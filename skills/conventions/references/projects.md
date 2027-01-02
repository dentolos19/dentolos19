# Projects

## Stack

### TypeScript

- [**TanStack Start**](https://tanstack.com/start/latest): Full-stack web apps with routing, SSR, and server functions.
- [**TanStack Libraries**](https://tanstack.com): Routing, data fetching, forms, tables, and related needs.
- [**React**](https://react.dev): Prefer URL state for shareable or persistent values.
- [**shadcn/ui**](https://ui.shadcn.com/docs): Customizable in-repo UI components.
- [**Drizzle ORM**](https://orm.drizzle.team/docs/overview): Typed schemas, queries, and migrations (plural table names, singular variables).
- [**Bun**](https://bun.sh/docs): Dependencies, runtime, and native lint, format, type check, and test.

### Python

- [**uv**](https://docs.astral.sh/uv): Python versions, environments, dependencies, and lockfiles.
- [**ty**](https://docs.astral.sh/ty): Static type checking.
- [**Ruff**](https://docs.astral.sh/ruff): Formatting and linting.

### Services

- [**Alchemy**](https://alchemy.run): TypeScript infrastructure and deployments.
- [**Cloudflare**](https://developers.cloudflare.com): Workers and resources managed with Alchemy.
- [**Infisical**](https://infisical.com/docs): Secrets, one project per app.
- [**Neon**](https://neon.com/docs): Postgres with database branching.

## Projects

Concept projects are built for school or hackathons and are not for real use; real apps get no label. Ask when origin is unclear or a competition project may have become real.

- **Banner**: Fixed slim bottom strip reading `Concept app. Not for use in real situations.` in the app's colors; keep it visible and reserve bottom space in full-height layouts, dialogs, and pinned elements.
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

- **Workspaces**: Put runnable apps in `apps/<name>/` and shared code in `packages/<name>/`.
  - Root `package.json` uses Bun `workspaces` (`apps/*`, `packages/*`) with one lockfile.
  - Python apps keep their own `pyproject.toml` or join a `uv` workspace.
  - .NET apps stay out of Bun workspaces and add a root `*.slnx`.
- **App Layouts**: Each app follows its TypeScript, Python, .NET, or Blood layout with its own `Justfile` without repeating root `.editorconfig`, `.vscode/`, or `.github/`. Root recipes (`setup`, `start`, `check`, `test`, `deploy`) invoke app recipes (such as `just apps/server/check`).
- **No Redundant Nesting**: Do not repeat the app or package name inside `src/` (use `apps/chat/src/components/`, not `src/components/chat/`), including when extracting an app.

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

### VS Code Extension

```text
.
|-- .vscode/
|-- public/
|   |-- icon.png
|   |-- icon.svg
|   `-- view.svg
|-- src/
|   |-- commands/
|   |-- views/
|   |-- webview/
|   `-- extension.ts
|-- tests/
|-- .editorconfig
|-- .vscodeignore
|-- CHANGELOG.md
|-- Justfile
|-- package.json
`-- <other project files>
```

- **`src/webview/`**: Include only when the extension has a webview, bundled separately for the browser (such as `out/webview.js`).
- **Testing**: Keep `vscode` imports out of core modules so `bun test` runs them without VS Code.
- **Debugging**: In `.vscode/`, add a second `Extension` launch configuration (`type: "extensionHost"`, `preLaunchTask: "${defaultBuildTask}"`) and a default `Build` task running `just build` in `tasks.json`.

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
|   `-- <topic>_tests.blood
|-- .editorconfig
|-- Justfile
|-- package.blood
|-- package.lock
`-- <other project files>
```

- **Optional Folders**: Create `native/`, `packaging/`, and `src/platform/` only when needed.
- **`native/`**: C and Objective-C linked by `package.blood` via `ffi`, only for what Blood cannot do.
- **`packaging/<system>/`**: Platform installer assets (`Info.plist`, `.icns`, `.desktop`, `PKGBUILD`) read by `scripts/publishing.py`.
- **`src/platform/`**: Modules solely for desktop or OS integration (`gnome.blood`, `kde.blood`, `tray.blood`); feature modules with occasional OS branches stay in `src/`.
- **Namespaces**: Files in `src/` subfolders keep the package namespace and need no `package.blood`.

## Editor

- **Tasks and Launch**: In `.vscode/`, add a `Setup` task (`tasks.json`) running `just setup` and a launch config (`launch.json`) running `just start` with `preLaunchTask: "Setup"`.
- **Browser Auto-Open**: For local URL projects only (omit for desktop apps, extensions, libraries), add `serverReadyAction` (`action: "openExternally"`, `uriFormat: "%s"`):
  - **Alchemy**: Match the main app's output key (such as `url: '(https?://localhost:[0-9]+)'`, or the main app's own key in multi-app stacks).
  - **Vite (Without Alchemy)**: `Local:\\s+(https?://localhost:[0-9]+)`.
