---
name: elevate
description: Raises work to a professional standard through repeated rounds of inspecting, critiquing, and improving it. Use when asked to elevate something, push its quality, or make it as good as possible.
---

# Elevate

Make work that would impress someone who does this for a living. Take the time it needs, and spend most of it looking at the result and improving it, not on the first version.

This works for new work and for something that already exists. Elevate what was asked for, and do not add features to make it seem better.

## Process

1. **Set the Bar**: Study references of the real thing, such as photos, leading products, or respected examples. Note what makes them good, and what an expert would check first.
2. **Build It Roughly**: Get a complete version working end to end before polishing any part. For existing work, start from its current state.
3. **Inspect It**: Look at the actual result, not the code or your memory of it, and compare it with the references. Use the checks below.
4. **Fix the Worst Part**: Fix whatever looks weakest, then inspect again. If it still looks off after a few tweaks, throw that part out and rebuild it another way.
5. **Repeat**: Continue until a full inspection finds nothing an expert would object to.
6. **Get a Critique**: Treat the result as a first draft. Give a fresh subagent the request, the references, and the result, without your own opinion of it, and ask for the critique of a picky expert. Judge each point against the evidence, then take another full pass.
7. **Finish**: Produce the final version at full quality, and inspect that version too.

Use quick previews while working, and leave enough time for the final version.

## Checks

Small details count, including those in the background.

- **Visuals**: Render it and zoom in. Look at the edges, the background, lighting, materials, and spacing, not only the main subject.
- **Motion**: Compare back-to-back frames for flicker, jumps, and unnatural movement.
- **Interaction**: Use it the way the user would, including wrong turns, fast input, and long sessions.
- **Interfaces**: Check each screen size and theme, along with the empty, loading, and error states. Use the Unslop skill for anything that looks AI-generated.
- **Writing**: Read it from start to finish as its audience would. Check every fact, cut what does not help the reader, and use the Unslop skill's Writing guide when text sounds AI-written.
- **Code**: Run it with real and unusual input. Look for unclear names, needless complexity, unhandled failures, and slow paths.

## Boundaries

- Make the creative decisions yourself instead of stopping to ask, and note the important ones in the report. When calling the Unslop skill, keep this autonomy and Elevate's iteration loop instead of stopping for direction or capping renders. Still ask before a major structural redesign, removing features users rely on, spending money, deploying, or deleting their work.
- Read the Conventions skill for repository precedence, and follow the project's conventions and `DESIGN.md`. A higher standard is not a reason to replace its style.
- Stay within any time or cost limit the user sets. If it runs out, finish with a working version.

## Report

Say what improved, what is still weak, and what could not be checked. Do not call something checked unless it was inspected in its final form.
