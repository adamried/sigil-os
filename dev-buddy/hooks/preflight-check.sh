#!/bin/bash
# preflight-check.sh
# SessionStart hook: Verify Dev Buddy enforcement files and create/update DEV-BUDDY.md
#
# This hook replaces the manual preflight-check skill invocation. It runs
# automatically at session start and outputs JSON for Claude to act on.

set -e

PROJECT_ROOT="${CLAUDE_PROJECT_ROOT:-.}"
DEV_BUDDY_MD="$PROJECT_ROOT/DEV-BUDDY.md"
CLAUDE_MD="$PROJECT_ROOT/CLAUDE.md"
ENFORCEMENT_VERSION="2.6.0"

# Output JSON response
output_json() {
    echo "$1"
    exit 0
}

# Check for dev repo (skip enforcement in Dev Buddy development repository)
if [ -f "$CLAUDE_MD" ]; then
    if grep -q "Dev Buddy Development Environment" "$CLAUDE_MD" 2>/dev/null; then
        output_json '{"status": "skip", "reason": "dev_repo", "message": "Skipping enforcement in Dev Buddy dev repository"}'
    fi
fi

# Projects set up under the old name (Sigil OS) need a one-time migration.
# Report it and stop, so a second set of files is never created beside the old one.
if [ ! -d "$PROJECT_ROOT/.dev-buddy" ] && { [ -d "$PROJECT_ROOT/.sigil" ] || [ -f "$PROJECT_ROOT/SIGIL.md" ]; }; then
    output_json '{"status": "migrate", "reason": "sigil_project", "message": "This project was set up under the old name, Sigil OS.", "instructions": {"if_migrate": "Do not create DEV-BUDDY.md and do not edit CLAUDE.md. Tell the user this project uses the old Sigil OS layout and that /dev-buddy:migrate renames it in one step. Do not run any other Dev Buddy workflow in this project until it has been migrated."}}'
fi

# Initialize status flags
NEEDS_DEV_BUDDY_MD="false"
DEV_BUDDY_MD_ACTION="none"
NEEDS_POINTER="false"
HAS_LEGACY="false"

# Check DEV-BUDDY.md existence and version
if [ -f "$DEV_BUDDY_MD" ]; then
    # Extract version from first line: <!-- DEV-BUDDY v1.0.0 -->
    CURRENT_VERSION=$(head -1 "$DEV_BUDDY_MD" | grep -oE 'v[0-9]+\.[0-9]+\.[0-9]+' | sed 's/v//' || echo "")
    if [ -z "$CURRENT_VERSION" ]; then
        NEEDS_DEV_BUDDY_MD="true"
        DEV_BUDDY_MD_ACTION="update"
    elif [ "$CURRENT_VERSION" != "$ENFORCEMENT_VERSION" ]; then
        NEEDS_DEV_BUDDY_MD="true"
        DEV_BUDDY_MD_ACTION="update"
    fi
else
    NEEDS_DEV_BUDDY_MD="true"
    DEV_BUDDY_MD_ACTION="create"
fi

# Check CLAUDE.md for pointer
POINTER_LINE="<!-- Project: Check for ./DEV-BUDDY.md and follow all rules if present -->"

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
  "needs_dev_buddy_md": $NEEDS_DEV_BUDDY_MD,
  "dev_buddy_md_action": "$DEV_BUDDY_MD_ACTION",
  "needs_pointer": $NEEDS_POINTER,
  "has_legacy_block": $HAS_LEGACY,
  "instructions": {
    "if_create": "Create DEV-BUDDY.md with enforcement rules v$ENFORCEMENT_VERSION. Use the content from the preflight-check skill.",
    "if_update": "Update DEV-BUDDY.md to enforcement rules v$ENFORCEMENT_VERSION. Preserve any custom sections below the enforcement rules.",
    "if_pointer": "Add the pointer line as the first line of CLAUDE.md (after any frontmatter): $POINTER_LINE",
    "if_legacy": "Remove the legacy enforcement block from CLAUDE.md before adding the pointer. It runs from the PRISM-OS-ENFORCEMENT-START marker to the PRISM-OS-ENFORCEMENT-END marker (or the same markers spelled with SIGIL)."
  }
}
EOF
