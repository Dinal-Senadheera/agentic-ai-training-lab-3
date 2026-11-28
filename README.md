# Agentic AI Training: Lab 3

Two hands-on labs:

| Lab | Where |
| --- | --- |
| Data Engineering for AI: hardening agentic retrieval | `data-engineering-lab/` |
| Spec-Driven Development with the BMAD Method | this folder (the repository root) |

## Get the code

```
git clone https://github.com/Dinal-Senadheera/agentic-ai-training-lab-3.git
cd agentic-ai-training-lab-3
```

## Data Engineering for AI lab

Python 3.10 or newer, standard library only. No API keys, no packages.

```
cd data-engineering-lab
python lab_agent_retrieval.py
```

On macOS or Linux use `python3`. The script prints the naive retriever's three failures, then the
eval suite, which reports "not implemented" until you finish Exercise 3.

## Spec-Driven Development with BMAD lab

BMAD v7 (preview) is already installed in `.claude/skills/`, pinned to one tested commit
(`e435a22`, recorded in `skills-lock.json`). You do not need Node.js or the Skills CLI.

### Before the lab

1. Install Git, uv and Claude Code, and sign in to Claude Code with your Claude Pro account.
2. Check everything from the repository root:
   - Windows PowerShell: `powershell -ExecutionPolicy Bypass -File scripts\check_prereqs.ps1`
   - macOS, Linux or Git Bash: `bash scripts/check_prereqs.sh`

### Start

Open Claude Code from the repository root (not from `data-engineering-lab/`):

```
claude
```

In Claude Code, run `/bmad setup`, then `/bmad status`. Setup creates `_bmad/`.
If BMAD offers an update, decline it: the lab is pinned to the tested version.

Run tests at any time with `uv run --with pytest pytest -v`.
