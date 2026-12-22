---
name: launch-film
description: Make a manifesto-style launch film for a product - real public-domain archive pictures and early film set against today's phone, a performed voice-over, public-domain music, captions, in 9:16 and 16:9, in a short and a full cut. Use when someone asks for a launch film, manifesto video, brand film, "a video like the Sol launch", or a story-led launch video built from archive footage rather than screen recordings.
---

# Launch film

A one-to-two-minute film that argues one idea. Old pictures prove the idea is
true; the product is the last step of the story. It is built as an HTML page that
draws any moment of the film from a single function, `render(t)`, then rendered
frame by frame with a headless browser into ffmpeg.

The worked example is `examples/jumok/` next to this file: the thesis "Making got easier",
16 scenes, 33 voice lines, a 66 s and a 103 s cut, each in 9:16 and 16:9.

## Before starting

Ask in one go, then work without stopping:

1. **The idea.** One sentence the whole film argues. ("Making things got easier.
   Selling them didn't.") If the person has no idea, offer three, each a
   then-versus-now claim the product settles.
2. **Length.** Short (about 60 s), full (90 to 110 s), or both.
3. **Format.** 9:16, 16:9, or both.
4. **Voice.** Generated: ElevenLabs (sounds like a real narrator; needs their paid plan
   and key), Kokoro (free, fast, flat) or Chatterbox (free, slower, more feeling, can take a
   timbre such as a deep older narrator from `ref_voice.py`). Or a recorded
   voice they will supply, or captions only. If they name a famous voice, offer a
   synthetic voice in that style; never clone a real person without their consent.
5. **Music.** A public-domain recording (default) or a track they own. Offer two or
   three versions; the swell must land on the reveal.

Run `setup.sh` once (Kokoro voice, Python env), or `setup.sh --chatterbox` for the
Chatterbox voice too (about 3 GB). Needs ffmpeg and Node with Playwright.

## The steps

1. **Script.** Write the beats and lines. Read `references/script.md`.
2. **Pictures.** Find archive pictures and film for every "then" beat, check
   rights, and prepare them. Read `references/archive.md`.
3. **Voice.** First reword the lines the way people talk (`references/script.md`,
   "Write it the way people talk"). Then `scripts/el_narrate.py <film>` from
   `vo/script.json` (ElevenLabs, one continuous take), or write `vo/perf.json` as a
   performance and run `scripts/vo_perf.py <film>` (Kokoro) or `scripts/vo_cb.py <film>`
   (Chatterbox, every take checked by Whisper). Send the person a short sample first when the voice is new.
   Read `references/sound.md`.
4. **Timing.** List scenes and cues in `film.json` and run `scripts/timing.py <film>`.
   Scene lengths come from the voice, never the other way round.
5. **Composition.** Build `index.html` with `render(t)`. Start from the example and
   replace the content. Read `references/composition.md`.
   For a Reel: montages of short archive clips (`scripts/clips.py`), cuts and small
   pushes on the music (`STEM=1 scripts/mix.py`, then `scripts/beats.py`) and a constant
   camera. See "Motion for Reels" in references/composition.md.
6. **Check stills** before any video: `node scripts/render.cjs <film> vertical full stills 2,8,15,...`
   at every scene change and every cue. Look at each one.
7. **Sound.** `render.cjs <film> vertical <cut> sfx > out/sfx-<cut>.json`, then
   `scripts/sfx.py out/sfx-<cut>.json <seconds> <film>/out/sfx-<cut>.wav` for the faint
   pops and slides, then `scripts/mix.py <film> <cut> [version]` for each music version.
8. **Render and finish.** `render.cjs <film> <fmt> <cut> video`, then
   `finish.sh <film> <fmt> <cut>` (bakes the poster over frame 0 and adds sound).
   Four renders can run in parallel.
9. **Check the films.** `scripts/sheet.sh <video> 5` for a contact sheet, and
   `scripts/motion.py <video>` for how much of it holds still (under 20% for a Reel). Check the
   loudness is near -16 LUFS. Send the person the videos and say what you could
   not check (you cannot hear the mix).

## Rules

- **The pictures carry the film.** Every "then" beat gets a real archive picture or
  piece of film, never an illustration of one. Not a montage of unrelated stock:
  each picture is the specific first-of-its-kind thing the line names.
- **No flashing.** No white flashes, strobes, or hard cuts to bright frames. Scenes
  change by fading out to the paper colour and fading the next one in. Never
  cross-fade two busy frames into a double exposure.
- **Plain words on screen.** No taglines, eyebrows, fake stats or fake UI. Captions
  are the voice-over, word for word (punctuation may differ).
- **One idea, one turn.** The film argues one thing, turns once ("Selling them
  didn't"), and lands on the product. One small joke is allowed (the haircut beat).
- **Rights first.** Use only public-domain or CC0 material, check every item's
  rights line, and list every source in the closing credits. No franchise
  characters, no stills from modern films, no Pinterest.
- **No real people as endorsers.** Historical figures can appear as what they did
  (Edison with his phonograph), never as if they back the product. Customer names
  and stores shown in the film are made up.
- **Poster on frame 0.** Pick the strongest settled frame (usually the reveal with
  its line), render it as a still, and bake it over frame 0 so every feed shows
  it as the thumbnail.

## Files in a film folder

```
film.json        scenes, cues, spacing, music, poster
vo/perf.json     the voice performance
vo/*.wav         generated lines (vo_perf.py)
timing.json/.js  generated by timing.py
index.html       the composition: window.render(t), window.durations, window.ready
img/ seq/ cap/   pictures, frame sequences, product captures
fonts/ music/
out/             stills, silent renders, mixes, finished films
```

## Credits

The workflow shape (plan, storyboard, composition, render, best-frame poster baked
as frame 0, share copy) follows brag by latent-spaces:
https://github.com/latent-spaces/brag
