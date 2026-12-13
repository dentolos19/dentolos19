# Animation And 2D

This reference covers 2D motion graphics, technical and educational explainers, progressive diagram and data animations, Manim videos, and 2D vector character animation.

## Choose The 2D Engine

- **Plain HTML, CSS, SVG, And Canvas (`render(t)` + Playwright)**: Best for bespoke kinetic typography, UI/terminal explainers, vector diagrams, charts, maps, and motion-design overlays with zero build step.
- **Manim Community Edition (`manim`)**: Best for mathematics, algorithms, system architectures, network graphs, and 3Blue1Brown-style conceptual explainers where geometric precision matters more than photorealism.
- **Remotion Or HyperFrames**: Use Remotion when reusing an existing React/TypeScript component library; use `hyperframes` when the user wants a HyperFrames composition, registry blocks, or Studio-editable HTML scenes.

## Progressive Disclosure For Diagrams And Data

Never dump a complete architecture diagram, flowchart, or chart onto screen at once. Guide attention step by step:

1. **Reveal Order**: Build in order—**nodes -> edges -> labels**.
2. **Focus + Context**: Highlight the active node, edge, or series at full opacity (`1.0`) while dimming surrounding context (`0.3`–`0.35`) so the viewer never hunts for what changed.
3. **Consistent Color Grammar**: Assign each color a clear semantic meaning (input, compute, error, highlight) and keep that mapping fixed across the entire video.
4. **Comprehension Holds**: Hold every new conceptual step for `0.5`–`1.5s` so the viewer absorbs it before the next reveal starts.

### Deterministic SVG And Chart Mechanics

Drive every property from `t` (no CSS `@keyframes` or `transition` during rendered capture):

| Visual Goal          | Deterministic Mechanism                                                                             | Timing And Easing                                         |
| -------------------- | --------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| **Node Appear**      | `scale(0.8 -> 1)` + `opacity(0 -> 1)`, centered `transform-origin`                                  | `0.35`–`0.45s`, slight back overshoot or `easeOutExpo`    |
| **Edge Connect**     | `pathLength="1"` with `stroke-dashoffset` from `1 -> 0`                                             | `0.4`–`0.7s`, `easeInOutCubic`                            |
| **Data Packet Flow** | Deterministic `(t * speed) % 1` along SVG path (`getPointAtLength`) or marching `stroke-dashoffset` | Linear speed matched to beat                              |
| **Bar Chart Grow**   | `scaleY(0 -> 1)` anchored at baseline (`transform-origin: bottom`)                                  | `0.5`–`0.7s`, `easeOutExpo`, `0.06`–`0.10s` stagger       |
| **Line Chart Draw**  | Path `stroke-dashoffset` from `totalLength -> 0`                                                    | `0.8`–`1.2s`, `easeInOutCubic`                            |
| **Number Count-Up**  | Eased interpolation + `Intl.NumberFormat` + `tabular-nums`                                          | `0.6`–`1.2s`, `easeOutCubic`; always land on exact target |

## Manim Technical Explainers

Use Manim (`manim` CLI) for math, graphs, proofs, and systems explainers:

- **One Visual Thesis**: Define what the whole video proves in a single sentence, then split it into 3–6 focused scenes where each scene proves exactly one idea.
- **Show Before -> After**: For network graphs, algorithms, or optimizations, establish the messy or baseline state first, then transform it cleanly into the improved state using `Transform` / `ReplacementTransform` so motion explains causality.
- **Fast Iteration Loop**: Smoke-test structure and timing at low quality (`manim -ql scene.py SceneName`) and inspect frames before rendering final `1080p60` (`manim -qh` or `-qk` with `-r 1920,1080 --fps 60`).
- **Prevent Overcrowding**: Fade or shift older elements out before introducing new equations or subgraphs, and verify margins so labels never clip at frame edges.

## Kinetic Typography Craft

- **Legibility Floor**: Never set readable text smaller than `2.6%` of the frame's short side (about `28px` on `1080p`; `34px+` for mobile-first `9:16` shorts). When copy feels tight, cut words instead of shrinking the font.
- **Line Limits**: Keep hero claims to 1–3 short lines (roughly 5–8 words per line in vertical video).
- **One Technique Per Hero Beat**: Assign each major visual move (type slam, word highlight, split reveal, counter lockup) once as a protagonist rather than repeating the exact same animation on every card.
- **Clean Type Restraint**: Avoid decorative em-dashes in short punchy social titles, avoid cluttered drop shadows, and ensure strong figure-ground contrast (`>= 4.5:1` for body labels).

## 2D Vector And Character Animation

- **Clean Layered Rigs**: Group body parts hierarchically in SVG (`<g id="torso">`, `<g id="head">`, `<g id="arm-r">`) with explicit `transform-origin` pivots at joints so rotations swing cleanly without detaching.
- **Readable Silhouettes**: Test key poses as high-contrast silhouettes—gestures, posture, and direction of gaze must read instantaneously even at `360px` phone width.
- **Subtle Secondary Life**: Add small deterministic secondary motion from `t` (breathing scale, blinks on a deterministic schedule, slight anticipation and follow-through on gestures) so characters feel alive during holds without distracting from narration.
