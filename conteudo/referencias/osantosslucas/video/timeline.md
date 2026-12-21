---
videomd: 1
part: timeline
shots: 12
tokens: 797
---

# Timeline

One shot per line: `#<n> start-end (s) | key value | …`. A key ending in `~` is the tools' inference; keys without it are visible on screen or measured directly.
`story` job in the story and the point · `seen` what is on screen · `act` acting (emotion, strength, face) · `camera` camera move · `overlay` overlays · `made~` how it was made (inferred) · `material~` where the material came from (inferred) · `remake` remake route · `flag` needs a second look
Full detail for a shot is in `video/shots/<n>.md` (e.g. `video/shots/07.md`).

```videomd-timeline
#01 0.0-4.7 | camera smooth move | overlay subtitle, text | made~ 3D render 66% · runner-up code / template render 14% | material~ rendered by the creator | remake AI generation / 3D render · G1
#02 4.7-7.4 | camera smooth move | transition wipe 0.3s | made~ code / template render 68% · runner-up 3D render 22% | material~ rendered by the creator | remake code render · Part 1
#03 7.4-25.8 | camera smooth move | transition zoom 0.6s | made~ screen recording / screenshot 31% · runner-up 3D render 29% | material~ the user's real material: screen recordi… | remake screen recording · Part 1 | flag low confidence
#04 25.8-34.9 | camera handheld shake | transition wipe 0.1s | made~ code / template render 76% · runner-up 3D render 14% | material~ rendered by the creator | remake code render · Part 1
#05 34.9-46.6 | camera handheld shake | transition wipe 0.3s | overlay subtitle, styled text | made~ 3D render 64% · runner-up code / template render 24% | material~ rendered by the creator | remake AI generation / 3D render · G2
#06 46.6-52.6 | camera smooth move | transition wipe 1.2s | made~ code / template render 60% · runner-up 3D render 16% | material~ rendered by the creator; real or not, to… | remake code render · Part 2
#07 52.6-57.0 | camera smooth move | transition zoom 1.0s | overlay text, subtitle | made~ 3D render 40% · runner-up code / template render 39% | material~ rendered by the creator | remake AI generation / 3D render · G3 | flag low confidence
#08 57.0-63.0 | camera smooth move | transition wipe 0.5s | made~ code / template render 68% · runner-up 3D render 11% | material~ rendered by the creator | remake code render · Part 3
#09 63.0-64.6 | camera smooth move | transition zoom 1.1s | overlay text | made~ 3D render 48% · runner-up code / template render 30% | material~ rendered by the creator | remake AI generation / 3D render · G3 | flag low confidence
#10 64.6-70.4 | camera smooth move | transition slide 0.2s | made~ code / template render 72% · runner-up 3D render 19% | material~ rendered by the creator | remake code render · Part 4
#11 70.4-83.0 | camera smooth move | transition wipe 0.4s | overlay subtitle, title | made~ 3D render 67% · runner-up code / template render 18% | material~ rendered by the creator | remake AI generation / 3D render · G4
#12 83.0-96.7 | camera handheld shake | transition zoom 0.6s | overlay text, subtitle | made~ 3D render 59% · runner-up code / template render 23% | material~ rendered by the creator | remake AI generation / 3D render · G5 | flag low confidence
```
