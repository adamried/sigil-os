# Migration Guide: Global Installation to Plugin

> **Sunset Notice:** The global `install-global.sh` installation method is no longer supported as of v2.0.0. All users should migrate to the plugin architecture described below.

This guide is for people who installed Sigil OS, the old name for Dev Buddy, with the global `install-global.sh` script. It moves you to the Claude Code plugin. The paths in Step 1 keep their old names on purpose: they are what is on your machine.

## Overview

In v2.0 the project moved from a shell-script-based installation to a Claude Code plugin. This provides:

- **Automatic enforcement** via lifecycle hooks (no more relying on Claude following instructions)
- **Standard distribution** via Claude Code's plugin marketplace
- **Easy updates** via `claude plugin update dev-buddy@dev-buddy`
- **Team distribution** via project-scoped plugin configuration

## Prerequisites

- Claude Code v1.0+ with plugin support
- Existing Sigil OS global installation (optional, for migration)

## Migration Steps

### Step 1: Uninstall Global Installation (if present)

If you have an existing global installation:

```bash
# Run the uninstall command
~/.sigil-os/install-global.sh --uninstall

# Or manually remove:
rm -rf ~/.claude/agents/
rm -rf ~/.claude/skills/
rm -rf ~/.claude/chains/
rm -rf ~/.claude/commands/
rm -f ~/.claude/.sigil-version
rm -rf ~/.sigil-os/
```

**Note:** This removes the old global components. Your project files in `.sigil/` are not touched here. Step 3 renames them.

### Step 2: Install the Plugin

```bash
# Add marketplace and install
claude plugin marketplace add adamried/dev-buddy
claude plugin install dev-buddy@dev-buddy
```

### Step 3: Rename the Project Files

Start a new Claude Code session in your project:

```bash
cd your-project
claude
```

Then run:
```
/dev-buddy:migrate
```

This renames `.sigil/` to `.dev-buddy/` and `SIGIL.md` to `DEV-BUDDY.md`, updates the pointer line in `CLAUDE.md`, and refreshes the rules file. See the [Sigil OS migration guide](migration-from-sigil.md) for details.

### Step 4: Verify Installation

```
/dev-buddy:build status
```

You should see the Dev Buddy status dashboard.

## What Stays the Same

The contents of these project files are **not affected** by the migration. Only the folder name changes:

| Directory | Purpose | Migration Impact |
|-----------|---------|------------------|
| `.dev-buddy/constitution.md` | Project principles | No change |
| `.dev-buddy/project-context.md` | Workflow state | No change |
| `.dev-buddy/learnings/` | Captured learnings | No change |
| `.dev-buddy/specs/` | Feature specifications | No change |

## What Changes

| Before (v1.x) | After (v2.0) |
|---------------|--------------|
| Components at `~/.claude/` | Components in plugin |
| Manual preflight check | Automatic via SessionStart hook |
| Git-based updates | Plugin marketplace updates |
| `install-global.sh` | `claude plugin install` |
| Instruction-based enforcement | Hook-based enforcement |

## Team Installation

For teams, add Dev Buddy to your project's plugin configuration:

**`.claude/settings.json`** (committed to repo):
```json
{
  "plugins": {
    "dev-buddy": {
      "enabled": true,
      "version": "2.1.2"
    }
  }
}
```

Team members will automatically have Dev Buddy installed when they open the project in Claude Code.

## Troubleshooting

### "Plugin not found" error

Ensure Claude Code v1.0+ is installed and plugin support is enabled:
```bash
claude --version
```

### Old enforcement rules still appearing

If `DEV-BUDDY.md` shows old rules, run `/dev-buddy:build` to trigger the automatic update, or manually delete `DEV-BUDDY.md` to regenerate it.

### Skills not invoking correctly

Verify the plugin is installed:
```bash
claude plugin list
```

Should show `dev-buddy` in the installed plugins.

### Hook scripts not running

Check that hooks are enabled in your Claude Code settings and that the hook scripts are executable.

## Getting Help

- **Documentation:** `/dev-buddy:build help`
- **Issues:** https://github.com/adamried/dev-buddy/issues
- **Updates:** `/dev-buddy:update`
