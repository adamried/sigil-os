#!/bin/bash
# remove-legacy-global-install.sh: remove what the Prism OS global installer left in ~/.claude/.
#
# Prism OS was this project's first name. From 2026-01-26 to 2026-02-05 it shipped
# an install-global.sh that copied commands, agents, skills, and chains into the
# shared ~/.claude/ folders. Those folders also hold your own customizations, so
# this script never removes a folder and never removes a file by name alone.
#
# A file under ~/.claude/{commands,agents,skills,chains} is removed only when
# BOTH its path and its contents match a file version the installer shipped
# (see legacy-global-manifest.txt). Anything else is left in place:
#   - a file with an installer file's name but different contents (you may have
#     edited it, or it may be your own file with the same name)
#   - every file the installer never shipped
#
# Also handled:
#   ~/.claude/.prism-version          removed
#   Prism OS section in CLAUDE.md     removed, between its "# PRISM-OS-START" and
#                                     "# PRISM-OS-END" markers. A backup copy is kept
#   ~/.prism-os/                      reported, never removed (it may hold local changes)
#   ~/.claude/.prism-backups/         reported, never removed (backups of YOUR files)
#   ~/.prism/                         reported, never removed (old registry and cache)
#
# Usage:
#   remove-legacy-global-install.sh            preview, changes nothing
#   remove-legacy-global-install.sh --apply    remove the verified items
#   remove-legacy-global-install.sh --manifest <file>   use another manifest (tests)
#
# Exit codes: 0 done or nothing to do, 2 bad usage or missing manifest.

set -e

APPLY="false"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MANIFEST="$SCRIPT_DIR/legacy-global-manifest.txt"

while [ $# -gt 0 ]; do
    case "$1" in
        --apply) APPLY="true" ;;
        --manifest)
            shift
            [ -n "$1" ] || { echo "ERROR: --manifest needs a file" >&2; exit 2; }
            MANIFEST="$1"
            ;;
        -h|--help) sed -n '2,29p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "ERROR: unknown option '$1'" >&2; exit 2 ;;
    esac
    shift
done

[ -f "$MANIFEST" ] || { echo "ERROR: manifest not found: $MANIFEST" >&2; exit 2; }

USER_HOME="${DEV_BUDDY_HOME_OVERRIDE:-$HOME}"
CLAUDE_DIR="$USER_HOME/.claude"
SOURCE_DIR="$USER_HOME/.prism-os"
BACKUPS_DIR="$CLAUDE_DIR/.prism-backups"
OLD_STATE_DIR="$USER_HOME/.prism"
VERSION_FILE="$CLAUDE_DIR/.prism-version"
GLOBAL_MD="$CLAUDE_DIR/CLAUDE.md"

hash_file() {
    if command -v sha256sum >/dev/null 2>&1; then
        sha256sum "$1" | cut -d' ' -f1
    else
        shasum -a 256 "$1" | cut -d' ' -f1
    fi
}

VERIFIED="$(mktemp)"
UNCERTAIN="$(mktemp)"
trap 'rm -f "$VERIFIED" "$UNCERTAIN"' EXIT

# ── Classify each file the installer could have copied ─────────────────────

while IFS= read -r rel; do
    [ -n "$rel" ] || continue
    # Only paths inside the four shared folders are ever considered.
    case "$rel" in
        /*|*..*) continue ;;
        commands/*|agents/*|skills/*|chains/*) ;;
        *) continue ;;
    esac
    target="$CLAUDE_DIR/$rel"
    # A symlink is never ours to remove, whatever it points at.
    if [ -L "$target" ]; then
        echo "$rel" >> "$UNCERTAIN"
        continue
    fi
    [ -f "$target" ] || continue
    if grep -Fqx "$(hash_file "$target")  $rel" "$MANIFEST"; then
        echo "$rel" >> "$VERIFIED"
    else
        echo "$rel" >> "$UNCERTAIN"
    fi
done < <(grep -v '^#' "$MANIFEST" | sed 's/^[0-9a-f]\{64\}  //' | sort -u)

HAS_VERSION="false"
[ -f "$VERSION_FILE" ] && [ ! -L "$VERSION_FILE" ] && HAS_VERSION="true"

# The CLAUDE.md section counts only when both markers are present, in order.
MD_STATE="none"
if [ -f "$GLOBAL_MD" ] && [ ! -L "$GLOBAL_MD" ]; then
    start_line="$(grep -n '^# PRISM-OS-START' "$GLOBAL_MD" | head -1 | cut -d: -f1)"
    end_line="$(grep -n '^# PRISM-OS-END' "$GLOBAL_MD" | head -1 | cut -d: -f1)"
    if [ -n "$start_line" ] && [ -n "$end_line" ] && [ "$start_line" -lt "$end_line" ]; then
        MD_STATE="section"
    elif [ -n "$start_line" ] || [ -n "$end_line" ]; then
        MD_STATE="broken"
    fi
fi

verified_count="$(wc -l < "$VERIFIED" | tr -d ' ')"
uncertain_count="$(wc -l < "$UNCERTAIN" | tr -d ' ')"

if [ "$verified_count" -eq 0 ] && [ "$uncertain_count" -eq 0 ] && [ "$HAS_VERSION" = "false" ] \
    && [ "$MD_STATE" = "none" ] && [ ! -d "$SOURCE_DIR" ] && [ ! -d "$BACKUPS_DIR" ] \
    && [ ! -d "$OLD_STATE_DIR" ]; then
    echo "No Prism OS global install found. Nothing to do."
    exit 0
fi

# ── Report ─────────────────────────────────────────────────────────────────

if [ "$APPLY" = "true" ]; then
    echo "Prism OS global install: removing verified items"
else
    echo "Prism OS global install: preview (nothing is changed)"
fi
echo ""

removable=$verified_count
[ "$HAS_VERSION" = "true" ] && removable=$((removable + 1))
[ "$MD_STATE" = "section" ] && removable=$((removable + 1))

if [ "$verified_count" -gt 0 ]; then
    echo "Verified installer files in ~/.claude/ (path and contents match): $verified_count"
    sed 's/^/  /' "$VERIFIED"
    echo ""
fi
if [ "$HAS_VERSION" = "true" ] || [ "$MD_STATE" = "section" ]; then
    echo "Other installer items:"
    [ "$HAS_VERSION" = "true" ] && echo "  .prism-version"
    [ "$MD_STATE" = "section" ] && echo "  Prism OS section in CLAUDE.md, lines $start_line to $end_line (a backup copy is kept)"
    echo ""
fi
if [ "$uncertain_count" -gt 0 ]; then
    echo "LEFT IN PLACE: same name as an installer file, but the contents differ: $uncertain_count"
    echo "(you may have edited these, or they may be your own files)"
    sed 's/^/  /' "$UNCERTAIN"
    echo ""
fi
if [ "$MD_STATE" = "broken" ]; then
    echo "LEFT IN PLACE: CLAUDE.md has only one of the two Prism OS markers. Edit it by hand."
    echo ""
fi
if [ -d "$SOURCE_DIR" ] || [ -d "$BACKUPS_DIR" ] || [ -d "$OLD_STATE_DIR" ]; then
    echo "LEFT IN PLACE: for you to check and delete yourself:"
    [ -d "$SOURCE_DIR" ] && echo "  ~/.prism-os/               the installer's source folder (may hold local changes)"
    [ -d "$BACKUPS_DIR" ] && echo "  ~/.claude/.prism-backups/  backups the installer made of your own files"
    [ -d "$OLD_STATE_DIR" ] && echo "  ~/.prism/                  shared-context registry and cache from that version"
    echo ""
fi
echo "Not touched: every other file and every folder under ~/.claude/."
echo ""

if [ "$APPLY" != "true" ]; then
    if [ "$removable" -gt 0 ]; then
        echo "Preview only: $removable item(s) would be removed. Run again with --apply to remove them."
    else
        echo "Preview only: nothing here is verified as an installer file, so nothing would be removed."
    fi
    exit 0
fi

# ── Apply ──────────────────────────────────────────────────────────────────

while IFS= read -r rel; do
    [ -n "$rel" ] || continue
    rm -f -- "$CLAUDE_DIR/$rel"
done < "$VERIFIED"

[ "$HAS_VERSION" = "true" ] && rm -f -- "$VERSION_FILE"

if [ "$MD_STATE" = "section" ]; then
    cp "$GLOBAL_MD" "$GLOBAL_MD.before-prism-cleanup"
    tmp="$(mktemp)"
    awk '/^# PRISM-OS-START/{skip=1} skip!=1{print} /^# PRISM-OS-END/{skip=0}' "$GLOBAL_MD" > "$tmp"
    cat "$tmp" > "$GLOBAL_MD"
    rm -f "$tmp"
fi

# Remove subfolders the installer created, only when they are now empty.
# rmdir refuses a folder that still holds anything. The four shared top-level
# folders are never removed.
sed 's|/[^/]*$||' "$VERIFIED" | awk -F/ 'NF > 1' | sort -u | awk '{ print gsub("/", "/") " " $0 }' \
    | sort -rn | cut -d' ' -f2- | while IFS= read -r dir; do
        while [ -n "$dir" ] && [ "${dir#*/}" != "$dir" ]; do
            rmdir "$CLAUDE_DIR/$dir" 2>/dev/null || break
            dir="${dir%/*}"
        done
    done

echo "Done: $removable item(s) removed."
