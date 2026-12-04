# Migration Guide: Sigil OS to Dev Buddy

Sigil OS was renamed to Dev Buddy in v0.34.0. The workflow, agents, and skills are the same. Only names changed.

This guide takes about five minutes per machine, plus one command per project.

## What Changed

| Before | Now |
|--------|-----|
| Plugin `sigil`, marketplace `sigil-os` | Plugin `dev-buddy`, marketplace `dev-buddy` |
| `/sigil:draw` | `/dev-buddy:build` |
| Every other `/sigil:` command | The same command under `/dev-buddy:` |
| `.sigil/` in each project | `.dev-buddy/` |
| `SIGIL.md` in each project | `DEV-BUDDY.md` |
| `~/.sigil/` (personal settings, shared-context registry, cache) | `~/.dev-buddy/` |
| Config keys `sigil_team`, `sigil_team_id`, `sigil_board_id` | `dev_buddy_team`, `dev_buddy_team_id`, `dev_buddy_board_id` |
| Feature branches `sigil/<name>` | `dev-buddy/<name>` (existing `sigil/` branches keep working) |
| Commit type `sigil:` for workflow artifacts | `dev-buddy:` |

## Step 1: Replace the Plugin

Do this once per machine.

```bash
claude plugin uninstall sigil@sigil-os
claude plugin marketplace remove sigil-os
claude plugin marketplace add adamried/dev-buddy
claude plugin install dev-buddy@dev-buddy
```

Check it:

```bash
claude plugin list
```

You should see `dev-buddy` and no `sigil`.

## Step 2: Migrate Each Project

Open the project in a new Claude Code session and run:

```
/dev-buddy:migrate
```

It shows what it will rename, asks you to confirm, and then:

1. Renames `.sigil/` to `.dev-buddy/` and `SIGIL.md` to `DEV-BUDDY.md`
2. Updates old paths and command names in `DEV-BUDDY.md`, `CLAUDE.md`, `.gitignore`, and the files under `.dev-buddy/`
3. Renames `~/.sigil/` to `~/.dev-buddy/` (the first time only)
4. Refreshes the rules in `DEV-BUDDY.md`

Nothing is deleted and nothing is committed. Audit history under `.dev-buddy/audit/` is left exactly as it was written.

Until a project is migrated, Dev Buddy will not run a workflow in it. It tells you to migrate instead. This prevents a second, empty layout from being created next to your existing specs.

## Step 3: Commit

```bash
git status
git add -A
git commit -m "chore: rename Sigil OS project files to Dev Buddy"
```

## Teams

- One person migrates the project and commits. Teammates pull.
- Each teammate still runs Step 1 on their own machine. They also run `/dev-buddy:migrate` once in any project, which moves their personal `~/.sigil/` settings. In a project that is already migrated, that is the only thing it does.
- If you use a shared context repository, nothing in that repository needs to change.

## Running the Script Yourself

`/dev-buddy:migrate` runs a script that ships with the plugin. You can run it directly:

```bash
# Preview. Changes nothing.
bash <plugin-folder>/scripts/migrate-from-sigil.sh --dry-run --project /path/to/project

# Apply.
bash <plugin-folder>/scripts/migrate-from-sigil.sh --project /path/to/project
```

Add `--skip-global` to leave `~/.sigil/` alone. The script is safe to run twice.

## Troubleshooting

### "CONFLICT: both .sigil/ and .dev-buddy/ exist"

A new layout was created before the old one was migrated. The script changes nothing in this case. Decide which folder holds your real specs (almost always `.sigil/`), move anything you need out of the other, delete the one you do not want, and run the migration again.

### A command still says `/sigil:` somewhere

The migration updates command names in Dev Buddy's own files. Your own notes, specs, and learnings are left as you wrote them. Search and replace them if you want them to match.

### `DEV-BUDDY.md` still shows old rules

Start a new Claude Code session. The session-start check compares the rules version and refreshes the file.

### In-flight feature on a `sigil/` branch

Keep working. Dev Buddy recognizes `sigil/<name>` branches and resumes on them. Only new feature branches use the `dev-buddy/` prefix.

## Getting Help

- **Documentation:** `/dev-buddy:build help`
- **Issues:** https://github.com/adamried/dev-buddy/issues
