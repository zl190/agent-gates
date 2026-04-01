#!/usr/bin/env bash
# Test Gate — blocks git commits if tests haven't passed recently.
#
# Claude Code PreToolUse hook on Bash. Reads JSON from stdin.
# Only triggers on git commit commands.
# Exit 0 = allow, Exit 2 = block

set -euo pipefail

INPUT=$(cat)
TOOL_NAME=$(echo "$INPUT" | jq -r '.tool_name // empty')
COMMAND=$(echo "$INPUT" | jq -r '.tool_input.command // empty')

# Only gate Bash tool
if [[ "$TOOL_NAME" != "Bash" ]]; then
    exit 0
fi

# Only check git commit commands
case "$COMMAND" in
    *"git commit"*) ;;
    *) exit 0 ;;
esac

# Check for test result marker (within last 10 minutes)
TEST_MARKER=".test-passed"
if [[ -f "$TEST_MARKER" ]]; then
    if [[ "$(uname)" == "Darwin" ]]; then
        AGE=$(( $(date +%s) - $(stat -f %m "$TEST_MARKER") ))
    else
        AGE=$(( $(date +%s) - $(stat -c %Y "$TEST_MARKER") ))
    fi

    if [[ $AGE -lt 600 ]]; then
        exit 0
    fi
    echo "Tests last passed $(( AGE / 60 )) minutes ago. Run tests before committing." >&2
    exit 2
fi

echo "No test results found. Run tests before committing:" >&2
echo "  pytest && touch .test-passed" >&2
exit 2
