# Composition

The film is one HTML page. Copy `examples/jumok/index.html` (in this skill folder) and replace the content;
the machinery stays.

## The contract

- `index.html?f=vertical|landscape&c=<cut>` sets the stage to 1080x1920 or 1920x1080.
- `window.render(t)` draws the film at time `t` seconds. It must be pure: the same `t`
  always gives the same frame, whatever was drawn before. No CSS transitions, no
  timers, no `requestAnimationFrame`. Every motion is a function of `t`.
- `window.durations[cut]` is the cut's length (sum of scene lengths from timing.js).
- `window.ready` is a promise that resolves when fonts and images are loaded.
- Without `?f=`, the page plays in a preview with buttons for format, cut and pause, for checking by hand.

## Scenes and cues

`timing.js` gives each cut as a list of scenes `{id, s, d, cues: {key: {at, dur, text}}}`.
Inside a scene, work in local time `lt = t - s` and drive motion from cue times, so
when a line gets longer the picture follows it. Helpers in the example: `seg(t, a, b)`
(0..1 ramp), `eo` / `eio` (easing), `lerp`.

## Layout

- Type in `rem` with `html { font-size: 10px }`. Body caption about 5 rem, big lines
  14 rem (vertical) or 17 rem (landscape).
- Captions sit low: 320 px from the bottom in 9:16 (clear of app buttons), 64 px in 16:9.
  Show the cue with the highest opacity, word for word.
- Archive pieces sit in a white mat with a plaque. In "then / now" beats the archive
  frame shrinks to one side at the turn and the phone comes in beside it; nothing
  overlaps the plaque or the captions.
- Product shots: render the real product's screens where you can (screenshots go in
  `cap/`), or build a faithful mock in HTML.

## Transitions

Fade out to the paper colour, then fade the next scene in ("dip through the paper").
In the example: the outgoing scene fades over the first 55% of the 0.5 s overlap and
the incoming one starts at 40%, so two busy frames are never on screen at once.

## Checking

Render stills at every scene start, every cue and every transition midpoint, in both
formats, and look at each. Common faults: text behind a picture, a caption over a
plaque, a mock-up running off the edge in 16:9, a double exposure at a scene change.

## Sound effect cues and credits

- `window.sfxEvents(cut)` returns `[[time_s, kind, gain], ...]` for `scripts/sfx.py`.
  Compute times from the same cues and constants the scenes use, so a sound can never
  drift from its picture. Kinds: pop, tick, key, click, shutter, slide, fall, swish,
  drift, chime, thump.
- The page reads `?m=<music version>` so the closing credit names the right recording.
