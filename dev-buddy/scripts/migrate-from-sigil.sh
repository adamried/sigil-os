#!/bin/bash
# migrate-from-sigil.sh: move a project set up under the old name (Sigil OS) to Dev Buddy.
#
# Renames, in the project:
#   .sigil/      ->  .dev-buddy/
#   SIGIL.md     ->  DEV-BUDDY.md
# and updates old paths and command names inside DEV-BUDDY.md, CLAUDE.md,
# .gitignore, and the text files under .dev-buddy/ (audit history is left alone).
#
# Renames, for the user (skip with --skip-global):
#   ~/.sigil/    ->  ~/.dev-buddy/
#
# Usage:
#   migrate-from-sigil.sh [--dry-run] [--project <dir>] [--skip-global]
#
# Safe to run twice: a migrated project reports "Nothing to migrate".
# Never commits. Never deletes. Stops without changing anything when both the
# old and the new folder exist.
#
# Exit codes: 0 done or nothing to do, 2 conflict or bad usage.

set -e

DRY_RUN="false"
SKIP_GLOBAL="false"
PROJECT="${CLAUDE_PROJECT_ROOT:-.}"

while [ $# -gt 0 ]; do
    case "$1" in
        --dry-run) DRY_RUN="true" ;;
        --skip-global) SKIP_GLOBAL="true" ;;
        --project)
            shift
            [ -n "$1" ] || { echo "ERROR: --project needs a directory" >&2; exit 2; }
            PROJECT="$1"
            ;;
        -h|--help) sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "ERROR: unknown option '$1'" >&2; exit 2 ;;
    esac
    shift
done

[ -d "$PROJECT" ] || { echo "ERROR: not a directory: $PROJECT" >&2; exit 2; }
PROJECT="$(cd "$PROJECT" && pwd)"
GLOBAL_HOME="${DEV_BUDDY_HOME_OVERRIDE:-$HOME}"

CHANGES=0

say() { echo "$1"; }

move() {
    # move <from> <to> <label>
    CHANGES=$((CHANGES + 1))
    if [ "$DRY_RUN" = "true" ]; then
        say "  would move   $3"
    else
        mv "$1" "$2"
        say "  moved        $3"
    fi
}

rewrite() {
    # rewrite <file> <label>: old paths, command names, and config keys to the new ones.
    # Only the exact folder name is rewritten. A longer name such as `.sigil-other` is left alone.
    [ -f "$1" ] || return 0
    local tmp
    tmp="$(mktemp)"
    sed \
        -e 's|/sigil:draw|/dev-buddy:build|g' \
        -e 's|/sigil:|/dev-buddy:|g' \
        -e 's|SIGIL\.md|DEV-BUDDY.md|g' \
        -e 's|\.sigil\([^A-Za-z0-9-]\)|.dev-buddy\1|g' \
        -e 's|\.sigil$|.dev-buddy|g' \
        -e 's|sigil_team|dev_buddy_team|g' \
        -e 's|sigil_board_id|dev_buddy_board_id|g' \
        "$1" > "$tmp"
    if cmp -s "$1" "$tmp"; then
        rm -f "$tmp"
        return 0
    fi
    CHANGES=$((CHANGES + 1))
    if [ "$DRY_RUN" = "true" ]; then
        rm -f "$tmp"
        say "  would update $2"
    else
        cat "$tmp" > "$1"
        rm -f "$tmp"
        say "  updated      $2"
    fi
}

# ── Project ────────────────────────────────────────────────────────────────

OLD_DIR="$PROJECT/.sigil"
NEW_DIR="$PROJECT/.dev-buddy"
OLD_MD="$PROJECT/SIGIL.md"
NEW_MD="$PROJECT/DEV-BUDDY.md"

if [ -d "$OLD_DIR" ] && [ -d "$NEW_DIR" ]; then
    echo "CONFLICT: both .sigil/ and .dev-buddy/ exist in $PROJECT" >&2
    echo "Nothing was changed. Merge the two folders by hand, remove .sigil/, then run this again." >&2
    exit 2
fi
if [ -f "$OLD_MD" ] && [ -f "$NEW_MD" ]; then
    echo "CONFLICT: both SIGIL.md and DEV-BUDDY.md exist in $PROJECT" >&2
    echo "Nothing was changed. Keep the one you want as DEV-BUDDY.md, remove SIGIL.md, then run this again." >&2
    exit 2
fi

say "Project: $PROJECT"

if [ -d "$OLD_DIR" ]; then
    move "$OLD_DIR" "$NEW_DIR" ".sigil/ -> .dev-buddy/"
fi
if [ -f "$OLD_MD" ]; then
    move "$OLD_MD" "$NEW_MD" "SIGIL.md -> DEV-BUDDY.md"
fi

# In a dry run the folder has not moved yet, so read from wherever it is.
SCAN_DIR="$NEW_DIR"
SCAN_MD="$NEW_MD"
if [ "$DRY_RUN" = "true" ]; then
    [ -d "$OLD_DIR" ] && SCAN_DIR="$OLD_DIR"
    [ -f "$OLD_MD" ] && SCAN_MD="$OLD_MD"
fi

rewrite "$SCAN_MD" "DEV-BUDDY.md"
rewrite "$PROJECT/CLAUDE.md" "CLAUDE.md"
rewrite "$PROJECT/.gitignore" ".gitignore"

if [ -d "$SCAN_DIR" ]; then
    while IFS= read -r file; do
        rewrite "$file" ".dev-buddy/${file#"$SCAN_DIR"/}"
    done < <(find "$SCAN_DIR" -type f \( -name '*.md' -o -name '*.yaml' -o -name '*.yml' -o -name '*.json' \) \
        -not -path "$SCAN_DIR/audit/*" -not -name 'audit-log*.md*' | sort)
fi

# ── User-level settings ────────────────────────────────────────────────────

if [ "$SKIP_GLOBAL" != "true" ]; then
    OLD_GLOBAL="$GLOBAL_HOME/.sigil"
    NEW_GLOBAL="$GLOBAL_HOME/.dev-buddy"
    if [ -d "$OLD_GLOBAL" ] && [ -d "$NEW_GLOBAL" ]; then
        say "User settings: both ~/.sigil/ and ~/.dev-buddy/ exist. Left as they are."
    elif [ -d "$OLD_GLOBAL" ]; then
        say "User settings:"
        move "$OLD_GLOBAL" "$NEW_GLOBAL" "~/.sigil/ -> ~/.dev-buddy/"
        SCAN_GLOBAL="$NEW_GLOBAL"
        [ "$DRY_RUN" = "true" ] && SCAN_GLOBAL="$OLD_GLOBAL"
        for name in config.yaml registry.json; do
            rewrite "$SCAN_GLOBAL/$name" "~/.dev-buddy/$name"
        done
    fi
fi

# ── Summary ────────────────────────────────────────────────────────────────

if [ "$CHANGES" -eq 0 ]; then
    say "Nothing to migrate."
    exit 0
fi

if [ "$DRY_RUN" = "true" ]; then
    say ""
    say "Dry run: $CHANGES change(s) planned, nothing written. Run again without --dry-run to apply."
else
    say ""
    say "Done: $CHANGES change(s)."
    say "Next: start a new Claude Code session so DEV-BUDDY.md is refreshed, then review with 'git status' and commit."
fi
