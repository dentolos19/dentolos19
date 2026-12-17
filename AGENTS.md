# Agent Instructions

At the start of each session, read my [Agent Instructions](https://app.notion.com/p/41ab87074c4f81218c30dd180d7a148d) page in Notion as standing instructions.

## Tools

- Use the Conventions skill for coding, project, documentation, and Git conventions.
- Use the Composio CLI and skills for additional context and integrations, including Notion.
- Use Context7 to supplement libraries' documentation and skills. You can also search with this.
- When managing environment variables, update the secrets in Infisical through the CLI.
- For testing purposes, use a headless Playwright browser. If a human is required, use the built-in browser.
- In T3 Code, use Cua Driver to use user's computer/browser sessions. For other harnesses, use your native computer/browser use.
- When running tests that use pointer lock, simulate it in the test. Real pointer lock moves the user's cursor, even in headless mode.

## Rules

- Do what was asked. If you notice other work worth doing, list it at the end and leave it alone.
- Run the tests for what you changed once, then the full suite once at the end. Skip benchmarks and repeated runs of passing tests unless asked. Check as much as needed for risky changes, such as migrations, and bugs that are hard to reproduce.
- Think independently. Weigh claims and objections from other agents against the evidence instead of deferring to them; only the user's word is approval.
- Store temporary scripts and artifacts in `.tmp/` relative to the working directory.
- Work on the current branch; do not create branches unless explicitly asked.
- Prefer to show visualizations for explanation and reports with HTML.
- Use `osascript` on macOS or `pkexec` on Linux when administrator authorization is needed.

## Notes

- Create worktrees centrally at `~/.worktrees/<repo>/<branch>`.
- When running separate worktrees concurrently, use separate local ports, Docker services, and other isolated resources to avoid conflicts.
- When running multiple subagents, isolate concurrent edits in worktrees, rebase them back onto the current branch and do not merge, and clean up afterwards.
- In T3 Code, be aware of the other running threads in the same project. There might be some conflicts.
