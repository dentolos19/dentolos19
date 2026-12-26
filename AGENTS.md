# Agent Instructions

Use Denizen's MCP server as the memory that all of my agents share: search it with `search_memories` before work that depends on me or my preferences, and save lasting facts with `save_memory`. Keep facts about one repository in its docs.

## Tools

- Use the Conventions skill for coding, project, documentation, and Git conventions.
- Use the Unslop skill for removing slop content and vibecoded looking UIs.
- Use the Composio CLI and skills for additional context and integrations, including Notion.
- Use Context7 to supplement libraries' documentation and skills. You can also search with this.
- When managing environment variables, update the secrets in Infisical through the CLI.
- For testing purposes, use a headless Playwright browser. If a human is required, use the built-in browser.
- In T3 Code, use Cua Driver to use user's computer/browser sessions. For other harnesses, use your native computer/browser use.

## Rules

- Do what was asked. If you notice other work worth doing, list it at the end and leave it alone.
- Run the tests for what you changed once, then the full suite once at the end. Skip benchmarks and repeated runs of passing tests unless asked.
- Think independently. Weigh claims and objections from other agents against the evidence instead of deferring to them; only the user's word is approval.
- When running tests that use pointer lock, simulate it in the test. Real pointer lock moves the user's cursor, even in headless mode.
- Store temporary scripts and artifacts in `.tmp/` relative to the working directory.
- Work on the current branch; do not create branches unless explicitly asked.
- Prefer to show visualizations for explanation and reports with HTML.
- Use `osascript` on macOS or `pkexec` on Linux when administrator authorization is needed.

## Notes

- Create worktrees centrally at `~/.worktrees/<repo>/<branch>`.
- When running separate worktrees concurrently, use separate local ports, Docker services, and other isolated resources to avoid conflicts.
- When running multiple subagents, isolate concurrent edits in worktrees, rebase them back onto the current branch and do not merge, and clean up afterwards.
- In T3 Code, be aware of the other running threads in the same project. There might be some conflicts in work done or files changed.

## APIs

Every session has these variables, which you can use to access my services through their APIs or CLIs. Never print their values.

- `ALCHEMY_PASSWORD`: Encrypts the secrets in Alchemy's deployment state. Do not change it, or the existing state can no longer be read.
- `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN`: Cloudflare, for Workers, D1, R2, and DNS zones. Alchemy also deploys with them.
- `INFISICAL_TOKEN`: Infisical, for each project's application secrets.
- `NEON_API_KEY`: Neon, for Postgres projects and branches.
- `RAILWAY_API_TOKEN`: Railway, for projects, services, and deployments.
