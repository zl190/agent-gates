#!/usr/bin/env bash
# Diagnosis Gate — blocks edits to source files if no diagnosis exists.
#
# Claude Code PreToolUse hook. Reads JSON from stdin per hooks protocol.
# Exit 0 = allow, Exit 2 = block (stderr → feedback to Claude)
#
# Usage in .claude/settings.json:
#   "PreToolUse": [{"matcher": "Edit", "hooks": [
#     {"type": "command", "command": "bash ./hooks/diagnosis-gate.sh"}
#   ]}]

set -euo pipefail

INPUT=$(cat)
TOOL_NAME=$(echo "$INPUT" | jq -r '.tool_name // empty')
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')

# Only gate Edit tool
if [[ "$TOOL_NAME" != "Edit" ]]; then
    exit 0
fi

# Skip non-source files
case "$FILE_PATH" in
    *.md|*.json|*.toml|*.yaml|*.yml|*.cfg|*.ini|*.txt)
        exit 0 ;;
    */test_*|*_test.*|*/tests/*)
        exit 0 ;;
esac

# Check for diagnosis file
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
echo "  echo 'Root cause: [explanation]' > .diagnosis" >&2
exit 2
