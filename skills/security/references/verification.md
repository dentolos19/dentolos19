# Verification and Incident Response

Live verification steps to confirm fixes against a running app, plus the response steps when an exposed secret is discovered.

## Runtime Verification

Static scans and unit tests miss deployment, header, cookie, and middleware wiring bugs. When the app can be started locally or in a staging environment you own, run the checks below (using `curl` or a headless Playwright browser). Never run active probes against third-party or unowned targets.

- **Security Headers**: Inspect response headers on an HTML page and an API endpoint (`curl -sSI <url>`). Confirm `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, and `X-Frame-Options` or CSP `frame-ancestors` are present, and no verbose `X-Powered-By` or server stack leak is returned.
- **Cookie Flags**: Inspect `Set-Cookie` on sign-in and session responses. Confirm session cookies set `HttpOnly`, `SameSite`, and (on HTTPS) `Secure` plus `__Secure-`, and confirm no session token is written to `localStorage` or `sessionStorage`.
- **CORS and Origin Enforcement**: Send a preflight or state-changing request with an untrusted `Origin: https://untrusted.example` header. Confirm the response does not echo that origin with `Access-Control-Allow-Credentials: true`, and that mutations and WebSocket upgrades reject untrusted origins.
- **Authentication Gates**: Call protected server functions, API routes, and admin endpoints with no session cookie or token. Confirm every protected route returns `401` or `403` rather than `200` or leaked data.
- **Authorization and IDOR**: Where two test accounts exist, request or mutate account A's resource using account B's session. Confirm access is denied (`403` or `404`) and the underlying record is unchanged.
- **Error Hygiene**: Trigger a malformed request or validation error on an API or server function. Confirm the response returns a clean error without stack traces, SQL errors, file paths, or binding names.
- **Public Search and Storage**: Confirm private R2/S3 objects are not publicly readable without auth, uploaded HTML/SVG files cannot execute scripts inline on the app's origin, and private pages carry `noindex`.

## Exposed Secret Response

If `gitleaks`, a code review, or logs reveal an active credential, token, or private key in tracked files or Git history, treat it as compromised immediately and follow this order:

1. **Do Not Print the Value**: Reference only the file path, line number, commit SHA, and variable or key type in chat, issues, and reports.
2. **Revoke and Rotate First**: Flag the exposure to the user so the credential is revoked and rotated at the provider (and updated in Infisical and any affected deployments) before touching Git history. History rewrites do not undo exposure once a commit has reached a remote.
3. **Check for Misuse**: Recommend checking provider audit logs, API usage, billing spikes, and recent sessions for unauthorized activity during the exposure window.
4. **Remove From Current Code**: Replace the hardcoded value with an environment variable loaded from Infisical, ensure `.env*` and key files are gitignored, and verify no copies remain in configs, fixtures, or CI logs.
5. **Scrub History (With User Approval)**: Once rotated, ask before rewriting Git history (`git filter-repo` or equivalent) and force-pushing. Note that collaborators must re-clone or reset and cached GitHub objects/PR refs may still need support cleanup on public repos.
6. **Verify Clean**: Re-run `just secure` (`gitleaks` over full history) and confirm zero remaining hits without adding an allowlist entry for the leaked value.
