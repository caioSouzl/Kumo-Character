---
videomd: 1
name: v
description: '“v”. Made with (inferred): 3D render 50%, code / template render 31%, screen recording / screenshot 19%'
source:
  file: v.mp4
  sha256: 0d8b438e7c7b663b97f39dd44251c09822cbf6d01b0c71d4c2aaa75410690ab5
  duration: 96.733
  size: 720x1280
  fps: 30.0
  aspect: '9:16'
shots: 12
lang: en
made_mix:
  cg_3d: 0.5038
  code_render: 0.3057
  screen_capture: 0.1906
confidence: 0.579
readers:
- tools
open_questions: 8
generator:
  name: rea-video
  version: 0.1.0
---

# v.mp4

**Verdict** (inferred): Mixed production: 3D render 50% + code / template render 31% + screen recording / screenshot 19%; overlays: styled text, text labels, subtitles, title (composited in code / an editor); real material used: screen recording (18.4s); audio: voice + music 112.3BPM (to confirm, leaning stock library music) + 59 sound effects; packaging: 11 subtitle lines, styled text ×1, text labels ×61, 14 sound effects land on text / sticker pops
**Made with** (inferred, by duration): 3D render 50%, code / template render 31%, screen recording / screenshot 19%
**Remake**: 6 3D render shots → 5 generation units, 5 MiniMax H3 / H3 Max calls; code render / screen capture 6 shots → 1 code project (4 parts)
**Real material to collect**: 1 shots (19% of the duration), list in `video/remake.md`

## Next steps

- No VLM ran: if you can see images, review first: `rea-video review <this dir>` → fill `review_answers.json` → `rea-video apply-review <this dir>`
- Remake: Capsule Cinema does the generation, assembly and checks. `rea-video remake <this dir>` hands over to it, does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in code by a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series), optionally on HyperFrames or Remotion, from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation use Capsule Cinema: `scripts/remake_reference.py prepare <this dir>`, then `run <jobs.json> --dry-run` (paid: ask the user first)

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-vi…
- Shot #3 (7.4–25.8s): screen recording / screenshot at only 31% confidence, runner-up 3D render
- Shot #6 (46.6–52.6s): photo / image: real material or generated, to confirm
- Shot #7 (52.6–57.0s): 3D render at only 40% confidence, runner-up code / template render
- Shot #9 (63.0–64.6s): 3D render at only 48% confidence, runner-up code / template render
- Shot #12 (83.0–96.7s): 3D render at only 59% confidence, runner-up code / template render
- No AI listened to the soundtrack: real voice versus TTS is inferred from the waveform; the effects were found on the separated effects track and their types are…
- music source to confirm: most likely stock library music (63%); how to check is under “Sound”

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 812 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 87 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 32 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 1320 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 800 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/packaging.md | 2669 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 5570 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 630 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 123752 | Full raw data · for programs; a model rarely needs it
shots/ | - | contact sheet, first and last frame of each shot · checking by eye
storyboard.jpg | - | storyboard of the whole video · the whole video at a glance
stems/ | - | voice, music and effects stems · listening, remaking the sound
sfx/ | - | a clip of each sound effect · finding matching effects
packaging/ | - | subtitle files, packaging timeline, sticker frames · remaking subtitles and packaging
frames/ | - | picture scenes: full-size frames, the drawn layer cut out and sampled, measurements · remaking rendered pictures
audio.png | - | waveform and beat chart · seeing the rhythm
```

## How to read

- One shot per line: `#<n> start-end (s) | key value | …`. A key ending in `~` is the tools' inference; keys without it are visible on screen or measured directly.
- `story` job in the story and the point · `seen` what is on screen · `act` acting (emotion, strength, face) · `camera` camera move · `overlay` overlays · `made~` how it was made (inferred) · `material~` where the material came from (inferred) · `remake` remake route · `flag` needs a second look
- Full detail for a shot is in `video/shots/<n>.md` (e.g. `video/shots/07.md`).
- What is “seen” can be checked against the frames; what is “inferred” is the tools' and image readers' judgement, with the basis in each shot file. When they disagree, trust the frames.
