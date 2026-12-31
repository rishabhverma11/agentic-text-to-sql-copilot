# GitHub preparation — publication pending approval

Suggested repository name: **agentic-text-to-sql-copilot**. At the start of this request the local branch was `master`, HEAD was `a48de02`, the working tree was clean and no remote was configured. Real source-baseline/incremental commits are preserved. Current changes and verification are in FINAL_SUBMISSION_REPORT.md. No push, public repository creation, history rewrite or squash has been performed.

Before publishing, personally review SECURITY_REVIEW.md, the selected redacted AI snapshot, source/seed ownership and the author identity already present in genuine Git history. Complete available genuine AI evidence and demo recording. Do not copy `.env`, user files, checkpoints, private data or raw sessions into Git. A limited zero-finding scan does not establish ownership or complete confidentiality.

The supplied workspace's .git is owned by the managed sandbox account. Git running as the desktop user detected this ownership difference during local commits. The commands below trust only the **current reviewed repository for that command**, without changing global Git configuration or filesystem ownership. Run them from this trusted project root. A normal fresh clone owned by your account generally does not need the per-command option.

## PowerShell commands after explicit approval

First create an **empty private** GitHub repository named `agentic-text-to-sql-copilot` in the approved account, without a generated README/license/gitignore. Sign in using your normal Git credential manager; never put a token in a remote URL. Choose a license only after resolving ownership; none is invented here.

```powershell
$copilotRepoPath = (Get-Location).Path.Replace('\', '/')
$copilotGitArgs = @('-c', "safe.directory=$copilotRepoPath")
git @copilotGitArgs status --short
git @copilotGitArgs branch --show-current
git @copilotGitArgs remote -v
git @copilotGitArgs diff --check
.\.venv\Scripts\python.exe scripts/secret_scan.py
git @copilotGitArgs log --oneline --decorate
```

Review results. Replace `YOUR_GITHUB_USERNAME` below with the approved account. These commands preserve the existing `master` branch/history and use no force push:

```powershell
git @copilotGitArgs remote add origin https://github.com/YOUR_GITHUB_USERNAME/agentic-text-to-sql-copilot.git
git @copilotGitArgs remote -v
git @copilotGitArgs push -u origin master
```

If `origin` already exists when you reach this step, inspect it and confirm the intended destination; do not blindly replace it. If the remote is not empty, inspect its history and resolve normally; do not force-push or rewrite the real project history. GitHub's current default branch can remain `master`; renaming it is unnecessary.

After reviewing the private repository's files/history/settings and obtaining separate explicit approval for public visibility, change visibility in GitHub settings. Do not treat this document as authorization to push or make anything public. Update the README clone URL only when an actual repository URL exists.
