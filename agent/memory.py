import os
import json
import sqlite3
import hashlib

from pathlib import Path
from contextlib import closing
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")

os.environ.setdefault(
    "LANGGRAPH_STRICT_MSGPACK",
    "true"
)

from langgraph.checkpoint.sqlite import SqliteSaver


# Create memory directory.

MEMORY_DIR = ROOT / "data" / "agent_memory"

MEMORY_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ------------------------------------
# Short-term memory: Checkpointer
# ------------------------------------

connection = sqlite3.connect(
    MEMORY_DIR / "checkpoints.sqlite",
    check_same_thread=False
)

checkpointer = SqliteSaver(connection)


# ------------------------------------
# Trusted local user identity
# ------------------------------------

TENANT = os.getenv("LEDGER_TENANT", "retail_demo")

GROUP = os.getenv("LEDGER_ACCESS_GROUP", "analyst")

USER = os.getenv("LEDGER_USER_ID", "local_analyst")


NAMESPACE = hashlib.sha256(
    json.dumps([TENANT, GROUP, USER]).encode()
).hexdigest()


def thread_config(thread_id):

    return {
        "configurable": {
            "thread_id": f"{NAMESPACE}:{thread_id}"
        }
    }


# ------------------------------------
# Long-term preference storage
# ------------------------------------

PREFERENCES_DB = MEMORY_DIR / "preferences.sqlite"


with closing(sqlite3.connect(PREFERENCES_DB)) as db:

    db.execute("""
        CREATE TABLE IF NOT EXISTS preferences (
            namespace TEXT PRIMARY KEY,
            revenue_basis TEXT NOT NULL
        )
    """)

    db.commit()


def get_preference():

    with closing(sqlite3.connect(PREFERENCES_DB)) as db:

        row = db.execute(
            """
            SELECT revenue_basis
            FROM preferences
            WHERE namespace = ?
            """,
            (NAMESPACE,)
        ).fetchone()

    return row[0] if row else "ask"


def save_preference(value):

    if value not in [
        "ask",
        "completed_orders",
        "paid_payments"
    ]:
        raise ValueError("Invalid preference.")

    with closing(sqlite3.connect(PREFERENCES_DB)) as db:

        db.execute(
            """
            INSERT INTO preferences (
                namespace,
                revenue_basis
            )
            VALUES (?, ?)

            ON CONFLICT(namespace)
            DO UPDATE SET
                revenue_basis = excluded.revenue_basis
            """,
            (NAMESPACE, value)
        )

        db.commit()

    return value


# ------------------------------------
# Safe response fields for React
# ------------------------------------

def public_result(state):

    context = state.get("rag_context") or {}

    return {
        "intent": state.get("intent"),
        "status": state.get("status"),
        "message": state.get("message"),

        "resolved_question": state.get("question"),

        "tables": context.get("tables", []),
        "joins": context.get("joins", []),

        "sql_plan": state.get("sql_plan", {}),

        "sql": (
            state.get("sql", "")
            if state.get("status") == "sql_validated"
            else ""
        ),

        "sql_attempts": state.get("sql_attempts", 0),

        "validation_error": state.get(
            "validation_error", ""
        )
    }