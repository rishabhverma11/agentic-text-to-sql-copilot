"""Best-effort source/history scan. Prints paths and rule names, never secrets."""
import re
import subprocess
from pathlib import Path
from dotenv import dotenv_values
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(["git", "-c", f"safe.directory={ROOT.as_posix()}", *args], cwd=ROOT)


def scan():
    values = dotenv_values(ROOT / ".env")
    secrets = {k:v for k,v in values.items() if v and any(word in k for word in ("TOKEN", "PASSWORD", "SECRET"))}
    for key, value in values.items():
        if value and value.startswith("postgresql"):
            password = make_url(value).password
            if password:
                secrets[f"{key} password"] = password
    rules = {
        "private-key": rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
        "aws-access-key": rb"(?:AKIA|ASIA)[0-9A-Z]{16}",
        "openai-key": rb"sk-(?:proj-)?[A-Za-z0-9_-]{40,}",
        "github-token": rb"(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})",
        "gitlab-token": rb"glpat-[A-Za-z0-9_-]{20,}",
        "slack-token": rb"xox[baprs]-[A-Za-z0-9-]{20,}",
        "google-api-key": rb"AIza[A-Za-z0-9_-]{35}",
        "huggingface-token": rb"hf_[A-Za-z0-9]{30,}",
    }
    findings = []
    def inspect(label, content):
        for key, value in secrets.items():
            if len(value) >= 8 and value.encode() in content:
                findings.append((label, key))
        for key, pattern in rules.items():
            if re.search(pattern, content):
                findings.append((label, key))
    files = git("ls-files", "-co", "--exclude-standard").decode().splitlines()
    for name in files:
        path = ROOT / name
        if path.is_file():
            inspect(name, path.read_bytes())
    objects = git("rev-list", "--objects", "--all").decode().splitlines()
    for line in objects:
        object_id, _, name = line.partition(" ")
        if git("cat-file", "-t", object_id).strip() == b"blob":
            inspect(f"history:{name}", git("cat-file", "blob", object_id))
    for label, rule in findings:
        print(f"REVIEW {label}: {rule}")
    print(f"Inspected {len(files)} candidate files and {len(objects)} Git objects; {len(findings)} findings.")
    return bool(findings)


if __name__ == "__main__":
    raise SystemExit(scan())
