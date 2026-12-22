# Voice and music

## Performing the voice-over

A text-to-speech voice reads a sentence flatly. The feeling comes from directing
it phrase by phrase, which `scripts/vo_perf.py` does. Each line in `vo/perf.json` is
a list of phrases, each `[text, speed, pause_after_s, gain]`:

```json
"pivot":  [["But selling what you make?", 0.84, 0.5, 1.0], ["That never got easy.", 0.76, 0, 0.9]],
"until":  [["Until now.", 0.7, 0, 0.88]],
"reveal": [["Jumok.", 0.8, 0.42, 1.0], ["One link,", 0.86, 0.12, 1.0], ["that is the shop.", 0.82, 0, 1.0]]
```

- **Break where a person would breathe.** "The first photograph / took eight hours."
- **Hold before the payoff.** 0.2 to 0.5 s of silence before the line that matters.
- **Slow the last words.** Speed 0.95 for set-up, 0.75 to 0.85 for the words that land.
- **Drop the level on quiet lines.** Gain 0.88 to 0.95 for "Until now." or "someone leaves."
- **Questions and lists.** A "?" lifts the pitch; short list items ("A list." "Then a
  page.") at speed 0.92 sound like counting.
- **A "!" adds energy**, but keep it out of the captions (`subs`).
- Kokoro voices: `af_heart` (warm, default), `af_bella`, `bf_emma` (British), `am_michael`,
  `bm_george`. Generate the same line in two or three and pick by ear when you can.

If it still sounds read, the next steps up are a voice model with emotion control
(Chatterbox, open source) or a paid service (ElevenLabs), or a person reading the
script against the timing.

## Music

- Public-domain recordings: the LOC National Jukebox and other LOC audio (pre-1923
  recordings are public domain in the US). Classical works suit the archive look.
  The Jumok film uses Grieg's *Morning* from *Peer Gynt*, Columbia Symphony
  Orchestra, 1919.
- Old recordings have hiss and rumble. `clean` in film.json runs a high-pass, low-pass
  and noise reduction before mixing. They will still sound old; say so.
- **Land the swell on the reveal.** Find where the recording builds (`swell_at`) and
  `mix.py` offsets the music so that moment hits the reveal scene. After the climax it
  cross-fades into a calm passage (`restart_at`) for the rest.

## The mix

`scripts/mix.py` places every voice line at scene start + cue time, ducks the music
under the voice with a sidechain compressor, and normalises to -16 LUFS with
true peak at -1.5 dB. That suits Instagram, TikTok and most players.
Check: `ffmpeg -i out/audio-full.wav -af ebur128 -f null - 2>&1 | tail -12`.
