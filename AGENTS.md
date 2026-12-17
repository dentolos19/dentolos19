# Agent Instructions

At the start of each session, read my [Agent Instructions](https://app.notion.com/p/41ab87074c4f81218c30dd180d7a148d) page in Notion as standing instructions.

## Tools

- Use the Conventions skill for coding, project, documentation, and Git conventions.
- Use the Composio CLI and skills for additional context and integrations, including Notion.
- Use Context7 to supplement libraries' documentation and skills. You can also search with this.
- For testing purposes, use a headless Playwright browser. If a human is required, use the built-in browser.
- In T3 Code, use Cua Driver to use user's computer/browser sessions. For other harnesses, use your native computer/browser use.
- When running tests that uses pointer lock, simulate it in the test. Real pointer lock moves the user's cursor, even in headless mode.

## Rules

- Store temporary scripts and artifacts in `.tmp/` relative to the working directory.
- Work on the current branch; do not create branches unless explicitly asked.
- Prefer HTML files for generating reports; show visualizations and keep explanations simple.
- Use `osascript` on macOS or `pkexec` on Linux when administrator authorization is needed.
- When updating environment variables, update Infisical as well through the CLI.

## Notes

- In T3 Code, be aware of the other running threads in the same project. There might be some conflicts.
- Create worktrees at `<repo>.worktrees/<branch>`, beside the repository, as GitKraken does.
- When running multiple subagents, isolate concurrent edits in worktrees, rebase them back onto the current branch and do not merge, and clean up afterwards.
