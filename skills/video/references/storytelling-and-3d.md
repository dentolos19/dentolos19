# Storytelling And 3D

This reference covers planning and producing 3D animated shorts, narrative micro-films, and 3D educational or informational videos—both vertical (`9:16`) and widescreen (`16:9`).

## Story And Educational Structure

Choose the narrative spine that fits the goal:

- **Rule-Based Storytelling Short (30–60s)**:
  1. **Immediate Hook (`0:00`)**: Open directly on the inciting action—no logo bumper or slow fade-in.
  2. **Teach The Rule Visually**: Demonstrate the core premise in the first 3–5 seconds by showing it work, briefly undo or fail, and re-engage in a grounded everyday setting.
  3. **Escalating Beats**: Apply the same rule across 4–6 escalating scales (for example, personal object -> shared space -> local facility -> home/asset -> neighborhood -> whole city or world).
  4. **Continuity Anchor**: Carry one recognizable prop, character goal, or motif through every scene so the audience tracks progress instantly.
  5. **Payoff And Relief**: Resolve the running tension in a concise final beat with room to breathe.
- **Educational / Informational Explainer (45–120s)**:
  1. **Concrete Question Or Surprise**: Open with a vivid visual question or contrast rather than an abstract definition.
  2. **Mental Model**: Introduce one clear spatial metaphor, cutaway, or exploded view before adding terminology.
  3. **Progressive Proof**: Walk through 2–4 concrete steps or examples, changing one variable at a time so cause and effect stay obvious.
  4. **Scale Or Context Shift**: Pull out to a map, timeline, or system view to show why the concept matters at scale.
  5. **Clean Takeaway**: End on one crisp visual summary and spoken or captioned closing line.

## Storyboard Format

Before modeling or animating, present a timecoded shot table with exact pacing, visual action, and narration:

| Time           | On-Screen Action                                                               | Narration / Audio                                     |
| -------------- | ------------------------------------------------------------------------------ | ----------------------------------------------------- |
| `0:00–0:04.25` | **Scene Title**: Exact framing, character action, graphic change, and cut cue. | Exact spoken lines, pauses, and signature sound cues. |

Break dense sequences into 1–2 second shots (for example, ~18–25 shots for a 35–45 second short) so every beat has a clear visual job.

## Characters And Visual Performance

- **Readable Silhouettes**: Design original characters with distinct shapes, color palettes, and postures that read cleanly even on small phone screens.
- **Behavioral Contrast**: Pair contrasting temperaments or roles (for example, an earnest protagonist trying to complete a simple task vs. a calm, matter-of-fact catalyst) so conflict reads without dialogue.
- **Silent Acting Under Narration**: When an offscreen narrator carries the script, let characters stay silent and communicate through timing, eye-lines, body language, and reaction beats.
- **Consistent Props**: Keep key props, costumes, and graphic motifs visually identical across every shot unless a change is itself the story beat.

## Pacing, Framing, And Transitions

- **Shot Rhythm**: Give most shots 1–2 seconds of screen time. Let narration flow seamlessly across cuts instead of starting and stopping every sentence on a hard cut.
- **Same-Frame Punchlines**: Whenever a joke or explanation depends on juxtaposition (two adjacent doors, a cause and its immediate effect, a landmark and a tiny prop), stage both elements inside the **same frame** so the audience gets it instantaneously.
- **Recurring Motif Shots**: Repeat the exact same close-up angle and timing for a recurring trigger action, then cut immediately on impact to the consequence.
- **Intentional Match-Cuts**: Connect locations and scale jumps with geometric or motion match-cuts—for example, matching vehicle doors opening to elevator doors opening, a passing train window wiping to a new skyline, or a small plaque outline cutting directly into a full overhead map.
- **Perspective Variety**: Alternate between tight trigger inserts, eye-level reaction shots, top-down/overhead views for repetition or map zooms, and wide establishing shots for scale payoffs.
- **Leave Room For Reveals**: Pause narration briefly before or during visual gags and let the final payoff land in silence when it hits harder than another line.

## 3D Production Craft (Blender And Three.js)

- **Original Craft**: Build original character models, sets, props, lighting, and 2D overlays (maps, stamps, signage, labels). Avoid copyrighted models or mismatched stock packs.
- **Tooling Options**:
  - **Blender**: Scriptable 3D scenes, characters, camera rigs, lighting, and Cycles/EEVEE PNG frame sequences (`blender --background scene.blend --python ...` or MCP for Blender when available).
  - **Three.js / WebGL**: Deterministic real-time 3D rendered inside the `window.FILM.seek(t)` HTML + Playwright pipeline when combining 3D worlds with crisp HTML/SVG motion graphics, maps, or UI overlays.
  - **Deterministic Simulation**: In Three.js or generative 3D, pre-simulate physics, particles, or agents once at load into arrays using seeded randomness, then index by `t` so `render(t)` stays pure and frames can render in any order.
- **Camera And Staging**: One hero object beats a cluttered crowd. Push or dive through space instead of aimlessly orbiting. Never tilt flat SaaS product UI awkwardly into 3D perspective unless a deliberate physical device mockup calls for it.
- **Lighting And Materials**: Start with a warm key light, cool rim light, grounded contact shadow, and subtle environment strips. Keep metallic roughness realistic (`>= 0.45` under low light to avoid harsh white streaks). Keep bloom restrained to bright highlights only, and clamp shader divisions so a single `NaN` pixel never turns a whole frame black under bloom.
- **Readable In-World Text**: Style flipping signs, plaques, displays, and map stamps with bold, high-contrast typography sized for mobile (`9:16` at `1080x1920`) as well as desktop (`16:9` at `1920x1080`).

## Structured 3D Motion Inspection And Quality Gate

Do not judge rigged 3D characters or animations from one viewport screenshot alone—screenshots hide axis flips, bone roll errors, and subtle foot sliding.

1. **Inspect Scene State Programmatically (`bpy`)**: Before full rendering, extract scene facts via Blender Python or MCP:
   - Inventory meshes, armatures, cameras, lights, modifiers, and helper/proxy geometry.
   - Verify forward, up, and side axes together across head, chest, feet, and root displacement (watch for glTF Y-up vs. Blender Z-up mismatches or backwards-facing imports).
   - Sample key frames (first, middle, contact, airborne, turns, extremes) and measure:
     - **Ground Penetration**: Flag foot vertices dipping more than `1–2 cm` below the floor plane.
     - **Foot Sliding**: Check world-space foot coordinates across planted frames.
     - **Scale Drift**: Flag unexpected animated bounding-box changes above `5%`.
     - **Heading Jumps Or Crossover**: Flag root heading snaps `> 30°/frame` or unintended left/right ankle flips.
2. **Contact-Sheet Quality Gate**: Before accepting a full render, inspect a multi-frame contact sheet across seven dimensions: subject dominance, layer separation, silhouette stability, texture coherence (no sudden pops or unregistered morphs), motion coherence, export truth, and individual still aesthetics.

## Sound Design, Narration, And Captions

- **Narration Tone**: Keep lines dry, concise, and complementary—never narrate every literal movement already obvious on screen.
- **Signature Sound Motif**: Keep the primary trigger sound effect identical from the smallest moment to the largest scale payoff so the viewer feels the escalating pattern immediately.
- **Diegetic Audio Bridges**: Use environmental cues (door hiss, chime, mechanical click, transit rumble) to glue location cuts together.
- **Strategic Silence**: Drop ambient sound right before a surprise reveal and let key comic or emotional beats land in silence.
- **Caption Placement**: Keep captions short (one or two compact lines) inside the safe zone so they never cover trigger props, transforming signs, maps, or facial reactions.
