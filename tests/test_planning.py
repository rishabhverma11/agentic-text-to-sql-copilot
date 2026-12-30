from copy import deepcopy
import pytest

from agent.plan_models import PlanChoice
from agent.sql_generator import compile_sql
from agent.sql_validation import SQLValidationError, validate_sql


def choose(knowledge, table, aggregation):
    return next(r.id for r in knowledge.semantic_layer if r.table == table and r.aggregation == aggregation)


@pytest.mark.parametrize("table,aggregation,groups,premium", [
    ("retail.customers","COUNT",[],False),
    ("retail.products","AVG",[],False),
    ("retail.orders","SUM",[],False),
    ("retail.orders","SUM",["retail.customers.city"],False),
    ("retail.orders","SUM",[],True),
])
def test_five_required_plans(planning, context, knowledge, monkeypatch, table, aggregation, groups, premium):
    filters = [r.id for r in knowledge.semantic_layer if premium and r.kind == "filter"]
    choice = PlanChoice(status="ready", metric_id=choose(knowledge, table, aggregation), group_by=groups, filter_ids=filters)
    monkeypatch.setattr(planning, "select_plan", lambda *args: choice)
    question = "How many customers do we have?" if aggregation == "COUNT" else "Business metric"
    result = planning.create_sql_plan(question, context)
    assert result["status"] == "plan_ready"
    plan = result["sql_plan"]
    sql = validate_sql(compile_sql(plan), plan)
    assert aggregation + "(" in sql
    assert plan["tables"] == sorted({table} | ({"retail.customers"} if groups or premium else set()))
    assert len(plan["joins"]) == int(bool(groups or premium))


def test_glossary_recovers_rule_outside_top_k(planning, context, knowledge, monkeypatch):
    ctx = deepcopy(context)
    ctx["context_chunks"] = [c for c in ctx["context_chunks"] if c["document_type"] != "semantic_layer"]
    choice = PlanChoice(status="ready", metric_id="semantic:"+choose(knowledge, "retail.products", "AVG"))
    monkeypatch.setattr(planning, "select_plan", lambda *a: choice)
    assert planning.create_sql_plan("Average product price", ctx)["status"] == "plan_ready"


def test_unknown_rule_requires_clarification(planning, context, monkeypatch):
    monkeypatch.setattr(planning, "select_plan", lambda *a: PlanChoice(status="ready", metric_id="invented"))
    assert planning.create_sql_plan("Business metric", context)["status"] == "clarification_required"


def test_explicit_dimension_survives_model_omission(planning, context, knowledge, monkeypatch):
    monkeypatch.setattr(planning, "select_plan", lambda *a: PlanChoice(status="ready", metric_id=choose(knowledge,"retail.orders","SUM")))
    plan = planning.create_sql_plan("Revenue by customer city",context)["sql_plan"]
    assert plan["group_by"] == ["retail.customers.city"]
    assert len(plan["joins"]) == 1


def test_aggregate_fanout_is_rejected(planning, context, knowledge):
    columns, rules, _ = planning.build_catalog(context)
    choice = PlanChoice(status="ready", metric_id=choose(knowledge,"retail.customers","COUNT"), group_by=["retail.orders.status"])
    with pytest.raises(ValueError, match="duplicate metric"):
        planning.build_plan("Customers by order status", choice, columns, rules, context)


def simple_plan(planning, context, knowledge):
    columns, rules, _ = planning.build_catalog(context)
    return planning.build_plan("Revenue", PlanChoice(status="ready", metric_id=choose(knowledge,"retail.orders","SUM")), columns, rules, context)


@pytest.mark.parametrize("sql", [
    "DELETE FROM retail.orders", "SELECT * FROM retail.orders AS o", "SELECT SUM(o.amount) FROM retail.orders AS o; DROP TABLE retail.orders",
    "SELECT pg_sleep(1) FROM retail.orders AS o", "SELECT SUM(o.amount) FROM private.orders AS o",
    "SELECT SUM(amount) FROM retail.orders AS o", "SELECT SUM(o.amount) FROM retail.orders AS o WHERE o.status='cancelled'",
    "WITH x AS (SELECT 1) SELECT SUM(o.amount) FROM retail.orders AS o", "SELECT SUM(o.amount) FROM retail.orders AS o FOR UPDATE",
    "SELECT SUM(o.amount) FROM retail.orders AS o WHERE o.status='completed' OR 1=1",
    "SELECT SUM(orders.amount) FROM retail.orders WHERE orders.status='completed'",
])
def test_sql_attack_and_plan_disagreement(planning, context, knowledge, sql):
    with pytest.raises(SQLValidationError):
        validate_sql(sql, simple_plan(planning, context, knowledge))


def test_parameter_binding_keeps_injection_as_value(planning, context, knowledge):
    plan = simple_plan(planning, context, knowledge)
    plan["filters"][0]["value"] = "x'; DROP TABLE retail.orders; --"
    validated = validate_sql(compile_sql(plan), plan)
    assert "DROP TABLE" in validated  # Remains a single string literal, never code.
    bound = compile_sql(plan, bind_values=True)
    assert ":filter_0" in bound and "DROP TABLE" not in bound


def test_numeric_filter_cannot_match_substring(planning, context, knowledge):
    columns, rules, _ = planning.build_catalog(context)
    choice = PlanChoice(status="ready",metric_id=choose(knowledge,"retail.products","AVG"),literal_filters=[{"column":"retail.products.price","operator":">","value":1}])
    with pytest.raises(ValueError,match="not explicit"):
        planning.build_plan("Average product price above 10",choice,columns,rules,context)
