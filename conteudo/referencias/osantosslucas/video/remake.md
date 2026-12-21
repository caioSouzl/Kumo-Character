---
videomd: 1
part: remake
tokens: 5558
---

## Remake plan

### Step by step

This is a 3D / animation. Do the steps in this order; the detail for each is in the matching subsection below. 31% of the time is a motion-graphics explainer; its steps are included.

1. **Write the content**: one picture of your own for each of the 12 shots in the shot list
2. **Collect material**: the real material in the picture (screen recording) needs the original files, listed under “What to prepare”
3. **Fill in the prompts**: this run had no image reading, so the shot descriptions in the units are empty; have the agent read the shots first
4. **Generate**: 5 calls (49 s), several shots each. Each shot gets one source frame for composition (subtitles erased, in `remake/refs/`), the swapped-in people, animals and products get reference images, and the prompt lists the shots in order
5. **Adapt the prompts to your model**: each unit's draft is already laid out in MiniMax H3 / H3 Max's shot, tag and audio format; refine it against the model's prompt guide before generating, or have the agent rewrite it against the guide
6. **Motion graphics**: have the agent make an editable first version and change the text and pictures on top of it rather than starting from scratch; the first version is only a start, where it differs from the original is under “Code build”
7. **Voice**: the original is TTS voice-over; record it yourself or use TTS
8. **Edit**: follow the order and lengths in the shot list; the original has 12 shots at 8.1s each; 11 transitions under “Edit”
9. **Subtitles and styled text**: import `packaging/subtitles.srt` and replace the words; timing and style under “Packaging layer”
10. **Music**: find a track at the same tempo and mood (source: to confirm, about 112 BPM, F major)
11. **Sound effects**: 59; place similar ones from a library at the times under “Sound”
12. **Put it together and compare**: hand the shots you made to the agent; it places them on the original timeline, keeps the original where yours are missing, and renders a side-by-side comparison with the original

**6 3D render shots → 5 generation units, 5 MiniMax H3 / H3 Max calls; code render / screen capture 6 shots → 1 code project (4 parts)**

### Generation units

- **How it is generated**: multi-shot from key frames

| Part | Shots | Time | Length | Prepare |
|---|---|---|---|---|
| G1 | #1 | 0.0–4.7s | 4.7s | reference images |
| G2 | #5 | 34.9–46.6s | 11.8s | reference images |
| G3 | #7, #9 | 52.6–57.0s, 63.0–64.6s | 6.0s | reference images |
| G4 | #11 | 70.4–83.0s | 12.6s | reference images |
| G5 | #12 | 83.0–96.7s | 13.7s | reference images |

**Why it is split this way**

- Grouping: consecutive shots share a call where they fit, ≤10s per call, ≤4 shots; a long stretch is cut at a scene change first
- Inputs: the model also takes reference video, but key frames are used here: one key frame per shot fixes composition and look, swapped-in things get their own images
- Audio: the model can generate action sound effects and ambience along with the picture; voice-over is better done as separate TTS and mixed in, so copy and timing stay editable
- Packaging: the text label, subtitle, styled text, counter on the generated shots is post-production packaging: keep it out of the prompts (erased from source references) and lay it back on from the packaging timeline after generation

**Frames to make first (6)**

When swapping people or products, or switching to shot-by-shot image-to-video, prepare each shot's first frame as below:

| Shot | Role | How | Reference images | Save as |
|---|---|---|---|---|
| #1 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_001_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot001.png` |
| #5 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_005_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot005.png` |
| #7 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_007_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot007.png` |
| #9 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_009_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot009.png` |
| #11 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_011_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot011.png` |
| #12 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_012_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot012.png` |

- **#1 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera pull-out
- **#5 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera push-in
- **#7 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#9 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera pull-out
- **#11 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject centred in frame, camera pull-out
- **#12 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera pull-out

**G1 · shots #1 · 4.7s**

- reference images: source frames of shots #1 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; night / low-light ambient, no dedicated fill, medium-soft, cool tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G2 · shots #5 · 11.8s**

- reference images: source frames of shots #5 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; night / low-light ambient, no dedicated fill, medium-soft, cool tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G3 · shots #7, #9 · 6.0s**

- reference images: source frames of shots #7, #9 (subtitles erased)

- these shots are separated by inserts in the cut: generate them together and put the inserts back in the edit

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; night / low-light ambient, no dedicated fill, medium-soft, cool tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:04.433, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G4 · shots #11 · 12.6s**

- reference images: source frames of shots #11 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; night / low-light ambient, no dedicated fill, medium-soft, cool tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G5 · shots #12 · 13.7s**

- reference images: source frames of shots #12 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; night / low-light ambient, no dedicated fill, medium-soft, cool tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**Prompt guides for MiniMax H3 / H3 Max**

- https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md
- https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md
- https://platform.minimax.io/docs/api-reference/video-generation-v2-create
- https://docs.comfy.org/tutorials/video/minimax/minimax-h3-prompt-guide.md
- https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/SKILL.md
- https://fuser.studio/articles/minimax-h3-prompt-guide
- https://fal.ai/learn/devs/minimax-h3-prompting-guide

### Code composition

Have a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series) rebuild it in code as one project, optionally on an HTML video framework such as HyperFrames or Remotion: cuts, transitions and each shot's key frames from "Rhythm and key frames", layout, colours and elements from the scenes below. Text and UI are 100% controllable, changing copy is a data change.

- Part 1: shots #2–#4 (4.7–34.9s); #3 use real screen recordings
- Part 2: shots #6 (46.6–52.6s)
- Part 3: shots #8 (57.0–63.0s)
- Part 4: shots #10 (64.6–70.4s)

Remake assets (all in the report folder; hand them over together with the data below to whoever writes the code, or to an LLM):
- `shots/shot_XXX_first.jpg` / `_last.jpg`: first / last frame of each shot at full size, for layout, type size and margins
- `shots/shot_XXX_strip.jpg`: key frames about every 0.5 s, to follow the animation
- `shots/shot_XXX_elements.jpg` and `_el_NN.jpg` / `_st_NN.jpg` / `_ly_NN.jpg`: full-size crop of every element once settled, numbered as in the motion timeline; redraw shapes from them, cut out icons, logos and illustrations that cannot be redrawn
- `packaging/overlays.ass`, `packaging/timeline.json`: timing, position and colour of the text

How to build the pictures (by the measured picture type):
- UI / document: HTML / CSS cards and layout matched to the frame (radius, shadow, type sizes), elements enter with spring(); a real UI can be screen-recorded
- data chart: SVG / D3 scales for axes and marks, numbers counted up with interpolate(), bars / lines grown with spring()

| Shot | Time | Build | Picture | Camera | Colours | On-screen text |
|---|---|---|---|---|---|---|
| #2 | 4.7–7.4s | UI / document | (to fill from the images: what the elements form and how they move) | push in 6%/s, picture drifts left, rotates | ground #f6f4f7 · #111316 #dedddf #919094 #b6b5b7 · drawn #f6f4f7 #161416 #8f8d8f #444244 | com cara de / I.A? / Eas / ¿sens |
| #3 | 7.4–25.8s | data chart | (to fill from the images: what the elements form and how they move) | push in 2%/s, picture drifts up | ground #0d0c10 · #131517 #1c1c1e #f3f1f3 · drawn #eeecef #484648 #1f1d1f #8f8d8f | 01 / Um celular no centro do quadro. |
| #4 | 25.8–34.9s | UI / document | (to fill from the images: what the elements form and how they move) | push in 2%/s, picture drifts up | ground #e5e6e8 · #f8f7f9 #f0eff1 #0e0d12 · drawn #161417 #a2a0a3 #5b595c #f4f2f4 | aquela |
| #6 | 46.6–52.6s | UI / document | (to fill from the images: what the elements form and how they move) | push in 4%/s, picture drifts left, rotates | ground #e6e7e9 · #f8f7f9 #f1f0f4 #1c1c1e #545457 · drawn #4b494c #706e70 #211f21 #a2a0a2 | O caminho / Entrou / Pra ondefoi? |
| #8 | 57.0–63.0s | UI / document | (to fill from the images: what the elements form and how they move) | push in 4%/s, picture drifts up, rotates | ground #e3e4e6 · #f8f7f9 #f1f0f2 #ebeaef · drawn #161416 #f7f5f7 #adabae #615f61 | — |
| #10 | 64.6–70.4s | UI / document | (to fill from the images: what the elements form and how they move) | push in 1%/s, picture drifts up, rotates | ground #e3e4e6 · #f4f2f4 #edebee #1b1d1f #333236 · drawn #1c1a1c #4a484a #908e90 #f2f0f2 | Skill |

**Picture scenes** (a new scene whenever what is drawn moves or changes shape as a whole inside a shot. `frames/` holds first / middle / last full-size frames per scene, `scene_XX_layer.png` the drawn layer of the middle frame (background and text removed, alpha by how strongly it stands out), `frames/points/scene_XX.json` samples of that layer, one `x y r g b a` per row with x, y in 0–1. Place particles, trace lines or redraw shapes from these instead of guessing from a description. `track` in `frames/scenes.json` follows the layer's centre and spread over time)

| Scene | Shot | Time | Ground | Background glow | Drawn colours | Pieces | Area (x0 y0 x1 y1) | Motion |
|---|---|---|---|---|---|---|---|---|
| scene_01 | #2 | 4.7–7.4s | #f7f7f7 | #3f3f3f, centre (0.59, 0.34), radius 0.25 | #151515 #363636 #7a7a7a | 9 | 0.24 0.22 0.81 0.40 | zoom in 2%/s, turns anticlockwise 1.3°/s, pans (+0.1%, +5.1%)/s, points wander |
| scene_02 | #4 | 25.8–28.8s | #ebebeb | #7e7e7e, centre (0.51, 0.56), radius 0.19 | #2a2a2a #121212 #6c6c6c | 2 | 0.18 0.57 0.78 0.60 | zoom in 7%/s, turns clockwise 1.4°/s, pans (+10.7%, -2.1%)/s |
| scene_03 | #4 | 28.8–34.9s | #e9e9e9 | #a7a7a7, centre (0.46, 0.31), radius 0.20 | #747474 #8c8c8c #adadad | 2 | 0.43 0.19 0.75 0.29 | morphs in from the last scene, zoom out 46%/s, turns anticlockwise 18.4°/s, pans (+8.1%, +29.1%)/s, points wander |
| scene_04 | #6 | 46.6–49.9s | #e8e8e8 | #6e6e6e, centre (0.53, 0.58), radius 0.21 | — | — | — | pans (-0.7%, +2.0%)/s, points wander |
| scene_05 | #6 | 49.9–52.6s | #eaeaea | #aeaeae, centre (0.44, 0.61), radius 0.13 | — | — | — | morphs in from the last scene, zoom in 46%/s, turns anticlockwise 4.3°/s, pans (+2.2%, -2.2%)/s, points wander |
| scene_06 | #8 | 57.0–59.0s | #ebebeb | #b2b2b2, centre (0.46, 0.28), radius 0.18 | #b1b1b1 #4a4a4a #7b7b7b | 42 | 0.01 0.54 0.99 0.57 | zoom in 15%/s, points wander |
| scene_07 | #8 | 59.0–61.5s | #e9e9e9 | #b9b9b9, centre (0.32, 0.48), radius 0.14 | #111111 | 2 | 0.60 0.47 0.76 0.50 | morphs in from the last scene, zoom out 7%/s, pans (+1.8%, -2.8%)/s |
| scene_08 | #8 | 61.5–63.0s | #eaeaea | #a9a9a9, centre (0.47, 0.48), radius 0.12 | #bababa #adadad #9d9d9d | 1 | 0.42 0.57 0.52 0.58 | morphs in from the last scene, zoom out 6%/s, turns anticlockwise 1.3°/s, pans (-1.7%, +0.3%)/s, points wander |
| scene_09 | #10 | 64.6–67.3s | #e9e9e9 | #474747, centre (0.43, 0.29), radius 0.19 | #161616 #3a3a3a #828282 | 20 | 0.22 0.21 0.65 0.46 | zoom in 11%/s, turns anticlockwise 1.5°/s, pans (-3.4%, -0.1%)/s |
| scene_10 | #10 | 67.3–70.4s | #eaeaea | #3f3f3f, centre (0.46, 0.51), radius 0.27 | #212121 #3f3f3f #6d6d6d | 2 | 0.18 0.39 0.72 0.49 | morphs in from the last scene, zoom out 18%/s, turns anticlockwise 77.0°/s, pans (-4.1%, -3.4%)/s, points wander |

Per-shot motion timeline (measured: positions in % of frame width / height, colours sampled once the element settles; read together with the key-frame strip)

**Motion #2 4.7–7.4s (wipe in) · 1 events**

- Ground #f6f4f7; other main colours #111316 #dedddf #919094 #b6b5b7; drawn layer #f6f4f7 #161416 #8f8d8f #444244
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

- [crop L1](shots/shot_002_ly_01.jpg) [crop L2](shots/shot_002_ly_02.jpg) · Continuous layer: 29% of the frame moves through the whole shot (x 18%–89%, y 19%–83%), e.g. drifting gradients, particle flow, breathing glow
1. 4.73–4.93s · middle (x 0%–100%, y 0%–100%) · disappears, moves upward, ease-in-out · #121013 · text “Eas / ¿sens / com Ca” · [crop](shots/shot_002_el_01.jpg)

**Motion #3 7.4–25.8s (zoom in) · 4 events**

- Ground #0d0c10; other main colours #131517 #1c1c1e #f3f1f3; drawn layer #eeecef #484648 #1f1d1f #8f8d8f
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

- [crop L1](shots/shot_003_ly_01.jpg) [crop L2](shots/shot_003_ly_02.jpg) · Continuous layer: 6% of the frame moves through the whole shot (x 22%–71%, y 35%–54%), e.g. drifting gradients, particle flow, breathing glow
1. 7.43–7.57s · middle (x 0%–100%, y 0%–100%) · disappears, moves downward, instant · #545255 · text “Del / Descreva a cena| / 01” · [crop](shots/shot_003_el_01.jpg)
2. 16.30–16.90s · middle (x 2%–80%, y 40%–68%) · disappears, moves leftward, ease-in · #1f1d20 · text “Del / Descreva a cena| / 07” · [crop](shots/shot_003_el_02.jpg)
3. 23.43–23.77s · middle (x 20%–76%, y 11%–76%) · disappears, moves upward, ease-in · #eceaed · text “Descreva a cena| / Um celular no centro do quadro. / Comece pela lente da câmera.” · [crop](shots/shot_003_el_03.jpg)
4. 24.57–25.70s · middle (x 0%–100%, y 0%–90%) · appears, slides leftward, ease-in-out · #c8c6c9 · text “Del / Descreva a cena| / 01” · [crop](shots/shot_003_el_04.jpg)

**Motion #4 25.8–34.9s (wipe in) · 4 events**

- Ground #e5e6e8; other main colours #f8f7f9 #f0eff1 #0e0d12; drawn layer #161417 #a2a0a3 #5b595c #f4f2f4
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

- [crop L1](shots/shot_004_ly_01.jpg) [crop L2](shots/shot_004_ly_02.jpg) · Continuous layer: 9% of the frame moves through the whole shot (x 18%–78%, y 34%–58%), e.g. drifting gradients, particle flow, breathing glow
1. 25.87–25.93s · top (x 0%–100%, y 0%–26%) · disappears, instant · #151316 · [crop](shots/shot_004_el_01.jpg)
2. 25.87–25.93s · bottom (x 0%–100%, y 56%–100%) · disappears, instant · #0e0c0f · text “cor / cor e tamanho / que muda o” · [crop](shots/shot_004_el_02.jpg)
3. 31.87–32.27s · top (x 18%–76%, y 11%–22%) · changes, moves rightward, ease-in-out · #f6f4f7 · [crop](shots/shot_004_el_03.jpg)
4. 32.80–34.80s · middle (x 9%–87%, y 21%–64%) · changes, moves upward, ease-in-out · #1c1a1d · text “Legenda / Legendà / cor” · [crop](shots/shot_004_el_04.jpg)

**Motion #6 46.6–52.6s (wipe in) · 1 events**

- Ground #e6e7e9; other main colours #f8f7f9 #f1f0f4 #1c1c1e #545457; drawn layer #4b494c #706e70 #211f21 #a2a0a2
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

- [crop L1](shots/shot_006_ly_01.jpg) [crop L2](shots/shot_006_ly_02.jpg) · Continuous layer: 18% of the frame moves through the whole shot (x 18%–98%, y 18%–74%), e.g. drifting gradients, particle flow, breathing glow
1. 52.43–52.57s · middle (x 31%–67%, y 38%–42%) · appears, instant · #969497 · [crop](shots/shot_006_el_01.jpg)

**Motion #8 57.0–63.0s (wipe in) · 0 events**

- Ground #e3e4e6; other main colours #f8f7f9 #f1f0f2 #ebeaef; drawn layer #161416 #f7f5f7 #adabae #615f61
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

- [crop L1](shots/shot_008_ly_01.jpg) [crop L2](shots/shot_008_ly_02.jpg) · Continuous layer: 4% of the frame moves through the whole shot (x 16%–71%, y 31%–57%), e.g. drifting gradients, particle flow, breathing glow

**Motion #10 64.6–70.4s (slide in) · 3 events**

- Ground #e3e4e6; other main colours #f4f2f4 #edebee #1b1d1f #333236; drawn layer #1c1a1c #4a484a #908e90 #f2f0f2
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

- [crop L1](shots/shot_010_ly_01.jpg) [crop L2](shots/shot_010_ly_02.jpg) · Continuous layer: 14% of the frame moves through the whole shot (x 18%–71%, y 24%–70%), e.g. drifting gradients, particle flow, breathing glow
1. 64.63–64.77s · middle (x 33%–100%, y 0%–100%) · disappears, moves downward, instant · #151316 · text “pra tirar / essacara / ssacara” · [crop](shots/shot_010_el_01.jpg)
2. 64.97–67.23s · top (x 22%–49%, y 20%–22%) · disappears, ease-out · #656366 · [crop](shots/shot_010_el_02.jpg)
3. 67.70–68.43s · bottom left (x 2%–36%, y 74%–86%) · changes, scales up, ease-in-out · #e3e1e4 · [crop](shots/shot_010_el_03.jpg)

### Real material in the picture (the original files are needed)

1 shots, 18.43s (19%) contain real material (screen recordings, screenshots, photos, embedded video); a model cannot stand in for them:

- **screen recording** (whole frame): shots #3, 18.4s in all
