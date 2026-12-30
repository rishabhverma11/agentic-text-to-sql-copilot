"""Human interrupt and independent checks immediately before reader execution."""
from langgraph.types import interrupt
from contextlib import contextmanager
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
import httpx

from agent.memory import approval_fingerprint, execution_receipt, claim_execution, save_execution
from agent.nodes import finish_turn
from agent.plan_models import PlanChoice
from agent.planner import build_catalog, build_plan
from agent.execution import execute_approved, format_answer
from agent.sql_validation import validate_sql
from agent.observability import measured, event
from rag.retrieval_store import checked_scope, fetch_rule_chunks, engine as knowledge_engine


@contextmanager
def publication_guard(state):
    # Ingestion takes the matching exclusive transaction lock. Keep publication
    # fixed between the final knowledge check and completion of the reader query.
    scope = state["sql_plan"]["scope"]
    with knowledge_engine.begin() as connection:
        connection.execute(text("SELECT pg_advisory_xact_lock_shared(hashtextextended(:scope,0))"), {"scope": f"{scope['tenant']}:{scope['group']}"})
        yield


def prepare_approval(state):
    update = {"approval_id": approval_fingerprint(state), "status": "awaiting_approval", "message": "Review the validated SQL and business plan, then approve or reject."}
    update.update(finish_turn({**state, **update}))
    return update


def human_approval(state):
    # Interrupts restart this node on resume; there are no side effects before it.
    decision = interrupt({"approval_id": state["approval_id"], "turn_id": state["turn_id"], "sql": state["sql"]})
    approved = isinstance(decision, dict) and decision.get("approved") is True and decision.get("approval_id") == state["approval_id"]
    event("human_approval", approved=approved)
    return {"approved": approved, "status": "approved" if approved else "rejected", "message": "Query approved." if approved else "Query rejected. No SQL was executed."}


def revalidate_plan(state):
    context = state["rag_context"]
    scope = checked_scope(context)
    owner = state["owner"]
    if scope["tenant"] != owner["tenant"] or scope["group"] != owner["group"]:
        raise ValueError("Authorization scope changed.")
    plan = state["sql_plan"]
    extra = fetch_rule_chunks(scope, tables=plan["tables"])
    current = {**context, "context_chunks": context["context_chunks"] + extra}
    columns, rules, _ = build_catalog(current)
    metric_id = plan["metric"]["id"] if plan["metric"] else None
    sources = {item["source"] for item in plan["filters"]} - {"user_question", metric_id}
    choice = PlanChoice(status="ready", metric_id=metric_id, filter_ids=sorted(sources), group_by=plan["group_by"], select_columns=plan["select_columns"], literal_filters=[{k:f[k] for k in ("column", "operator", "value")} for f in plan["filters"] if f["source"] == "user_question"])
    rebuilt = build_plan(state["question"], choice, columns, rules, current)
    for key in ("metric", "tables", "joins", "group_by", "select_columns", "scope"):
        if rebuilt[key] != plan[key]:
            raise ValueError("Approved plan no longer matches the schema or knowledge.")
    import json
    if sorted(json.dumps(f, sort_keys=True) for f in rebuilt["filters"]) != sorted(json.dumps(f, sort_keys=True) for f in plan["filters"]):
        raise ValueError("Approved filters changed.")
    if validate_sql(state["sql"], plan) != state["sql"]:
        raise ValueError("SQL validation changed.")


def execute_sql(state):
    try:
        if not state.get("approved") or state["approval_id"] != approval_fingerprint(state):
            raise ValueError("Approval is missing or stale.")
        with publication_guard(state):
            measured("pre_execution_validation", revalidate_plan, state)
            previous = execution_receipt(state["approval_id"], state["owner"])
            if previous is not None:
                return {"result": previous, "status": "executed"}
            # Durable claim is written before the query. A crash cannot replay it.
            claim_execution(state["approval_id"], state["owner"])
            result = measured("sql_execution", execute_approved, state)
            save_execution(state["approval_id"], state["owner"], result)
            return {"result": result, "status": "executed"}
    except (ValueError, RuntimeError, SQLAlchemyError, httpx.HTTPError, KeyError, TypeError) as exc:
        event("execution_failure", error_type=type(exc).__name__)
        return {"result": None, "status": "execution_error", "message": "The approved query could not run safely. Check service readiness or submit a new question; this approval will not execute again."}


def generate_answer(state):
    return {"status": "completed", "message": format_answer(state["result"], state["sql_plan"])}


def answer_knowledge(state):
    checked_scope(state["rag_context"])
    chunks = [c for c in state["rag_context"]["context_chunks"] if c["document_type"] == "business_glossary"][:3]
    if not chunks:
        return {"status": "clarification_required", "message": "No approved business definition was retrieved. Please specify the term."}
    return {"status": "knowledge_answer", "message": "\n\n".join(c["content"][:2000] for c in chunks)}
