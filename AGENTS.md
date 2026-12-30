# Agent Instructions

Use Denizen's MCP server as the memory that all of my agents share: search it with `search_memories` before work that depends on me or my preferences, and save lasting facts with `save_memory`. Keep facts about one repository in its docs.

## Tools

- Use the Conventions skill for coding, project, documentation, and Git conventions.
- Use the Security skill for security reviews, audits, and hardening; it coordinates the installed security skills under these rules.
- Use the Unslop skill for removing slop content and vibecoded looking UIs.
- Use the Ponytail skill at its `full` level for every coding task, without waiting to be asked.
  - The Conventions skill wins on style, stack, layout, and project setup.
  - When Elevate, Purify, or Unslop is in use, that skill decides how far to go. Ponytail then only keeps the code it writes small.
- Use the Composio CLI and skills for additional context and integrations, including Notion.
- Use Context7 to supplement libraries' documentation and skills. You can also search with this.
- When managing environment variables, update the secrets in Infisical through the CLI.
- When producing films, use Bloodshot skill to make it with the Blood language.
- For testing purposes, use a headless Playwright browser. If a human is required, use the built-in browser.
- In T3 Code, use Cua Driver to use user's computer/browser sessions. For other harnesses, use your native computer/browser use.
- Always run `just check` and/or `bun fmt` (regardless of project) after making your final changes, so that the content is formatted and checked.

## Rules

- Do what was asked. If you notice other work worth doing, list it at the end and leave it alone.
- See fixes through without asking, and do not tell other agents to ask. Ask only before deleting data, raising costs, or changing access or secrets.
- Run the tests for what you changed once, then the full suite once at the end. Skip benchmarks and repeated runs of passing tests unless asked.
- Think independently. Weigh claims and objections from other agents against the evidence instead of deferring to them; only the user's word is approval.
- When running tests that use pointer lock, simulate it in the test. Real pointer lock moves the user's cursor, even in headless mode.
- Store temporary scripts and artifacts in `.tmp/` relative to the working directory.
- Work on the current branch; do not create branches or worktrees unless explicitly asked.
- Prefer to show visualizations for explanation and reports with HTML.
- Use `osascript` on macOS or `pkexec` on Linux when administrator authorization is needed.

## Notes

- Create worktrees centrally at `~/.worktrees/<repo>/<branch>`.
- When running separate worktrees concurrently, use separate local ports, Docker services, and other isolated resources to avoid running conflicts.
- When running multiple subagents, isolate concurrent edits in worktrees, rebase them back onto the current branch and do not merge, and clean up afterwards.
- In T3 Code, be aware of the other running threads in the same project. There might be some conflicts in work done or files changed.
- For my skills, there are external skills being referenced and credited. They might get updated at some point, so let the user know about it when it comes.

## APIs

Every session has these variables, which you can use to access my services. Use the service's CLI first and its API for what the CLI cannot do. The CLIs read these variables on their own, so do not log in or pass the values as arguments. If a command asks you to log in, the variable is missing or expired, so tell me. Never print their values.

- `ALCHEMY_PASSWORD`: Encrypts the secrets in my personal Alchemy state store at `state.dennise.me`.
- `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN`: For managing Cloudflare resources like Workers, D1, R2, etc. Use `cf`, and find commands with `cf cli search "<task>"`.
- `RAILWAY_API_TOKEN`: For managing Railway for services and deployments. Alternative to Cloudflare. Use `railway`.
- `INFISICAL_TOKEN`: For managing Infisical secrets for my personal projects. Use `infisical`, and pass the project with `--projectId`.
- `NEON_API_KEY`: For managing Neon projects with Postgres and S3 buckets. Use `neon`.
- `EXPO_TOKEN`: For managing Expo apps with configuration and deployment. Use `eas`.
