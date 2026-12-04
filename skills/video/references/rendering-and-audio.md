# Rendering And Audio

This reference covers the deterministic HTML/CSS/JS module contract, preview and probe tooling, chunked Playwright capture, 3D frame sequences, beat-sync timing, `ffmpeg` encoding, loudness-normalized audio mixing, final MP4 verification, and browser rendering gotchas.

## Web Film Architecture (No Framework, No Build Step)

For code-rendered videos (product demos, kinetic explainers, Canvas/SVG/Three.js films), keep the project minimal with plain HTML, CSS, and native ES modules:

```text
film/
├── index.html          # Fixed stage (1920x1080 or 1080x1920), fonts, preview bar
├── styles.css          # Scoped styles, backdrop, reconstructed UI or graphics
├── script.js           # All copy, named timeline beats (seconds), dummy data
├── film.js             # Pure render(t), easing helpers, layout metrics, window.FILM
├── render.mjs          # Local HTTP server + chunked resumable Playwright renderer
└── probe.mjs           # Captures key timestamps and builds a contact sheet PNG
```

Store intermediate frame PNGs outside Git (for example, in `.tmp/frames/` or an ignored `frames/` folder).

### `script.js` Timeline Contract

Keep all copy and named beat timings in seconds inside one `script.js` file so every scene, camera move, and cue reads from a single source of truth:

```js
export const timeline = {
  hookStart: 0.0,
  hookCut: 2.8,
  turnStart: 3.0,
  feature1Start: 5.5,
  // ...
  logoStart: 52.0,
  fadeStart: 56.5,
  duration: 58.0,
};
```

### Pure `render(t)` And `window.FILM`

Wait for web fonts (and any 3D/asset setup) before measuring layout or painting the first frame. Ban CSS transitions, CSS animations, `setTimeout`, `setInterval`, `Date.now()`, and unseeded `Math.random()` (use a deterministic seeded PRNG or index hash instead):

```js
await document.fonts.ready;
const metrics = measureLayout(); // heights, word boxes, scroll targets

function seek(t) {
  render(clamp(t, 0, timeline.duration), metrics);
}

window.FILM = { duration: timeline.duration, seek };
```

### Preview Mode

- Support `?t=12.5` to freeze immediately on `12.5s` and hide preview controls.
- Support `?render=1` (used by headless capture) to hide preview controls and lock the stage to exact canvas dimensions (`1920x1080` or `1080x1920`) with zero scrollbars.
- In interactive preview (no `?render=1` and no `?t=`), mount a scrubbable timeline bar, play/pause toggle, and timestamp readout wired to `window.FILM.seek(t)`.

## Probe And Contact Sheet Workflow

Before committing to a full render:

1. Run `probe.mjs` (or render test keyframes in Blender/Manim) across representative timestamps covering frame `0`, every beat entrance, peak visual state, match-cut/transition, and ending.
2. Tile probed frames into a contact sheet PNG with timestamps overlaid on each tile, plus a simulated phone-width (`360px`) check for social or text-heavy videos.
3. Inspect for P0 defects first: unreadable or clipped text, empty frame `0` on social clips, safe-zone collisions, overlaps, dead stretches (`> 3s` with nothing changing), broken continuity, or awkward empty space.
4. Fix defects and re-probe affected timestamps until clean.

## Frame Capture

### Chunked Resumable Playwright Capture (Web / Three.js)

Serve the film over a local HTTP server (native ES modules do not load over `file://`) and capture PNG frames in resumable chunks using Playwright Chromium (or Puppeteer when a project already uses it):

- **Viewport**: Create a browser context matching the target canvas (`viewport: { width: 1920, height: 1080 }` for `16:9` or `{ width: 1080, height: 1920 }` for `9:16`) with `deviceScaleFactor: 1`.
- **Readiness**: Wait for `window.FILM` (`await page.waitForFunction(() => Boolean(window.FILM))`) before seeking so web fonts and layout metrics have settled.
- **Chunk Size**: Launch a fresh headless Chromium instance every ~400 frames so long renders (2,000–4,500 frames) never stall or leak memory.
- **Resume Support**: Name frames sequentially from zero (`frame_000000.png` through `frame_NNNNNN.png`). Skip any frame whose non-empty PNG already exists on disk.
- **Per-Frame Loop**: Call `await page.evaluate((time) => window.FILM.seek(time), frameIndex / fps)`, wait one `requestAnimationFrame` if needed for paint commit, then save `await page.screenshot({ path, type: "png" })` (or use `context.newCDPSession(page)` for raw `Page.captureScreenshot` calls on long captures).

### 3D And Manim Frame Sequences

Render Blender shots to a sequential PNG image sequence (`.tmp/frames/frame_%06d.png`) rather than directly to MP4 so individual shots can be inspected, patched, and resumed before `ffmpeg` encoding.

## Beat-Sync And Rhythm Math

When cutting or animating to music, align edits to the track's rhythmic grid rather than arbitrary timestamps:

- **Grid Formula**: `frames_per_beat = (60 / BPM) * fps`. Always anchor the grid to the track's actual beat-1 offset and round **cumulative** beat numbers (`Math.round(offsetFrames + beatIndex * frames_per_beat)`) so rounding error never drifts over a long video.
- **Verify Against Kicks**: Automated beat trackers can lock onto the off-beat; inspect kick transients below `120 Hz` (for example via `librosa` or waveform peaks) and shift the grid if kicks sit off the lines.
- **Cut On Phrases, Not Every Beat**: Cut every 2, 4, or 8 beats depending on mood (1–2 beats only at peak climax), and land the single biggest visual reveal on the musical drop.
- **Shape An Energy Arc**: `Establish` (longer holds) -> `Develop` (shortening shots) -> `Climax` (fastest cuts + drop) -> `Resolve` (hold to breathe).

## Encoding With `ffmpeg`

Keep `-framerate` (`60` for 60fps masters, `30` for 30fps shorts) and `-start_number` aligned with the PNG sequence. Always enforce even dimensions and `-pix_fmt yuv420p` for universal playback.

### Silent Master Copy (`CRF 16`)

```bash
ffmpeg -y \
  -framerate 60 -start_number 0 \
  -i .tmp/frames/frame_%06d.png \
  -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p \
  -movflags +faststart \
  output-master.mp4
```

### Web Copy (`CRF 21–23`, Fast Start)

```bash
ffmpeg -y \
  -framerate 60 -start_number 0 \
  -i .tmp/frames/frame_%06d.png \
  -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p \
  -movflags +faststart \
  output-web.mp4
```

## Audio, SFX, Music, And Loudness Mixing

- **Keep The Silent Master**: Add music only as a separate output file when producing silent-first films.
- **Use Real Recorded Audio**: Never synthesize music or SFX with raw code oscillators or sine beeps. Use user-provided tracks, verified CC0/royalty-free recordings (such as Freesound CC0 or Kenney), or dedicated audio generation tools, and confirm license terms for the target publishing platform before export.
- **Intentional SFX Placement**: Give every sound effect a clear on-screen cause (click on real clicks, whoosh on fast moves/cuts starting ~2 frames early, pop on landing badges, riser ending on the impact). Land impact peaks ~1 frame after visual contact (light arrives before sound), and rotate 2–3 takes of repeated sounds so edits do not sound mechanical.
- **Mix Hierarchy**: Prioritize `voiceover > SFX > music`. Sit SFX `3–6 dB` above the bed, and duck music `8–12 dB` under speech.
- **Beat Alignment And Loudness Targets**:
  - Trim or offset royalty-free music so its drop aligns with the biggest visual reveal.
  - Normalize standalone music or final social mixes to `-14` to `-16 LUFS` integrated (`-20` to `-22 LUFS` for a softer background bed under narration).
  - Keep true peak `<= -1 dBTP` (aiming around `-4 dBFS` headroom prevents clipping after AAC compression and on phone speakers).
  - Fade music out smoothly alongside the closing fade to black.

Example `ffmpeg` music pass (adjust `-ss` for drop alignment, `I` for target LUFS, and `afade` timing to match the closing fade):

```bash
ffmpeg -y \
  -i output-master.mp4 \
  -ss 12.4 -i music.mp3 \
  -map 0:v:0 -map 1:a:0 \
  -af "loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=out:st=56.5:d=1.5" \
  -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart \
  output-master-music.mp4
```

## Final MP4 Verification

Always verify the **exported MP4** itself rather than trusting intermediate PNGs or WAV files:

1. **Stream Metadata (`ffprobe`)**:

```bash
ffprobe -v error \
  -show_entries stream=codec_type,codec_name,pix_fmt,width,height,r_frame_rate,duration \
  -of default=noprint_wrappers=1 output-web.mp4
```

2. **Visual Verification**: Extract 12–16 evenly spaced frames across the full duration (from `0s` through the final frame) into a verification contact sheet and inspect for compression artifacts, timing drift, cropping, and clean endings.
3. **Audio Measurement (Stereo And Mono)**:

```bash
ffmpeg -nostats -i output-master-music.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12
ffmpeg -nostats -i output-master-music.mp4 -ac 1 -af ebur128=peak=true -f null - 2>&1 | tail -12
```

In your final delivery note, state that audio was measured rather than heard and list the 3–5 highest-risk timestamps (major beat drop, tightest cut, longest SFX, fade-out) for the user to audition.

## Known Browser Gotchas

- **Gradient Text With `background-clip: text`**:
  - Applying a CSS `transform` to a child inside a gradient-clipped heading breaks the mask. Give each animated word its own `background-clip: text` slice of one shared gradient, offset via `background-position` and `background-size` from its measured layout position.
  - Make the gradient taller than the line box (with extra bottom padding or line-height headroom) so descenders (`g`, `y`, `p`, `j`, `q`) are not clipped.
  - Add horizontal padding around tightly tracked words so tight `letter-spacing` or italic overhangs do not clip the last letter.
- **Measure Layout Once After Fonts Load**: Measure element heights, word offsets, and scroll targets once after `await document.fonts.ready` and before the first `render(t)`. Never measure inside `render(t)` after transforms are applied.
- **Unique SVG Gradient IDs**: Give every `<linearGradient>` and `<radialGradient>` a globally unique `id`. Never define a referenced SVG gradient inside a hidden element (`display: none`), because Chromium stops resolving it; place shared `<defs>` in an always-rendered offscreen `<svg>` (`width="0" height="0" style="position:absolute"`).
- **CSS Class Isolation**: Prefix reconstructed UI classes (for example, `.ui-*`) separately from stage, headline, and preview classes (`.stage-*`, `.headline-*`, `.preview-*`) so reused styles do not collide.
