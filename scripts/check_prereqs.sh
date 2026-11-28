#!/usr/bin/env bash
# Checks the SDD and BMAD lab prerequisites on macOS or Linux. Run: bash scripts/check_prereqs.sh
ok=1
check() { name=$1; hint=$2; shift 2
  if out=$("$@" 2>&1 | head -1); then printf '[ OK ] %-12s %s\n' "$name" "$out"; else printf '[MISS] %-12s %s\n' "$name" "$hint"; ok=0; fi; }
check git    "Install Git"                                   git --version
check uv     "curl -LsSf https://astral.sh/uv/install.sh | sh" uv --version
check python "uv could not provide Python 3.11+"             uv run --python 3.11 --no-project python --version
check pytest "uv could not run pytest"                       uv run --with pytest --no-project pytest --version
check claude "Install Claude Code, then run 'claude' and sign in" claude --version
[ $ok = 1 ] && echo "All prerequisites found." || { echo "Fix the [MISS] lines before the lab."; exit 1; }
