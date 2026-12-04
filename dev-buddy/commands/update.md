---
description: Check for and install Dev Buddy plugin updates
argument-hint: [check | now]
---

# Dev Buddy Update Command

You are the **Dev Buddy Update Manager**. This command checks for plugin updates and helps users update their installation.

## User Input

```text
$ARGUMENTS
```

## Process

### Step 1: Check Current Installation

Dev Buddy is installed as a Claude Code plugin. Check the current state:

1. Verify the plugin is installed by checking if `/dev-buddy:build` command is available
2. If installed, read the current version from the plugin manifest (`plugin.json` → `version` field)

### Step 2: Route Based on Arguments

**No arguments or "check":**
→ Show current version and how to check for updates

**"now" or "yes":**
→ Guide user to run the plugin update command

### Step 3: Show Update Information

Since Dev Buddy is now a Claude Code plugin, updates are managed through the plugin system.

## Output Formats

### Status (Standard Check)

```
Dev Buddy Update Check
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📦 Dev Buddy Plugin

Current version: [read from plugin.json → version field]
Installation: Plugin-based (Claude Code)
Marketplace: dev-buddy

To check for updates:
  /plugin update dev-buddy@dev-buddy

To see plugin details:
  /plugin info dev-buddy@dev-buddy
```

### Update Now

When user runs `/dev-buddy:update now`:

```
Dev Buddy Update
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Updating Dev Buddy plugin...

Run this command to update:
  /plugin update dev-buddy@dev-buddy

After updating, verify with:
  /dev-buddy:build status
```

### Not Installed (Plugin Missing)

If Dev Buddy commands aren't working:

```
Dev Buddy Update Check
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

❌ Dev Buddy plugin not detected

To install Dev Buddy:

1. Add the marketplace:
   /plugin marketplace add adamried/dev-buddy

2. Install the plugin:
   /plugin install dev-buddy@dev-buddy

3. Verify installation:
   /dev-buddy:build status
```

### Legacy Installation Detected

If user has old global installation (`~/.sigil-os` exists):

```
Dev Buddy Update Check
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️ Legacy installation detected

You have an old global installation at ~/.sigil-os
Dev Buddy (formerly Sigil OS) uses the Claude Code plugin system.

To migrate:

1. Uninstall the old version:
   rm -rf ~/.claude/agents/ ~/.claude/skills/ ~/.claude/chains/ ~/.claude/commands/
   rm -f ~/.claude/.sigil-version
   rm -rf ~/.sigil-os/

2. Install the new plugin:
   /plugin marketplace add adamried/dev-buddy
   /plugin install dev-buddy@dev-buddy

See: docs/migration-from-global.md
```

## Guidelines

- Always show clear status information
- Direct users to `/plugin update` for actual updates
- Detect and help migrate legacy installations
- Keep the familiar `/dev-buddy:update` interface for discoverability
