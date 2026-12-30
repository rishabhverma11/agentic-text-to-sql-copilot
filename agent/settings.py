"""Small shared settings; secrets remain in the environment."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def positive_int(name: str, default: int, maximum: int) -> int:
    value = int(os.getenv(name, str(default)))
    if not 1 <= value <= maximum:
        raise ValueError(f"Invalid {name} configuration")
    return value


MAX_ROWS = positive_int("LEDGER_MAX_ROWS", 100, 1000)
QUERY_TIMEOUT_MS = positive_int("LEDGER_QUERY_TIMEOUT_MS", 5000, 60000)
ALLOWED_SCHEMAS = tuple(s.strip() for s in os.getenv("LEDGER_ALLOWED_SCHEMAS", "retail").split(",") if s.strip())


def database_engine(url: str):
    from sqlalchemy import create_engine, event
    from sqlalchemy.engine import make_url
    driver = make_url(url).drivername
    args = {"timeout": 5} if "pg8000" in driver else {"connect_timeout": 5}
    engine = create_engine(url, pool_pre_ping=True, connect_args=args)

    @event.listens_for(engine, "connect")
    def set_timeout(connection, _):
        cursor = connection.cursor()
        try:
            cursor.execute("SET statement_timeout = 5000")
            connection.commit()
        finally:
            cursor.close()
    return engine
