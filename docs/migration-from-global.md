# Migration Guide: Prism OS Global Install to the Dev Buddy Plugin

This guide applies only if you ran `install-global.sh` in early 2026, when this project was called Prism OS. That installer shipped from 2026-01-26 to 2026-02-05. If you have only ever used the Claude Code plugin, you do not need this page.

Not sure? You have the global install if either of these exists:

```bash
ls -d ~/.prism-os ~/.claude/.prism-version
```

## What the Installer Left Behind

| Location | What it is |
|----------|------------|
| `~/.claude/commands/`, `agents/`, `skills/`, `chains/` | Prism OS files, **mixed in with your own** commands, agents, and skills |
| `~/.claude/CLAUDE.md` | A section between `# PRISM-OS-START` and `# PRISM-OS-END` |
| `~/.claude/.prism-version` | The installed version |
| `~/.claude/.prism-backups/` | Backups the installer made of **your own** files before each install |
| `~/.prism-os/` | The installer's source folder |
| `~/.prism/` | Shared-context registry and cache from that version |

> **Do not delete the shared folders.** Earlier versions of this guide, and the old installer's own `--uninstall`, removed `~/.claude/agents/`, `~/.claude/skills/`, `~/.claude/chains/`, and `~/.claude/commands/` whole. Those folders hold every personal command, agent, and skill you have, not only Prism OS files. Use the steps below instead. Do not run `~/.prism-os/install-global.sh --uninstall`.

## Step 1: Install the Plugin

```bash
claude plugin marketplace add adamried/dev-buddy
claude plugin install dev-buddy@dev-buddy
```

## Step 2: Preview the Cleanup

In a Claude Code session, run `/dev-buddy:update`. It detects the old install and shows a preview. Or run the script yourself. Without options it changes nothing:

```bash
bash <plugin-folder>/scripts/remove-legacy-global-install.sh
```

The preview sorts everything into groups:

| Group | What it means | What happens |
|-------|---------------|--------------|
| Verified installer files | The file's path **and** its contents match a file the installer shipped | Removed in Step 3 |
| Left in place: contents differ | The name matches an installer file but the contents do not. You edited it, or it is your own file with the same name | Never removed |
| Left in place: for you to check | `~/.prism-os/`, `~/.prism/`, `~/.claude/.prism-backups/` | Never removed |
| Not touched | Every other file, and every folder | Never removed |

Verification uses a list of content hashes for every file version the installer ever shipped (`scripts/legacy-global-manifest.txt`). A file is not removed because of its name.

## Step 3: Apply

```bash
bash <plugin-folder>/scripts/remove-legacy-global-install.sh --apply
```

This removes the verified files, the version file, and the Prism OS section of `~/.claude/CLAUDE.md`. A copy of `CLAUDE.md` is saved beside it as `CLAUDE.md.before-prism-cleanup` first. A subfolder the installer created is removed only if it is now empty.

Running it again is safe. It reports what is left and removes nothing more.

## Step 4: Review What Was Left

- **Files whose contents differ.** Open each one. If it is an installer file you edited and no longer want, delete it yourself. If it is yours, keep it.
- **`~/.claude/.prism-backups/`.** These are copies of your own files from before the install. Check them before deleting.
- **`~/.prism-os/` and `~/.prism/`.** Delete them yourself once you are sure you have no local changes there.

## Projects From That Version

A project set up with Prism OS has a `PRISM.md` file and a `memory/` folder. `/dev-buddy:migrate` does not convert those. It handles projects set up as Sigil OS, which have `.sigil/` and `SIGIL.md`. For a Prism OS project, run `/dev-buddy:setup` to start fresh and copy over what you need from `memory/`.

For a Sigil OS project, see the [Sigil OS migration guide](migration-from-sigil.md).

## Getting Help

- **Documentation:** `/dev-buddy:build help`
- **Issues:** https://github.com/adamried/dev-buddy/issues
- **Updates:** `/dev-buddy:update`
