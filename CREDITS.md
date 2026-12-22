# Credits

## brag

This skill grew out of making launch videos with **brag** by latent-spaces
(Shunit Haviv Hakimi), MIT licence: https://github.com/latent-spaces/brag

From brag it takes the shape of the work: read the product, plan, storyboard, build a
composition, render, pick the strongest settled frame as the poster and bake it over
frame 0, write share copy. It also uses Kokoro for the voice, as brag does. brag makes
short, punchy product videos; this skill makes a longer, story-led film from archive
material. If you want a 20-second launch video, use brag.

## Tools

- Kokoro TTS (hexgrad/Kokoro-82M, Apache 2.0), run through kokoro-onnx by thewh1teagle (MIT).
- ElevenLabs text-to-speech (eleven_v4) for the narration, following ElevenLabs' official
  agent skill (github.com/elevenlabs/skills, MIT). The Jumok film's narrator is ElevenLabs'
  premade voice "Bill", used under a paid plan.
- Chatterbox TTS by Resemble AI (MIT), for the more expressive voice. Every take is checked
  with OpenAI Whisper (base.en, MIT) through Hugging Face Transformers (Apache 2.0).
- No real person's voice was cloned for any version of the Jumok film.
- ffmpeg, Playwright and Chromium.

## Style reference

Manifesto launch films of the kind popularised by Sol's launch film (@a1tkid).
Nothing from that film is used here.

## The Jumok example: pictures and film

Public domain, Library of Congress (no known restrictions on publication):

- *The Enchanted Drawing*, J. Stuart Blackton for Edison, 1900. LOC 2024600560. Picture only; the modern score on the LOC transfer is not used.
- *The Horse in Motion ("Sallie Gardner")*, Eadweard Muybridge, 1878. LOC ppmsca 06607.
- Thomas Edison with his phonograph, Brady-Handy studio, about 1878. LOC cwpbh 04044.
- *Mulberry Street, New York*, Detroit Publishing Co., about 1900. LOC det 4a27268.
- *No. 452, The Barber Shop*, stereograph, 1861. LOC stereo 1s05212.

Public domain, Wikimedia Commons:

- *View from the Window at Le Gras*, Nicéphore Niépce, 1827.
- *The Printer* (Der Buchdrucker), Jost Amman, 1568.

CC0, Wikimedia Commons:

- Tulips: rawpixel.com. Cutting along a rule: Roman Kraft. Barber: Mostafameraji.
  Bookbinder gilding a spine: Cornettesax. Nails: Kris Atomic. Bread: Kate Remmer.
  Paper-wrapped bouquet: Lizzie.

The store, names and orders shown are made up.

## The Jumok example: music

Czech National Symphony Orchestra, Musopen Kickstarter Project, released into the public
domain by Musopen (archive.org item `musopen-dvd-in-lossless-flac-format`):

- Johannes Brahms, Symphony No. 1 in C minor, Op. 68, IV (excerpt from 0:40 to 2:50).
- Edvard Grieg, *Peer Gynt* Suite No. 1, Op. 46, I. Morning.
- Edvard Grieg, *Peer Gynt* Suite No. 1, Op. 46, IV. In the Hall of the Mountain King.

Also:

Edvard Grieg, *Peer Gynt* Suite No. 1, "Morning", Columbia Symphony Orchestra, 1919.
Library of Congress National Jukebox (jukebox-751483). Composition and recording are in
the public domain in the US (recordings made before 1923 entered it on 1 January 2022).

## Fonts

Instrument Serif and Instrument Sans, SIL Open Font License 1.1 (licences in
skills/launch-film/examples/jumok/fonts/).
