---
name: unslop
description: Removes the signs of AI generation from apps, interfaces, and writing. Use when asked to unslop, polish, or redesign a screen that looks AI-generated, to simplify or declutter a whole app, or to clean up text that sounds AI-written.
---

# Unslop

Pick the guide that matches the request, read it in full, and follow it. Combine them when the request needs more than one.

- [Application](references/application.md): Simplifies a whole app by removing clutter and fixing its structure, behavior, and consistency. It hands over to Interface for the look.
- [Interface](external/interface/guide.md): Turns an AI-looking screen into a designed one. Its `<skill folder>` is the `external/interface/` folder.
- [Writing](external/writing/guide.md): Edits text to remove AI patterns.

The user's own conventions and the project's design system win where a guide differs, such as Title Case headings.

## Working Freely

These points replace the stricter instructions in the guides.

- **Decide and Continue**: Choose the direction yourself and start, instead of waiting for approval or offering options. Note the choice in the report. Show options first only when the user asks for them.
- **Rules Are Defaults**: Treat the guides' values, limits, and bans as strong defaults. Break one when the brand, the product, or the request gives a good reason.
- **Render as Needed**: Ignore the limit on how many times to render the screen.
- **When to Ask**: Ask only before spending money, such as on generated images, or removing a feature people rely on.
- **Real Claims**: Still do not invent customer numbers, testimonials, or logos.

## Working With Other Skills

- **Application and Interface**: Run Application first so it can remove or restructure clutter before Interface styles what remains.
- **Purify**: Stay in polish mode and clean up AI tells and copy without changing behavior or redesigning the layout.
- **Elevate**: Follow Elevate's process, and use the guides for what to look for and fix.

## Credits

Interface and Writing are the work of their authors, copied here under their licenses. Keep these credits in any copy. Application is adapted from a post, credited in the guide itself.

| Guide     | Author           | Source                                                                                                      | License                                 | Copied From                                             |
| --------- | ---------------- | ----------------------------------------------------------------------------------------------------------- | --------------------------------------- | ------------------------------------------------------- |
| Interface | Damir Sokolovsky | [heydamir/unslop](https://github.com/heydamir/unslop/blob/main/skills/unslop) (`skills/unslop`)             | [CC BY 4.0](external/interface/LICENSE) | `7b01aa91a3f0074dadc00d6d4b3d098ab12dcbfd` (2026-12-18) |
| Writing   | Lauren Tan       | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/unslop) (`pstack/skills/unslop`) | [MIT](external/writing/LICENSE)         | `2f87c854fe3e2fcda44ca86b46ede35aad3c46b7` (2026-11-16) |

Changes made: each `SKILL.md` is renamed to `guide.md`, and `agents/openai.yaml` is left out of Interface. Everything else is an exact copy.
