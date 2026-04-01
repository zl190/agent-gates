#!/usr/bin/env bash
# Spec Gate — blocks edits if no specification exists.
#
# Claude Code PreToolUse hook. Reads JSON from stdin.
# Exit 0 = allow, Exit 2 = block

set -euo pipefail

INPUT=$(cat)
TOOL_NAME=$(echo "$INPUT" | jq -r '.tool_name // empty')
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')

# Only gate Edit/Write
case "$TOOL_NAME" in
    Edit|Write) ;;
    *) exit 0 ;;
esac

# Skip non-source files
case "$FILE_PATH" in
    *.md|*.json|*.toml|*.yaml|*.yml|*.cfg|*.ini|*.txt)
        exit 0 ;;
    */test_*|*_test.*|*/tests/*)
        exit 0 ;;
esac

SPEC_FILE=".spec"
if [[ -f "$SPEC_FILE" ]] && [[ -s "$SPEC_FILE" ]]; then
    exit 0
fi

echo "No specification found. Before coding, define what you're building:" >&2
echo "  echo 'Expected behavior: [description]' > .spec" >&2
exit 2
