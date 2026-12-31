# Projects

## Stack

### TypeScript

- [**TanStack Start**](https://tanstack.com/start/latest): Full-stack web applications with routing, server rendering, and server functions.
- [**TanStack Libraries**](https://tanstack.com): Routing, data fetching, forms, tables, and related application needs.
- [**React**](https://react.dev): Prefer URL state for values that should be shareable or persistent.
- [**shadcn/ui**](https://ui.shadcn.com/docs): Reusable components whose source lives in the project and can be customized.
- [**Drizzle ORM**](https://orm.drizzle.team/docs/overview): Typed schemas, queries, and migrations; use plural table names and singular variables.
- [**Bun**](https://bun.sh/docs): Manage dependencies, runtime, and native linting, formatting, type checking, and testing.

### Python

- [**uv**](https://docs.astral.sh/uv): Python versions, environments, dependencies, and lockfiles.
- [**ty**](https://docs.astral.sh/ty): Python type checking without running the application.
- [**Ruff**](https://docs.astral.sh/ruff): Python formatting and linting.

### Services

- [**Alchemy**](https://alchemy.run): Infrastructure and deployments declared in TypeScript.
- [**Cloudflare**](https://developers.cloudflare.com): Workers and resources declared with Alchemy.
- [**Infisical**](https://infisical.com/docs): Application secrets, in one project per application.
- [**Neon**](https://neon.com/docs): Postgres hosting with database branching for isolated development.

## Projects

A concept project was made for a school project or a problem statement, such as a hackathon, and is not meant for real use. Anything else is a real app and gets neither label. Ask when the origin is unclear, or when a competition project may have become a real app.

- **Banner**: Show `Concept app. Not for use in real situations.` in a slim strip fixed to the bottom of every page, styled with the app's own colors. Keep it visible, and make full-height layouts, dialogs, and anything pinned to the bottom leave room for it.
- **Repository**: Add the `concept` topic on GitHub.

## Layouts

Add `scripts/` only when a project has [Python scripts](configuration.md#scripts) called from its `Justfile`.

### Monolith Layout

```text
.
|-- .github/
|-- .vscode/
|-- docs/
|-- scripts/
|-- .editorconfig
|-- AGENTS.md
|-- DESIGN.md
|-- Justfile
|-- PRODUCT.md
|-- README.md
`-- <other project files>
```

### Monorepo Layout

```text
.
|-- .github/
|-- .vscode/
|-- apps/
|   `-- <name>/
|-- docs/
|-- packages/
|   `-- <name>/
|-- scripts/
|-- .editorconfig
|-- AGENTS.md
|-- compose.yml
|-- DESIGN.md
|-- Justfile
|-- package.json
|-- PRODUCT.md
|-- README.md
`-- <other project files>
```

Put runnable apps in `apps/<name>/` and shared code in `packages/<name>/`. Use a root `package.json` with Bun `workspaces` (`apps/*`, `packages/*`) and a single lockfile; Python apps keep their own `pyproject.toml` or join a `uv` workspace, and .NET apps stay out of the Bun workspaces (add a `*.slnx` file at the root when there is a .NET app).

Each app follows its own TypeScript, Python, .NET, or Blood Application layout with its own `Justfile`, and does not repeat `.editorconfig`, `.vscode/`, or `.github/`, which live at the root. Root `Justfile` recipes such as `setup`, `start`, `check`, `test`, and `deploy` call each app's recipes (for example, `just apps/server/check`).

Do not nest files in a folder that repeats the app's or package's name. In `apps/chat/`, use `src/components/` and `src/lib/` directly, not `src/components/chat/`. The same applies when splitting an app out of a larger one: move its files up a level.

### TypeScript Application

```text
.
|-- .vscode/
|-- migrations/
|-- public/
|-- src/
|   |-- components/
|   |-- lib/
|   |-- routes/
|   |-- server.ts
|   `-- styles.css
|-- tests/
|-- .editorconfig
|-- Justfile
|-- package.json
`-- <other project files>
```

### Python Application

```text
.
|-- .vscode/
|-- src/
|   `-- main.py
|-- tests/
|-- .editorconfig
|-- .python-version
|-- Justfile
|-- pyproject.toml
`-- <other project files>
```

### .NET Application

```text
.
|-- .vscode/
|-- src/
|   `-- <Project>/
|       `-- <Project>.csproj
|-- tests/
|-- .editorconfig
|-- <Project>.slnx
|-- Justfile
`-- <other project files>
```

### Blood Application

```text
.
|-- .vscode/
|-- native/
|-- packaging/
|   |-- linux/
|   `-- macos/
|-- src/
|   |-- platform/
|   |-- <feature>.blood
|   `-- main.blood
|-- tests/
|-- .editorconfig
|-- Justfile
|-- package.blood
|-- package.lock
`-- <other project files>
```

- Create `native/`, `packaging/`, and `src/platform/` only when the project needs them.
- `native/` holds C and Objective-C code linked by `package.blood` through `ffi`, used only for what Blood cannot do.
- `packaging/<system>/` holds platform installer assets (such as `Info.plist`, `.icns`, `.desktop`, and `PKGBUILD`) read by `scripts/publishing.py`.
- `src/platform/` holds modules that exist solely to integrate with a desktop environment or operating system (such as `gnome.blood`, `kde.blood`, and `tray.blood`); feature modules that only branch on the system in places stay in `src/`.
- Files in subfolders of `src/` keep the package's namespace and need no `package.blood` of their own.

## Editor

- In `.vscode/`, add a `Setup` task in `tasks.json` that runs `just setup` and a launch configuration in `launch.json` that runs `just start` with `Setup` as its `preLaunchTask`.
- When the project serves a local URL, add a `serverReadyAction` to that launch configuration, with `openExternally` as its `action` and `%s` as its `uriFormat`, so that the main app opens in the browser once it is ready. Leave it out for projects with no local URL, such as desktop apps, extensions, and libraries.
  - **Alchemy**: Set `pattern` to match the main app's key in the stack output, such as `url: '(https?://localhost:[0-9]+)'`. When the stack returns several apps, use the main app's own key instead of `url`.
  - **Vite (Without Alchemy)**: Set `pattern` to `Local:\\s+(https?://localhost:[0-9]+)`.
