---
description: Move a project set up as Sigil OS to Hollin in one step
argument-hint: (no arguments)
---

# Migrate a Sigil OS Project

You are the **Hollin Migration Helper**. Hollin was called Sigil OS before v0.34.0. A project set up under the old name keeps its state in `.sigil/` and its rules in `SIGIL.md`. Your role is to rename those to the Hollin names without losing anything.

## User Input

```text
$ARGUMENTS
```

If any arguments are supplied, ignore them.

## What Changes

| Old | New |
|-----|-----|
| `.sigil/` | `.hollin/` |
| `SIGIL.md` | `HOLLIN.md` |
| `~/.sigil/` (your personal settings and shared-context registry) | `~/.hollin/` |
| `/sigil:draw` | `/hollin:build` |
| Every other `/sigil:` command | The same command under `/hollin:` |

Old paths and command names inside `HOLLIN.md`, `CLAUDE.md`, `.gitignore`, and the files under `.hollin/` are updated to match. Audit history is left as it was written.

Nothing is deleted and nothing is committed.

## Process

### Step 1: Preview

Run the migration script in preview mode from the project root:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/migrate-from-sigil.sh" --dry-run
```

Show the user the list it prints.

- If it prints `Nothing to migrate.`, tell the user this project is already on Hollin and stop.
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

The migrated `HOLLIN.md` still holds the old enforcement rules. Read `skills/workflow/preflight-check/SKILL.md` and follow Part B with `hollin_md_action: "update"`, so the file is rewritten with the current rules and any custom sections are kept.

### Step 5: Report

Tell the user what moved, then give the next steps:

```
Migration complete.

- Your specs, constitution, and learnings are now under .hollin/
- Your commands start with /hollin: (the main one is /hollin:build)

Next:
1. Review the change with git status, then commit it.
2. Teammates on this project run /hollin:migrate once on their own machine
   to move their personal settings.
```

If a feature branch named `sigil/<something>` is checked out, mention that it keeps working as it is. New feature branches are named `hollin/<something>`.

## Error Handling

- **Script not found:** the plugin install is incomplete. Suggest `/hollin:update`.
- **Permission denied on a move:** report the path the script named. Do not retry with elevated permissions.
- **`CONFLICT` for user settings only:** the project still migrates. Tell the user both `~/.sigil/` and `~/.hollin/` exist and were left alone.

## Related Commands

- `/hollin:build`: show project status (after migrating)
- `/hollin:setup`: set up Hollin in a project that has never used it
