# Dev Buddy

**Describe it. Ship it.**

**Specification-driven development for Claude Code — built for product managers, works for engineers too.**

Dev Buddy is a plugin for Claude Code, Anthropic's AI coding tool. Transform natural language descriptions into implemented, tested features through structured workflows.

> **v0.34.0** · Active development — expect breaking changes between minor versions.

---

## What Is Dev Buddy?

Dev Buddy is like having a technical team that speaks your language. You describe what you want to build in plain English, and Dev Buddy's agents write specs, plan implementation, and generate code — with checkpoints along the way where you review and approve before anything ships. Simple requests get fast-tracked; complex ones get full specification-and-review workflows automatically.

```mermaid
flowchart LR
    A["You describe<br>a feature"] --> B["Dev Buddy writes<br>the spec"] --> C["You review<br>& approve"] --> D["Dev Buddy builds<br>& tests"] --> E["Working<br>code"]

    style A fill:#e0f2fe,stroke:#0ea5e9,color:#1e293b
    style B fill:#a5b4fc,stroke:#6366f1,color:#1e293b
    style C fill:#fef3c7,stroke:#f59e0b,color:#1e293b
    style D fill:#a5b4fc,stroke:#6366f1,color:#1e293b
    style E fill:#d1fae5,stroke:#10b981,color:#1e293b
```

### Where It Fits

Dev Buddy works on its own. It needs no other plugin. `/dev-buddy:setup` prepares a project, and `/dev-buddy:build "description"` takes a plain description through spec, plan, tasks, code, and review. `/dev-buddy:spec` and `/dev-buddy:tasks` run those stages one at a time.

It can also be the third stage of a product pipeline, after [PM Copilot and PO Buddy](https://github.com/adamried/product-plugins). That is optional:

```text
PM Copilot  ->  PRD and ready designs  ->  PO Buddy  ->  tickets  ->  Dev Buddy  ->  tested code
```

Hand Dev Buddy a ticket key (`/dev-buddy:build PROJ-123`) and it builds against the ticket's acceptance criteria, requirement IDs, and design links instead of writing a new spec. See [Tickets From PO Buddy](docs/mcp-integration.md#tickets-from-po-buddy).

### Two Ways to Work

Dev Buddy adapts to how you think. During setup, you pick a track that shapes the entire experience.

| | Non-Technical (default) | Technical |
|---|---|---|
| **Best for** | Product managers, founders, solo builders | Engineers, tech leads |
| **Communication** | Plain English, no jargon | Agent names, file paths, trade-offs |
| **Technical decisions** | Handled automatically | Surfaced for your input |
| **Progress** | "3 of 8 steps done" | "T003/T008 implementing (api-developer)" |
| **Specialists** | Work silently in the background | Named in output so you can see who's doing what |

Switch anytime with `/dev-buddy:config set user_track technical` (or `non-technical`). Your track is a personal setting — it won't affect your teammates.

---

## Coming From Sigil OS?

Dev Buddy is the new name for Sigil OS, as of v0.34.0. The workflow is the same. The names changed:

| Before | Now |
|---|---|
| `/sigil:draw` | `/dev-buddy:build` |
| Other `/sigil:` commands | Same command under `/dev-buddy:` |
| `.sigil/` and `SIGIL.md` in your project | `.dev-buddy/` and `DEV-BUDDY.md` |

Install the plugin under its new name, then run `/dev-buddy:migrate` once in each existing project. See the [migration guide](docs/migration-from-sigil.md).

---

## Installation

Dev Buddy requires Claude Code with a Pro, Max, or API plan. See [Anthropic's setup guide](https://docs.anthropic.com/en/docs/claude-code) to install Claude Code if you haven't already.

Once Claude Code is installed, add Dev Buddy:

```bash
claude plugin marketplace add adamried/dev-buddy
```

```bash
claude plugin install dev-buddy@dev-buddy
```

Verify it worked:

```bash
claude plugin list
```

You should see `dev-buddy` in the list.

Something not working? See the [Troubleshooting Guide](docs/troubleshooting.md).

**Quick checklist:**

- [ ] `claude --version` shows a version number
- [ ] `claude plugin list` shows `dev-buddy`
- [ ] `/dev-buddy:build status` shows the Dev Buddy dashboard

---

## Quick Start

After installing the plugin, set up your first project in four commands:

```
cd your-project
claude
/dev-buddy:setup
/dev-buddy:build "Add a contact form with email validation"
```

`/dev-buddy:setup` creates your project's constitution (rules that guide Dev Buddy), optionally generates a project profile, and configures enforcement. You only run it once per project.

`/dev-buddy:build "..."` starts building. Dev Buddy assesses complexity, selects the right workflow track, and assigns specialized agents to handle specification, planning, implementation, and review.

See the [Quick Start Guide](docs/quick-start.md) for a detailed walkthrough.

### How the Build Loop Works

Once Dev Buddy starts building, each task goes through a validate-and-fix cycle before moving on. After all tasks pass, you review the final result.

```mermaid
sequenceDiagram
    actor You
    participant Dev as Developer
    participant QA

    loop Each task
        Dev->>Dev: Build task
        Dev->>QA: Validate
        loop Auto-fix (up to 5 attempts)
            QA-->>Dev: Issues found
            Dev->>QA: Fix applied
        end
        QA-->>Dev: Pass
    end

    Dev->>You: Code review
    You->>Dev: Approved
```

---

## Commands

### Core

| Command | Purpose |
|---------|---------|
| `/dev-buddy:build` | Show status and menu |
| `/dev-buddy:build "description"` | Start building a feature |
| `/dev-buddy:build continue` | Resume where you left off |
| `/dev-buddy:build help` | Show all commands |

### Setup & Configuration

| Command | Purpose |
|---------|---------|
| `/dev-buddy:setup` | Initialize Dev Buddy in a new project |
| `/dev-buddy:config` | View or change configuration (track, mode) |
| `/dev-buddy:constitution` | View or edit project rules |
| `/dev-buddy:profile` | Generate or view project profile |
| `/dev-buddy:connect` | Link project to shared context repo |
| `/dev-buddy:migrate` | Move a project set up as Sigil OS to Dev Buddy |

### Utilities

| Command | Purpose |
|---------|---------|
| `/dev-buddy:handoff` | Generate engineer review package |
| `/dev-buddy:learn` | View, search, or review learnings |
| `/dev-buddy:update` | Check for plugin updates |

See the [Command Reference](docs/command-reference.md) for detailed usage.

### Sharing Context Across Projects

Connect multiple projects to a shared GitHub repo. Learnings and project profiles sync automatically so each project benefits from what the others have learned.

```mermaid
---
config:
  layout: dagre
---
flowchart LR
    subgraph Project A
        A1[Learnings]
        A2[Profile]
    end

    subgraph Project B
        B1[Learnings]
        B2[Profile]
    end

    subgraph Project C
        C1[Learnings]
        C2[Profile]
    end

    subgraph Shared Repo
        S1[("Shared<br>Learnings")]
        S2[("Project<br>Profiles")]
    end

    A1 <-->|sync| S1
    B1 <-->|sync| S1
    C1 <-->|sync| S1

    A2 <-->|sync| S2
    B2 <-->|sync| S2
    C2 <-->|sync| S2

    style S1 fill:#a5b4fc,stroke:#6366f1,color:#1e293b
    style S2 fill:#a5b4fc,stroke:#6366f1,color:#1e293b
    style A1 fill:#d1fae5,stroke:#10b981,color:#1e293b
    style A2 fill:#d1fae5,stroke:#10b981,color:#1e293b
    style B1 fill:#e0f2fe,stroke:#0ea5e9,color:#1e293b
    style B2 fill:#e0f2fe,stroke:#0ea5e9,color:#1e293b
    style C1 fill:#fef3c7,stroke:#f59e0b,color:#1e293b
    style C2 fill:#fef3c7,stroke:#f59e0b,color:#1e293b
```

See the [Shared Context Setup Guide](docs/shared-context-setup.md) to get started.

---

## Documentation

- [Quick Start Guide](docs/quick-start.md)
- [User Guide](docs/user-guide.md)
- [Command Reference](docs/command-reference.md)
- [Shared Context Setup](docs/shared-context-setup.md) — share learnings and context across multiple repositories


---

Built for [Claude Code](https://www.anthropic.com/claude-code) by Anthropic.
