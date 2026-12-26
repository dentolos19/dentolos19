# Application

Security checks and stack-specific hardening for web, API, cloud, and AI applications. Follow the Conventions skill for repository precedence, browser storage, GitHub settings, and `Justfile` structure.

## Automated Checks

### Standard `just secure` Recipe

Run `just secure` first when it exists. When adding it to a repository that lacks one, include the scanners that apply to the stack and exit non-zero if any check fails:

- **Secrets (`gitleaks`)**: Scan full Git history with the repository's `.gitleaks.toml` and `.gitleaksignore`, mounting `git rev-parse --path-format=absolute --git-common-dir` so worktrees work too. Always pass `--redact`.
- **Dependencies**: Run `bun audit --prod --audit-level=high` for Bun projects, and `uv export --frozen --no-emit-project --quiet | uvx pip-audit --disable-pip --require-hashes --requirement /dev/stdin` for Python projects.
- **GitHub Actions (`zizmor`)**: Run `uvx zizmor --min-severity high .github` when `.github/` exists.
- **Static Analysis (`semgrep`)**: Run `uvx semgrep scan --metrics off --error --quiet` with `--config p/security-audit --config p/owasp-top-ten` plus the matching language packs (`p/typescript`, `p/python`), excluding `.github`.

### Repository and CI Baseline

- **Workflow**: Keep `.github/workflows/security.yml` running `just secure` with `fetch-depth: 0`, `persist-credentials: false`, minimal `permissions`, full-SHA pinned actions, and `GH_TOKEN: ${{ github.token }}`.
- **GitHub Settings**: Keep secret scanning, push protection, and `.github/SECURITY.md` in place per the Conventions Git reference.
- **Suppressions**: Fix the underlying vulnerability before adding an ignore rule. Every entry in `.gitleaks.toml`, `.gitleaksignore`, or Semgrep `--exclude-rule` must carry a short comment explaining why the flagged pattern is safe. Never ignore a real secret or reachable flaw.

## Stack Hardening

### TanStack Start and React

- **Server Functions as Public Endpoints**: Treat every `createServerFn`, API route, and form action as an untrusted public HTTP endpoint. Validate all inputs with a schema at the handler boundary, and verify authentication and resource ownership inside the server handler instead of relying on route loaders or hidden UI controls.
- **Server-Only Boundaries**: Keep database clients, API keys, and admin logic strictly inside server-only modules. Never expose secrets through public client environment prefixes such as `VITE_*`.
- **Output and SSR Safety**: Avoid `dangerouslySetInnerHTML`, unsanitized HTML or Markdown rendering, and unvalidated redirect or `href` URLs (block `javascript:` and protocol-relative `//` targets). Return only fields the UI needs from loaders and server functions so SSR payloads do not leak private columns.

### Better Auth and Sessions

Load the installed `better-auth-security-best-practices` skill for Better Auth setup (secret entropy, database or shared-store rate limiting on serverless runtimes, CSRF, `trustedOrigins`, OAuth token encryption, and audit logging), and apply the Conventions Web reference on top:

- **Cookies**: Keep `HttpOnly`, `Secure` (on HTTPS), `SameSite`, and Better Auth's `__Secure-` prefix in production, with `<app>.sessionToken` naming. Never store session tokens in `localStorage` or `sessionStorage`.
- **Cross-Subdomain Origins**: Enforce server-side `Origin` checks on state-changing requests and live connections (WebSockets, SSE), because `SameSite` treats sibling subdomains as the same site.

### Cloudflare Workers, Storage, and Edge

- **Object Storage (R2 / S3)**: Keep buckets private unless every object is intentionally public. Gate private uploads and downloads behind a server check that verifies ownership, caps file size, validates MIME type and magic bytes, ignores client-supplied paths, and serves untrusted downloads with `Content-Disposition: attachment` and safe `Content-Type` (never render untrusted HTML or SVG inline on the app's origin).
- **Response Headers**: Set baseline security headers (`Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, and `X-Frame-Options` or CSP `frame-ancestors`). Keep `Secure` cookies and HSTS conditional on HTTPS so local development keeps working.
- **Webhooks**: Verify webhook signatures against the raw request body using constant-time comparison and timestamp or nonce replay checks before parsing or acting on events.
- **Outbound Requests (SSRF)**: Validate any user-influenced URL (link previews, imports, webhooks, proxies) before fetching: allowlist `https:` (and hosts where possible), block private, loopback, and link-local IP ranges for IPv4 and IPv6, forbid blind redirects, and enforce timeouts and response-size caps.
- **Errors**: Return generic error messages to callers. Keep stack traces, SQL errors, and Worker binding details in server logs only.

### Drizzle ORM and Postgres

- **Parameterized Queries**: Use Drizzle's typed query builders and parameterized `sql` templates. Treat `sql.raw()` as high risk, and allowlist any dynamic table name, column name, or sort direction.
- **Tenant and Owner Scoping**: Scope every read, update, and delete to the authenticated user or organization (for example, `and(eq(items.id, id), eq(items.userId, session.userId))`) to prevent IDOR.
- **Public Identifiers**: Use random, non-sequential IDs (UUID or random tokens) for externally exposed resources where enumeration would leak sensitive data or counts.
- **Database Branches**: Keep non-production Neon branches schema-only (`initSource: "schema-only"` per Conventions) so production user data is not copied into development or preview environments.

### AI and LLM Features

- **Untrusted Model Output**: Treat model responses, tool arguments, and retrieved text (RAG documents, fetched pages, user uploads) as untrusted input. Validate every tool call argument with a schema, and never pass model output directly to SQL, shell commands, `eval`, file paths, or raw HTML.
- **Code-Enforced Permissions**: Never treat the system prompt as a security boundary. Enforce authentication, authorization, tenant scoping, and destructive-action gates in server code.
- **Data Isolation**: Keep secrets, internal credentials, and other users' data out of prompts, tool results, and shared embeddings or vector indexes.
- **Resource Limits**: Enforce per-user rate limits, token caps, input size limits, and tool-call or recursion limits to prevent denial of service and runaway API spend.

### Secrets and Dependencies

- **Secret Management**: Store application secrets in Infisical and environment variables, never in source code, committed `.env` files, test fixtures, or logs.
- **Lockfiles and Upgrades**: Keep installs frozen (`bun install --frozen-lockfile`, `uv sync --frozen`). Review new dependencies, lockfile changes, and lifecycle scripts; triage audit advisories by actual reachability instead of blindly running forced major upgrades.
