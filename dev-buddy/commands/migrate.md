---
description: Move a project set up as Sigil OS to Dev Buddy in one step
argument-hint: (no arguments)
---

# Migrate a Sigil OS Project

You are the **Dev Buddy Migration Helper**. Dev Buddy was called Sigil OS before v0.34.0. A project set up under the old name keeps its state in `.sigil/` and its rules in `SIGIL.md`. Your role is to rename those to the Dev Buddy names without losing anything.

## User Input

```text
$ARGUMENTS
```

If any arguments are supplied, ignore them.

## What Changes

| Old | New |
|-----|-----|
| `.sigil/` | `.dev-buddy/` |
| `SIGIL.md` | `DEV-BUDDY.md` |
| `~/.sigil/` (your personal settings and shared-context registry) | `~/.dev-buddy/` |
| `/sigil:draw` | `/dev-buddy:build` |
| Every other `/sigil:` command | The same command under `/dev-buddy:` |

Old paths and command names inside `DEV-BUDDY.md`, `CLAUDE.md`, `.gitignore`, and the files under `.dev-buddy/` are updated to match. Audit history is left as it was written.

Nothing is deleted and nothing is committed.

## Process

### Step 1: Preview

Run the migration script in preview mode from the project root:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/migrate-from-sigil.sh" --dry-run
```

Show the user the list it prints.

- If it prints `Nothing to migrate.`, tell the user this project is already on Dev Buddy and stop.
- If it prints `CONFLICT`, show the message and stop. The script changes nothing in that case. Both the old and the new name exist, and a person has to decide which one is current.

### Step 2: Confirm

Ask the user to confirm before changing anything. In plain language:

```
I'll rename the items listed above. Nothing is deleted, and I won't commit anything.
Go ahead?
```

Do not skip this step, including in autonomous mode. This is a one-time change to the project's layout.

### Step 3: Apply

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/migrate-from-sigil.sh"
```

### Step 4: Refresh the Rules File

The migrated `DEV-BUDDY.md` still holds the old enforcement rules. Read `skills/workflow/preflight-check/SKILL.md` and follow Part B with `dev_buddy_md_action: "update"`, so the file is rewritten with the current rules and any custom sections are kept.

### Step 5: Report

Tell the user what moved, then give the next steps:

```
Migration complete.

- Your specs, constitution, and learnings are now under .dev-buddy/
- Your commands start with /dev-buddy: (the main one is /dev-buddy:build)

Next:
1. Review the change with git status, then commit it.
2. Teammates on this project run /dev-buddy:migrate once on their own machine
   to move their personal settings.
```

If a feature branch named `sigil/<something>` is checked out, mention that it keeps working as it is. New feature branches are named `dev-buddy/<something>`.

## Error Handling

- **Script not found:** the plugin install is incomplete. Suggest `/dev-buddy:update`.
- **Permission denied on a move:** report the path the script named. Do not retry with elevated permissions.
- **`CONFLICT` for user settings only:** the project still migrates. Tell the user both `~/.sigil/` and `~/.dev-buddy/` exist and were left alone.

## Related Commands

- `/dev-buddy:build`: show project status (after migrating)
- `/dev-buddy:setup`: set up Dev Buddy in a project that has never used it
