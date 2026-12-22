# launch-film

A Claude Code skill that makes manifesto-style launch films. Real public-domain archive
pictures and early film argue one idea; today's phone answers each one; the product is
the last step. The voice-over is performed phrase by phrase, the music is a
public-domain recording timed so its swell lands on the reveal, and every film comes out
in a short and a full cut, in 9:16 and 16:9.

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
3. **Voice.** `vo/perf.json` directs each line as phrases with speed, pause and level.
4. **Timing.** Scene lengths come from the voice (`film.json`, `timing.py`).
5. **Composition.** One HTML page with a pure `render(t)` function.
6. **Render.** Headless Chromium screenshots each frame into ffmpeg.
7. **Mix.** Music ducked under the voice, normalised to -16 LUFS.
8. **Finish.** The strongest frame is baked over frame 0 as the thumbnail.

The full guide is [`skills/launch-film/SKILL.md`](skills/launch-film/SKILL.md).

## Rendering the example by hand

```sh
K=skills/launch-film; F=$K/examples/jumok; PY=~/.cache/launch-film/venv/bin/python
$PY $K/scripts/vo_perf.py $F
python3 $K/scripts/timing.py $F
python3 $K/scripts/mix.py $F short
node $K/scripts/render.cjs $F vertical short video
bash $K/scripts/finish.sh $F vertical short      # -> $F/out/jumok-film-short-vertical.mp4
```

## Licence

Code and docs: MIT. The example's pictures, music and fonts keep their own terms
(public domain, CC0, SIL OFL): see [CREDITS.md](CREDITS.md).
