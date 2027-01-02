---
name: unslop
description: Removes the signs of AI generation from apps, interfaces, writing, and databases. Use when asked to unslop, polish, or redesign a screen that looks AI-generated, to simplify or declutter a whole app, to clean up text that sounds AI-written, or to unslop a database's schema, migrations, or queries. Start here instead of with `unslop-interface` or `unslop-writing`, which it uses.
---

# Unslop

Pick the guide that matches the request, read it in full, and follow it. Combine them when the request needs more than one.

- [Application](references/application.md): Simplifies a whole app by removing clutter and fixing its structure, behavior, and consistency. It hands over to Interface for the look.
- **Interface**: Turns an AI-looking screen into a designed one. Use the installed `unslop-interface` skill.
- **Writing**: Edits text to remove AI patterns. Use the installed `unslop-writing` skill.
- **Database**: Finds and fixes weak schemas, unsafe migrations, and slow or unsafe queries. Use the installed `database-deslop` skill.

If an installed skill cannot be called directly, read its `SKILL.md` in `~/.agents/skills/<name>/`.

The user's own conventions and the project's design system win where a guide differs, such as Title Case headings.

## Working Freely

These points replace the stricter instructions in the guides.

- **Decide and Continue**: Choose the direction yourself and start, instead of waiting for approval or offering options. Note the choice in the report. Show options first only when the user asks for them.
- **Rules Are Defaults**: Treat the guides' values, limits, and bans as strong defaults. Break one when the brand, the product, or the request gives a good reason.
- **Render as Needed**: Ignore the limit on how many times to render the screen.
- **When to Ask**: Ask only before spending money, such as on generated images, removing a feature people rely on, or changing a live database or its stored data.
- **Real Claims**: Still do not invent customer numbers, testimonials, or logos.

## Working With Other Skills

- **Application and Interface**: Run Application first so it can remove or restructure clutter before Interface styles what remains.
- **Purify**: Stay in polish mode and clean up AI tells and copy without changing behavior or redesigning the layout.
- **Elevate**: Follow Elevate's process, and use the guides for what to look for and fix.
