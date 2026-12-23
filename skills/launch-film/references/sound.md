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

## ElevenLabs: a real narrator (best)

When the film must sound presented rather than generated, use `scripts/el_narrate.py`
(ElevenLabs, a paid plan for commercial use; it follows ElevenLabs' official text-to-speech
skill, github.com/elevenlabs/skills). It differs from the per-line scripts in one way that
matters most: **the whole script is read in one take.** Every line knows what came before
and after, so the intonation carries across lines the way a person talks. The character
timings that come back cut it into lines and soften the breaths between words, which
otherwise sound heavy once music and effects sit under them. Soften, never mute: muting
the gaps makes the voice drop in and out. The script cuts by where the sound is,
not by ElevenLabs' character times, which can be 0.2 s late: a clip padded from those
times catches the start of the next word or loses its own first sound, and every line
then starts with a hiccup.

- Write the script first the way people talk (`references/script.md`). Ellipses and
  audio tags make the model breathe and act; commas and ordinary wording make it talk.
- Pick a voice from the premade list (`GET /v2/voices?category=premade`) or the Voice
  Library. Documentary narration: Bill (old, wise, American), Brian (deep, resonant),
  George (British storyteller). Skip any library voice styled on a real, famous narrator.
- Send the person the whole read (`vo/take-clean.wav`) before rendering; it takes a minute
  to remake and the film takes half an hour.
- Starter plan output is MP3 at 128 kbps; 192 kbps needs Creator.
- Keep spacing tight (`timing.py` gap about 0.6): long gaps between lines undo the flow.
- A joke needs a beat and a flat read. Put an audio tag on the punchline line
  (`"[deadpan] They still do."`) and give it a longer gap in `film.json` (about 1.5 s)
  so the picture lands before the words do.
- Duck the music gently (ratio about 2.5, slow release) and set the bed lower instead.
  Hard, fast ducking pumps the music down on every word and sounds like the audio is
  dropping out.

## Chatterbox: more feeling

When Kokoro still sounds read, use `scripts/vo_cb.py` (open source, Resemble AI). It takes
the same perf.json. Phrases with a pause of 0.25 s or more become separate takes joined
by that silence; the rest are spoken as one sentence, which keeps the intonation whole.

- `"strong": [keys]` marks the lines that carry the film (the turn, the payoff, the
  close). They get more exaggeration and a lower cfg weight, which is slower and more
  felt. Use it on five to eight lines, not all of them.
- `"names": ["jumok"]` lists made-up words, so the Whisper check matches them loosely.
- Every take is transcribed by Whisper and regenerated if a word is missing or added.
  Read the "check these takes" list at the end: a number written as digits ("12") or a
  spelling ("colors") is fine; a lost first word is not. Rephrase that line rather than
  retrying forever (the Jumok film changed "Then your colours!" to "And then your
  colors!" because "Then" kept disappearing).
- **A voice of a type.** `REF=voice.wav` speaks in the timbre of a reference clip. Make
  one with `scripts/ref_voice.py am_onyx ref.wav 0.89` (deep American; also `am_fenrir`,
  warm, and `bm_george`, older British). It is synthetic, so no real person's voice is
  used. If someone asks for a famous voice, offer this, never a clone of that person.
- It is slow on CPU (about 12 s per second of speech; a 100 s film takes about 25 min).
  Make a 10 s sample of three lines in two or three voices first and let the person pick.
- After a new voice, rerun `timing.py`: the scene lengths come from the voice.

If it still sounds read, use a paid service (ElevenLabs) or a person reading the
script against the timing.

## Music

- Public-domain recordings: the LOC National Jukebox and other LOC audio (pre-1923
  recordings are public domain in the US). Classical works suit the archive look.
  The Jumok film uses Grieg's *Morning* from *Peer Gynt*, Columbia Symphony
  Orchestra, 1919.
- Old recordings have hiss and rumble. `clean` in film.json runs a high-pass, low-pass
  and noise reduction before mixing. They will still sound old; say so.
- Modern recordings are better: the Musopen Kickstarter Project (Czech National Symphony
  Orchestra, public domain, archive.org item `musopen-dvd-in-lossless-flac-format`) has
  Brahms, Beethoven, Grieg and more in lossless audio.
- **Land the swell on the reveal.** Find where the recording builds (`swell_at`) and
  `mix.py` offsets the music so that moment hits the reveal scene. To find it, print a
  loudness map, one character per second, and look for the climb to the loudest point:
  `ffmpeg -i x.flac -af "aresample=8000,asetnsamples=8000,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=x.rms" -f null -`
  then refine to 0.1 s around it. If the swell comes too early in the recording to reach
  back to the film's start, `loop_from` plays the opening and crosses back. After the
  climax it can cross into a calm passage (`restart_at`) or another piece (`then_file`).
- **Make it build.** The music rises by `lift_db` (default 4 dB) over the 7 s before the
  reveal and ducks less under the voice while the reveal lands. Without this the voice
  ducking flattens the swell and the reveal feels unannounced.
- **Several versions.** Put each under `music.versions` in film.json with its own
  `credit`, mix each with `mix.py <film> <cut> <version>`, and render the closing credits
  per version with `MUSIC=<version>` (`FROM=<cta start>` renders only that scene, to splice).
  The Jumok example has Brahms 1 (horn call on the logo, the default), Grieg's Morning,
  In the Hall of the Mountain King (a build to a crash on the logo), and the 1919 Grieg.

## Sound effects

Faint pops, slides, a shutter and typing make the screen feel touched. The composition
lists them in `window.sfxEvents(cut)` as `[time, kind, gain]`, timed from the same cues
as the pictures: a pop when a card or window appears, a slide when a frame moves, a fall
when windows leave, a swish into the reveal, a soft thump under a big number, a chime on
a payout. `scripts/sfx.py` synthesises them (nothing to license) and `mix.py` adds them at
-7 dB, well under the voice. Keep them sparse: one sound per visible event, never a bed.

## The mix

`scripts/mix.py` places every voice line at scene start + cue time, ducks the music
under the voice with a sidechain compressor, adds the effects, and sets the mix to
-16 LUFS with a limiter. That suits Instagram, TikTok and most players.
Check: `ffmpeg -i out/audio-full.wav -af ebur128 -f null - 2>&1 | tail -12`.

## Direct every line, and leave room

- **Give every line a direction tag**, not only the joke: `[warm, unhurried]`,
  `[storyteller]`, `[wry]`, `[firm]`, `[quieter]`, `[softly]` before the turn,
  `[confident, warm]` on the reveal, `[a small smile]` on the closing callback.
  Undirected lines come out evenly read, which owners hear as "simple".
- **A deadpan line needs three things the tag alone does not give:** a real
  pause before it (put it in the timing, about 0.8 s, not in the voice), a
  flat pitch, and no lift at the end. Measure it: the joke line's pitch should
  move less than the setup line's. Record three reads and let the owner pick by
  ear; take reads from different takes if that is what sounds best.
- **Record two full takes** (stability 0.5 and 0.0) and let the owner choose.
  Mixing lines across takes of the same voice is fine.
- **Leave air.** Owners hear a Reel as rushed long before it feels slow to you.
  About half a second between lines in a scene and a full second or more
  between scenes. Expect a directed, unhurried 24-line script to run 75 to 80 s;
  if it must be shorter, cut a line, never the pauses.
