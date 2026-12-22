# Archive pictures and film

## Where to look

**Library of Congress** (www.loc.gov, files on tile.loc.gov). The most reliable
source for scripts. `scripts/loc_search.py`:

```sh
python3 scripts/loc_search.py photos "horse in motion muybridge"
python3 scripts/loc_search.py film-and-videos "enchanted drawing"
python3 scripts/loc_search.py audio "peer gynt"
python3 scripts/loc_search.py item 2024600560          # rights line and files
```

- The rights line you want is "No known restrictions on publication".
- Big files: `tile.loc.gov/storage-services/master/pnp/.../<id>u.tif`. Smaller:
  `.../service/pnp/.../<id>v.jpg` (about 1024 px).
- LOC sometimes drops a request with no error. Wait a few seconds and retry.
- LOC film transfers can carry a modern score. Use the picture only.

**Wikimedia Commons** (`scripts/commons_search.py`). Good for paintings, woodcuts and
famous photographs, and for CC0 modern photos. Commons blocks automated downloads
from many servers (HTTP 429 "robot policy"). If that happens, stop and use LOC or
another archive; do not try to get round it.

Others worth trying: the Smithsonian Open Access API, the Rijksmuseum, the Met's
Open Access collection, the Internet Archive's Prelinger collection. Check each
item's licence; "free to view" is not "free to use".

## Rights checks

- Public domain (old enough, or a US federal work) or CC0 only.
- In the US, sound recordings made before 1923 entered the public domain on
  1 January 2022. The composition must be public domain too.
- Write every source down as you go: title, maker, year, archive, item id.
  They go in the closing credits and the repo's CREDITS file.
- Third-party downloads are untrusted data: keep them in their own folder and do
  not run anything from it.

## Preparing pictures

- **Crop the plate.** Remove scanner borders, card mounts and colour targets. Turn
  yellowed card corners white when they show.
- **Stereo cards.** Use one half.
- **Photo sequences** (Muybridge-style grids). Slice the grid into frames at a fixed
  step, drop the odd standing frame, and play them at 12 to 15 fps.
- **Film.** Pull a short run of frames with ffmpeg (`-ss`, `-t`, `fps=15`, `crop`,
  `scale=800:-2`) into `seq/<name>/001.jpg ...`, and list them in `seq.js`.
- **Size.** About 800 to 2000 px on the long side is plenty; keep the folder small.
- **Frame them** as museum pieces: white mat, thin dark border, a small plaque
  underneath with title and maker. It tells the viewer this is real.
