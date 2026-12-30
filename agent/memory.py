"""SQLite state for one backend process; every public thread has an owner."""
import hashlib
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver
from agent.settings import ROOT

os.environ.setdefault("LANGGRAPH_STRICT_MSGPACK", "true")
MEMORY_DIR = Path(os.getenv("LEDGER_MEMORY_DIR", str(ROOT / "data" / "agent_memory")))
MEMORY_DIR.mkdir(parents=True, exist_ok=True)
connection = sqlite3.connect(MEMORY_DIR / "checkpoints.sqlite", check_same_thread=False)
connection.execute("PRAGMA journal_mode=WAL")
checkpointer = SqliteSaver(connection)
PREFERENCES_DB = MEMORY_DIR / "preferences.sqlite"
DEFAULT_OWNER = {"tenant": os.getenv("LEDGER_TENANT", "retail_demo"), "group": os.getenv("LEDGER_ACCESS_GROUP", "analyst"), "user_id": os.getenv("LEDGER_USER_ID", "local_analyst")}


def namespace(owner=None):
    owner = owner or DEFAULT_OWNER
    return hashlib.sha256(json.dumps([owner["tenant"], owner["group"], owner["user_id"]]).encode()).hexdigest()


def thread_config(thread_id, owner=None):
    return {"configurable": {"thread_id": f"{namespace(owner)}:{thread_id}"}}


with closing(sqlite3.connect(PREFERENCES_DB)) as db:
    db.executescript("""
        CREATE TABLE IF NOT EXISTS preferences(namespace TEXT PRIMARY KEY, revenue_basis TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS conversations(thread_id TEXT PRIMARY KEY, namespace TEXT NOT NULL,
            title TEXT NOT NULL, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS executions(fingerprint TEXT PRIMARY KEY, namespace TEXT NOT NULL,
            status TEXT NOT NULL, result TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
    """)
    db.commit()


def get_preference(owner=None):
    with closing(sqlite3.connect(PREFERENCES_DB)) as db:
        row = db.execute("SELECT revenue_basis FROM preferences WHERE namespace=?", (namespace(owner),)).fetchone()
    return row[0] if row else "ask"


def save_preference(value, owner=None):
    if value not in {"ask", "completed_orders", "paid_payments"}:
        raise ValueError("Invalid preference.")
    with closing(sqlite3.connect(PREFERENCES_DB)) as db:
        db.execute("INSERT INTO preferences VALUES(?,?) ON CONFLICT(namespace) DO UPDATE SET revenue_basis=excluded.revenue_basis", (namespace(owner), value))
        db.commit()
    return value


def delete_preference(owner=None):
    with closing(sqlite3.connect(PREFERENCES_DB)) as db:
        db.execute("DELETE FROM preferences WHERE namespace=?", (namespace(owner),))
        db.commit()


def claim_thread(thread_id, owner, title):
    with closing(sqlite3.connect(PREFERENCES_DB)) as db:
        db.execute("INSERT OR IGNORE INTO conversations(thread_id,namespace,title) VALUES(?,?,?)", (thread_id, namespace(owner), title[:100]))
        row = db.execute("SELECT namespace FROM conversations WHERE thread_id=?", (thread_id,)).fetchone()
        if row[0] != namespace(owner):
            raise PermissionError("Conversation not found.")
        db.execute("UPDATE conversations SET updated_at=CURRENT_TIMESTAMP WHERE thread_id=?", (thread_id,))
        db.commit()


def require_thread(thread_id, owner):
    with closing(sqlite3.connect(PREFERENCES_DB)) as db:
        row = db.execute("SELECT namespace FROM conversations WHERE thread_id=?", (thread_id,)).fetchone()
    if not row or row[0] != namespace(owner):
        raise PermissionError("Conversation not found.")


def list_threads(owner):
    with closing(sqlite3.connect(PREFERENCES_DB)) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute("SELECT thread_id,title,updated_at FROM conversations WHERE namespace=? ORDER BY updated_at DESC LIMIT 50", (namespace(owner),)).fetchall()
    return [dict(row) for row in rows]


def approval_fingerprint(state):
    # Binding contains no token: exact owner, request, publication, plan and SQL.
    payload = {key: state.get(key) for key in ("owner", "thread_id", "turn_id", "original_question", "sql_plan", "sql")}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def execution_receipt(fingerprint, owner):
    with closing(sqlite3.connect(PREFERENCES_DB)) as db:
        row = db.execute("SELECT status,result FROM executions WHERE fingerprint=? AND namespace=?", (fingerprint, namespace(owner))).fetchone()
    if not row:
        return None
    if row[0] == "done":
        return json.loads(row[1])
    raise RuntimeError("Execution already attempted; start a new question to avoid replay.")


def claim_execution(fingerprint, owner):
    with closing(sqlite3.connect(PREFERENCES_DB)) as db:
        try:
            db.execute("INSERT INTO executions(fingerprint,namespace,status) VALUES(?,?,'running')", (fingerprint, namespace(owner)))
            db.commit()
        except sqlite3.IntegrityError:
            raise RuntimeError("Execution already claimed.") from None


def save_execution(fingerprint, owner, result):
    with closing(sqlite3.connect(PREFERENCES_DB)) as db:
        db.execute("UPDATE executions SET status='done',result=? WHERE fingerprint=? AND namespace=?", (json.dumps(result), fingerprint, namespace(owner)))
        db.commit()


def public_result(state):
    context = state.get("rag_context") or {}
    status = state.get("status", "")
    return {
        "intent": state.get("intent"), "status": status, "message": state.get("message", ""),
        "resolved_question": state.get("question"), "tables": context.get("tables", []), "joins": context.get("joins", []),
        "sql_plan": {k:v for k,v in state.get("sql_plan", {}).items() if k != "explanation"},
        "sql": state.get("sql", "") if status in {"awaiting_approval", "approved", "completed", "rejected", "execution_error", "sql_validated"} else "",
        "sql_attempts": state.get("sql_attempts", 0), "validation_error": state.get("validation_error", ""),
        "turn_id": state.get("turn_id"), "approval_id": state.get("approval_id", ""),
        "result": state.get("result"),
    }
