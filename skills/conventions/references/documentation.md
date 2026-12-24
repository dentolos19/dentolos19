# Documentation

Write documentation for the next agent or engineer. Keep each file short, factual, and current. Link to code instead of duplicating it.

## Root Files

- `README.md`: The public overview for humans. See [README.md](#readmemd).
- `AGENTS.md`: The index. It holds general instructions, commands, and links to the other documents. It is read first, so keep it brief. If `CLAUDE.md` is needed, it contains only `@AGENTS.md`.
- `PRODUCT.md`: What is being built and why. It covers the purpose, users, core features, and scope, including what is out of scope.
- `DESIGN.md`: How it should look and feel. It covers the design system, tokens, components, and UI framework rules. Create it only for projects with a user interface.

Use these exact top-level headings:

- `AGENTS.md`: `# Agent Instructions`
- `PRODUCT.md`: `# Product Specifications`
- `DESIGN.md`: `# Design System`
- `docs/README.md`: `# Documentation Guidelines`

## `README.md`

`README.md` is the public overview for humans. Link to `AGENTS.md`, `PRODUCT.md`, `DESIGN.md`, and `docs/README.md` instead of repeating them.

### Structure

Use the sections below in this order, omitting any that do not apply.

```markdown
<img alt="<Project Name>" src="banner.png">

---

<One or two short paragraphs: what the project does, who it is for, and its core approach.>

## Features

- **<Area>**: <What it does.>

## Tech Stack

- [<Framework>](<official url>) <and what it is used for>.

## Getting Started

### Prerequisites

- [<Tool>](<official url>) <minimum version> or newer

### Setup

1. <Run `just setup`.>
2. <Connect Alchemy to Infisical once with `bunx alchemy profile edit --add Infisical`. Without Infisical access, use your own or ask the owner for the secrets and put them into `.env`.>
3. <Run `just start` and open the local URL.>

## Documentation

- [Agent Instructions](AGENTS.md)
- [Product Specifications](PRODUCT.md)
- [Design System](DESIGN.md)
- [Documentation Guidelines](docs/README.md)
- [<Guide Title>](docs/guides/<topic>.md)

## License

Licensed under the [MIT License](LICENSE).
```

- Keep feature bullets to one line each.
- Treat `### Setup` as the canonical quick start. Do not repeat it in a guide; write guides only for what goes beyond it.
- Put each setup command in its own fenced block under its step.
- Link the project's actual license, and omit `## License` when there is none.

### Banner

- Save it at the repository root as `banner.png`.
- Render at 2560x640, a 4:1 ratio drawn at 1280x320 and scaled 2x for high-density displays.
- Build it from [banner.html](../scripts/banner.html), which has the exact sizes.
  - **Layout**: Put the project name with a one-line tagline under it on the left, and the logo large on the right. Add nothing else, such as feature chips, screenshots, gradients, glows, or patterns.
  - **Background**: Use the solid background color of `icon.svg`. When that is white, use a light tint, such as `#edf1f7`, so that the banner stands out from a white page.
  - **Logo**: Use the mark from `icon.svg` without its background, whole and never cropped.
  - **Text**: Set the name in the app's own heading font, or Inter when it has none, in white, or in the app's ink color on a light background. Say what the project does in a tagline under 55 characters, in an accent color from the logo that reads clearly on the background.
- Use only the project name as the `alt` text.

## Agent Instructions

Structure `AGENTS.md` as below. Omit `## Rules` when there are none, and add a section for a project-specific tool, such as Effect, only when agents need it.

```markdown
# Agent Instructions

<One or two sentences on what the project is and where it runs.>

## Commands

- `just check`: <What it verifies.>
- `<test command> <path>`: Runs one test file.

## Rules

- <Project-specific rule that agents would otherwise get wrong, and why.>

## Documentation

- [Product Specifications](PRODUCT.md)
- [Design System](DESIGN.md)
- [Documentation Guidelines](docs/README.md)
- [<Guide Title>](docs/guides/<topic>.md)
```

- Include only what agents cannot see from the code: how to verify work, misleading patterns, decisions made elsewhere, and corrections made more than once. Leave out stack, folder, and code descriptions, which go stale and are quicker to read from the source.
- List the commands for verifying work and any whose use is not obvious, in `Justfile` order. Leave the rest to `just --list`.
- Enforce rules that cannot have exceptions with a check, hook, or permission rule instead of stronger wording.
- Under `## Documentation`, link to guides, not individual decisions or plans. A rule may link to the decision it comes from.

## Documentation Folder

```text
docs/
|-- README.md
|-- decisions/
|   `-- 0001-<title>.md
|-- guides/
|   `-- <topic>.md
`-- plans/
    `-- <yyyy-mm-dd>-<title>.md
```

- `README.md`: Copied instructions from this file so other developers and their agents follow them without this skill. Link it from `AGENTS.md`. Create it when setting up `docs/`, and keep it in sync when these instructions change.
- `decisions/`: Architecture decision records. One decision per file, numbered in order with kebab-case titles.
- `guides/`: How-to documents for recurring tasks, such as setup, deployment, and runbooks. Title each with a Title Case `#` heading.
- `plans/`: Specs and plans for work in progress. Delete when the work lands; record any lasting choice as a decision.

## Decisions

- Record a decision when choosing between options, adding or removing a dependency or service, changing architecture, data, or APIs, or deviating from these conventions.
- Do not rewrite accepted decisions. Supersede them with a new record and update the old status to `Superseded by 0007`.
- Use the template below.

```markdown
# 0001. <Title>

- Status: Proposed | Accepted | Superseded by 0000
- Date: <yyyy-mm-dd>

## Context

The problem and constraints.

## Decision

What was chosen and the alternatives considered.

## Consequences

Trade-offs and follow-up work.
```

## Rules

- Put each document in one place only. Product goes in `PRODUCT.md`, design in `DESIGN.md`, decisions in `docs/decisions/`, how-tos in `docs/guides/`, and everything else is linked from `AGENTS.md`.
- Update the relevant document in the same change as the code it describes.

## Skills

When authoring or revising skills, `AGENTS.md`, or task prompts, follow the [Skill Authoring Best Practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices). Write third-person descriptions that state what the skill does and when to use it, keep `SKILL.md` concise, load detailed guidance from references only when relevant, and define outcomes and boundaries without prescribing unnecessary steps.

For how to write instructions for current Claude models, see:

- [Rethinking Claude Code Best Practices](https://claude.dev/blog/rethinking-claude-code-best-practices/) for what belongs in `CLAUDE.md` and `AGENTS.md`, and when to use permission rules, hooks, or checks instead
- [Getting the Most Out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/) for prompting, testing limits, effort levels, and subagent reviews
