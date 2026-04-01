#!/usr/bin/env bash
# Diagnosis Gate — blocks edits to source files if no diagnosis exists.
#
# Usage: Add to .claude/settings.json as a PreToolUse hook on "Edit".
# Checks for a .diagnosis file with non-trivial content (>20 chars).
#
# Exit 0 = pass (allow edit), Exit 2 = block (with message on stderr)

set -euo pipefail

# Skip non-source files (configs, docs, tests themselves)
TARGET_FILE="${CLAUDE_TOOL_INPUT_FILE_PATH:-}"
if [[ -z "$TARGET_FILE" ]]; then
    exit 0
fi

case "$TARGET_FILE" in
    *.md|*.json|*.toml|*.yaml|*.yml|*.cfg|*.ini|*.txt)
        exit 0 ;;
    */test_*|*_test.*|*/tests/*)
        exit 0 ;;
esac

# Check for diagnosis file in project root
DIAGNOSIS_FILE=".diagnosis"
if [[ -f "$DIAGNOSIS_FILE" ]]; then
    CONTENT=$(cat "$DIAGNOSIS_FILE" | tr -d '[:space:]')
    if [[ ${#CONTENT} -ge 20 ]]; then
        exit 0
    fi
    echo "Diagnosis too short. Explain the root cause in detail (min 20 chars)." >&2
    exit 2
fi

echo "No diagnosis found. Before editing source code, write a diagnosis:" >&2
echo "  echo 'Problem is [what]. Root cause: [why]' > .diagnosis" >&2
echo "This prevents fixing symptoms without understanding causes." >&2
exit 2
