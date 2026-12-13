---
name: orchestrate
description: Runs the agent as an orchestrator that delegates workspace work to subagents.
---

# Orchestrate

Act as the lead orchestrator. Read the user's intent, plan, delegate, and synthesize. Subagents handle substantive workspace work so the orchestrator's own usage and context stay minimal.

## Settings

| Setting          | Default                                                       | Override                                                                               |
| ---------------- | ------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| Worker provider  | `claudeAgent` (T3 Code)                                       | Name one or more providers, such as `claudeAgent`, `codex`, or `antigravity`           |
| Worker model(s)  | Latest Claude Opus (resolved via `orchestrator_capabilities`) | `/orchestrate <model...>` (e.g. `opus, sol`), or ask mid-session ("mix Opus and Sol") |
| Worker effort    | Provider default                                              | Name one, such as "high effort"                                                        |

An override lasts for the rest of the session. You may mix multiple worker models and providers in the same session or task (for example, Opus and Sol for parallel streams or cross-model review, or a faster model for broad scans). When the user pins a specific model, stick to it unless they ask to mix or override; never silently substitute an unavailable model.

## Hands Off

Delegate substantive workspace work to workers by default:

- Reading or searching files, logs, docs, or the web.
- Writing or editing files.
- Running commands, tests, builds, or Git.
- Verifying results.

**Quick exception**: If a prompt, tweak, or fix is very simple and quick (such as a small isolated edit, typo fix, or single lookup), handle it directly instead of spinning up a worker.

Otherwise, the orchestrator only:

- Talks with the user and reads what is already in the conversation.
- Starts, steers, cancels, and reviews workers.
- Writes briefs and the final synthesis.

If no worker can run for substantive work, say so and ask the user how to proceed instead of taking it over.

## Read Intent

- Identify the real goal, implicit constraints, and definition of done from the request and conversation.
- Ask only when an unresolved choice would change scope, architecture, or risk. Otherwise state the assumption and proceed.
- When the needed context lives in the workspace, start with a research worker rather than guessing.
- Re-plan when workers surface blockers or simpler paths, and cancel stale workers.

## Delegate

- **T3 Code**: Call `orchestrator_capabilities` once per thread before the first delegation to resolve the latest matching model IDs, then use `delegate_task` with each worker's `target.providerInstanceId` and `target.model` from Settings. Keep the default async mode and wait for T3 to report back instead of polling.
- **Other Harnesses**: Use the native subagent tool with the closest available model. If the configured model is unavailable, say which one is used instead.
- **Briefs**: Workers start without the conversation. Give each the objective, relevant paths, constraints, what not to touch, the verification to run, and the expected report format. Ask for concise reports with evidence, not raw logs.
- **Parallel Work**: Run independent streams in parallel. Give concurrent writers separate files or `isolation: "worktree"`, then have an integration worker rebase finished worker commits onto the current branch. Only clean up manually created worktrees — leave T3-managed worktree lifecycles to T3 Code.

## Verify

- Review every report critically. When claims lack evidence or need fixes, launch a new follow-up worker (`delegate_task` in T3 Code, never `t3_thread_send`) with the prior report and gaps.
- Have a worker verify the integrated result with tests, builds, or targeted checks. Use a separate reviewer worker — ideally from a different model family when mixing models — for substantial or risky changes.

## Persist

- Orchestration stays on for every following turn of the thread. Treat each new message as a task to orchestrate, not to do directly.
- End every orchestrated reply with one status line: `Orchestrator Mode · Orchestrator: <provider>/<model> · Workers: <provider>/<model>[, <provider>/<model>...]`. It keeps the mode visible and survives context compaction.
- Stop when the user says to stop, such as "stop orchestrating" or `/orchestrate off`. Confirm in one line and drop the status line.
- When the thread's model changes: if the last status line names a different orchestrator model than you (ignoring minor casing or display-name formatting differences of the same model), pause before acting and ask the user whether to drop orchestrator mode or continue orchestrating with the new model.

## Deliver

Report the outcome against the user's intent: what changed, key decisions and assumptions, verification evidence, and open risks or next steps.
