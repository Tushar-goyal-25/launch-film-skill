# launch-film

A Claude Code skill that makes manifesto-style launch films. Real public-domain archive
pictures and early film argue one idea; today's phone answers each one; the product is
the last step. The script is reworded the way people talk and read as one continuous take by an
ElevenLabs narrator (or, free, Kokoro or Chatterbox, every take checked by Whisper), the music is a public-domain recording timed so
its swell builds into the reveal, faint synthesised pops and slides follow what moves on
screen, and every film comes out in a short and a full cut, in 9:16 and 16:9, in as many
music versions as you like.

![The Jumok film at the reveal](media/poster.jpg)

Example: [the Jumok launch film, short cut, 16:9](media/jumok-film-short-landscape.mp4).
Its source is in [`skills/launch-film/examples/jumok`](skills/launch-film/examples/jumok).

Built on what we learned making launch videos with
**[brag](https://github.com/latent-spaces/brag)** by latent-spaces. See [CREDITS.md](CREDITS.md).

## Install

Copy the skill into your skills folder:

```sh
git clone https://github.com/Tushar-goyal-25/launch-film-skill
cp -r launch-film-skill/skills/launch-film ~/.claude/skills/        # all projects
# or: cp -r launch-film-skill/skills/launch-film .claude/skills/   # one project
bash ~/.claude/skills/launch-film/setup.sh                          # voice model, once
```

You also need ffmpeg, and Node with Playwright (`npm i playwright && npx playwright install chromium`).

Then ask Claude for a launch film, for example: "Make a launch film for this product, the
idea is that X got easier but Y didn't."

## How it works

1. **Script.** One idea, then-and-now beats, one turn, the reveal, a callback.
2. **Pictures.** Library of Congress and Wikimedia Commons search scripts, with rights checks.
3. **Voice.** `vo/perf.json` directs each line as phrases with speed, pause and level;
   Kokoro reads it fast, Chatterbox reads it with feeling in a voice of your choosing.
4. **Timing.** Scene lengths come from the voice (`film.json`, `timing.py`).
5. **Composition.** One HTML page with a pure `render(t)` function.
6. **Render.** Headless Chromium screenshots each frame into ffmpeg.
7. **Sound.** Effects synthesised from the composition's own cues; music lifted into the
   reveal, ducked under the voice, set to -16 LUFS. One mix per music version.
8. **Finish.** The strongest frame is baked over frame 0 as the thumbnail.

The full guide is [`skills/launch-film/SKILL.md`](skills/launch-film/SKILL.md).

## Rendering the example by hand

```sh
K=skills/launch-film; F=$K/examples/jumok; PY=~/.cache/launch-film/venv/bin/python
$PY $K/scripts/vo_perf.py $F       # or, for the film's deep narrator (setup.sh --chatterbox):
# $PY $K/scripts/ref_voice.py am_onyx /tmp/ref.wav 0.89 && REF=/tmp/ref.wav HF_HUB_DISABLE_XET=1 ~/.cache/launch-film/cb-venv/bin/python $K/scripts/vo_cb.py $F
python3 $K/scripts/timing.py $F
node $K/scripts/render.cjs $F vertical short sfx > $F/out/sfx-short.json
$PY $K/scripts/sfx.py $F/out/sfx-short.json 63.8 $F/out/sfx-short.wav
python3 $K/scripts/mix.py $F short brahms           # or morning, mountain, grieg-1919
MUSIC=brahms node $K/scripts/render.cjs $F vertical short video
bash $K/scripts/finish.sh $F vertical short brahms  # -> $F/out/jumok-film-short-vertical-brahms.mp4
```

## Licence

Code and docs: MIT. The example's pictures, music and fonts keep their own terms
(public domain, CC0, SIL OFL): see [CREDITS.md](CREDITS.md).
