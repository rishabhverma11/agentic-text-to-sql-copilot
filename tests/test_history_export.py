import json

import pytest

from scripts.export_visible_history import ROOT, export


def record(kind, **payload):
    return {"timestamp": "2026-12-30T11:00:00Z", "type": kind, "payload": payload}


def source_file(tmp_path, records):
    path = tmp_path / "session.jsonl"
    path.write_text("\n".join(json.dumps(row) for row in records), encoding="utf-8")
    return path


def test_export_selects_visible_text_and_redacts_private_fields(tmp_path, monkeypatch):
    monkeypatch.setattr("scripts.export_visible_history.dotenv_values", lambda path: {"LEDGER_APP_TOKEN": "private-token-marker"})
    records = [record("session_meta", cwd=str(ROOT)),
        record("response_item", type="message", role="developer", content=[{"type":"input_text", "text":"hidden-instructions-marker"}]),
        record("response_item", type="reasoning", text="private-reasoning-marker"),
        record("response_item", type="function_call_output", output="tool-secret-marker"),
        record("response_item", type="message", role="user", content=[{"type":"input_text", "text":"<external_codex_apps_open_page>private-context</external_codex_apps_open_page>"}]),
        record("response_item", type="message", role="user", content=[{"type":"input_text", "text":f"Question at {ROOT}, user@example.com, private-token-marker"}]),
        record("response_item", type="message", role="assistant", phase="analysis", content=[{"type":"output_text", "text":"hidden-assistant-marker"}]),
        record("response_item", type="message", role="assistant", phase="final_answer", content=[{"type":"output_text", "text":"Visible answer"}])]
    output = tmp_path / "export"
    export(source_file(tmp_path, records), output)
    transcript = (output / "codex-visible-transcript.md").read_text(encoding="utf-8")
    for private in ("hidden-instructions-marker", "private-reasoning-marker", "tool-secret-marker", "private-context", "hidden-assistant-marker", "private-token-marker", "user@example.com", str(ROOT)):
        assert private not in transcript
    assert "Visible answer" in transcript and "[WORKSPACE]" in transcript
    manifest = json.loads((output / "codex-visible-manifest.json").read_text())
    assert manifest["visible_message_count"] == 2 and manifest["automatic_redactions"]["configured credential"] == 1


@pytest.mark.parametrize("metadata,context", [
    ({"cwd": "C:/unrelated-project"}, []),
    ({"cwd": str(ROOT)}, [record("turn_context", model="codex-auto-review")]),
])
def test_export_refuses_unrelated_and_internal_review_sessions(tmp_path, metadata, context):
    path = source_file(tmp_path, [record("session_meta", **metadata), *context])
    output = tmp_path / "export"
    with pytest.raises(ValueError):
        export(path, output)
    assert not output.exists()
