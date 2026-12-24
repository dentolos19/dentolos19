# Application

Simplify a whole app, so that every screen is clear, quiet, and consistent. This guide removes clutter and fixes structure and behavior. The Interface guide then handles the look: direction, color, type, spacing, icons, and motion.

Every visible element must have a reason to be there. Removing something is usually better than restyling it.

## Process

1. **Understand It**: Work out who uses the app, and the main task on each screen.
2. **Audit It**: Look at every screen running, along with its code and shared components. List the problems by page, with the worst first.
3. **Agree on Big Changes**: Go ahead with small, clearly justified fixes. For a major redesign, show up to three structurally different options with their trade-offs, and wait for the user to choose.
4. **Fix It**: Work through the areas below in order. Fix a shared component at its source, then apply the change to every sibling page.
5. **Style It**: Follow the Interface guide for what is left. Agree on its direction once for the whole app, not per screen.
6. **Simplify Again**: Go through every screen once more, and remove anything that still has no clear purpose.
7. **Verify It**: Compare screenshots from before and after with the same data and sizes, and use everything that was changed. Check at 1440, 1280, 1024, 768, and 390 pixels wide.

## Areas

### Text

- Remove text that people can finish their task without, such as descriptions that repeat the heading.
- Show each piece of information once per page, and use one term for each concept across the app.
- Replace internal terms, such as database names and implementation details, with words the customer uses.
- Give each input one clear label. Keep helper text only when it is needed to fill in the field or fix an error.
- Name buttons after what they do, such as `Create Project` instead of `Submit`.
- Avoid contrast phrases such as "X, not Y", small labels above headings, and numbering such as `01`.
- Separate unrelated details with layout and spacing instead of dots or pipes.

### Clutter

- Remove cards that only wrap content, cards inside cards, nested borders, and colored left borders used as decoration.
- Remove statistics, charts, timestamps, and counters that do not help anyone decide or act.
- Keep badges for exceptions, warnings, and states that need attention, not for ordinary details or default states.
- Hide sections that do not apply to the current user.

### Layout

- Give each screen one dominant element, and make the main task obvious.
- Place controls beside the content they affect.
- Keep the main content and primary action visible without scrolling on a 14-inch laptop.
- Use the shared page container and the available width before wrapping or truncating content.
- Reserve space for loading, hover, and selected states so that nothing shifts. Do not change the font weight on selection if it moves the text.

### Behavior

- Make the whole row clickable when it leads somewhere, and show that before hover. Keep its other actions, keyboard access, and text selection working.
- Show a summary before details, and collapse long lists behind a clear control.
- Use one filled primary action per view, and make destructive actions look different.
- Do not open a modal from another modal. Use a drawer, an inline control, or a page instead.
- Keep tabs, filters, sorting, and pagination in the URL, so that refreshing or sharing it restores the view.
- Use one skeleton that matches the final layout, without a chain of skeletons and spinners. Never show an empty state while data is still loading.
- Explain what an empty state means, and add a button only when the user can act on it.
- Give clear feedback after each action, and prevent duplicate submissions.

### Consistency

- List the existing shared components before creating one, and merge those that do the same job.
- Match headers, action placement, navigation, and alignment across sibling pages.
- Match the hover, focus, disabled, selected, and error states of each kind of component.
- Use real logos for integrations and services, and give logos and icon-only controls accessible names.
- Show isolated points in charts, including when there is only one.

## Boundaries

- Keep what the app does, along with its brand, API contracts, database schemas, authentication, and permissions.
- Ask before removing a feature or information that someone may rely on. Removing repeated or decorative elements does not need approval.
- Do not hide essential information in a tooltip, or trade accessibility for looks.
- Do not add a design system, a dependency, decoration, or mock data in real app screens to make the app look premium. Static product previews handled by the Interface guide may use plausible sample data.
- Remove the styles, state, and imports left behind by removed elements, once nothing else uses them.

## Checklist

Ask these about every screen before finishing, and simplify again if an answer is wrong.

- Can someone understand it within five seconds?
- Is the next action obvious?
- Can anything else go without making it less useful?

## Report

List what was removed, simplified, and merged by page, how it was verified, and what is left for the user to decide. Do not claim a screen was checked without looking at it rendered.

## Credits

Adapted from a [prompt by Sujay (@Sujay__Raj)](https://x.com/Sujay__Raj/status/2136447337807429837) on 2026-12-25. It is shortened and reworded, and leaves out what the Interface guide already covers or handles differently.
