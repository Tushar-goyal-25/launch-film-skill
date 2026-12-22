"""How much a rendered film moves: the check for 'too slow for a Reel'.

usage: python motion.py <video.mp4> [timing.json cut]

Prints the average change between frames, the share of frames where nothing moves, the
number of hard cuts, and every stretch of 0.3 s or more where nothing moves (with its
scene, when timing.json and the cut are given). For a Reel aim for under 20% still frames
and a cut or a new shot at least every second or two. The Jumok reel went from 49% still
and 29 cuts (v6) to 18% and 64 (v7) with montages, beat cuts and a constant push.
"""
import json, subprocess, sys
import numpy as np

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", "scale=270:480,format=gray", "-f", "rawvideo", "-"],
                     capture_output=True).stdout
b = np.frombuffer(raw, np.uint8).reshape(-1, 480, 270).astype(np.float32)
d = np.abs(np.diff(b, axis=0)).mean((1, 2)); st = d < .15
print(f"frames {len(b)} | average change {d.mean():.2f} | still {st.mean() * 100:.0f}% | hard cuts {(d > 12).sum()}")
T = json.load(open(sys.argv[2]))[sys.argv[3]] if len(sys.argv) > 3 else None
i = 0
while i < len(st):
    if st[i]:
        j = i
        while j < len(st) and st[j]: j += 1
        if (j - i) / 30 >= .3:
            where = [s["id"] for s in T if s["s"] <= i / 30][-1] if T else ""
            print(f"  still {i / 30:5.1f}-{j / 30:5.1f}s {where}")
        i = j
    else: i += 1
