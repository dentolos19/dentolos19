---
name: purify
description: Cleans up a codebase without changing what it does by removing dead code, redundant files, and noisy comments, flattening folders, and tidying the interface. Use when asked to purify a codebase or part of one.
---

# Purify

Clean up a codebase so that it holds only what it needs, in the simplest structure, without changing what it does. Cover the whole repository unless the user names a part of it.

Read the Conventions skill first. Its references set the layout, naming, and writing style used below, and its precedence rules decide whose conventions apply.

## Process

1. Start from a clean working tree, or leave files with uncommitted changes alone. Run `just check` and `just test` first, so that existing failures are not mistaken for new ones.
2. Survey the codebase against the areas below before editing.
3. Work through one area at a time, in order. Delete before moving or restyling, so that no effort goes into code that is about to go.
4. Run the checks and tests again, and compare the main screens before and after when the interface changed.
5. Report what was removed, moved, and changed, and list anything left for the user to decide.

## Areas

### Files

- Remove unused source files, assets, and generated output, along with old copies, finished plans, and leftover template files.
- Remove configuration that no tool reads or that repeats defaults.
- Merge files that do the same job.

### Code

- Remove dead code: unused exports, functions, components, routes, styles, variables, parameters, and dependencies, code that can never run, and commented-out code.
- Remove comments that repeat the code, describe past changes, or no longer match it. Keep those that explain why, along with license notices, tool directives such as `biome-ignore`, and to-dos that still apply.
- Remove backward-compatible paths, such as old aliases, fallbacks, and wrappers that only pass through, once nothing depends on them.
- Merge duplicated logic into one shared function, and replace custom code that an installed library or existing component already covers.

### Structure

- Match the layout in the Projects reference.
- Do not nest files in a folder that repeats the app's or package's name. In `apps/chat/`, use `src/components/` and `src/lib/` directly, not `src/components/chat/`.
- Flatten folders that hold a single file or only another folder, unless a framework or the layout requires them.
- Follow the naming style in the Personal reference, and update every import, path, and link after a move.

### Interface

- Use the Unslop skill in polish mode for AI tells and text, and follow `DESIGN.md` when there is one. Skip major redesigns and behavior changes, such as rewriting navigation, modals, or URL state, unless the user asks for them.
- Replace one-off components, colors, and spacing with the shared ones.
- Remove elements that do nothing, such as dead links, placeholder sections, and repeated labels.

### Documentation

- Update or remove documentation that no longer matches the code, following the Documentation reference.

## Boundaries

- Confirm that something is unused before removing it. Search for dynamic imports, file-based routes, configuration, scripts, workflows, and other apps in the repository, not only direct imports.
- Ask before removing a feature users can reach, a public API, or anything tied to stored data. Do not delete or edit applied migrations, environment variables, secrets, or deployed resources.
- Ask before deleting untracked or ignored files, since Git cannot restore them.
- Keep licenses, credits, and tests for code that remains.
