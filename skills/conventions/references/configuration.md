# Configuration

## Ignores

- Always include `.editorconfig`, copied from `dentolos19`.
- Start `.gitignore` from `dentolos19`, then add the stack's entries from the closest reference project.
- Sync other ignore files, including `.dockerignore`, from the local `.gitignore`.
- Put normal rules at the top and exception rules at the bottom, separated by an empty line.
- Sort each group in byte order (`LC_ALL=C sort`: symbols, uppercase, lowercase). Do not add comments.

## Just

Use a `Justfile` as the central command interface. Start with this header:

```just
environment := ""
```

- Run every command from the `Justfile`. Leave `scripts` out of `package.json`, and put those steps in recipes such as `setup`.
- Always include `setup`, `start`, and `check` at the root.
- Put dependency and toolchain installation, plus code generation (such as `bun install --frozen-lockfile`, `uv sync --frozen`, `blood toolchain install`, and route generation), in `setup` rather than a separate `install` recipe. Reserve `install` for apps that install themselves onto the user's system (such as a desktop or CLI binary).
- Add other recipes only as needed, in this order: `setup`, `start`, `compose`, `decompose`, `build`, `install`, `package`, `check`, `test`, `secure`, `plan`, `drift`, `deploy`, and `destroy`. Put project-specific recipes after the closest standard one.
- In Alchemy projects, derive `stage := if environment == "" { "production" } else { environment }` right below `environment`, and require an explicit `environment` before running `destroy`.
- In monorepos, forward `environment={{ quote(environment) }}` from root recipes to workspace recipes. When `start` runs several apps together, mark it `[parallel]` with `[private]` `start-<app>` helpers. Keep workspace `Justfile`s to the recipes that apply to them, and use `[working-directory("../..")]` when a command must run from the root.
- Use `[private]` for internal helpers, `[macos]` and `[linux]` for OS-specific build, `install`, and `package` recipes, `[arg("<name>", pattern="...")]` to constrain choice arguments, and `{{ quote(...) }}` for interpolated values.
- Use frozen dependency installs (`bun install --frozen-lockfile`, `uv sync --frozen`).
- Run package binaries with `bun x` rather than `bunx` inside `Justfile` recipes so tests that replace `bun` intercept the call.
- For Bun checks, run `bun lint --fix && bun fmt && bun check --no-script`.
- For Python checks, run `uv run ruff check --fix && uv run ruff format && uv run ty check`.
- For .NET checks, run `dotnet format && dotnet build`, and `dotnet test` for tests.
- For Blood checks, run `blood check && blood lint`, and `blood test` for tests.
- Skip `compose` and `decompose` when `CI=true`, and add `compose` as a dependency of recipes that need local services.

### Scripts

- Keep `Justfile` recipes short. Plain one-line commands (such as `plan`, `drift`, and `deploy`) can stay in the recipe, while multi-line shell logic or shebang (`#!`) scripts belong in `scripts/`, with the recipe as the entry point so `just <recipe>` and CI stay the same.
- Write scripts in Python by default and run them through `uv`, replacing `.sh` and other script languages so they work on Linux, macOS, and Windows.
- Group related recipes into one file named after its area and pass the recipe name as a subcommand — for example, `compose` and `decompose` in `scripts/containers.py` or `install` and `package` in `scripts/publishing.py`. Create only the files a project needs.
- Copy the shared scripts as-is when a project needs them:
  - **[security.py](../scripts/security.py)**: Runs `secure` (`uv run --script scripts/security.py`) with only the checks that apply (`gitleaks` in Docker, `bun audit` with `bun.lock`, `uv audit` with `uv.lock`, vulnerable NuGet packages for non-test `*.csproj`, `zizmor`, and `semgrep`). Extra recipe arguments go to `bun audit` (such as `--ignore=<advisory>`); for Python packages, configure `ignore-until-fixed` under `[tool.uv.audit]` in `pyproject.toml`.
  - **[infrastructure.py](../scripts/infrastructure.py)**: Runs Alchemy `destroy` (`uv run --script scripts/infrastructure.py destroy --stage {{ quote(environment) }} {{ args }}`), passing `environment` instead of `stage` so a bare `just destroy` is refused rather than falling back to production.
  - **[development.py](../scripts/development.py)**: Used only when `start` needs a helper process beside the main command; takes two quoted commands and stops the first when the second ends.
  - **[ports.py](../scripts/ports.py)**: Used only when several local services must know each other's ports; prints the first step-of-10 offset where all given ports are free. See [Ports](#ports).

```just
secure:
    uv run --script scripts/security.py

destroy *args:
    uv run --script scripts/infrastructure.py destroy --stage {{ quote(environment) }} {{ args }}
```

- Prefer the Python standard library and inline script metadata (`# /// script` with `requires-python` and `dependencies`), with no `pyproject.toml` needed. When a script has dependencies, add them with `uv add --script`, lock them with `uv lock --script`, commit `<script>.py.lock`, and run with `uv run --locked --script`. Use a `pyproject.toml` only when several scripts share code or dependencies.

## Secrets

- **Precedence**: Load Infisical first, then let a local `.env` override individual settings. If Infisical is unavailable (down, signed out, or not installed), fall back to `.env` alone. If neither is available, stop with a clear message. Report when `.env` is used, by setting name only — never values.
- **Production**: Use Infisical only. Never read `.env`, and stop if Infisical is unavailable.
- **Just and Bun**: Do not load `.env` from the `Justfile` header (`set dotenv-load`), and disable Bun's automatic `.env` loading by setting `env = false` in `bunfig.toml`.
- **Alchemy**: Later entries override earlier ones. Wrap `Infisical.Secrets` with `Layer.catch` only outside production when `.env` exists, so a run with neither source fails with Infisical's own error instead of silently continuing:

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

- **Python Scripts and Other Commands**: Copy [environment.py](../scripts/environment.py) to `scripts/environment.py` and import it with `import environment` (do not name it `secrets.py`, which shadows Python's standard `secrets` module). Scripts that import it list `python-dotenv` in their inline metadata; scripts that need no secrets, such as `scripts/security.py`, omit it.

## Ports

- Start local service ports at `3000` and count up by `1` for each additional service in the main worktree (`3000`, `3001`, `3002`, and so on).
- Offset ports by `+100` for each additional worktree (`3100`, `3101`, `3102`, then `3200`, `3201`, `3202`, and so on) so concurrent worktrees do not conflict.
- When a project runs several local services that must know each other's ports, copy [ports.py](../scripts/ports.py) and compute `PORT_OFFSET` in the `Justfile` before Alchemy starts, then apply the offset in `alchemy.run.ts` only in development. Choosing it inside `alchemy.run.ts` fails because Alchemy re-evaluates the stack on every change while the running apps already hold their ports. Single-Worker Cloudflare apps do not need it: with `dev: { port: 3000 }`, Alchemy already moves to the next free port and `Cloudflare.Worker.URL` provides the real address.
- `ports.py` steps by `10` so each service keeps its last digit, only shifts the ports passed to it (such as app and server ports, leaving Compose containers untouched), and checks availability before startup (so two projects started at the same moment can still pick the same offset).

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

- In `tsconfig.json`, place `include` and `exclude`, when present, before `compilerOptions`.
- Remove stale includes and exclusions, unused cache settings, and compiler options that repeat defaults. Keep framework-required settings, aliases, and intentional strictness options.

## Alchemy

Name every resource explicitly instead of using Alchemy's generated names. Derive the names from one `names` helper in `alchemy.run.ts`, copied from the closest reference project.

- **Main Resources**: Give the Worker that serves the main domain, the database, and the bucket the app's plain name, such as `acme`. Cloudflare keeps the names of different resource types separate, so they can share one.
- **Other Resources**: Use `<app>-<resource>`, such as `acme-notifications`. This includes additional Workers.
- **Equal Apps**: When a project holds several equal apps, name every Worker `<project>-<app>`, including the one on the main domain, such as `acme-portfolio` and `acme-mail`.
- **Stages**: Leave production without a suffix. Append `-<stage>` in every other stage, in lowercase and with hyphens in place of anything outside `a-z`, `0-9`, and `-`, such as `acme-staging`.
- **Railway**: Name the project `<app>` or `<app>-<stage>`, and its services by role: `app`, `server`, `edge`, `database`, and `storage`. Each stage has its own project, so services need no suffix.
- **Neon**: Use one project per app, named `<app>`, with one branch per stage: `main` for production, and the stage's name for the others, such as `staging`. Production creates the project, and other stages refer to it with `Neon.Project.ref`.
  - Set `databaseName` to `main` and `roleName` to `<app>` when creating the project, because changing either later replaces the whole project.
  - Set `initSource: "schema-only"` on other stages' branches, because the default copies production's data. This also leaves out Alchemy's migration history, so `migrations` on such a branch would run again on tables that already exist. Settle how to handle that with the user before the first deployment.
- **AWS**: Use the same names as Cloudflare: `<app>` for the main resource, `<app>-<resource>` for the rest, and `-<stage>` outside production.
  - Deploy production and the other stages to separate accounts, one for production and one for development, each shared by all apps. Keep the stage suffix, because several stages share the development account.
  - End S3 bucket names with the account ID, after any stage, such as `<app>-backups-<account ID>` or `<app>-staging-<account ID>`, because every AWS customer shares the same bucket names. Read the ID from a setting instead of writing it in the code.
  - Put Parameter Store secrets under `/<app>/<stage>/<KEY>`, and name the app's log group `/<app>/<stage>`. Write production out here, such as `/acme/production`.
- **Logical IDs**: Use PascalCase roles, such as `Database`, `Bucket`, and `App`. Changing one replaces the resource unless `Alchemy.renamedFrom` declares the old ID.
- **Renaming**: Do not rename a deployed resource only to match these rules. A new name replaces a Worker, D1 database, R2 bucket, queue, or Vectorize index and deletes the old one with its data, including a Worker's Durable Objects. Plan it as a migration and ask first.

## GitHub Actions

- Order top-level keys as `name`, `run-name`, `on`, `permissions`, `concurrency`, `env`, and `jobs`. Match `run-name` to `name`, with an optional parenthetical suffix.
- Set top-level `permissions` to `contents: read`. Scope elevated permissions (such as `id-token: write`) and secret `env` to the specific job that needs them.
- Set `concurrency` with short workflow-prefixed groups: `Build-${{ inputs.environment || 'Preview' }}` (with `cancel-in-progress: false`), `Deploy-${{ inputs.environment || 'Preview' }}` (with `cancel-in-progress: false`, or `Deploy-${{ github.ref_name }}` for single-stage projects), `Drift-${{ github.ref_name }}` (with `cancel-in-progress: false`), `Security-${{ github.ref_name }}`, and for reusable PR/call workflows `Test-${{ github.event_name == 'pull_request' && github.ref_name || github.run_id }}`.
- Capitalize environment names in Title Case (`Dev`, `Preview`, `Production`) for workflow inputs, `run-name` suffixes, `concurrency`, and GitHub `environment`, defaulting dispatch inputs to `Preview` and lowercasing them (`${ENVIRONMENT,,}`) when passing them to `just` or tag names.
- Pin every action to a full commit SHA with its release tag in a comment (`actions/checkout@<sha> # v7.0.1`), pass `persist-credentials: false` to `actions/checkout`, and set `timeout-minutes` on every job.
- Give jobs and steps Title Case names (such as `Checkout Source`, `Setup Bun`, and `Deploy App`) and separate steps with an empty line.
- Include a `Setup uv` step in any job that runs a Python script recipe (such as `just secure`).
- Format cache keys as `v{version}-{group}-{dependencies}`, with no spaces or dashes in `{group}` and only the inputs needed for invalidation or isolation. Use matching prefixes for `restore-keys`, reuse the restore step's `cache-primary-key` in separate save steps, and bump the version when the format becomes incompatible.

### Workflows

- **Quality Gate**: In `.github/workflows/test.yml`, name the workflow `Quality Gate` and trigger on `pull_request`, `workflow_call`, and `workflow_dispatch`. Run `just setup`, `just check` followed by `git diff --exit-code` to fail on unformatted pushes (when the stack has a formatter), and `just test`. For multi-OS native apps, run `Check Code (${{ matrix.os }})` across a matrix (such as `macos-latest` and `ubuntu-24.04` with `fail-fast: false`) and share system setup through a local composite action in `.github/actions/setup`.
- **Security Checks**: In `.github/workflows/security.yml`, name the workflow `Security Checks` and trigger on `pull_request`, `push` to `main`, and `workflow_dispatch`. Check out with `fetch-depth: 0` and run `just secure` with `GH_TOKEN: ${{ github.token }}`. Do not block deployments on security check failures.
- **Alchemy Deployment**: In `.github/workflows/deploy.yml`, name the workflow `Alchemy Deployment` and trigger on `push` to `main` and `workflow_dispatch`. Run `Quality Gate` first (`uses: ./.github/workflows/test.yml`) and gate `deploy` with `needs: test`. Scope `environment` (with no secrets or variables), `permissions` (`contents: read`, `id-token: write`), and repository-secret `env` (`ALCHEMY_PASSWORD`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`, `INFISICAL_IDENTITY_ID`) to the `deploy` job. Sign in to Infisical via GitHub OIDC using the shared `github-actions` machine identity (added to each project as a Viewer, ID stored as the `INFISICAL_IDENTITY_ID` repository secret), and run `just deploy --yes`.
  - When a project has a `Preview` stage, `push` to `main` deploys `Preview`, and `workflow_dispatch` selects `Preview` (default) or `Production` to deploy production by hand, with `run-name: Alchemy Deployment (${{ inputs.environment || 'Preview' }})`.
  - When the project also ships an Expo app with OTA updates, sign in to Infisical via OIDC and run `just apps/mobile/update "${STAGE,,}" --non-interactive` right after deploying the backend so updates never run ahead of the server.
- **App and Expo Builds**: In `.github/workflows/build.yml`, name the workflow `App Build` (desktop or native binaries) or `Expo Build` (Expo/EAS apps), with `run-name: <Name> (${{ inputs.environment || 'Preview' }})` (or `(${{ inputs.environment }})` when manual-only).
  - Trigger `App Build` on `push` to `main` (defaulting to `Preview`) and `workflow_dispatch` with an `environment` choice (`Preview`, `Production`, default `Preview`). Trigger `Expo Build` on `workflow_dispatch` only (with `platform` and `environment`: `Dev`, `Preview`, `Production`, default `Preview`), since `Alchemy Deployment` sends OTA updates on pushes to `main` and native Expo builds are slow and quota-limited.
  - Run `prepare` (`Choose Release`) and `test` (`Quality Gate`, via `uses: ./.github/workflows/test.yml`) in parallel before `build` (`needs: [prepare, test]`), then `release` (`Create Release`, `needs: [prepare, build]`) with `permissions: contents: write` scoped strictly to `release`.
  - In `prepare`, fail before building if a `Production` release tag (`release/vX.Y.Z`, read from the project manifest such as `app.json` or `package.blood`) is already published (`isDraft == false`).
  - For non-production builds (`Dev`, `Preview`), replace the rolling prerelease (`release/dev`, `release/preview`) titled with the environment name (`gh release delete "$TAG" --cleanup-tag --yes || true` followed by `gh release create ... --prerelease`).
  - For `Production` builds, create `release/vX.Y.Z` titled `Release X.Y.Z` as a draft (`--draft`) so a person writes the notes and publishes it. Rebuilding an existing draft updates its commit and assets (`gh release edit "$TAG" --target "$GITHUB_SHA"` and `gh release upload "$TAG" ... --clobber`) while keeping its notes.
  - For Linux builds, target an older LTS runner (such as `ubuntu-24.04`) so binaries keep working on older distributions.
- **Alchemy Drift**: In `.github/workflows/drift.yml`, name the workflow `Alchemy Drift` and trigger on `schedule` (`0 0 * * sat`) and `workflow_dispatch`. Run `just drift` with `--no-input` so it only reports drift and never repairs, using a `stage` matrix with `fail-fast: false` when there are several live stages. Leave out `environment`, set `cancel-in-progress: false`, and scope `permissions` (`contents: read`, `id-token: write`) and repository-secret `env` (`ALCHEMY_PASSWORD`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`, `INFISICAL_IDENTITY_ID`, plus any other provider tokens the stack reads) to the `drift` job.

## Schedules

- Write cron expressions in UTC, using three-letter lowercase day names (such as `sat`) instead of numbers.
- Run daily jobs, including backups, at `00:00 UTC` (`0 0 * * *`), weekly jobs on Saturday at `00:00 UTC` (`0 0 * * sat`), and faster jobs on the hour (`0 * * * *`) or every 5 minutes (`*/5 * * * *`).
