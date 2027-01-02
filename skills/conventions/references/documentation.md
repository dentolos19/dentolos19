# Documentation

Write for the next agent or engineer. Keep every file short, factual, and current, linking to code instead of duplicating it.

## Root Files

- `README.md`: Public overview for humans. See [README.md](#readmemd).
- `AGENTS.md`: Brief index of instructions, commands, and links (read first). If `CLAUDE.md` is needed, put only `@AGENTS.md` in it.
- `PRODUCT.md`: Purpose, users, core features, and scope (including out of scope).
- `DESIGN.md`: Design system, tokens, components, and UI framework rules (UI projects only).
- `CHANGELOG.md`: Allowed for VS Code extensions (shown on the Marketplace); top-level `# Changelog` with `## [X.Y.Z] - yyyy-mm-dd` entries linking to each GitHub release.
- **Exact Top-Level Headings**:
  - `AGENTS.md`: `# Agent Instructions`
  - `PRODUCT.md`: `# Product Specifications`
  - `DESIGN.md`: `# Design System`
  - `docs/README.md`: `# Documentation Guidelines`

## `README.md`

Keep `README.md` concise and direct for humans, linking to guides and `AGENTS.md` instead of repeating them.

### Structure

Use these sections in order, omitting any that do not apply:

````markdown
<img alt="<Project Name>" src="docs/banner.png">

[![Website: <domain>](https://img.shields.io/badge/Website-<domain>-<brand color>?style=flat-square)](https://<domain>)

---

<One short paragraph: what the project does and who it is for. Origin or awards may follow.>

> [!NOTE]
> <Only for concept, early, or unmaintained projects. Concept: "This is a concept project and is not for use in real situations.">

<img alt="<What the demo shows>" src="docs/demo.png">

## Features

- **<Area>**: <What the user can do, in a few words.>

## Installation

## Usage

## Development

You need:

- [<Tool>](<official url>) <minimum version> or newer

```sh
just setup
just start
```

Then open http://localhost:3000.

Secrets come from Infisical or a `.env` file. Set them up first by following [Local Development](docs/guides/development.md).

## Documentation

- [<Guide Title>](docs/guides/<topic>.md)
- [Agent Instructions](AGENTS.md)

## License

Licensed under the [MIT License](LICENSE).
````

- **No Tech Stack**: Omit tech stack sections everywhere in `README.md` and do not move them elsewhere.
- **Badges**: Use `style=flat-square` brand-colored badges under the banner instead of raw links (one per destination: website, package/marketplace, wiki, or downloads). Omit the line when there is nowhere to link.
  - **NuGet**: `https://img.shields.io/nuget/v/<Package>`
  - **VS Code Marketplace**: `https://vsmarketplacebadges.dev/version-short/<publisher>.<name>.svg` (shields.io retired its own)
- **Demo**: Include one UI demo showing the product itself where possible:
  - Image at `docs/demo.png` (1920 px wide), or video at `docs/demo.mp4`.
  - GitHub does not play repo videos inline, so link a video from `docs/demo.png` or an animated `docs/demo.gif`: `[<img alt="..." src="docs/demo.png">](docs/demo.mp4)`.
- **Features**: At most six user-facing bullets, one short line each.
- **Installation and Usage**: Place before `## Development` for libraries, extensions, desktop apps, and CLIs; test code samples against the published version.
- **Development**:
  - List prerequisites one per line and keep commands in one fenced block.
  - Move Infisical steps (`## Secrets` in `docs/guides/development.md`), releases, packaging, architecture, and detailed usage into guides.
- **Documentation**: Link only guides and `AGENTS.md` (which links `PRODUCT.md`, `DESIGN.md`, and `docs/README.md`).
- **License**: Link the actual license; omit `## License` if unlicensed.

### Banner

- Save as `docs/banner.png` at 2560x640 (1280x320 drawn at 2x scale) using [banner.html](../examples/banner.html).
  - **Layout**: Project name with a one-line tagline on the left, large logo on the right; no chips, screenshots, gradients, glows, or patterns.
  - **Background**: Solid background color of `icon.svg` (or a light tint such as `#edf1f7` when white so it stands out on white pages).
  - **Logo**: Full uncropped mark from `icon.svg` without its background.
  - **Text**: Name in the app's heading font (or Inter) in white, or ink color on light backgrounds; tagline under 55 characters in a readable logo accent color.
- Set `alt` text to the project name only.

## Agent Instructions

Structure `AGENTS.md` as below, omitting `## Rules` when empty and adding tool-specific sections (such as Effect) only when needed:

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

- **Signal Only**: Include verification steps, misleading patterns, external decisions, and repeated corrections; omit stack, folder, and code descriptions.
- **Commands**: List verification and non-obvious commands in `Justfile` order; leave the rest to `just --list`.
- **Enforcement**: Back strict rules with checks, hooks, or permissions instead of stronger wording.
- **Documentation Links**: Link guides, not individual decisions or plans (a rule may link its decision).

## Documentation Folder

```text
docs/
|-- README.md
|-- banner.png
|-- demo.png
|-- decisions/
|   `-- 0001-<title>.md
|-- guides/
|   `-- <topic>.md
`-- plans/
    `-- <yyyy-mm-dd>-<title>.md
```

- `README.md`: Copy of these instructions (linked from `AGENTS.md`) kept in sync when conventions change.
- `banner.png`: Banner for the root `README.md`.
- `demo.png`: Screenshot (or video, `demo.mp4`) for the root `README.md`.
- `decisions/`: Numbered kebab-case architecture decision records.
- `guides/`: Recurring how-tos (setup, deployment, runbooks) with Title Case `#` headings.
  - For VS Code extensions, add `docs/guides/releasing.md` following this order: bump and push (so the Marketplace loads `README.md` images from GitHub), run `App Build` with `Production`, write notes in the draft, publish the drafted `.vsix` to the Marketplace, then publish the draft.
- `plans/`: In-progress specs and plans; delete when shipped and record lasting choices as decisions.

## Decisions

- **When to Record**: Choosing between options, adding/removing dependencies or services, changing architecture/data/APIs, or departing from conventions.
- **Immutability**: Never rewrite accepted decisions; supersede with a new record and set the old status to `Superseded by 0007`.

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

- Keep one source of truth: product in `PRODUCT.md`, design in `DESIGN.md`, decisions in `docs/decisions/`, how-tos in `docs/guides/`, and everything else linked from `AGENTS.md`.
- Update docs in the same change as the code they describe.
- Keep personal details out of docs, screenshots, and recordings, including names, emails, account details, home folder paths, notifications, and other tabs or windows. Use a demo account with made-up data, and check every image and the whole recording before saving it.

## Skills

- Follow [Skill Authoring Best Practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) when writing skills, `AGENTS.md`, or prompts: third-person descriptions stating what and when, concise `SKILL.md`, on-demand references, and clear outcomes/boundaries without over-prescribing steps.
- **Claude Instruction References**:
  - [Rethinking Claude Code Best Practices](https://claude.dev/blog/rethinking-claude-code-best-practices/) for `CLAUDE.md`/`AGENTS.md` scope and using permissions, hooks, or checks instead
  - [Getting the Most Out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/) for prompting, testing limits, effort levels, and subagent reviews
