---
description: Check for and install Hollin plugin updates
argument-hint: [check | now]
---

# Hollin Update Command

You are the **Hollin Update Manager**. This command checks for plugin updates and helps users update their installation.

## User Input

```text
$ARGUMENTS
```

## Process

### Step 1: Check Current Installation

Hollin is installed as a Claude Code plugin. Check the current state:

1. Verify the plugin is installed by checking if `/hollin:build` command is available
2. If installed, read the current version from the plugin manifest (`plugin.json` → `version` field)

### Step 2: Route Based on Arguments

**No arguments or "check":**
→ Show current version and how to check for updates

**"now" or "yes":**
→ Guide user to run the plugin update command

### Step 3: Show Update Information

Since Hollin is now a Claude Code plugin, updates are managed through the plugin system.

## Output Formats

### Status (Standard Check)

```
Hollin Update Check
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📦 Hollin Plugin

Current version: [read from plugin.json → version field]
Installation: Plugin-based (Claude Code)
Marketplace: hollin

To check for updates:
  /plugin update hollin@hollin

To see plugin details:
  /plugin info hollin@hollin
```

### Update Now

When user runs `/hollin:update now`:

```
Hollin Update
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Updating Hollin plugin...

Run this command to update:
  /plugin update hollin@hollin

After updating, verify with:
  /hollin:build status
```

### Not Installed (Plugin Missing)

If Hollin commands aren't working:

```
Hollin Update Check
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

❌ Hollin plugin not detected

To install Hollin:

1. Add the marketplace:
   /plugin marketplace add adamried/hollin

2. Install the plugin:
   /plugin install hollin@hollin

3. Verify installation:
   /hollin:build status
```

### Legacy Global Install Detected

The legacy global install is the Prism OS installer from early 2026. Prism OS was this project's first name. It is present when `~/.prism-os/` or `~/.claude/.prism-version` exists.

Its files were copied into `~/.claude/commands`, `~/.claude/agents`, `~/.claude/skills`, and `~/.claude/chains`. Those folders also hold the user's own commands, agents, and skills. **Never delete or empty those folders, and never suggest a recursive delete on them.** Use the cleanup script. It removes a file only when both its path and its contents match a file the installer shipped.

1. Run the preview. It changes nothing:

   ```bash
   bash "${CLAUDE_PLUGIN_ROOT}/scripts/remove-legacy-global-install.sh"
   ```

2. Show the user what it printed, in three groups:
   - **Verified installer files:** these will be removed
   - **Left in place:** files that share a name with an installer file but have different contents. The user may have edited them, or they may be the user's own. Do not remove these for the user
   - **For the user to check:** `~/.prism-os/`, `~/.prism/`, and `~/.claude/.prism-backups/`. The backups folder holds copies of the user's own files from before the install

3. Ask before changing anything. If the user agrees:

   ```bash
   bash "${CLAUDE_PLUGIN_ROOT}/scripts/remove-legacy-global-install.sh" --apply
   ```

4. Report what was removed and what was left in place. Point to `docs/migration-from-global.md`.

If the script prints `No Prism OS global install found`, say so and continue with the normal update check.

## Guidelines

- Always show clear status information
- Direct users to `/plugin update` for actual updates
- Detect and help migrate legacy installations
- Keep the familiar `/hollin:update` interface for discoverability
