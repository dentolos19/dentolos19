# Application

Security checks, stack-specific hardening, and operational baselines for web, API, and cloud applications. Follow the Conventions skill for repository precedence, browser storage, GitHub settings, and `Justfile` structure.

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

### Real-Time Connections (WebSockets, SSE, Durable Objects)

- **Handshake Auth and Origin**: Verify session authentication and the `Origin` header on the initial HTTP upgrade or SSE request before accepting the connection or forwarding to a Durable Object.
- **Per-Message Authorization**: Re-check room, channel, and tenant permissions on subscribe and write messages rather than trusting client-supplied IDs after connect. Handle session revocation or expiry on long-lived connections.
- **Message Limits**: Enforce per-message payload size caps, schema validation on every incoming frame, and per-connection rate limits to prevent memory exhaustion and message floods.

### Drizzle ORM and Postgres

- **Parameterized Queries**: Use Drizzle's typed query builders and parameterized `sql` templates. Treat `sql.raw()` as high risk, and allowlist any dynamic table name, column name, or sort direction.
- **Tenant and Owner Scoping**: Scope every read, update, and delete to the authenticated user or organization (for example, `and(eq(items.id, id), eq(items.userId, session.userId))`) to prevent IDOR.
- **Public Identifiers**: Use random, non-sequential IDs (UUID or random tokens) for externally exposed resources where enumeration would leak sensitive data or counts.
- **Database Branches**: Keep non-production Neon branches schema-only (`initSource: "schema-only"` per Conventions) so production user data is not copied into development or preview environments.

### Business Logic, Billing, and Abuse Controls

- **Server-Side Authority**: Calculate prices, discounts, credits, quotas, and plan entitlements strictly on the server from trusted records. Never accept totals, roles, or subscription flags from the client or grant entitlements from a return URL parameter such as `?success=true`.
- **Race Conditions and Idempotency**: Protect balance updates, credit deductions, coupon redemptions, and quota checks with atomic database transactions, conditional updates (`WHERE balance >= amount`), or unique idempotency keys so concurrent requests cannot double-spend or bypass limits.
- **Webhook State Machines**: Deduplicate billing and external webhook events by provider event ID, handle out-of-order deliveries safely, and update state only after signature verification succeeds.
- **Outbound Abuse Caps**: Cap user-triggered emails, invites, notifications, and metered third-party API calls per user and per IP, and keep domain SPF, DKIM, and DMARC configured so the app cannot be used as a spam or cost relay.

### Secrets and Dependencies

- **Secret Management**: Store application secrets in Infisical and environment variables, never in source code, committed `.env` files, test fixtures, or logs.
- **Lockfiles and Upgrades**: Keep installs frozen (`bun install --frozen-lockfile`, `uv sync --frozen`). Review new dependencies, lockfile changes, and lifecycle scripts; triage audit advisories by actual reachability instead of blindly running forced major upgrades.

## Operational Baseline

General security controls drawn from public standards (OWASP ASVS, NIST, and cloud security baselines) that apply across every production app:

- **Access and Session Lifecycle**: Default-deny authorization, separate privileged or admin routes from standard user paths, and require MFA (passkeys or TOTP) for privileged accounts. Enforce idle and absolute session expiry, rotate session identifiers on sign-in or privilege change, and revoke active sessions when passwords, MFA settings, or account status change.
- **API Keys and Service Credentials**: Scope keys to the minimum required permissions, set expiry where practical, store only hashed keys on the server, and support revocation without downtime.
- **Cryptography and Key Hygiene**: Enforce TLS 1.2+ (prefer TLS 1.3) in transit and encryption at rest for databases, storage buckets, and backups. Use modern algorithms (AES-256 or ChaCha20, SHA-256+, Argon2id or scrypt for passwords) and separate keys by environment and purpose so development, preview, and production never share signing or encryption material.
- **Audit Logging**: Log security-relevant events (sign-ins, failed logins, MFA and password changes, role changes, API key lifecycle, admin actions, and authorization denials) with timestamp, actor, action, target, and source IP. Keep secrets and unnecessary personal data out of logs, and sanitize untrusted values against log injection.
- **Environment Isolation and Surface Minimization**: Isolate credentials, databases, buckets, and webhooks per environment. Keep debug modes, test accounts, and dev bypasses out of production, disable unused routes or ports, and avoid exposing unauthenticated internal endpoints.
- **Backups and Availability**: Keep automated backups enabled for production databases and critical storage, verify restores periodically, and protect public endpoints with rate limits, payload size caps, timeouts, and edge WAF rules.
- **Patching and Drift**: Remediate reachable critical and high vulnerabilities promptly across runtimes, packages, containers, and workflows. Pair CI security checks with scheduled infrastructure drift checks so out-of-band console changes are caught early.
