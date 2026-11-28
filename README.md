# Agentic AI Training: Lab 3, Spec-Driven Development with BMAD

Spec-Driven Development with the BMAD Method. The Data Engineering for AI lab is on the
`data-engineering-lab` branch.

## Prerequisites

Install these first, then open a new terminal.

**Git** (needed to clone the repository)

- Windows: `winget install --id Git.Git -e`
- macOS: `xcode-select --install`
- Ubuntu or Debian: `sudo apt install git`

**uv and Python 3.11**

- Windows PowerShell: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
- macOS or Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Then, in a new terminal: `uv python install 3.11`

**Claude Code** (no Node.js needed)

- Windows PowerShell: `irm https://claude.ai/install.ps1 | iex`
- macOS, Linux or WSL: `curl -fsSL https://claude.ai/install.sh | bash`

Check each tool in a new terminal: `git --version`, `uv --version`, `claude --version` (prints a version
number followed by "(Claude Code)"). The first time you run `claude`, it opens a browser to sign in:
use your Claude Pro account (the free plan does not include Claude Code).

## Get the code

```
git clone https://github.com/Dinal-Senadheera/agentic-ai-training-lab-3.git
cd agentic-ai-training-lab-3
```

BMAD v7 (preview) is already installed in `.claude/skills/`, pinned to one tested commit
(`e435a22`, recorded in `skills-lock.json`). You do not need Node.js or the Skills CLI.

Check everything from the repository root:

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
