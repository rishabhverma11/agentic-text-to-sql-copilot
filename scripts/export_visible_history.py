"""Export a genuine LedgerAI Codex conversation for private review.

Only user text and explicitly visible assistant commentary/final messages are
selected. Hidden instructions, reasoning, tools and account metadata are omitted.
Raw source files are never copied. Output defaults to an ignored directory.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

from dotenv import dotenv_values
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[1]


def export(source, output):
    raw = source.read_bytes()
    records = [json.loads(line) for line in raw.splitlines() if line.strip()]
    metadata = records[0].get("payload", {})
    if Path(metadata.get("cwd", "")).resolve() != ROOT:
        raise ValueError("The source session does not belong to this workspace.")
    models = sorted({row["payload"]["model"] for row in records
        if row.get("type") == "turn_context" and isinstance(row.get("payload", {}).get("model"), str)})
    if any("review" in model.lower() for model in models):
        raise ValueError("Internal approval-review sessions must not be exported.")

    secrets = set()
    for key, value in dotenv_values(ROOT / ".env").items():
        if not value:
            continue
        if any(part in key for part in ("TOKEN", "PASSWORD", "SECRET")):
            secrets.add(value)
        if value.startswith("postgresql"):
            password = make_url(value).password
            if password:
                secrets.add(password)
    redactions = Counter()
    omissions = Counter()

    def redact(text):
        for secret in sorted(secrets, key=len, reverse=True):
            if len(secret) >= 6:
                redactions["configured credential"] += text.count(secret)
                text = text.replace(secret, "[REDACTED: configured credential]")
        text, count = re.subn(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[REDACTED: email address]", text)
        redactions["email address"] += count
        for path, label in ((ROOT, "[WORKSPACE]"), (Path.home(), "[USER_HOME]")):
            for spelling in {str(path), path.as_posix()}:
                text, count = re.subn(re.escape(spelling), lambda _: label, text, flags=re.I)
                redactions[label] += count
        return text

    messages = []
    for row in records:
        payload = row.get("payload", {})
        if row.get("type") != "response_item" or payload.get("type") != "message":
            omissions["non-message records, including tools/reasoning/metadata"] += 1
            continue
        role, phase = payload.get("role"), payload.get("phase")
        if role != "user" and not (role == "assistant" and phase in {"commentary", "final_answer"}):
            omissions["hidden or unrecognized message roles/phases"] += 1
            continue
        text = "\n".join(item.get("text", "") for item in payload.get("content", [])
            if item.get("type") in {"input_text", "output_text"})
        if role == "user" and text.lstrip().startswith(("<environment_context>", "# AGENTS.md instructions", "<external_codex_apps_open_page>")):
            omissions["injected environment/project instructions"] += 1
            continue
        messages.append({"timestamp": row.get("timestamp"), "role": role,
            "phase": phase, "text": redact(text)})

    output.mkdir(parents=True, exist_ok=True)
    transcript = output / "codex-visible-transcript.md"
    manifest = output / "codex-visible-manifest.json"
    if transcript.exists() or manifest.exists():
        raise FileExistsError("Choose a new output directory to preserve the earlier snapshot.")
    heading = ("# Genuine Codex visible-conversation snapshot\n\n"
        "Selected directly from a local session log. Redactions and omissions are in the manifest. "
        "This is a partial snapshot of an ongoing session, not the raw/full log or earlier ChatGPT history.\n\n")
    transcript.write_text(heading + "\n\n".join(
        f"## {number}. {item['role']} / {item['phase'] or 'user input'} / {item['timestamp']}\n\n{item['text']}"
        for number, item in enumerate(messages, 1)) + "\n", encoding="utf-8")
    details = {
        "source_filename": source.name,
        "source_snapshot_sha256": hashlib.sha256(raw).hexdigest(),
        "exported_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_model_labels": models,
        "model_label_note": "Observed log labels; not independent attestation of a serving snapshot.",
        "visible_message_count": len(messages),
        "first_visible_timestamp": messages[0]["timestamp"] if messages else None,
        "last_visible_timestamp": messages[-1]["timestamp"] if messages else None,
        "automatic_redactions": dict(redactions),
        "omissions": dict(omissions),
        "scope": "Only this LedgerAI primary session snapshot. No internal review sessions or earlier ChatGPT sessions.",
        "tool_omission_reason": "Tool payloads can contain credentials/local data. Actual test evidence is separately reported.",
        "privacy_review": "Automatic redaction requires human public-release review; output is ignored by Git by default.",
    }
    manifest.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(messages)} visible messages; raw logs, hidden instructions, reasoning and tools excluded.")
    print("Automatic redaction is incomplete by design; review before selecting a public copy.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "docs/ai-history/exports/local-review")
    arguments = parser.parse_args()
    export(arguments.source, arguments.output)
