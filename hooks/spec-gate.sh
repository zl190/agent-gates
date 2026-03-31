#!/usr/bin/env bash
# Spec Gate — blocks coding if no specification exists for the task.
#
# Usage: Add to .claude/settings.json as a PreToolUse hook on "Edit".
# Checks for a .spec file or spec section in the task description.
#
# Exit 0 = pass, Exit 2 = block

set -euo pipefail

SPEC_FILE=".spec"
if [[ -f "$SPEC_FILE" ]] && [[ -s "$SPEC_FILE" ]]; then
    exit 0
fi

echo "No specification found. Before coding, define what you're building:" >&2
echo "  echo 'Expected behavior: [description]' > .spec" >&2
echo "This prevents solving the wrong problem fluently." >&2
exit 2
