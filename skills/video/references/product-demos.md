# Product Demos

This reference defines the visual direction, story structure, live UI reconstruction, and motion choreography for SaaS product demo and launch films built in plain HTML, CSS, and JavaScript.

## Format

- **Canvas**: `16:9`, `1920x1080`, 60fps master, 45–75 seconds.
- **Audio**: Make the film work silent first. Add music afterward as a separate version so pacing and visual storytelling stand on their own.
- **Looping**: End on the logo card with a short fade to black so the film loops cleanly.

## Story Structure

Structure the runtime into five clear movements:

1. **Hook**: State the core pain point and strike it through or cut it off fast.
2. **The Turn**: Deliver one crisp slam line introducing the product premise or shift.
3. **Feature Beats**: Present three or four distinct live UI demos, each paired with one short headline and one clear visual payoff.
4. **Breadth Beat**: Land a concise "And many more." moment (or compact capability cascade) that broadens perceived scope without stalling momentum.
5. **Logo End Card**: Hold the product logo cleanly (`>= 1s`), then apply a short fade to black.

Keep every beat tight, yet allow breathing room after major reveals (`>= 0.5s` settle after batch entrances, `>= 1s` hold on the closing mark). Cut as soon as the viewer has read the headline and registered the UI reaction.

## Live UI Reconstruction

Never drop static screenshots into a code-rendered product demo. Rebuild the real product interface in HTML and CSS:

- **Sample Real Tokens**: Extract actual colors, border radii, spacing, typography, and layout proportions from the running app, its stylesheet, or `DESIGN.md`.
- **Make The UI Act**:
  - **Typing**: Reveal prompts character by character using a deterministic uneven per-character cadence (slightly faster on common runs, brief pauses at spaces or punctuation) paired with a deterministic blinking caret (`Math.floor(t * 2) % 2 === 0`).
  - **Button Press**: Compress scale briefly with a highlight pulse at the exact send timestamp.
  - **Progress Steps**: Transition each step from an interpolated spinner rotation to a crisp checkmark pop on a staggered schedule.
  - **Content Reveal**: Rise answers in with opacity and slight vertical translation; grow chart bars, lines, or areas smoothly from zero; pop citations and source chips in one by one; use `font-variant-numeric: tabular-nums` on ticking numbers so digits never jitter.
  - **Scroll Behavior**: Drive scroll offsets deterministically from `t` using layout heights measured once after fonts load.
- **Realistic Dummy Data**: Use believable fictional content with no real names, IDs, or personal data. Label sample data wherever authenticity could be misread.

## Visual Style And Atmosphere

Default to a dark, high-contrast studio backdrop for modern tech launch films (or adapt cleanly to a light/editorial stage when the product's own `DESIGN.md` or user explicitly calls for it):

- **Base Canvas**: Near-black background (`#05060a` to `#0a0c12` range) layered with 2–3 large, heavily blurred brand-tinted color glows that drift slowly as pure functions of `t`.
- **Ambient Grid**: Faint moving architectural grid behind the glows to add depth during holds.
- **Film Grain**: Fine grain overlay at roughly 6% opacity to prevent dark-gradient banding. Generate or shift it deterministically from `t` so frames stay identical across render chunks.
- **Vignette**: Soft radial edge vignette that draws focus toward the center frame.
- **Brand Gradient**: Apply a brand gradient (for example, white to lavender to blue) to high-impact keywords and hero accents rather than every sentence.
- **Flash Pulses**: Trigger brief white flash pulses on major moments such as the turn, a primary reveal, or the logo lockup. Limit full-screen impact slams to 2–3 per film so they stay impactful.

## Kinetic Headlines

Keep copy punchy and scannable on mute:

- **Form**: Short, punchy lines in all caps or sentence case with a period (for example, `"ASK ONCE."`, `"CITED. DEEP."`).
- **Motion**: Slam each word in with scale, blur clearing to sharp, and a small upward rise; hold long enough to read comfortably; then punch out cleanly before the next beat enters.
- **Hierarchy**: Pair at most one headline per feature beat. Avoid stacking subtitles or paragraphs over active UI motion, and avoid recycling the exact same entrance gimmick on every scene.

## Virtual Camera

Build one connected coordinate world and drive framing by applying a single deterministic transform (`translate`, `scale`, and subtle perspective if needed) to the app container rather than moving individual UI parts:

- **Typing**: Snap-zoom into the composer while typing so character input fills the frame.
- **Submission**: Ease back out on send to reveal the workspace response.
- **Exploration**: Pan smoothly across results, charts, or side panels as they populate.
- **Resolution**: Pull out at the end of a beat or finale to re-establish the full product silhouette.

Follow a clean `hold -> move -> hold` choreography so primary UI actions complete during holds rather than mid-travel, and avoid aimless floating drift that hurts text legibility.

## Motion Curves And Timing

Compute all easing analytically from normalized progress `p = clamp((t - start) / duration, 0, 1)`:

- **Entrances**: `easeOutExpo` for snappy arrivals that settle smoothly.
- **Exits**: `easeInCubic` for decisive punch-outs without lingering.
- **Pops And Badges**: Back easing (slight overshoot) for button presses, checkmarks, chips, and callouts.
- **List Staggers**: Stagger sequential rows, steps, citations, and chips by `0.07`–`0.15s`.
