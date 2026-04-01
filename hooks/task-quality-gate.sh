#!/usr/bin/env bash
# Task Quality Gate — prevents marking tasks complete without passing tests.
#
# Claude Code TaskCompleted hook. Reads JSON from stdin.
# Exit 0 = allow completion, Exit 2 = block completion

set -euo pipefail

INPUT=$(cat)
TASK_SUBJECT=$(echo "$INPUT" | jq -r '.task_subject // empty')

# Run project tests
if [[ -f "pyproject.toml" ]] || [[ -f "setup.py" ]]; then
    if ! python -m pytest --quiet 2>/dev/null; then
        echo "Tests failing. Fix before marking task '$TASK_SUBJECT' complete." >&2
        exit 2
    fi
elif [[ -f "package.json" ]]; then
    if ! npm test --silent 2>/dev/null; then
        echo "Tests failing. Fix before marking task '$TASK_SUBJECT' complete." >&2
        exit 2
    fi
fi

exit 0
