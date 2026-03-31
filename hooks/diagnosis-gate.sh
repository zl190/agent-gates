#!/usr/bin/env bash
# Diagnosis Gate — blocks edits to source files if no diagnosis exists.
#
# Usage: Add to .claude/settings.json as a PreToolUse hook on "Edit".
# The hook checks whether a diagnosis file or storage entry exists
# before allowing code edits. Skips non-source files.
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
    # Diagnosis exists — check it has the "because" pattern
    if grep -qi "because" "$DIAGNOSIS_FILE" 2>/dev/null; then
        exit 0
    fi
    echo "Diagnosis file exists but doesn't explain root cause. Use format: 'Problem is X because Y'" >&2
    exit 2
fi

echo "No diagnosis found. Before editing source code, write a diagnosis:" >&2
echo "  echo 'Problem is [what] because [root cause]' > .diagnosis" >&2
echo "This prevents fixing symptoms without understanding causes." >&2
exit 2
