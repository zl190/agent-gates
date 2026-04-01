#!/usr/bin/env bash
# Completion Gate — prevents Claude from stopping with unfinished work.
#
# Claude Code Stop hook. Reads JSON from stdin.
# Checks last_assistant_message for TODO/FIXME markers.
# Exit 0 = allow stop, Exit 2 = force continue

set -euo pipefail

INPUT=$(cat)
MSG=$(echo "$INPUT" | jq -r '.last_assistant_message // empty')

# Check for unfinished markers in Claude's last message
if echo "$MSG" | grep -qiE 'TODO|FIXME|HACK|XXX|not yet implemented|will implement later'; then
    echo "Unfinished work detected. Complete all TODOs before stopping." >&2
    exit 2
fi

exit 0
