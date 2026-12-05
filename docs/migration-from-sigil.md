# Migration Guide: Sigil OS to Hollin

Sigil OS was renamed to Hollin in v0.34.0. The workflow, agents, and skills are the same. Only names changed.

This guide takes about five minutes per machine, plus one command per project.

## What Changed

| Before | Now |
|--------|-----|
| Plugin `sigil`, marketplace `sigil-os` | Plugin `hollin`, marketplace `hollin` |
| `/sigil:draw` | `/hollin:build` |
| Every other `/sigil:` command | The same command under `/hollin:` |
| `.sigil/` in each project | `.hollin/` |
| `SIGIL.md` in each project | `HOLLIN.md` |
| `~/.sigil/` (personal settings, shared-context registry, cache) | `~/.hollin/` |
| Config keys `sigil_team`, `sigil_team_id`, `sigil_board_id` | `hollin_team`, `hollin_team_id`, `hollin_board_id` |
| Feature branches `sigil/<name>` | `hollin/<name>` (existing `sigil/` branches keep working) |
| Commit type `sigil:` for workflow artifacts | `hollin:` |

## Step 1: Replace the Plugin

Do this once per machine.

```bash
claude plugin uninstall sigil@sigil-os
claude plugin marketplace remove sigil-os
claude plugin marketplace add adamried/hollin
claude plugin install hollin@hollin
```

Check it:

```bash
claude plugin list
```

You should see `hollin` and no `sigil`.

## Step 2: Migrate Each Project

Open the project in a new Claude Code session and run:

```
/hollin:migrate
```

It shows what it will rename, asks you to confirm, and then:

1. Renames `.sigil/` to `.hollin/` and `SIGIL.md` to `HOLLIN.md`
2. Updates old paths and command names in `HOLLIN.md`, `CLAUDE.md`, `.gitignore`, and the files under `.hollin/`
3. Renames `~/.sigil/` to `~/.hollin/` (the first time only)
4. Refreshes the rules in `HOLLIN.md`

Nothing is deleted and nothing is committed. Audit history under `.hollin/audit/` is left exactly as it was written.

Until a project is migrated, Hollin will not run a workflow in it. It tells you to migrate instead. This prevents a second, empty layout from being created next to your existing specs.

## Step 3: Commit

```bash
git status
git add -A
git commit -m "chore: rename Sigil OS project files to Hollin"
```

## Teams

- One person migrates the project and commits. Teammates pull.
- Each teammate still runs Step 1 on their own machine. They also run `/hollin:migrate` once in any project, which moves their personal `~/.sigil/` settings. In a project that is already migrated, that is the only thing it does.
- If you use a shared context repository, nothing in that repository needs to change.

## Running the Script Yourself

`/hollin:migrate` runs a script that ships with the plugin. You can run it directly:

```bash
# Preview. Changes nothing.
bash <plugin-folder>/scripts/migrate-from-sigil.sh --dry-run --project /path/to/project

# Apply.
bash <plugin-folder>/scripts/migrate-from-sigil.sh --project /path/to/project
```

Add `--skip-global` to leave `~/.sigil/` alone. The script is safe to run twice.

## Troubleshooting

### "CONFLICT: both .sigil/ and .hollin/ exist"

A new layout was created before the old one was migrated. The script changes nothing in this case. Decide which folder holds your real specs (almost always `.sigil/`), move anything you need out of the other, delete the one you do not want, and run the migration again.

### A command still says `/sigil:` somewhere

The migration updates command names in Hollin's own files. Your own notes, specs, and learnings are left as you wrote them. Search and replace them if you want them to match.

### `HOLLIN.md` still shows old rules

Start a new Claude Code session. The session-start check compares the rules version and refreshes the file.

### In-flight feature on a `sigil/` branch

Keep working. Hollin recognizes `sigil/<name>` branches and resumes on them. Only new feature branches use the `hollin/` prefix.

## Getting Help

- **Documentation:** `/hollin:build help`
- **Issues:** https://github.com/adamried/hollin/issues
