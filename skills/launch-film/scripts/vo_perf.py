"""Voice-over, performed rather than read.

usage: python vo_perf.py <film_dir>

Reads <film_dir>/vo/perf.json and writes one WAV per line to <film_dir>/vo/,
plus lines.json (subtitle text) and durations.json (seconds per line).

perf.json:
  {"voice": "af_heart", "lang": "en-us",
   "lines": {"key": [["phrase", speed, pause_after_s, gain], ...]},
   "subs":  {"key": "subtitle text when it should differ from the spoken text"}}

Each line is rendered phrase by phrase. The feeling comes from where the
phrases break, how long the pauses hold, and slowing down on the last words.
"""
import json, os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

film = sys.argv[1]
models = os.environ.get("KOKORO_DIR", os.path.expanduser("~/.cache/launch-film/kokoro"))
k = Kokoro(os.path.join(models, "kokoro-v1.0.onnx"), os.path.join(models, "voices-v1.0.bin"))
P = json.load(open(os.path.join(film, "vo/perf.json")))
voice, lang = P.get("voice", "af_heart"), P.get("lang", "en-us")
lines, durs = {}, {}
for key, segs in P["lines"].items():
    parts, sr = [], 24000
    for i, (text, speed, pause, gain) in enumerate(segs):
        s, sr = k.create(text, voice=voice, speed=speed, lang=lang, trim=True)
        n = int(sr * 0.012); ramp = np.linspace(0, 1, n)
        s = s.copy(); s[:n] *= ramp; s[-n:] *= ramp[::-1]   # no clicks at phrase edges
        parts.append(s * gain)
        if i < len(segs) - 1:
            parts.append(np.zeros(int(sr * (0.07 + pause)), dtype=np.float32))
    y = np.concatenate(parts).astype(np.float32)
    sf.write(os.path.join(film, f"vo/{key}.wav"), y, sr)
    lines[key] = P.get("subs", {}).get(key) or " ".join(t for t, *_ in segs)
    durs[key] = round(len(y) / sr, 2)
json.dump(lines, open(os.path.join(film, "vo/lines.json"), "w"), indent=1, ensure_ascii=False)
json.dump(durs, open(os.path.join(film, "vo/durations.json"), "w"), indent=0)
print(durs)
