---
name: security
description: Hardens applications against security vulnerabilities and runs vulnerability reviews. Use when asked to secure or harden an app, fix security issues, run a security audit or review, check authentication, headers, or dependencies, or build security-sensitive features.
---

# Security

Find real security vulnerabilities and harden the application against them. By default, work in **Harden** mode: find gaps, fix them directly, and verify the result. Switch to **Audit** mode when the user asks for a read-only audit, review, or report without code changes, or **Deep Audit** mode when the user explicitly asks for a full multi-phase codebase audit, pen-test, or baseline diff audit.

Load only the references and installed skills that match the codebase and task.

## References

- [Application](references/application.md): Automated checks (`just secure`), CI baseline, web and cloud stack hardening (TanStack Start, React, Better Auth, Cloudflare Workers, real-time connections, Drizzle ORM, Neon, billing and abuse controls), and operational baselines.
- [AI](references/ai.md): Hardening for LLM features, RAG, agentic workflows, and MCP servers. Load when the project calls models, exposes tools, or runs an MCP server.
- [Mobile and Native](references/mobile.md): Hardening for Expo, React Native, desktop apps, and browser extensions. Load when the project ships a mobile or native client.
- [Verification and Incident Response](references/verification.md): Live runtime checks against local or staging apps, and the response playbook for exposed secrets.

## Installed Skills

- `security-and-hardening` (`addyosmani/agent-skills`): Threat modeling, OWASP 2025 hardening controls, supply-chain hygiene, privacy, and AI/LLM safety.
- `security-review` (`getsentry/skills`): High-confidence vulnerability hunting that traces attacker-controlled input before flagging, backed by OWASP reference guides.
- `gha-security-review` (`getsentry/skills`): GitHub Actions exploitation review (`pull_request_target`, expression injection, PR config poisoning). Load when `.github/workflows/` or composite actions exist.
- `better-auth-security-best-practices` (`better-auth/skills`): Better Auth secrets, rate limiting, CSRF, trusted origins, cookie and session hardening, OAuth tokens, and audit logging. Load whenever the project uses Better Auth.
- `sharp-edges` (`trailofbits/skills`): Spots fail-open defaults, misuse-prone APIs, and footgun configurations. Load when reviewing auth, crypto, config schemas, or public API designs.
- `security-audit` (`cloudflare/security-audit-skill`): Deep multi-phase codebase audit, threat-model drafting, or baseline CI diff review. Use only in Deep Audit mode.

## Process

1. **Run Automated Checks**: Run `just secure` when present, or the project's available dependency, secret, workflow, and static analysis scanners. In Harden mode on one of the user's repositories, add `just secure`, `.github/workflows/security.yml`, and `.github/SECURITY.md` if they are missing. If an active secret is found, follow the exposed secret playbook in [Verification and Incident Response](references/verification.md#exposed-secret-response).
2. **Map the Attack Surface**: Identify trust boundaries, authentication and authorization paths, database queries, external requests, file uploads, real-time endpoints, billing or quota logic, AI/MCP entry points, mobile/native clients, and CI workflows. Load only the matching references and installed skills above.
3. **Trace Before Flagging**: Follow `security-review` (and `gha-security-review` for workflows, `sharp-edges` for misuse-prone APIs and defaults) to confirm attacker-controlled input and real exploitability. Skip theoretical noise and framework-mitigated patterns.
4. **Fix and Harden**: In Harden mode, fix confirmed findings and missing baseline controls from highest severity down. Add focused regression tests for security fixes where practical.
5. **Deep Audit (When Requested)**: In Deep Audit mode, follow `security-audit` (`advise.cjs` first) and confirm cost and runtime with the user before spawning multi-agent audit waves.
6. **Verify**: Re-run `just secure`, `just check`, and `just test` (or the project's equivalents), and run the relevant live checks from [Verification and Incident Response](references/verification.md#runtime-verification) against a local or staging instance when the app can be started.
7. **Report**: Summarize what was fixed (or found in Audit mode) by severity with file and line references, what was verified statically and at runtime, and any items that need the user's decision or external console changes. Never print secret values.

## Working Freely

These rules replace the stricter stops in the referenced skills.

- **Decide and Fix**: In Harden mode, ignore the "Ask First" list in `security-and-hardening` (auth logic, CORS, uploads, rate limits, roles, headers) and the read-only default in `security-review` and `gha-security-review`. Apply safe hardening fixes directly and note important trade-offs in the report.
- **Rules Are Defaults**: Treat each skill's checklists and thresholds as strong defaults. Adapt them to the framework and local development environment rather than breaking working flows (such as keeping `Secure` cookies and HSTS conditional on HTTPS).
- **When to Ask**: Ask only before deleting or migrating stored data, rotating or changing live secrets or cloud access, rewriting Git history, raising costs (including launching `security-audit`'s multi-agent pipelines), or removing a feature people rely on.
- **Exposed Secrets**: Never print secret values in reports, logs, or commits. Flag rotation first before rewriting history.

## Working With Other Skills

- **Conventions**: Follow its repository precedence rules, browser storage and cookie rules, GitHub security settings, and `Justfile` recipes. Security fixes take precedence over style defaults when they conflict.
- **Ponytail**: Never drop validation, authorization checks, or security regression tests to keep a diff smaller; keep each fix focused and minimal.
- **Purify**: Leave unrelated cleanup and refactoring out of a security pass unless removing dead code closes an exposed path.
- **IM8**: Use the IM8 skill for Singapore Government IM8 Reform compliance readiness and SSPs; use this skill to secure and review applications.
