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

Two styles are in the example.

- **Push (default for Reels).** The incoming scene rises 5% and fades in over 0.32 s;
  the outgoing one lifts 4% and fades over 0.22 s. Quick enough for a Reel, and never
  two busy frames at full strength at once.
- **Dip through the paper (slower, for a calm 16:9 cut).** Fade out to the paper colour,
  then fade the next scene in: the outgoing scene fades over the first 55% of a 0.5 s
  overlap and the incoming one starts at 40%.

## Motion for Reels

A Reel that holds still loses people. Measure it with `scripts/motion.py` (share of
frames where nothing moves, number of cuts, and where the still stretches are) and aim
for under 20% still. What moved the Jumok reel from 49% still to 18% without making it
loud:

1. **Montages of real moving footage.** Where the script says something general
   ("people have always made things", "selling never got easy"), cut between 4-8 short
   archive clips instead of holding one picture: sculptor, drawing, baker, painter for
   making; a market and a shop for selling. `scripts/clips.py` cuts each clip into a
   frame sequence; `montagePiece()` in the example plays them in one frame, one shot at a
   time, with its own slow push and drift per shot and the plaque updating to match.
   About 0.6 s a shot for makers, 0.8 s for crowds. Skip the reel's title cards.
   A montage is pictures, not examples: keep the spoken examples few (see script.md),
   and let the montage carry the variety.
2. **Cuts on the music.** `scripts/beats.py` finds onsets in the placed music stem
   (`STEM=1 mix.py`) and writes `beats.js`. `cutsFor(sceneStart, a, b, n)` spreads n
   cuts over a scene and snaps each to an onset within 0.25 s. Beats differ per music
   version, so render each version on its own.
3. **A small push on strong beats.** `punch(t)` decays over about half a second; the
   example scales each scene by 1.6% of it. Scale only: no flash, no shake, no colour.
4. **A constant camera.** Every scene creeps in by about 7% over its length, and the
   then-and-now pictures and outcome photos push and drift harder (12% and a side
   drift). Screen recordings and product UI move gently (4%), or they read as wobbly.
5. **Show the product moving.** The reveal cuts between looks of a real screen
   recording of the editor, on the beat, in a phone-shaped frame. Crop the recording to
   the whole preview card, edge to edge (measure it: find the rows and columns where the
   card's colour starts), and give the screen the card's own corner radius. A tighter
   crop or a phone-sized radius clips the corners and the page's text. Pick looks where
   the template has finished switching, and don't zoom the UI.
6. **The product goes unframed.** Archive pictures hang in black gallery frames; the
   product never does, and gets no black phone bezel either: just the page, rounded,
   with a hairline and a soft shadow. A black frame on the app "looks bad", and the
   frame's mat also shrinks the picture box. Size the box so the screenshot ends in an
   empty band of the page (measure the bands), never mid-sentence.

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

## Every scene a Reel keeps needs its lines

A shorter cut must not keep a scene's visual steps and drop the lines that name them.
The Jumok reel first kept the link-in-bio page growing (list, page, colours) and the
checkout and calendar cards popping out, but only said one line over each; viewers
noticed at once. Either keep all of a scene's lines or cut the scene's steps with them.

## Footage fills the screen

Archive film and photos are not exhibits on a page. Give them the whole frame:

- **Montages run full-bleed**, edge to edge, with a soft dark scrim at the top
  and bottom so white captions and subtitles read over any picture. The credit
  (title, maker, year) sits small in a corner, white.
- **Then and now is a split screen.** The old picture fills the screen first,
  then gives up half of it (top half in vertical, left half in landscape) as
  today's version slides into the other half. Credits sit by the seam.
- **Grids go edge to edge** with hairline gaps (about 8 px): the outcome tiles
  and the closing wall of pictures fill the width, text goes in the space below.
- **Subtitles turn white** with a soft shadow over footage, and stay ink on the
  paper scenes.
- **No frames of any kind**: no dark gallery frames, no white mats, no phone
  bezels. Viewers read a frame as a mistake ("what is the black thing on the
  picture?") and a small framed picture as wasted screen. The product UI (a
  store page, a checkout sheet) is the one thing that stays a card on paper.
