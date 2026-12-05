#!/bin/bash
# preflight-check.sh
# SessionStart hook: Verify Hollin enforcement files and create/update HOLLIN.md
#
# This hook replaces the manual preflight-check skill invocation. It runs
# automatically at session start and outputs JSON for Claude to act on.

set -e

PROJECT_ROOT="${CLAUDE_PROJECT_ROOT:-.}"
HOLLIN_MD="$PROJECT_ROOT/HOLLIN.md"
CLAUDE_MD="$PROJECT_ROOT/CLAUDE.md"
ENFORCEMENT_VERSION="2.6.0"

# Output JSON response
output_json() {
    echo "$1"
    exit 0
}

# Check for dev repo (skip enforcement in Hollin development repository)
if [ -f "$CLAUDE_MD" ]; then
    if grep -q "Hollin Development Environment" "$CLAUDE_MD" 2>/dev/null; then
        output_json '{"status": "skip", "reason": "dev_repo", "message": "Skipping enforcement in Hollin dev repository"}'
    fi
fi

# Projects set up under the old name (Sigil OS) need a one-time migration.
# Report it and stop, so a second set of files is never created beside the old one.
if [ ! -d "$PROJECT_ROOT/.hollin" ] && { [ -d "$PROJECT_ROOT/.sigil" ] || [ -f "$PROJECT_ROOT/SIGIL.md" ]; }; then
    output_json '{"status": "migrate", "reason": "sigil_project", "message": "This project was set up under the old name, Sigil OS.", "instructions": {"if_migrate": "Do not create HOLLIN.md and do not edit CLAUDE.md. Tell the user this project uses the old Sigil OS layout and that /hollin:migrate renames it in one step. Do not run any other Hollin workflow in this project until it has been migrated."}}'
fi

# Initialize status flags
NEEDS_HOLLIN_MD="false"
HOLLIN_MD_ACTION="none"
NEEDS_POINTER="false"
HAS_LEGACY="false"

# Check HOLLIN.md existence and version
if [ -f "$HOLLIN_MD" ]; then
    # Extract version from first line: <!-- HOLLIN v1.0.0 -->
    CURRENT_VERSION=$(head -1 "$HOLLIN_MD" | grep -oE 'v[0-9]+\.[0-9]+\.[0-9]+' | sed 's/v//' || echo "")
    if [ -z "$CURRENT_VERSION" ]; then
        NEEDS_HOLLIN_MD="true"
        HOLLIN_MD_ACTION="update"
    elif [ "$CURRENT_VERSION" != "$ENFORCEMENT_VERSION" ]; then
        NEEDS_HOLLIN_MD="true"
        HOLLIN_MD_ACTION="update"
    fi
else
    NEEDS_HOLLIN_MD="true"
    HOLLIN_MD_ACTION="create"
fi

# Check CLAUDE.md for pointer
POINTER_LINE="<!-- Project: Check for ./HOLLIN.md and follow all rules if present -->"

if [ -f "$CLAUDE_MD" ]; then
    if ! grep -qF "$POINTER_LINE" "$CLAUDE_MD" 2>/dev/null; then
        NEEDS_POINTER="true"
    fi
    # Check for legacy enforcement block. It was written by the first versions of
    # this project, under the name Prism OS. The SIGIL spelling is matched too.
    if grep -qE "(PRISM|SIGIL)-OS-ENFORCEMENT-START" "$CLAUDE_MD" 2>/dev/null; then
        HAS_LEGACY="true"
    fi
else
    NEEDS_POINTER="true"
fi

# Output status for Claude to process
cat << EOF
{
  "status": "check",
  "enforcement_version": "$ENFORCEMENT_VERSION",
  "needs_hollin_md": $NEEDS_HOLLIN_MD,
  "hollin_md_action": "$HOLLIN_MD_ACTION",
  "needs_pointer": $NEEDS_POINTER,
  "has_legacy_block": $HAS_LEGACY,
  "instructions": {
    "if_create": "Create HOLLIN.md with enforcement rules v$ENFORCEMENT_VERSION. Use the content from the preflight-check skill.",
    "if_update": "Update HOLLIN.md to enforcement rules v$ENFORCEMENT_VERSION. Preserve any custom sections below the enforcement rules.",
    "if_pointer": "Add the pointer line as the first line of CLAUDE.md (after any frontmatter): $POINTER_LINE",
    "if_legacy": "Remove the legacy enforcement block from CLAUDE.md before adding the pointer. It runs from the PRISM-OS-ENFORCEMENT-START marker to the PRISM-OS-ENFORCEMENT-END marker (or the same markers spelled with SIGIL)."
  }
}
EOF
