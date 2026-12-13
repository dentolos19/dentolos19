# Footage And Social

This reference covers editing real footage, talking-head videos, vlogs, and repurposing long-form recordings into polished YouTube (`16:9`), TikTok/Reels/Shorts (`9:16`), and feed (`1:1`) videos.

## Platform Specs And Safe Zones

| Platform                    | Aspect Ratio | Resolution                   | Loudness Target     | Notes                                              |
| --------------------------- | ------------ | ---------------------------- | ------------------- | -------------------------------------------------- |
| **YouTube / Landscape**     | `16:9`       | `1920x1080` (or `3840x2160`) | `-14` to `-16 LUFS` | Keep titles inside 90% action-safe, 80% title-safe |
| **TikTok / Reels / Shorts** | `9:16`       | `1080x1920`                  | `-14` to `-16 LUFS` | Recompose vertically; never shrink landscape bars  |
| **Feed / Square**           | `1:1`        | `1080x1080`                  | `-14` to `-16 LUFS` | Center focal subject and keep large mobile type    |

### Vertical `9:16` UI Safe Zone (`1080x1920`)

Short-form apps draw status bars, captions, handles, and action buttons over the video. Keep all essential text, faces, logos, and product actions inside the shared safe region:

- **Vertical Band**: `y = 288px` to `1248px` (keep clear of top search/status UI and bottom captions/description overlays, roughly bottom 14–35% depending on platform/ads).
- **Horizontal Band**: `x = 120px` to `888px`, narrowing to `x = 780px` below `y = 840px` where TikTok and Reels right-side action rails widen.
- **Outside The Band**: Background footage, texture, or ambient framing only.

## First-Second Hook And Short-Form Rhythm

- **Frame 0 Is The Thumbnail**: Open immediately on a face, visual payoff, or bold hook already visible at `t = 0`. Never open social clips on black frames or a slow logo bumper.
- **Hook Within 1–2 Seconds**: Deliver the question, tension, or visual surprise immediately so the clip works even on muted autoplay.
- **Visual Change Every 2–4 Seconds**: Keep retention high with purposeful changes timed to the exact spoken word—punch-in zooms (`1.05x`–`1.15x` on emphasis), B-roll cutaways, animated counters, terminals, charts, or recreated UI cards.
- **Motion Restraint**: Keep camera card geometry consistent rather than resizing the speaker window every shot. Hold full-camera direct address stretches for at least `5s` during stories or CTAs.
- **Every Beat Acts**: Avoid dropping static screenshots or still text cards over talking-head footage; animate the illustrating UI, counter, or diagram.

## Transcript-Driven Editing Pipeline

When editing raw talking-head, tutorial, interview, or vlog recordings, separate structure from visual polish:

1. **Probe And Extract Audio**: Inspect codec, resolution, fps, and duration with `ffprobe`, then extract `16kHz` mono PCM WAV for transcription:

```bash
ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,width,height,r_frame_rate -of compact=p=0 raw.mp4
ffmpeg -y -i raw.mp4 -vn -acodec pcm_s16le -ar 16000 audio.wav
```

2. **Word-Level Transcription**: Transcribe with word timestamps (local `whisper.cpp` or a high-accuracy API when recordings contain retakes, jargon, or names). Fix misheard brand names via caption replacement tables rather than editing timestamps.
3. **Pass 1 — Cut Silences Naturally**: Never splice speech to hard zero-millisecond gaps (it sounds robotic and clips soft endings). Use context-aware breath preservation:
   - Leave natural pauses below `0.55s` untouched.
   - Trim longer silences down to a brief natural breath: `0.14s` mid-sentence, `0.20s` after sentence-ending punctuation (`. ! ?`), and `0.24s` for long pauses (`>= 2s`), biased slightly toward the trailing end of the previous phrase.
   - Trim leading and trailing dead air to `~0.22s` head pad and `~0.34s` tail pad.
4. **Pass 2 — Cut Retakes And Mistakes**: Walk the transcript to drop false starts, stutters, and repeated attempts, keeping the last clean complete take of each line. Re-time the word transcript onto the tightened cut timeline so downstream captions, B-roll, and SFX land accurately.
5. **Pass 3 — Layer B-Roll, Overlays, And Captions**: Anchor each B-roll clip, kinetic callout, or recreated UI component to the exact word it illustrates.

## Transitions And Cuts

Default to **hard cuts** for 90% of edits. Use other transitions only when motivated:

- **Cut On Action**: Hide seams by cutting mid-movement and matching direction/velocity across shots.
- **J-Cut**: Bring incoming audio `4–12` frames early to pull the viewer into a new scene or speaker beat.
- **L-Cut**: Trail outgoing audio `12–24` frames under the incoming shot to smooth topic or location shifts.
- **Match Cut**: Align a shared shape, motion vector, or screen region across shots.
- **Speed Ramp**: Ease down into slow motion (`25%`) on a key impact or fast-forward (`2x`–`4x`) through repetitive waiting, then snap cleanly back to `100%`.

## Captions And Subtitles

- **Readability**: Keep lines short (up to 5–7 words per cue; break at natural clause or sentence boundaries) and use large mobile-legible sizing (`>= 28–34px` minimum on 1080p; larger bold weight for focal shorts captions).
- **Avoid Redundancy And Collisions**: Hide captions (`captions.hide` or skipped cues) when an on-screen title board or card already displays the same words. Never place captions over a speaker's face, UI composer, or platform chrome.
- **Formats**: Burn stylized `.ass` / `.srt` captions with `libass` (`ffmpeg -vf ass=subs.ass`) or render deterministic HTML/Remotion/HyperFrames caption overlays for word-by-word emphasis. Always export a clean `.srt` alongside the MP4 when delivering for YouTube or social upload.

## Copyable `ffmpeg` Editing Recipes

### Frame-Accurate Trim vs. Lossless Cut

```bash
# Frame-accurate trim (re-encodes; reliable A/V sync)
ffmpeg -y -ss 00:00:05 -to 00:00:12 -i raw.mp4 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k clip.mp4

# Fast lossless trim (cuts on nearest keyframe; may shift start slightly)
ffmpeg -y -ss 00:00:05 -to 00:00:12 -i raw.mp4 -c copy clip.mp4
```

### Sync-Safe Multi-Segment Cut (`trim` / `atrim` Filtergraph)

For EDL silence/mistake removal, generate a `filter_complex` script (`-filter_complex_script cuts.txt`) using paired `trim`/`setpts` and `atrim`/`asetpts` segments into `concat=n=K:v=1:a=1` so audio never drifts across dozens of cuts.

### Detect Silences And Scene Cuts

```bash
# Silence spans (adjust noise threshold and min duration)
ffmpeg -i raw.mp4 -af silencedetect=noise=-30dB:d=0.55 -f null - 2>&1 | grep silence

# Visual scene changes (threshold 0.3 = moderate sensitivity)
ffmpeg -i raw.mp4 -vf "select='gt(scene,0.3)',showinfo" -vsync vfr -f null - 2>&1 | grep showinfo
```

### Reframe `16:9` To `9:16` Vertical

```bash
# Center crop to 1080x1920
ffmpeg -y -i wide.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920,setsar=1" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy vertical.mp4

# Off-center subject crop (replace X_OFFSET with pixel offset)
ffmpeg -y -i wide.mp4 -vf "crop=ih*9/16:ih:200:0,scale=1080:1920,setsar=1" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy vertical.mp4

# Full landscape frame centered over blurred vertical background
ffmpeg -y -i wide.mp4 -filter_complex \
  "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:2[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1" \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy vertical-blur.mp4
```

### Concatenate Mixed Clips Safely

Ensure every clip entering `concat` has matching resolution, SAR, fps, and an audio stream (add `-f lavfi -i anullsrc=r=48000:cl=stereo -shortest` for silent clips):

```bash
ffmpeg -y -i a.mp4 -i b.mp4 -filter_complex \
  "[0:v]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v0];\
   [1:v]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v1];\
   [v0][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k joined.mp4
```

### Burn Captions And Duck Music Under Speech

```bash
# Burn styled SRT captions (requires ffmpeg compiled with libass)
ffmpeg -y -i vertical.mp4 -vf "subtitles=subs.srt:force_style='FontName=Arial,FontSize=14,Bold=1,Outline=2,Alignment=2,MarginV=60'" \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy captioned.mp4

# Sidechain-duck background music under voice
ffmpeg -y -i captioned.mp4 -i music.mp3 -filter_complex \
  "[0:a]asplit=2[voice][key];[1:a]volume=0.35[m];[m][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[ducked];[voice][ducked]amix=inputs=2:duration=first:normalize=0[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart final.mp4
```

## Repurposing And Style Decomposition

- **Long-Form To Shorts**: Transcribe long recordings -> score and select self-contained 30–60s insights -> cut silences and retakes -> reframe vertically -> add hook visual on frame 0 + captions -> export MP4, `.srt`, and platform-ready title/description copy.
- **Reverse-Engineering An Edit Style**: Extract cut-point frames from a reference edit to build a reusable beat sheet (average shot length, cut rhythm, caption style, punch-in cadence, transition types). Apply only the editing grammar to original footage, scripts, and licensed audio.
