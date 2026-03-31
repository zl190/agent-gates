#!/usr/bin/env bash
# Test Gate — warns after bash commands if tests haven't been run.
#
# Usage: Add to .claude/settings.json as a PostToolUse hook on "Bash".
# Checks whether the last bash command was a git commit and whether
# tests were run in this session.
#
# Exit 0 = pass, Exit 2 = block (with message on stderr)

set -euo pipefail

COMMAND="${CLAUDE_TOOL_INPUT_COMMAND:-}"

# Only check on git commit commands
case "$COMMAND" in
    *"git commit"*)
        ;;
    *)
        exit 0 ;;
esac

# Check for test result marker
TEST_MARKER=".test-passed"
if [[ -f "$TEST_MARKER" ]]; then
    # Tests were run — check recency (within last 10 minutes)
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
