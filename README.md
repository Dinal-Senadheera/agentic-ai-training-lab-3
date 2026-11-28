# Agentic AI Training: Lab 3, Spec-Driven Development with BMAD

Spec-Driven Development with the BMAD Method. The Data Engineering for AI lab is on the
`data-engineering-lab` branch.

## Get the code

```
git clone https://github.com/Dinal-Senadheera/agentic-ai-training-lab-3.git
cd agentic-ai-training-lab-3
```

BMAD v7 (preview) is already installed in `.claude/skills/`, pinned to one tested commit
(`e435a22`, recorded in `skills-lock.json`). You do not need Node.js or the Skills CLI.

## Before the lab

1. Install Git, uv and Claude Code, and sign in to Claude Code with your Claude Pro account.
2. Check everything from the repository root:
   - Windows PowerShell: `powershell -ExecutionPolicy Bypass -File scripts\check_prereqs.ps1`
   - macOS, Linux or Git Bash: `bash scripts/check_prereqs.sh`

## Start

Open Claude Code from the repository root:

```
claude
```

In Claude Code, run `/bmad setup`, then `/bmad status`. Setup creates `_bmad/`.
If BMAD offers an update, decline it: the lab is pinned to the tested version.

Run tests at any time with `uv run --with pytest pytest -v`.
