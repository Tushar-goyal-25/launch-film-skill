"""Scene timing from the voice-over.

usage: python timing.py <film_dir>

film.json "cuts" lists scenes as [scene_id, [[cue_key, gap_before_s], ...], tail_s].
Scene length = its cues back to back (gap, then the line's own duration) plus a tail.
"spacing" {"gap", "tail"} scales every gap and tail, so the whole film can be
tightened or loosened in one place. Writes timing.json and timing.js
(window.TIMING) for the composition.
"""
import json, os, sys

film = sys.argv[1]
F = json.load(open(os.path.join(film, "film.json")))
D = json.load(open(os.path.join(film, "vo/durations.json")))
T = json.load(open(os.path.join(film, "vo/lines.json")))
GAP = F.get("spacing", {}).get("gap", 1.0)
TAIL = F.get("spacing", {}).get("tail", 1.0)

def build(spec):
    out, t0 = [], 0.0
    for sid, cues, tail in spec:
        t, cs = 0.0, {}
        tail = max(0.5, tail * TAIL)
        for k, gap in cues:
            t += max(0.2, gap * GAP)
            cs[k] = {"at": round(t, 3), "dur": D[k], "text": T[k]}
            t += D[k]
        d = round(t + tail, 3)
        out.append({"id": sid, "s": round(t0, 3), "d": d, "cues": cs})
        t0 += d
    return out

R = {cut: build(spec) for cut, spec in F["cuts"].items()}
open(os.path.join(film, "timing.js"), "w").write("window.TIMING=" + json.dumps(R) + ";")
json.dump(R, open(os.path.join(film, "timing.json"), "w"))
for c in R:
    print(c, round(sum(s["d"] for s in R[c]), 2), "s,", len(R[c]), "scenes")
