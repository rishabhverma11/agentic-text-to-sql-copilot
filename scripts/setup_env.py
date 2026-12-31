"""Create private local credentials for a new checkout; never replace .env."""
import os
from pathlib import Path
import secrets

ROOT = Path(__file__).resolve().parents[1]
PRIVATE_KEYS = (
    "POSTGRES_PASSWORD", "LEDGER_READER_PASSWORD", "LEDGER_INGEST_PASSWORD",
    "LEDGER_SEARCH_PASSWORD", "LEDGER_APP_TOKEN",
)


def setup(directory=ROOT):
    target = directory / ".env"
    if target.exists():
        print("Existing .env preserved. No credentials or database data changed.")
        return False
    lines = (directory / ".env.example").read_text(encoding="utf-8").splitlines()
    found = {line.split("=", 1)[0] for line in lines if "=" in line}
    if not set(PRIVATE_KEYS) <= found:
        raise ValueError("Environment template is missing required credential keys.")
    values = {key: secrets.token_urlsafe(32) for key in PRIVATE_KEYS}
    for index, line in enumerate(lines):
        key = line.split("=", 1)[0]
        if key in values:
            lines[index] = key + "=" + values[key]
    content = "\n".join(lines) + "\n"
    # Exclusive creation also protects against a concurrent setup process.
    descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)
    print("Created private .env with independent random credentials.")
    print("Open .env locally and copy LEDGER_APP_TOKEN into the app. Do not publish this file.")
    return True


if __name__ == "__main__":
    setup()
