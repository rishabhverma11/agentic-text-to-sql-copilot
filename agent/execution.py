from agent.settings import database_engine
"""Execute only a server-validated, owner-approved plan using a reader role."""
import json
import math
import os
from datetime import date, datetime
from decimal import Decimal
from time import perf_counter

from sqlalchemy import create_engine, inspect, text

from agent.settings import ALLOWED_SCHEMAS, MAX_ROWS, QUERY_TIMEOUT_MS
from agent.sql_generator import compile_sql
from agent.sql_validation import validate_sql
from agent.memory import approval_fingerprint


def reader_engine():
    # No administrative fallback: SOURCE_DATABASE_URL already uses ledger_reader.
    url = os.getenv("EXECUTION_DATABASE_URL") or os.environ["SOURCE_DATABASE_URL"]
    return database_engine(url)


def json_value(value):
    if isinstance(value, Decimal):
        return str(value)  # Preserve decimal precision in JSON and the UI.
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise ValueError("Unsupported result type.")


def verify_reader(conn, tables):
    role = conn.execute(text("SELECT rolsuper,rolcreaterole,rolcreatedb,rolbypassrls FROM pg_roles WHERE rolname=current_user")).one()
    if any(role):
        raise ValueError("Execution role is too privileged.")
    # Runtime credentials must have no write/ownership powers on business tables.
    for table in tables:
        if table.split(".", 1)[0] not in ALLOWED_SCHEMAS:
            raise ValueError("Unauthorized business schema.")
        allowed = conn.execute(text("""
            SELECT has_table_privilege(current_user,:table,'SELECT'),
                   has_table_privilege(current_user,:table,'INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER'),
                   pg_has_role(current_user,c.relowner,'USAGE')
            FROM pg_class c WHERE c.oid=CAST(:table AS regclass)
        """), {"table": table}).one()
        if not allowed[0] or allowed[1] or allowed[2]:
            raise ValueError("Execution requires a SELECT-only role.")


def execute_approved(state):
    if not state.get("approved") or state.get("approval_id") != approval_fingerprint(state):
        raise ValueError("Exact query approval is required.")
    plan = state["sql_plan"]
    if validate_sql(state["sql"], plan) != state["sql"]:
        raise ValueError("Validated SQL changed.")
    start = perf_counter()
    engine = reader_engine()
    try:
        with engine.begin() as conn:
            conn.execute(text("SET TRANSACTION READ ONLY"))
            conn.execute(text("SELECT set_config('statement_timeout',:timeout,true)"), {"timeout": str(QUERY_TIMEOUT_MS)})
            conn.execute(text("SELECT set_config('lock_timeout','1000',true)"))
            verify_reader(conn, plan["tables"])
            inspector = inspect(conn)
            for table in plan["tables"]:
                schema, name = table.split(".", 1)
                if not inspector.has_table(name, schema=schema):
                    raise ValueError("Physical schema changed.")
            # Recompile only the saved plan. No SQL submitted by the browser is used.
            query = compile_sql(plan, bind_values=True).rstrip(";") + " LIMIT :result_limit"
            params = {f"filter_{i}": f["value"] for i, f in enumerate(plan["filters"])}
            params["result_limit"] = MAX_ROWS + 1
            result = conn.execute(text(query), params)
            columns = list(result.keys())
            values = result.fetchmany(MAX_ROWS + 1)
            rows = [[json_value(v) for v in row] for row in values[:MAX_ROWS]]
            payload = {"columns": columns, "rows": rows, "returned_row_count": len(rows), "truncated": len(values) > MAX_ROWS}
            if len(json.dumps(payload).encode()) > 1_000_000:
                raise ValueError("Results exceed the response size limit.")
        payload["duration_ms"] = round((perf_counter() - start)*1000, 2)
        return payload
    finally:
        engine.dispose()


def format_answer(result, plan):
    rows = result["rows"]
    if plan.get("metric") and not plan.get("group_by") and len(rows) == 1:
        value = rows[0][0]
        if value is None:
            return f"{plan['metric']['name']}: no matching non-NULL values."
        return f"{plan['metric']['name']}: {value}."
    qualifier = " Results were truncated." if result["truncated"] else ""
    return f"Returned {result['returned_row_count']} result rows.{qualifier} The table shows the query results; this is not a count of all underlying business records."
