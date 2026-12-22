"""Music onsets in film time, so cuts and moves can land on the music.

usage: STEM=1 python mix.py <film_dir> <cut> [version]   (once per cut and music version)
       python beats.py <film_dir>                         ->  <film_dir>/beats.js

Reads every <film_dir>/out/audio-<cut>[-<version>]-stem.wav and writes
window.BEATS = {"<cut>-<version>": [[seconds, strength 0..1], ...]}. Strength is relative
to the loudest onsets of that track; the composition treats > 0.45 as a strong beat.
Orchestral music gives few strong beats (Brahms: about one every 4 s); music with a pulse
gives many (Grieg's Mountain King: about one a second). Choose the music with that in mind.
"""
import glob, json, os, re, sys
import numpy as np, soundfile as sf

MIN_GAP = .42   # seconds between kept onsets

def onsets(path):
    y, sr = sf.read(path)
    if y.ndim > 1: y = y.mean(1)
    hop, n = 512, 2048
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(y, (n // 2, n // 2)), n)[::hop] * np.hanning(n)
    mag = np.log1p(np.abs(np.fft.rfft(frames, axis=1)) * 10)
    flux = np.concatenate([[0], np.maximum(0, np.diff(mag, axis=0)).sum(1)])
    flux = np.convolve(flux, np.ones(3) / 3, "same"); fps = sr / hop
    k = int(fps * 1.5)
    med = np.array([np.median(flux[max(0, i - k):i + k]) for i in range(len(flux))])
    nov = np.maximum(0, flux - med * 1.15)
    peaks = sorted((i for i in range(1, len(nov) - 1) if nov[i] > nov[i - 1] and nov[i] >= nov[i + 1] and nov[i] > 0),
                   key=lambda i: -nov[i])
    keep = []
    for i in peaks:
        if all(abs(i - j) / fps >= MIN_GAP for j in keep): keep.append(i)
    keep.sort()
    top = np.percentile([nov[i] for i in keep], 95) if keep else 1
    return [[round(i / fps, 3), round(float(min(1, nov[i] / top)), 2)] for i in keep]

film = sys.argv[1]; B = {}
for p in sorted(glob.glob(os.path.join(film, "out", "audio-*-stem.wav"))):
    m = re.match(r"audio-(\w+?)(?:-(\w+))?-stem\.wav", os.path.basename(p))
    key = f"{m.group(1)}-{m.group(2) or 'default'}"; B[key] = onsets(p)
    strong = sum(1 for _, s in B[key] if s > .45)
    print(f"{key}: {len(B[key])} onsets, {strong} strong")
open(os.path.join(film, "beats.js"), "w").write("window.BEATS=" + json.dumps(B) + ";\n")
