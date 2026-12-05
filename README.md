# Hollin

**Describe it. Ship it.**

**Specification-driven development for Claude Code and Codex — built for product managers, works for engineers too.**

Hollin is a plugin for Claude Code with a Codex preview. Transform natural language descriptions into implemented, tested features through structured workflows.

> **Claude v0.34.2 · Codex v0.34.0-beta.2 preview** · Active development — expect breaking changes between minor versions.

---

## What Is Hollin?

Hollin is like having a technical team that speaks your language. You describe what you want to build in plain English, and Hollin's agents write specs, plan implementation, and generate code — with checkpoints along the way where you review and approve before anything ships. Simple requests get fast-tracked; complex ones get full specification-and-review workflows automatically.

![Five steps from left to right: you describe a feature, Hollin writes the spec, you review and approve, Hollin builds and tests, and you get working code.](docs/diagrams/overview-flow.svg)

### Where It Fits

Hollin works on its own. It needs no other plugin. `/hollin:setup` prepares a project, and `/hollin:build "description"` takes a plain description through spec, plan, tasks, code, and review. `/hollin:spec` and `/hollin:tasks` run those stages one at a time.

It can also start from a ticket. Hand Hollin a ticket key (`/hollin:build PROJ-123`). When the ticket follows the structured format, Hollin builds against its acceptance criteria, requirement IDs, and design links instead of writing a new spec. See [Structured Tickets](docs/mcp-integration.md#structured-tickets).

### Two Ways to Work

Hollin adapts to how you think. During setup, you pick a track that shapes the entire experience.

| | Non-Technical (default) | Technical |
|---|---|---|
| **Best for** | Product managers, founders, solo builders | Engineers, tech leads |
| **Communication** | Plain English, no jargon | Agent names, file paths, trade-offs |
| **Technical decisions** | Handled automatically | Surfaced for your input |
| **Progress** | "3 of 8 steps done" | "T003/T008 implementing (api-developer)" |
| **Specialists** | Work silently in the background | Named in output so you can see who's doing what |

Switch anytime with `/hollin:config set user_track technical` (or `non-technical`). Your track is a personal setting — it won't affect your teammates.

---

## Coming From Sigil OS?

Hollin is the new name for Sigil OS, as of v0.34.0. The workflow is the same. The names changed:

| Before | Now |
|---|---|
| `/sigil:draw` | `/hollin:build` |
| Other `/sigil:` commands | Same command under `/hollin:` |
| `.sigil/` and `SIGIL.md` in your project | `.hollin/` and `HOLLIN.md` |

Install the plugin under its new name, then run `/hollin:migrate` once in each existing project. See the [migration guide](docs/migration-from-sigil.md).

---

## Installation

### Claude Code

Hollin requires Claude Code with a Pro, Max, or API plan. See [Anthropic's setup guide](https://docs.anthropic.com/en/docs/claude-code) to install Claude Code if you haven't already.

Once Claude Code is installed, add Hollin:

```bash
claude plugin marketplace add adamried/hollin
```

```bash
claude plugin install hollin@hollin
```

Verify it worked:

```bash
claude plugin list
```

You should see `hollin` in the list.

Something not working? See the [Troubleshooting Guide](docs/troubleshooting.md).

**Quick checklist:**

- [ ] `claude --version` shows a version number
- [ ] `claude plugin list` shows `hollin`
- [ ] `/hollin:build status` shows the Hollin dashboard

### Codex preview

The Codex preview supports local Codex CLI and the ChatGPT desktop app. From a
clone of this repository:

```bash
codex plugin marketplace add /full/path/to/hollin
codex plugin add hollin@hollin
codex plugin list
```

Then open a project in a new Codex session and say:

> Use `$hollin:setup` to set up this project.

See the [Codex installation guide](docs/codex-installation.md) for runtimes,
hook trust, optional agents, connectors, migration, and removal.

---

## Quick Start

After installing the plugin, set up your first project in four commands:

```
cd your-project
claude
/hollin:setup
/hollin:build "Add a contact form with email validation"
```

`/hollin:setup` creates your project's constitution (rules that guide Hollin), optionally generates a project profile, and configures enforcement. You only run it once per project.

`/hollin:build "..."` starts building. Hollin assesses complexity, selects the right workflow track, and assigns specialized agents to handle specification, planning, implementation, and review.

See the [Quick Start Guide](docs/quick-start.md) for a detailed walkthrough.

### How the Build Loop Works

Once Hollin starts building, each task goes through a validate-and-fix cycle before moving on. After all tasks pass, you review the final result.

![The build loop. For each task the Developer builds it and QA validates it. If QA finds issues, the Developer fixes them and QA checks again, up to 5 attempts, until the task passes. After all tasks, the Developer sends the code to you for review and you approve it.](docs/diagrams/build-loop.svg)

---

## Commands

### Core

| Command | Purpose |
|---------|---------|
| `/hollin:build` | Show status and menu |
| `/hollin:build "description"` | Start building a feature |
| `/hollin:build continue` | Resume where you left off |
| `/hollin:build help` | Show all commands |

### Setup & Configuration

| Command | Purpose |
|---------|---------|
| `/hollin:setup` | Initialize Hollin in a new project |
| `/hollin:config` | View or change configuration (track, mode) |
| `/hollin:constitution` | View or edit project rules |
| `/hollin:profile` | Generate or view project profile |
| `/hollin:connect` | Link project to shared context repo |
| `/hollin:migrate` | Move a project set up as Sigil OS to Hollin |

### Utilities

| Command | Purpose |
|---------|---------|
| `/hollin:handoff` | Generate engineer review package |
| `/hollin:learn` | View, search, or review learnings |
| `/hollin:update` | Check for plugin updates |

See the [Command Reference](docs/command-reference.md) for detailed usage.

### Sharing Context Across Projects

Connect multiple projects to a shared GitHub repo. Learnings and project profiles sync automatically so each project benefits from what the others have learned.

![Three projects, A, B, and C, each with learnings and a profile. Every project syncs its learnings and its profile in both directions with one shared repo that holds shared learnings and project profiles.](docs/diagrams/shared-context.svg)

See the [Shared Context Setup Guide](docs/shared-context-setup.md) to get started.

---

## Documentation

- [Quick Start Guide](docs/quick-start.md)
- [User Guide](docs/user-guide.md)
- [Command Reference](docs/command-reference.md)
- [Shared Context Setup](docs/shared-context-setup.md) — share learnings and context across multiple repositories


---

Built for [Claude Code](https://www.anthropic.com/claude-code) by Anthropic.
