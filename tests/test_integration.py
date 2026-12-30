"""Real services are opt-in; trusted SQL supplies independent expected values."""
from uuid import uuid4
import pytest
from sqlalchemy import text
from langgraph.types import Command

from agent.memory import DEFAULT_OWNER, thread_config, approval_fingerprint
from agent.plan_models import PlanChoice
from agent.planner import build_catalog, create_sql_plan
from agent.sql_generator import compile_sql
from agent.sql_validation import validate_sql
from agent.execution import execute_approved, verify_reader, reader_engine
from rag.retrieval_store import get_active_scope, fetch_schema_chunks, fetch_rule_chunks

CASES = [
    ("How many customers do we have?", "retail.customers", "COUNT", [], False,
     "SELECT COUNT(*) FROM retail.customers"),
    ("What is the average product price?", "retail.products", "AVG", [], False,
     "SELECT AVG(price) FROM retail.products"),
    ("What is the completed-orders revenue?", "retail.orders", "SUM", [], False,
     "SELECT SUM(amount) FROM retail.orders WHERE status='completed'"),
    ("Show completed-orders revenue by customer city.", "retail.orders", "SUM", ["retail.customers.city"], False,
     "SELECT c.city,SUM(o.amount) FROM retail.orders o JOIN retail.customers c ON c.customer_id=o.customer_id WHERE o.status='completed' GROUP BY c.city"),
    ("What is the completed-orders revenue from premium customers?", "retail.orders", "SUM", [], True,
     "SELECT SUM(o.amount) FROM retail.orders o JOIN retail.customers c ON c.customer_id=o.customer_id WHERE o.status='completed' AND c.tier='Premium'"),
]


def actual_context():
    scope = get_active_scope()
    chunks = fetch_schema_chunks(scope)
    return {"status":"retrieved","knowledge_version":scope["version"],"scope":scope,"tables":[c["metadata"]["tables"][0] for c in chunks],"context_chunks":chunks}


def comparable(rows):
    return sorted(tuple(str(v) if v is not None else None for v in row) for row in rows)


@pytest.mark.integration
@pytest.mark.parametrize("question,table,aggregation,groups,premium,trusted", CASES)
def test_real_reader_execution_against_trusted_sql(monkeypatch,question,table,aggregation,groups,premium,trusted):
    context = actual_context()
    rules = {c["metadata"]["semantic_rule"]["id"]:c["metadata"]["semantic_rule"] for c in fetch_rule_chunks(context["scope"],tables=context["tables"])}
    metric = next(i for i,r in rules.items() if r["table"] == table and r["aggregation"] == aggregation)
    filters = [i for i,r in rules.items() if premium and r["kind"] == "filter"]
    monkeypatch.setattr("agent.planner.select_plan",lambda *a:PlanChoice(status="ready",metric_id=metric,filter_ids=filters,group_by=groups))
    plan = create_sql_plan(question,context)["sql_plan"]
    state = {"owner":DEFAULT_OWNER,"thread_id":str(uuid4()),"turn_id":str(uuid4()),"original_question":question,"question":question,"rag_context":context,"sql_plan":plan,"sql":validate_sql(compile_sql(plan),plan),"approved":True}
    state["approval_id"] = approval_fingerprint(state)
    from agent.approval import revalidate_plan
    revalidate_plan(state)
    result = execute_approved(state)
    engine = reader_engine()
    try:
        with engine.connect() as conn:
            expected = conn.execute(text(trusted)).all()
        assert comparable(result["rows"]) == comparable(expected)
        assert result["returned_row_count"] == len(expected)
    finally:
        engine.dispose()


@pytest.mark.integration
def test_real_role_and_unapproved_execution():
    engine = reader_engine()
    try:
        with engine.connect() as conn:
            verify_reader(conn,["retail.customers"])
        with pytest.raises(ValueError,match="approval"):
            execute_approved({"approved":False})
    finally:
        engine.dispose()


@pytest.mark.integration
def test_real_result_row_cap(monkeypatch):
    from agent.planner import build_plan
    monkeypatch.setattr("agent.execution.MAX_ROWS",2)
    monkeypatch.setattr("agent.sql_validation.MAX_ROWS",2)
    context = actual_context()
    columns, rules, _ = build_catalog(context)
    plan = build_plan("List customer IDs",PlanChoice(status="ready",select_columns=["retail.customers.customer_id"]),columns,rules,context)
    state = {"owner":DEFAULT_OWNER,"thread_id":str(uuid4()),"turn_id":str(uuid4()),"original_question":"List customer IDs","sql_plan":plan,"sql":validate_sql(compile_sql(plan),plan),"approved":True}
    state["approval_id"] = approval_fingerprint(state)
    result = execute_approved(state)
    assert result["returned_row_count"] == 2 and len(result["rows"]) == 2 and result["truncated"]


@pytest.mark.integration
def test_publication_lock_prevents_check_execute_race():
    import os
    from agent.approval import publication_guard
    from agent.settings import database_engine
    scope = get_active_scope()
    writer = database_engine(os.environ["KNOWLEDGE_WRITE_URL"])
    try:
        with publication_guard({"sql_plan":{"scope":scope}}):
            with writer.begin() as connection:
                acquired = connection.execute(text("SELECT pg_try_advisory_xact_lock(hashtextextended(:scope,0))"),{"scope":f"{scope['tenant']}:{scope['group']}"}).scalar()
                assert acquired is False
    finally:
        writer.dispose()


@pytest.mark.ollama
@pytest.mark.parametrize("question,table,aggregation,groups,premium,trusted", CASES)
def test_real_ollama_end_to_end(question,table,aggregation,groups,premium,trusted):
    from agent.graph import graph
    thread, turn = str(uuid4()), str(uuid4())
    config = thread_config(thread,DEFAULT_OWNER)
    state = graph.invoke({"question":question,"turn_id":turn,"thread_id":thread,"owner":DEFAULT_OWNER},config)
    assert state["status"] == "awaiting_approval", {"status":state["status"],"message":state.get("message")}
    assert state["sql_plan"]["metric"]["table"] == table
    assert state["sql_plan"]["metric"]["aggregation"] == aggregation
    assert state["sql_plan"]["group_by"] == groups
    state = graph.invoke(Command(resume={"approved":True,"approval_id":state["approval_id"]}),config)
    assert state["status"] == "completed", state.get("message")
    engine = reader_engine()
    try:
        with engine.connect() as conn:
            expected = conn.execute(text(trusted)).all()
        assert comparable(state["result"]["rows"]) == comparable(expected)
    finally:
        engine.dispose()


@pytest.mark.ollama
def test_real_followup_and_preference():
    from agent.graph import graph
    from agent.memory import save_preference, delete_preference
    owner = {**DEFAULT_OWNER, "user_id":"integration-followup-"+uuid4().hex}
    thread = str(uuid4())
    config = thread_config(thread,owner)
    def query(question, thread_id, cfg):
        state = graph.invoke({"question":question,"turn_id":str(uuid4()),"thread_id":thread_id,"owner":owner},cfg)
        assert state["status"] == "awaiting_approval", state.get("message")
        return graph.invoke(Command(resume={"approved":True,"approval_id":state["approval_id"]}),cfg)
    first = query("What is the completed-orders revenue?",thread,config)
    assert first["status"] == "completed"
    second = query("What about premium customers?",thread,config)
    assert second["status"] == "completed", second.get("message")
    engine = reader_engine()
    try:
        with engine.connect() as conn:
            expected = conn.execute(text(CASES[-1][-1])).all()
        assert comparable(second["result"]["rows"]) == comparable(expected)
        save_preference("paid_payments",owner)
        new_thread = str(uuid4())
        third = query("What is the revenue?",new_thread,thread_config(new_thread,owner))
        assert third["status"] == "completed"
        assert third["sql_plan"]["metric"]["table"] == "retail.payments"
    finally:
        delete_preference(owner)
        engine.dispose()
