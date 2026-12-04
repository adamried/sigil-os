#!/bin/bash
# test-scripts.sh: regression tests for the two scripts that change files on a
# user's machine.
#
#   dev-buddy/scripts/remove-legacy-global-install.sh
#   dev-buddy/scripts/migrate-from-sigil.sh
#
# Every test runs in a throwaway folder with a fake home. Nothing outside it is read
# or written. Usage: scripts/test-scripts.sh

set -u

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLEANUP="$REPO_ROOT/dev-buddy/scripts/remove-legacy-global-install.sh"
MIGRATE="$REPO_ROOT/dev-buddy/scripts/migrate-from-sigil.sh"
MANIFEST="$REPO_ROOT/dev-buddy/scripts/legacy-global-manifest.txt"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

PASS=0
FAIL=0
ok() { PASS=$((PASS + 1)); echo "  ok    $1"; }
bad() { FAIL=$((FAIL + 1)); echo "  FAIL  $1"; }
check() { if eval "$2"; then ok "$1"; else bad "$1"; fi; }

sha() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }
# One line per file and symlink under a folder, with contents hashed: a full picture of its state.
snapshot() {
    (cd "$1" && find . \( -type f -o -type l \) | sort | while IFS= read -r f; do
        if [ -L "$f" ]; then echo "link $f"; else echo "$(sha "$f") $f"; fi
    done; find . -type d | sort)
}

# ── 1. Legacy global cleanup ───────────────────────────────────────────────

echo "Legacy global cleanup"

H="$WORK/home"
C="$H/.claude"
mkdir -p "$C/commands" "$C/agents" "$C/skills/workflow" "$C/skills/qa" "$C/skills/my-personal-skill" \
    "$C/chains" "$C/.prism-backups/2026-01-27" "$H/.prism-os"

# Files the installer shipped. The test manifest below records these exact contents.
printf 'legacy prism command\n' > "$C/commands/prism.md"
printf 'legacy spec writer\n' > "$C/skills/workflow/spec-writer.md"
printf 'legacy qa validator\n' > "$C/skills/qa/qa-validator.md"
printf 'legacy chain\n' > "$C/chains/full-pipeline.md"

# Unrelated personal customizations. None of these may be touched.
printf 'my own skill\n' > "$C/skills/my-personal-skill/SKILL.md"
printf 'my own agent\n' > "$C/agents/my-agent.md"
printf 'my own note beside a legacy file\n' > "$C/skills/workflow/my-note.md"
printf 'my own command\n' > "$C/commands/deploy.md"
# Same name as an installer file, different contents: ownership is uncertain.
printf 'my own agent that happens to be called developer\n' > "$C/agents/developer.md"
# A symlink with an installer file's name.
printf 'target of my symlink\n' > "$H/elsewhere.md"
ln -s "$H/elsewhere.md" "$C/commands/spec.md"

printf '0.9.0\n' > "$C/.prism-version"
printf 'my backup\n' > "$C/.prism-backups/2026-01-27/deploy.md"
printf 'source checkout\n' > "$H/.prism-os/README.md"
printf 'my line above\n# PRISM-OS-START\nprism rules\n# PRISM-OS-END\nmy line below\n' > "$C/CLAUDE.md"

TEST_MANIFEST="$WORK/manifest.txt"
{
    echo "# test manifest"
    echo "$(sha "$C/commands/prism.md")  commands/prism.md"
    echo "$(sha "$C/skills/workflow/spec-writer.md")  skills/workflow/spec-writer.md"
    echo "$(sha "$C/skills/qa/qa-validator.md")  skills/qa/qa-validator.md"
    echo "$(sha "$C/chains/full-pipeline.md")  chains/full-pipeline.md"
    echo "0000000000000000000000000000000000000000000000000000000000000000  agents/developer.md"
    echo "0000000000000000000000000000000000000000000000000000000000000000  commands/spec.md"
    echo "0000000000000000000000000000000000000000000000000000000000000000  ../outside.md"
} > "$TEST_MANIFEST"

before="$(snapshot "$H")"
out="$(DEV_BUDDY_HOME_OVERRIDE="$H" bash "$CLEANUP" --manifest "$TEST_MANIFEST" 2>&1)"; code=$?
check "preview exits 0" '[ "$code" -eq 0 ]'
check "preview changes nothing" '[ "$before" = "$(snapshot "$H")" ]'
check "preview lists the verified legacy file" 'echo "$out" | grep -q "^  commands/prism.md$"'
check "preview reports the same-name personal agent as left in place" 'echo "$out" | grep -q "^  agents/developer.md$"'
check "preview never lists an unrelated personal file" '! echo "$out" | grep -Eq "my-personal-skill|my-agent|deploy.md|my-note"'

out="$(DEV_BUDDY_HOME_OVERRIDE="$H" bash "$CLEANUP" --manifest "$TEST_MANIFEST" --apply 2>&1)"; code=$?
check "apply exits 0" '[ "$code" -eq 0 ]'
check "verified legacy command removed" '[ ! -e "$C/commands/prism.md" ]'
check "verified legacy skills removed" '[ ! -e "$C/skills/workflow/spec-writer.md" ] && [ ! -e "$C/skills/qa/qa-validator.md" ]'
check "verified legacy chain removed" '[ ! -e "$C/chains/full-pipeline.md" ]'
check "unrelated personal skill kept, unchanged" '[ "$(cat "$C/skills/my-personal-skill/SKILL.md")" = "my own skill" ]'
check "unrelated personal agent kept, unchanged" '[ "$(cat "$C/agents/my-agent.md")" = "my own agent" ]'
check "unrelated personal command kept" '[ "$(cat "$C/commands/deploy.md")" = "my own command" ]'
check "personal file beside a legacy file kept" '[ "$(cat "$C/skills/workflow/my-note.md")" = "my own note beside a legacy file" ]'
check "same-name file with different contents kept" '[ -f "$C/agents/developer.md" ]'
check "symlink with a legacy name kept, target intact" '[ -L "$C/commands/spec.md" ] && [ -f "$H/elsewhere.md" ]'
check "emptied legacy subfolder removed" '[ ! -d "$C/skills/qa" ]'
check "subfolder that still holds a personal file kept" '[ -d "$C/skills/workflow" ]'
check "shared top-level folders kept, even when empty" '[ -d "$C/commands" ] && [ -d "$C/agents" ] && [ -d "$C/skills" ] && [ -d "$C/chains" ]'
check "version file removed" '[ ! -e "$C/.prism-version" ]'
check "CLAUDE.md keeps personal lines and loses the Prism section" '[ "$(cat "$C/CLAUDE.md")" = "$(printf "my line above\nmy line below")" ]'
check "CLAUDE.md backup kept" '[ -f "$C/CLAUDE.md.before-prism-cleanup" ]'
check "installer backups folder left in place" '[ -f "$C/.prism-backups/2026-01-27/deploy.md" ]'
check "installer source folder left in place" '[ -f "$H/.prism-os/README.md" ]'

after="$(snapshot "$H")"
DEV_BUDDY_HOME_OVERRIDE="$H" bash "$CLEANUP" --manifest "$TEST_MANIFEST" --apply >/dev/null 2>&1; code=$?
check "second apply exits 0 and changes nothing" '[ "$code" -eq 0 ] && [ "$after" = "$(snapshot "$H")" ]'

mkdir -p "$WORK/clean/.claude/skills/mine"; printf 'x\n' > "$WORK/clean/.claude/skills/mine/SKILL.md"
out="$(DEV_BUDDY_HOME_OVERRIDE="$WORK/clean" bash "$CLEANUP" --apply 2>&1)"
check "machine with no legacy install: nothing to do" 'echo "$out" | grep -q "Nothing to do" && [ -f "$WORK/clean/.claude/skills/mine/SKILL.md" ]'

bash "$CLEANUP" --nope >/dev/null 2>&1; code=$?
check "unknown option exits 2" '[ "$code" -eq 2 ]'

check "shipped manifest: every line is a sha256 and a path inside the four shared folders" \
    '! grep -v "^#" "$MANIFEST" | grep -Evq "^[0-9a-f]{64}  (commands|agents|skills|chains)/[A-Za-z0-9._/-]+$"'
check "shipped manifest: no path climbs out of its folder" '! grep -v "^#" "$MANIFEST" | grep -q "\.\."'

# ── 2. Project migration ───────────────────────────────────────────────────

echo "Project migration"

P="$WORK/project"
MH="$WORK/mhome"
mkdir -p "$P/.sigil/specs/001-x" "$P/.sigil/audit" "$MH/.sigil"
printf 'sigil_team: Payments\nsigil_board_id: 3\n' > "$P/.sigil/config.yaml"
printf 'Spec Path: /.sigil/specs/001-x/spec.md\nResume: /sigil:draw continue\n' > "$P/.sigil/project-context.md"
printf '# Spec\n' > "$P/.sigil/specs/001-x/spec.md"
printf 'wrote .sigil/specs/001-x/spec.md via /sigil:draw\n' > "$P/.sigil/audit/2026-07.md"
printf '<!-- SIGIL-OS v2.5.0 -->\nUse /sigil:draw. State is in .sigil/project-context.md\n' > "$P/SIGIL.md"
printf '<!-- Project: Check for ./SIGIL.md and follow all rules if present -->\nA longer name ~/.sigil-other/ stays.\n' > "$P/CLAUDE.md"
printf 'node_modules/\n.sigil/config.yaml\n' > "$P/.gitignore"
printf 'user_track: technical\n' > "$MH/.sigil/config.yaml"

before="$(snapshot "$WORK/project"; snapshot "$MH")"
DEV_BUDDY_HOME_OVERRIDE="$MH" bash "$MIGRATE" --dry-run --project "$P" >/dev/null 2>&1; code=$?
check "dry run exits 0 and changes nothing" '[ "$code" -eq 0 ] && [ "$before" = "$(snapshot "$WORK/project"; snapshot "$MH")" ]'

DEV_BUDDY_HOME_OVERRIDE="$MH" bash "$MIGRATE" --project "$P" >/dev/null 2>&1; code=$?
check "apply exits 0" '[ "$code" -eq 0 ]'
check "project folder renamed" '[ -d "$P/.dev-buddy" ] && [ ! -e "$P/.sigil" ]'
check "rules file renamed" '[ -f "$P/DEV-BUDDY.md" ] && [ ! -e "$P/SIGIL.md" ]'
check "spec carried over" '[ -f "$P/.dev-buddy/specs/001-x/spec.md" ]'
check "paths and commands updated in project state" 'grep -q "/.dev-buddy/specs/001-x/spec.md" "$P/.dev-buddy/project-context.md" && grep -q "/dev-buddy:build continue" "$P/.dev-buddy/project-context.md"'
check "config keys renamed" 'grep -q "^dev_buddy_team: Payments" "$P/.dev-buddy/config.yaml" && grep -q "^dev_buddy_board_id: 3" "$P/.dev-buddy/config.yaml"'
check "CLAUDE.md pointer updated" 'grep -q "Check for ./DEV-BUDDY.md" "$P/CLAUDE.md"'
check "longer folder name in CLAUDE.md left alone" 'grep -q "~/.sigil-other/ stays" "$P/CLAUDE.md"'
check ".gitignore updated" 'grep -q "^.dev-buddy/config.yaml$" "$P/.gitignore"'
check "audit history left as written" 'grep -q "/sigil:draw" "$P/.dev-buddy/audit/2026-07.md"'
check "user settings moved" '[ -f "$MH/.dev-buddy/config.yaml" ] && [ ! -e "$MH/.sigil" ]'

after="$(snapshot "$WORK/project"; snapshot "$MH")"
out="$(DEV_BUDDY_HOME_OVERRIDE="$MH" bash "$MIGRATE" --project "$P" 2>&1)"; code=$?
check "second run is a no-op" '[ "$code" -eq 0 ] && echo "$out" | grep -q "Nothing to migrate" && [ "$after" = "$(snapshot "$WORK/project"; snapshot "$MH")" ]'

mkdir -p "$WORK/conflict/.sigil" "$WORK/conflict/.dev-buddy"; printf 'a\n' > "$WORK/conflict/.sigil/a"
before="$(snapshot "$WORK/conflict")"
DEV_BUDDY_HOME_OVERRIDE="$MH" bash "$MIGRATE" --project "$WORK/conflict" >/dev/null 2>&1; code=$?
check "conflict exits 2 and changes nothing" '[ "$code" -eq 2 ] && [ "$before" = "$(snapshot "$WORK/conflict")" ]'

echo ""
echo "$PASS passed, $FAIL failed"
[ "$FAIL" -eq 0 ]
