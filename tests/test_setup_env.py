import pytest
from dotenv import dotenv_values

from scripts.setup_env import PRIVATE_KEYS, ROOT, setup


def test_setup_generates_private_url_safe_values_without_printing_them(tmp_path, capsys):
    (tmp_path / ".env.example").write_bytes((ROOT / ".env.example").read_bytes())
    assert setup(tmp_path)
    values = dotenv_values(tmp_path / ".env")
    output = capsys.readouterr().out
    assert len({values[key] for key in PRIVATE_KEYS}) == len(PRIVATE_KEYS)
    for key in PRIVATE_KEYS:
        value = values[key]
        assert len(value) >= 40 and value not in output and "replace-" not in value
        assert all(character.isalnum() or character in "-_" for character in value)
    assert values["LEDGER_READER_PASSWORD"] in values["EXECUTION_DATABASE_URL"]


def test_setup_preserves_existing_configuration_without_reading_template(tmp_path):
    original = b"PRIVATE_EXISTING_CONFIGURATION=unchanged\n"
    target = tmp_path / ".env"
    target.write_bytes(original)
    assert setup(tmp_path) is False
    assert target.read_bytes() == original


def test_incomplete_template_fails_before_writing_credentials(tmp_path):
    (tmp_path / ".env.example").write_text("LEDGER_APP_TOKEN=placeholder\n")
    with pytest.raises(ValueError, match="missing"):
        setup(tmp_path)
    assert not (tmp_path / ".env").exists()
