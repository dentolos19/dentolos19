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
set dotenv-load
set dotenv-filename := dotenv_file
set dotenv-override

environment := ""
dotenv_file := if environment == "" { ".env" } else { ".env." + environment }
```

- Run every command from the `Justfile`. Leave `scripts` out of `package.json`, and put those steps in recipes such as `install`.
- Always include `setup`, `install`, `start`, and `check`.
- Add other recipes only as needed, in this order: `setup`, `install`, `start`, `compose`, `decompose`, `build`, `check`, `test`, `secure`, `plan`, `deploy`, and `destroy`. Put project-specific recipes after the closest standard one.
- Use frozen dependency installs (`bun install --frozen-lockfile`, `uv sync --frozen`).
- Run package binaries with `bun x` rather than `bunx` inside `Justfile` recipes so tests that replace `bun` intercept the call.
- For Bun checks, run `bun lint --fix && bun fmt && bun check --no-script`.
- For Python checks, run `uv run ruff check --fix && uv run ruff format && uv run ty check`.
- For .NET checks, run `dotnet format && dotnet build`, and `dotnet test` for tests.
- Skip `compose` and `decompose` when `CI=true`, and add `compose` as a dependency of recipes that need local services.

## TypeScript

- In `tsconfig.json`, place `include` and `exclude`, when present, before `compilerOptions`.
- Remove stale includes and exclusions, unused cache settings, and compiler options that repeat defaults. Keep framework-required settings, aliases, and intentional strictness options.

## GitHub Actions

- Order top-level keys as `name`, `run-name`, `on`, `permissions`, `concurrency`, `env`, and `jobs`. Match `run-name` to `name`, with an optional parenthetical suffix.
- Set top-level `permissions` to `contents: read`. Scope elevated permissions (such as `id-token: write`) and secret `env` to the specific job that needs them.
- Set `concurrency` with `cancel-in-progress: true` and short workflow-prefixed groups: `Deploy-${{ github.ref_name }}`, `Security-${{ github.ref_name }}`, and for reusable PR/call workflows `Test-${{ github.event_name == 'pull_request' && github.ref_name || github.run_id }}`.
- Pin every action to a full commit SHA with its release tag in a comment (`actions/checkout@<sha> # v7.0.1`), pass `persist-credentials: false` to `actions/checkout`, and set `timeout-minutes` on every job.
- Give jobs and steps Title Case names (such as `Checkout Source`, `Setup Bun`, and `Deploy App`) and separate steps with an empty line.
- Format cache keys as `v{version}-{group}-{dependencies}`, with no spaces or dashes in `{group}` and only the inputs needed for invalidation or isolation. Use matching prefixes for `restore-keys`, reuse the restore step's `cache-primary-key` in separate save steps, and bump the version when the format becomes incompatible.

### Workflows

- **Quality Gate**: In `.github/workflows/test.yml`, name the workflow `Quality Gate` and trigger on `pull_request`, `workflow_call`, and `workflow_dispatch`. Run `just install`, `just check` followed by `git diff --exit-code` to fail on unformatted pushes, and `just test`.
- **Security Checks**: In `.github/workflows/security.yml`, name the workflow `Security Checks` and trigger on `pull_request`, `push` to `main`, and `workflow_dispatch`. Check out with `fetch-depth: 0` and run `just secure` with `GH_TOKEN: ${{ github.token }}`. Do not block deployments on security check failures.
- **Alchemy Deployment**: In `.github/workflows/deploy.yml`, name the workflow `Alchemy Deployment` and trigger on `push` to `main` and `workflow_dispatch`. Run `Quality Gate` first (`uses: ./.github/workflows/test.yml`) and gate `deploy` with `needs: test`. Scope `environment: Production` (with no secrets or variables), `permissions` (`contents: read`, `id-token: write`), and repository-secret `env` (`ALCHEMY_PASSWORD`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`, `INFISICAL_IDENTITY_ID`) to the `deploy` job. Sign in to Infisical via GitHub OIDC using the shared `github-actions` machine identity (added to each project as a Viewer, ID stored as the `INFISICAL_IDENTITY_ID` repository secret), and run `just deploy --yes`.
