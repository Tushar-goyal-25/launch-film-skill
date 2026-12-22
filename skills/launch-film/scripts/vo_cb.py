"""Chatterbox voice-over: more feeling than Kokoro, slower to make (about 12 s of CPU per second of speech).

usage: HF_HUB_DISABLE_XET=1 python vo_cb.py <film_dir> [keys...]
       REF=<voice.wav> ... to speak in the timbre of a reference clip (see ref_voice.py)

Reads <film_dir>/vo/perf.json (same format as vo_perf.py) and writes <film_dir>/vo/<key>.wav,
lines.json and durations.json. Phrases whose pause is >= 0.25 s become separate takes joined by
that silence. Every take is transcribed with Whisper and regenerated (up to 4 tries) when the
words don't match, so a garbled or skipped word never reaches the film. Results: vo/log.json.

perf.json extras used here:
  "strong": ["key", ...]   lines spoken with more feeling (exaggeration 0.75, cfg 0.3)
  "names":  ["jumok"]      made-up words; Whisper may spell them any way, so they match loosely
Never use a real person's recorded voice as REF without their consent.
"""
import difflib, json, os, re, sys
import numpy as np, soundfile as sf, torch
from chatterbox.tts import ChatterboxTTS
from transformers import pipeline

torch.set_num_threads(os.cpu_count())
film = sys.argv[1]; only = set(sys.argv[2:])
vo = os.path.join(film, "vo")
P = json.load(open(os.path.join(vo, "perf.json")))
lines = P["lines"]; STRONG = set(P.get("strong", [])); NAMES = {n.lower() for n in P.get("names", [])}
REF = os.environ.get("REF")
m = ChatterboxTTS.from_pretrained(device="cpu"); sr = m.sr
asr = pipeline("automatic-speech-recognition", model="openai/whisper-base.en", device="cpu")
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower()).split()

def trim(y, th=0.012):
    idx = np.where(np.abs(y) > th)[0]
    if not len(idx): return y
    return y[max(0, idx[0] - int(sr * .03)):min(len(y), idx[-1] + int(sr * .08))]

def score(text, y):
    got = asr({"raw": y.astype(np.float32), "sampling_rate": sr})["text"]
    want, have = norm(text), norm(got)
    def hit(w):
        if w in have: return True
        return w in NAMES and any(difflib.SequenceMatcher(None, w, h).ratio() >= .5 for h in have)
    return sum(map(hit, want)) / max(1, len(want)), got

log_path = os.path.join(vo, "log.json")
log = json.load(open(log_path)) if os.path.exists(log_path) else {}
for key, segs in lines.items():
    if only and key not in only: continue
    chunks, cur = [], []
    for text, _speed, pause, _gain in segs:
        cur.append(text)
        if pause >= 0.25: chunks.append((" ".join(cur), pause)); cur = []
    if cur: chunks.append((" ".join(cur), 0))
    ex, cfg = (0.75, 0.3) if key in STRONG else (0.6, 0.4)
    parts = []
    for i, (text, pause) in enumerate(chunks):
        best = None
        for tries in range(4):
            torch.manual_seed(1000 * tries + i + sum(map(ord, key)))
            y = m.generate(text, exaggeration=ex, cfg_weight=cfg, **({"audio_prompt_path": REF} if REF else {}))
            y = trim(y.squeeze(0).numpy()); s, got = score(text, y)
            n = len(text.split()); dur_ok = 0.18 * n < len(y) / sr < 0.75 * n + 0.8
            if best is None or (s, dur_ok) > (best[0], best[3]): best = (s, y, got, dur_ok)
            if s >= 0.99 and dur_ok: break
        log[f"{key}.{i}"] = {"text": text, "heard": best[2].strip(), "score": round(best[0], 2), "tries": tries + 1}
        print(key, i, log[f"{key}.{i}"], flush=True)
        parts.append(best[1])
        if i < len(chunks) - 1: parts.append(np.zeros(int(sr * (0.12 + pause)), dtype=np.float32))
    y = np.concatenate(parts).astype(np.float32)
    sf.write(os.path.join(vo, f"{key}.wav"), y / max(1e-6, np.abs(y).max()) * 0.89, sr)
json.dump(log, open(log_path, "w"), indent=1)
subs = P.get("subs", {})
lines_txt = {k: subs.get(k) or " ".join(t for t, *_ in v) for k, v in lines.items()}
durs = {k: round(sf.info(os.path.join(vo, f"{k}.wav")).duration, 3) for k in lines if os.path.exists(os.path.join(vo, f"{k}.wav"))}
json.dump(lines_txt, open(os.path.join(vo, "lines.json"), "w"), indent=1, ensure_ascii=False)
json.dump(durs, open(os.path.join(vo, "durations.json"), "w"), indent=0)
low = [k for k, v in log.items() if v["score"] < 1]
print("done;", "check these takes:" if low else "every take matched its words.", *low)
