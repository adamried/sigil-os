# Install Hollin for Codex

> Preview version: **0.34.0-beta.2**

The Codex edition currently works as a local plugin in Codex CLI and the
ChatGPT desktop app. It is not offered as a Codex IDE-extension plugin.

## Before you start

You need:

- macOS for the currently verified local preview run; Linux verification runs
  in CI before a public support claim is promoted;
- Codex CLI 0.174.0 (the version used for this preview's install test; other
  versions may behave differently);
- Git;
- Python 3.9 or newer; and
- `ruamel.yaml` 0.18.x for commands that edit Hollin settings.

Install the small settings dependency with:

```bash
python3 -m pip install "ruamel.yaml==0.18.*"
```

## Add the marketplace

From a cloned copy of this repository:

```bash
codex plugin marketplace add /full/path/to/hollin
```

When the repository is published as a Codex marketplace, you can use:

```bash
codex plugin marketplace add adamried/hollin
```

Check that Codex can see it:

```bash
codex plugin list --available
```

## Install and enable Hollin

```bash
codex plugin add hollin@hollin
codex plugin list
```

The list should show `hollin@hollin` as installed and enabled. The preview
includes Jira and Figma connectors. Codex may ask you to connect those services;
you may skip them and use every core local workflow.

## Review hook trust

Hollin includes optional hooks that provide short reminders at session start,
after relevant file edits, when a Hollin agent starts, and before a pending state
transition is abandoned. Codex asks whether you trust local hook commands.

You can decline. Hooks do not enforce the workflow and all core checks remain
in the Hollin skills. Trust hooks only after reviewing
`plugins/hollin/hooks/hooks.json` and its scripts.

## Set up a project

Open the project in Codex, then say:

> Use `$hollin:setup` to set up this project.

Hollin first shows a plan. It writes only after you confirm. Existing `.hollin/`
content, `CLAUDE.md`, root `HOLLIN.md`, and text outside Hollin's marked
`AGENTS.md` block are preserved.

At completion, start a new Codex session. This is required for new project
guidance and optional agents to be discovered reliably.

## Optional agents

Setup can generate nine agents. They are an accelerator, not a requirement.
Without them, Hollin performs the same roles sequentially.

**Where they go.** Setup asks whether you want them for this project or for
every project.

| Scope | Folder | Applies to |
|---|---|---|
| Project | `.codex/agents/` in the repository | This project, once you trust it in Codex |
| User | `~/.codex/agents/` | Every project you open |

**Which model they use.** The agents are in two tiers. Each tier has a model
and a reasoning effort, and `inherit` means "use whatever the session uses".

| Tier | Agents | Default |
|---|---|---|
| Deep | Architecture, task planning, code review, security | Effort `high`, model `inherit` |
| Standard | Specification, design, implementation, validation, deployment readiness | Effort `inherit`, model `inherit` |

The settings are `agent_deep_model`, `agent_deep_effort`,
`agent_standard_model`, and `agent_standard_effort`. Ask Hollin to change them
(`$hollin:config`), or leave the defaults. A project's settings win over your
global ones, and your global ones win over the defaults. User-scope agents use
only your global settings.

Two things to know:

- A model name or effort is checked for shape only when you save it. One that
  your account or model does not support fails when the agent starts.
- Changing a setting does not rewrite agent files that already exist. Ask
  Hollin to refresh them. The previous files are kept in `.hollin-previous/`
  beside the new ones.

## Remove the Codex edition

```bash
codex plugin remove hollin@hollin
codex plugin marketplace remove hollin
```

To remove project guidance, ask `$hollin:setup` to remove its marker block before
uninstalling. It can move generated `.codex/agents/hollin_*.toml` files into the
recoverable `.codex/agents/.hollin-removed/` folder. Do not delete `.hollin/`
unless you also intend to delete project specifications, rules, and workflow
history.

See [Codex migration](codex-migration.md), [Codex integrations](codex-integrations.md),
and [troubleshooting](troubleshooting.md).
