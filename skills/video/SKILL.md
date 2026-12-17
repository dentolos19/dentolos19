---
name: video
description: Creates, edits, animates, and verifies videos across all formats—including YouTube and TikTok/Reels/Shorts footage edits, SaaS product demos, 2D motion graphics and Manim explainers, and 3D animated storytelling shorts. Use when planning, cutting, building, mixing audio for, or rendering any video end to end.
---

# Video Production

Plan, create, edit, animate, mix, and verify videos across formats and stacks—from YouTube and TikTok footage edits to SaaS product demos, 2D/Manim explainers, and 3D storytelling shorts.

## Choose the Track

Start by checking for existing project context (`DESIGN.md`, brand assets, raw footage, or existing timelines) and confirming format and aspect ratio when ambiguous. Route each request to the right workflow instead of forcing one tool onto every job:

| Video Type                                         | Typical Format                                                              | Primary Stack                                                                     | Reference                                                |
| -------------------------------------------------- | --------------------------------------------------------------------------- | --------------------------------------------------------------------------------- | -------------------------------------------------------- |
| **YouTube, TikTok, Reels, Shorts & Footage Edits** | `16:9` (`1920x1080`) or `9:16` (`1080x1920`), `1:1` (`1080x1080`), 30–60fps | Transcript EDL + `ffmpeg` + HTML/Remotion/HyperFrames overlays                    | [Footage and Social](references/footage-and-social.md)   |
| **SaaS Product Demos & Launch Films**              | `16:9` (`1920x1080`), 60fps, 45–75s                                         | Plain HTML, CSS, ES modules (`render(t)` + `window.FILM`) + Playwright + `ffmpeg` | [Product Demos](references/product-demos.md)             |
| **2D Animation, Diagrams & Technical Explainers**  | `16:9` or `9:16`, 30–60fps, 30–120s                                         | Plain HTML/SVG/Canvas, Manim CE, Remotion, or `hyperframes`                       | [Animation and 2D](references/animation-and-2d.md)       |
| **3D Storytelling, Animated Shorts & Simulations** | `9:16` (`1080x1920`) or `16:9` (`1920x1080`), 30–60fps, 30–90s              | Blender (Python/MCP) or Three.js/WebGL + `ffmpeg`                                 | [Storytelling and 3D](references/storytelling-and-3d.md) |

**When to delegate to HyperFrames skills:** Hand off to `hyperframes` (and its companions `reverse-any-video`, `style-sampling`, `slideshow`, `remotion-to-hyperframes`, or `figma`) when the user asks for a HyperFrames/Studio-editable timeline, wants to recreate a reference video, wants an episode in a sampled style, or wants a live deck. Otherwise, use the track pipelines above. Use available media-generation tools (such as Denizen) only for bespoke assets—voiceover, music, textures, B-roll, or 3D props—that real footage or code cannot provide.

## Core Principles

- **Deterministic Time**: Drive programmatic frames from explicit timeline time `t` (a pure `render(t)` function in web pipelines, or keyframed scene frames in Manim/Blender). Never rely on CSS transitions, CSS animations, wall-clock timers, or unseeded randomness so every frame and chunk reproduces identically.
- **Authentic, Live Visuals**: Reconstruct product UIs live in HTML/CSS from real design tokens rather than pasting static screenshots. Use real logos and verified assets when available, and build original 2D/3D characters, sets, diagrams, and props.
- **Safe Data and Licensing**: Use realistic fictional data with no real names, IDs, or personal information; label sample data where it matters. Never use unverified third-party media; confirm and record audio/music licenses before final export.
- **Silent-First Clarity**: Make every visual story readable on mute. For product demos and music-only pieces, preserve a silent master and deliver music as a separate version; for spoken videos, pair clean audio with safe captions that never obscure focal subjects, signs, or platform UI.
- **Honest Verification**: Agents cannot hear audio and miss small framing defects without looking. Always verify visuals via contact sheets (including mobile-width checks) and verify audio via `ffmpeg` loudness and peak measurements rather than claiming an edit "sounds good."

## References

Read only the references needed for the current task:

- [Footage and Social](references/footage-and-social.md) for YouTube/TikTok/Reels/Shorts editing, safe zones, transcript-driven silence and retake cutting, B-roll pacing, reframing, captions, and `ffmpeg` editing recipes
- [Product Demos](references/product-demos.md) for SaaS launch film structure, live HTML/CSS UI reconstruction, dark studio or brand-matched aesthetics, kinetic typography, virtual camera, and motion curves
- [Animation and 2D](references/animation-and-2d.md) for progressive diagram and data animation, Manim technical explainers, kinetic typography floors, and 2D vector character motion
- [Storytelling and 3D](references/storytelling-and-3d.md) for 3D animated shorts and narrative explainers, rule-based escalation, shot-by-shot storyboards, match-cuts, Three.js/Blender craft, structured rig inspection, and sound motifs
- [Rendering and Audio](references/rendering-and-audio.md) for `script.js` and `window.FILM` architecture, preview and probe tools, chunked resumable Playwright capture, 3D PNG sequences, beat-sync math, `ffmpeg` encoding, loudness-normalized audio mixing, MP4 verification, and browser gotchas

## Working Method

Full-length renders are slow, so settle the direction and look on cheap previews first. Assume an offline render, where each frame can take as long as it needs, unless the user wants the piece to play live in a browser or app.

1. **Plan First**: Present a timecoded beat sheet, shot-by-shot storyboard, or edit decision list (timestamps, on-screen action, transitions/camera, and exact copy or narration) before building or cutting. Confirm direction with the user unless they explicitly asked for autonomous execution.
2. **Build or Cut, Then Probe**: Produce a low-cost rough cut, low-quality preview (`manim -ql` / Blender playblast), or `?t=` keyframe probes and compile a contact sheet. Inspect frames at full size and mobile (`360px`) width for clipping, overlaps, safe-zone violations, dead space, contrast, and continuity.
3. **Review With Fresh Eyes**: Before the full render of a polished piece, have a fresh subagent critique the contact sheet as a picky viewer, then fix what looks worst. Stop after two rounds unless the user wants more, and skip this for quick cuts and drafts.
4. **Fix, Render, and Mix**: Resolve P0 visual and structural defects and re-probe changed moments. Run the full resumable render (chunked Playwright capture, PNG image sequence, or sync-safe `ffmpeg` filtergraph), encode master (`CRF 16`) and web (`CRF 21–23`, `-movflags +faststart`) H.264 outputs, and create any music or sound mix as a separate file when keeping a silent master.
5. **Verify the Final MP4**: Inspect the final MP4 directly with `ffprobe` (duration, resolution, frame rate, codec, pixel format, audio streams), `ffmpeg` `ebur128` stereo and mono loudness/peak checks, and extracted verification frames across the full runtime. In delivery, note that audio was measured rather than heard and list the 3–5 riskiest timestamps for a quick human ear check.
