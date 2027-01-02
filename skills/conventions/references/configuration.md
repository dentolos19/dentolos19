# Configuration

## Ignores

- Copy `.editorconfig` from `dentolos19`.
- Start `.gitignore` from `dentolos19`, then add stack entries from the closest reference project.
- Sync other ignore files (including `.dockerignore`) from the local `.gitignore`, except `.vscodeignore` (see [VS Code Extensions](#vs-code-extensions)).
- Put normal rules above exception rules, separated by a blank line, sorted in byte order (`LC_ALL=C sort`: symbols, uppercase, lowercase) with no comments.

## Just

Use a `Justfile` as the central command interface, starting with:

```just
environment := ""
```

- **Central Interface**: Run every command through the `Justfile`, leaving `scripts` out of `package.json`.
- **Required Recipes**: Always include `setup`, `start`, and `check` at the root.
- **Setup vs. Install**: Put frozen dependency installs (`bun install --frozen-lockfile`, `uv sync --frozen`), toolchains (`blood toolchain install`), and code generation (such as route generation) in `setup`. Reserve `install` for apps that install themselves onto the user's system (desktop or CLI binaries).
- **Packaging**: Write all distribution files (installers, archives, `.vsix`) from `just package` to `dist/` (gitignored); `App Build` uploads `dist/` and attaches its files to the release. Keep compiled code that goes inside a package in the stack's own folder (such as `out/` for extensions).
- **Order**: Add recipes only as needed in this order: `setup`, `start`, `compose`, `decompose`, `build`, `install`, `package`, `check`, `test`, `secure`, `plan`, `drift`, `deploy`, `destroy`. Place project-specific recipes after the closest standard one.
- **Alchemy**: Derive `stage := if environment == "" { "production" } else { environment }` right below `environment`, and require an explicit `environment` for `destroy`.
- **Monorepos**:
  - Forward `environment={{ quote(environment) }}` from root recipes to workspace recipes.
  - Mark multi-app `start` `[parallel]` with `[private]` `start-<app>` helpers.
  - Keep workspace `Justfile`s to applicable recipes, using `[working-directory("../..")]` for root commands.
- **Attributes and Quoting**: Use `[private]` for helpers, `[macos]`/`[linux]` for OS-specific `build`/`install`/`package` recipes, `[arg("<name>", pattern="...")]` for choice arguments, and `{{ quote(...) }}` for interpolated values.
- **Local Services**: Skip `compose` and `decompose` when `CI=true`, and add `compose` as a dependency of recipes needing local services.
- **Stack Commands**:
  - **Bun**: Use `bun x` (not `bunx`) so mocked `bun` in tests intercepts calls; check with `bun lint --fix && bun fmt && bun check --no-script`.
  - **Python**: Check with `uv run ruff check --fix && uv run ruff format && uv run ty check`.
  - **.NET**: Check with `dotnet format && dotnet build`; test with `dotnet test`.
  - **Blood**: Check with `blood check && blood lint`; test with `blood test`.

### Scripts

- **Keep Recipes Short**: Plain one-liners (`plan`, `drift`, `deploy`) stay inline; multi-line shell logic or `#!` scripts move to `scripts/`, keeping `just <recipe>` and CI unchanged.
- **Default to Python**: Write scripts in Python run through `uv` instead of `.sh` or other languages so they work on Linux, macOS, and Windows.
- **Grouping**: Group related recipes by area with the recipe name as the subcommand (such as `compose`/`decompose` in `scripts/containers.py` or `install`/`package` in `scripts/publishing.py`). Create only what the project needs.
- **Shared Scripts** (copy as-is when needed):
  - **[security.py](../examples/security.py)**: Runs `secure` (`uv run --script scripts/security.py`) for only the checks that apply (`gitleaks` in Docker, `bun audit` with `bun.lock`, `uv audit` with `uv.lock`, vulnerable NuGet packages for non-test `*.csproj`, `zizmor`, and `semgrep`). Pass Bun ignores as recipe args (`--ignore=<advisory>`); set Python ignores under `[tool.uv.audit]` (`ignore-until-fixed`) in `pyproject.toml`.
  - **[infrastructure.py](../examples/infrastructure.py)**: Runs Alchemy `destroy`, passing `environment` instead of `stage` so a bare `just destroy` is refused rather than targeting production.
  - **[development.py](../examples/development.py)**: Used only when `start` needs a helper process beside the main command; takes two quoted commands and stops the first when the second ends.
  - **[ports.py](../examples/ports.py)**: Used only when several local services must know each other's ports; prints the first step-of-10 free offset. See [Ports](#ports).

```just
secure:
    uv run --script scripts/security.py

destroy *args:
    uv run --script scripts/infrastructure.py destroy --stage {{ quote(environment) }} {{ args }}
```

- **Dependencies**: Prefer the standard library and inline `# /// script` metadata (`requires-python`, `dependencies`) with no `pyproject.toml`. When a script needs dependencies, add them with `uv add --script`, lock with `uv lock --script`, commit `<script>.py.lock`, and run `uv run --locked --script`. Add a `pyproject.toml` only when scripts share code or dependencies.

## Secrets

- **Precedence**: Load Infisical first, then let `.env` override individual keys. Fall back to `.env` if Infisical is unavailable (down, signed out, or not installed); fail clearly if neither exists. Report `.env` usage by key name only, never values.
- **Production**: Use Infisical only — never read `.env`, and stop if Infisical is unavailable.
- **Just and Bun**: Do not use `set dotenv-load` in `Justfile`, and disable Bun's auto-loading with `env = false` in `bunfig.toml`.
- **Alchemy**: Later entries win. Wrap `Infisical.Secrets` with `Layer.catch` only outside production when `.env` exists, so missing both sources fails with Infisical's own error:

```ts
secrets: ({ stage }) => {
  const infisical = Infisical.Secrets({
    project: infisicalProject,
    environment: stage === productionStage ? "prod" : "dev",
  });
  if (stage === productionStage || !existsSync(".env")) return [Secrets.ProcessEnv(), infisical];
  const optional = infisical.layer.pipe(
    Layer.catch((error) =>
      ConfigProvider.layerAdd(
        Effect.logWarning(`${error instanceof Error ? error.message : String(error)} Using only \`.env\`.`).pipe(
          Effect.as(ConfigProvider.fromEnv({ env: {} })),
        ),
      ),
    ),
  );
  return [Secrets.ProcessEnv(), optional, Secrets.DotEnv()];
},
```

- **Python Scripts**: Copy [environment.py](../examples/environment.py) to `scripts/environment.py` and `import environment` (never `secrets.py`, which shadows Python's `secrets`). Declare `python-dotenv` in inline metadata; omit from scripts needing no secrets (`scripts/security.py`).

## Ports

- **Allocation**: Start at `3000` and count up by `1` per service in the main worktree (`3000`, `3001`, `3002`, ...); offset by `+100` per additional worktree (`3100`, `3101`, `3102`, then `3200`, ...).
- **Multi-Service Offset**: When local services must know each other's ports, copy [ports.py](../examples/ports.py), compute `PORT_OFFSET` in the `Justfile` before Alchemy starts, and apply it in `alchemy.run.ts` only in development:
  - Compute outside `alchemy.run.ts`, which re-evaluates on every change while running apps already hold their ports.
  - Skip for single-Worker Cloudflare apps (`dev: { port: 3000 }` auto-shifts, and `Cloudflare.Worker.URL` gives the live address).
  - Steps by `10` (preserving last digits), shifts only the ports passed (leaving Compose containers fixed), and checks before startup (simultaneous starts can still collide).

```just
# Moves every app together when one of their ports is taken.
start:
    PORT_OFFSET=$(uv run --script scripts/ports.py 3000 3001) && export PORT_OFFSET && bun x alchemy dev
```

```ts
const offset = development ? Number(process.env.PORT_OFFSET ?? 0) : 0;
const ports = { app: 3000 + offset, server: 3001 + offset };
```

## TypeScript

- Place `include` and `exclude` (when present) before `compilerOptions` in `tsconfig.json`.
- Remove stale includes/exclusions, unused cache settings, and default compiler options; keep framework-required settings, aliases, and intentional strictness.

## VS Code Extensions

- **`package.json`**:
  - Leave `scripts` out, including `vscode:prepublish`.
  - Set `galleryBanner` to the banner's background color.
  - Pin `@types/vscode` to the exact `engines.vscode` version (`vsce` rejects newer types).
- **`.vscodeignore` and `.gitignore`**: Use an allowlist in `.vscodeignore` (exception to syncing ignore files from `.gitignore`) so new folders are never published by accident (add `!out/webview.js` when bundling a webview), and ignore `dist/` in `.gitignore` instead of `*.vsix`:

```text
**

!CHANGELOG.md
!LICENSE
!README.md
!out/extension.js
!package.json
!public/icon.png
!public/view.svg
```

- **`Justfile`** (`mkdir -p dist` is required because `vsce` does not create the folder):

```just
start: build
    code --extensionDevelopmentPath={{ quote(justfile_directory()) }}

build *args="--sourcemap":
    bun x esbuild src/extension.ts --bundle --outfile=out/extension.js --format=cjs --platform=node --external:vscode {{ args }}

install: package
    code --install-extension dist/<name>.vsix

package: (build "--minify")
    mkdir -p dist
    bun x vsce pack --no-dependencies --out dist/<name>.vsix
```

- **Quality Gate**: Run `just package` (`Package Extension`) after `just test`.
- **App Build**: Use the standard `App Build` workflow (`.github/workflows/build.yml`) with one `Build Extension` job on `ubuntu-latest` (no matrix: runs `just setup`, `just package`, and uploads `dist/`) and `prepare` reading `.version` from `package.json` with `jq`. Keep Marketplace publishing manual so the access token stays out of GitHub.

## Alchemy

Name every resource explicitly via one `names` helper in `alchemy.run.ts`, copied from the closest reference project.

- **Cloudflare Naming**:
  - **Main Resources**: Main Worker, database, and bucket use `<app>` (such as `acme`).
  - **Other Resources**: Additional resources and Workers use `<app>-<resource>` (such as `acme-notifications`).
  - **Equal Apps**: Name every Worker `<project>-<app>` (such as `acme-portfolio`, `acme-mail`), including the main domain.
  - **Stages**: No suffix for production; `-<stage>` otherwise (lowercase, non-`a-z0-9-` replaced with `-`, such as `acme-staging`).
- **Railway**: Name projects `<app>` or `<app>-<stage>`, and services by role (`app`, `server`, `edge`, `database`, `storage`) with no stage suffix.
- **Neon**: One project `<app>` per app; branches `main` (production) and `<stage>` (others), referenced via `Neon.Project.ref`:
  - Set `databaseName: "main"` and `roleName: "<app>"` on creation (changing either replaces the project).
  - Set `initSource: "schema-only"` on non-production branches; because this skips Alchemy's migration history, settle how to handle existing tables before first deploy.
- **AWS**: Use the same `<app>` / `<app>-<resource>` / `-<stage>` naming:
  - Separate shared production and development accounts (keep stage suffixes in development).
  - End S3 bucket names with the account ID read from config (`<app>-backups-<account ID>`, `<app>-staging-<account ID>`).
  - Use `/<app>/<stage>/<KEY>` for Parameter Store and `/<app>/<stage>` for log groups, writing `production` explicitly (such as `/acme/production`).
- **Logical IDs**: Use PascalCase roles (`Database`, `Bucket`, `App`); changing one replaces the resource unless `Alchemy.renamedFrom` declares the old ID.
- **Renaming**: Never rename deployed resources just for convention (replaces Workers, D1, R2, queues, Vectorize, and Durable Objects with data loss). Plan as a migration and ask first.

## GitHub Actions

- **Structure**: Order top-level keys `name`, `run-name`, `on`, `permissions`, `concurrency`, `env`, `jobs`; match `run-name` to `name` (+ optional parenthetical suffix); use Title Case job/step names (`Checkout Source`, `Setup Bun`, `Deploy App`) separated by blank lines.
- **Security**: Set top-level `permissions: { contents: read }`; scope elevated permissions (`id-token: write`, `contents: write`) and secret `env` to the job; pin actions to full commit SHA with release comment (`actions/checkout@<sha> # v7.0.1`); pass `persist-credentials: false` to `actions/checkout`; set `timeout-minutes` on every job.
- **Environments**: Use Title Case (`Dev`, `Preview`, `Production`) for inputs, `run-name`, `concurrency`, and GitHub `environment`; default dispatch inputs to `Preview` and lowercase (`${ENVIRONMENT,,}`) for `just` and tags.
- **Concurrency**:
  - `Build-${{ inputs.environment || 'Preview' }}` (`cancel-in-progress: false`)
  - `Deploy-${{ inputs.environment || 'Preview' }}` (`cancel-in-progress: false`, or `Deploy-${{ github.ref_name }}` for single-stage)
  - `Drift-${{ github.ref_name }}` (`cancel-in-progress: false`)
  - `Security-${{ github.ref_name }}`
  - `Test-${{ github.event_name == 'pull_request' && github.ref_name || github.run_id }}` (reusable PR/call)
- **Tooling**: Include a `Setup uv` step in any job running a Python script recipe (such as `just secure`).
- **Caching**: Format keys as `v{version}-{group}-{dependencies}` (no spaces/dashes in `{group}`, only invalidating/isolating inputs); use matching `restore-keys` prefixes, reuse `cache-primary-key` in separate save steps, and bump the version on incompatible changes.

### Workflows

- **Quality Gate** (`.github/workflows/test.yml`):
  - Name `Quality Gate`; trigger on `pull_request`, `workflow_call`, `workflow_dispatch`.
  - Run `just setup`, `just check` + `git diff --exit-code` (when a formatter exists), and `just test`.
  - For VS Code extensions, run `just package` (`Package Extension`) after `just test`.
  - For multi-OS native apps, run `Check Code (${{ matrix.os }})` across a matrix (`macos-latest`, `ubuntu-24.04`, `fail-fast: false`) with shared setup in `.github/actions/setup`.
- **Security Checks** (`.github/workflows/security.yml`):
  - Name `Security Checks`; trigger on `pull_request`, `push` to `main`, `workflow_dispatch`.
  - Check out with `fetch-depth: 0` and run `just secure` with `GH_TOKEN: ${{ github.token }}`; do not block deployments on failures.
- **Alchemy Deployment** (`.github/workflows/deploy.yml`):
  - Name `Alchemy Deployment`; trigger on `push` to `main` and `workflow_dispatch`; gate `deploy` on `Quality Gate` (`needs: test`).
  - Scope `environment` (empty), `permissions` (`contents: read`, `id-token: write`), and secret `env` (`ALCHEMY_PASSWORD`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`, `INFISICAL_IDENTITY_ID`) to `deploy`.
  - Sign in to Infisical via GitHub OIDC using the shared `github-actions` Viewer identity (`INFISICAL_IDENTITY_ID`), then run `just deploy --yes`.
  - With a `Preview` stage: `push` to `main` deploys `Preview`; `workflow_dispatch` chooses `Preview` (default) or `Production` with `run-name: Alchemy Deployment (${{ inputs.environment || 'Preview' }})`.
  - With Expo OTA updates: sign in via OIDC and run `just apps/mobile/update "${STAGE,,}" --non-interactive` right after deploying the backend.
- **App and Expo Builds** (`.github/workflows/build.yml`):
  - Name `App Build` (desktop, native, or VS Code extension) or `Expo Build` (Expo/EAS); `run-name: <Name> (${{ inputs.environment || 'Preview' }})` (or `(${{ inputs.environment }})` when manual-only).
  - Trigger `App Build` on `push` to `main` (`Preview`) and `workflow_dispatch` (`Preview`/`Production`, default `Preview`); trigger `Expo Build` on `workflow_dispatch` only (`platform` and `Dev`/`Preview`/`Production`, default `Preview`).
  - Run `prepare` (`Choose Release`) and `test` (`Quality Gate`) in parallel before `build` (`needs: [prepare, test]`), then `release` (`Create Release`, `needs: [prepare, build]`, job-scoped `contents: write`).
  - In `prepare`, fail before building if `Production` tag `release/vX.Y.Z` (from the manifest, such as `app.json`, `package.blood`, or `package.json` via `jq`) is already published (`isDraft == false`).
  - For `Dev`/`Preview`, replace the rolling prerelease (`release/dev`, `release/preview`) titled with the environment (`gh release delete "$TAG" --cleanup-tag --yes || true` then `gh release create ... --prerelease`).
  - For `Production`, create draft `release/vX.Y.Z` titled `Release X.Y.Z` (`--draft`); rebuilds update commit and assets (`gh release edit "$TAG" --target "$GITHUB_SHA"`, `gh release upload "$TAG" ... --clobber`) while keeping notes.
  - For Linux builds, target an older LTS runner (such as `ubuntu-24.04`); for VS Code extensions, run one `Build Extension` job on `ubuntu-latest` (no matrix, uploading `dist/`) and keep Marketplace publishing manual.
- **Alchemy Drift** (`.github/workflows/drift.yml`):
  - Name `Alchemy Drift`; trigger on `schedule` (`0 0 * * sat`) and `workflow_dispatch`; set `cancel-in-progress: false` and omit `environment`.
  - Run read-only `just drift --no-input` (use a `stage` matrix with `fail-fast: false` for multiple live stages).
  - Scope `permissions` (`contents: read`, `id-token: write`) and secret `env` (`ALCHEMY_PASSWORD`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`, `INFISICAL_IDENTITY_ID`, plus stack provider tokens) to `drift`.

## Schedules

- Write UTC cron expressions with three-letter lowercase day names (`sat`, not numbers).
- Run daily jobs (including backups) at `00:00 UTC` (`0 0 * * *`), weekly jobs Saturday `00:00 UTC` (`0 0 * * sat`), and faster jobs hourly (`0 * * * *`) or every 5 minutes (`*/5 * * * *`).
