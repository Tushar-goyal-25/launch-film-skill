"""Narration with ElevenLabs: one continuous take, cut into lines, breaths removed.

usage: python el_narrate.py <film_dir>
needs: an ElevenLabs API key in ELEVENLABS_API_KEY (a paid plan for commercial use)

Reads <film_dir>/vo/script.json:
  {"voice_id": "...", "stability": 0.5,
   "breaks": ["photo1", "pivot"],          # start a new paragraph before these keys
   "lines": [["open", "People have always made things,"], ["hair2", "[deadpan] They still do."], ...],
   "extra": {"out_s": {"text": "...", "after": "reveal", "before": "pay"}}}  # lines only some cuts use
The whole script is read in ONE request, so every line is spoken knowing what came before and
after: the intonation carries across lines the way a person talks, instead of each line
starting fresh and ending on a full stop. The character timings that come back are used to cut
one WAV per line and to silence the breaths between words. Writes vo/<key>.wav, lines.json,
durations.json and vo/take-clean.wav (the whole read, to listen to before rendering).
"""
import base64, json, os, re, subprocess, sys, urllib.request
TAG = re.compile(r"\[[^\]]*\] ?")
import numpy as np, soundfile as sf

film = sys.argv[1]; vo = os.path.join(film, "vo")
S = json.load(open(os.path.join(vo, "script.json")))
KEY = os.environ.get("ELEVENLABS_API_KEY", "")

def take(lines, name):
    text, spans = "", {}
    for k, t in lines:
        if text: text += "\n\n" if k in S.get("breaks", []) else " "
        spans[k] = (len(text), len(text) + len(t)); text += t
    body = {"text": text, "model_id": S.get("model", "eleven_v4"),
            "voice_settings": {"stability": S.get("stability", 0.5), "similarity_boost": 0.8}}
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{S['voice_id']}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    try: r = json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e: sys.exit(f"ElevenLabs {e.code}: {e.read()[:300]}")
    mp3 = os.path.join(vo, f"{name}.mp3"); open(mp3, "wb").write(base64.b64decode(r["audio_base64"]))
    wav = os.path.join(vo, f"{name}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ac", "1", "-ar", "44100", wav], check=True); os.remove(mp3)
    y, sr = sf.read(wav); A = r["alignment"]
    ch, st, en = A["characters"], A["character_start_times_seconds"], A["character_end_times_seconds"]
    spoken = TAG.sub("", text)
    if "".join(ch) != text:                     # audio tags such as [deadpan] are not in the alignment
        assert "".join(ch) == spoken, "alignment text differs"
        pos = 0
        for k, t in lines:
            tt = TAG.sub("", t); a0 = spoken.index(tt, pos); spans[k] = (a0, a0 + len(tt)); pos = a0 + len(tt)
    words, i = [], 0
    while i < len(ch):
        if ch[i].isspace(): i += 1; continue
        j = i
        while j < len(ch) and not ch[j].isspace(): j += 1
        words.append((st[i], en[j - 1])); i = j
    g = np.ones(len(y)); f = int(.04 * sr)
    for (_, e0), (s1, _) in zip(words, words[1:]):     # breaths live in the gaps between words
        p, q = int((e0 + .05) * sr), int((s1 - .04) * sr)
        if s1 - e0 > 0.25 and q - p > 2 * f:          # soften, never mute: muting makes the voice drop out
            g[p:q] = .3; g[p:p + f] = np.linspace(1, .3, f); g[q - f:q] = np.linspace(.3, 1, f)
    y = y * g; peak = np.abs(y).max()
    sf.write(wav, (y / peak * .89).astype(np.float32), sr)
    # Cut by where the sound is, not by ElevenLabs' timings: those can be 0.2 s late, and a
    # clip padded from them catches the start of the next word or clips its own first sound,
    # which plays as a hiccup at every line. Each join is cut in the middle of the longest
    # quiet stretch near it, and each clip is trimmed to its own first and last sound.
    def letters(k):
        a, b = spans[k]; idx = [n for n in range(a, b) if ch[n].isalnum()]
        return min(st[n] for n in idx), max(en[n] for n in idx)
    SE = [letters(k) for k, _ in lines]
    fr = int(.01 * sr)
    lev = 20 * np.log10(np.sqrt(np.mean(y[:len(y) // fr * fr].reshape(-1, fr) ** 2, 1)) / peak + 1e-9)
    def boundary(e0, s1):
        lo, hi = max(0, int((e0 - .15) * 100)), int((s1 + .1) * 100)
        best = run = 0; bs = 0
        for i, quiet in enumerate(lev[lo:hi] < -40):
            run = run + 1 if quiet else 0
            if run > best: best, bs = run, i - run + 1
        if best >= 3: return (lo + bs + best / 2) / 100
        return (lo + int(np.argmin(np.convolve(lev[lo:hi], np.ones(3) / 3, "same")))) / 100
    B = [boundary(SE[i][1], SE[i + 1][0]) for i in range(len(lines) - 1)]
    out = {}
    for n, (k, _t) in enumerate(lines):
        lo = 0 if n == 0 else B[n - 1]; hi = len(y) / sr if n == len(lines) - 1 else B[n]
        loud = np.nonzero(lev[int(lo * 100):int(hi * 100)] > -40)[0]
        a = max(lo, lo + loud[0] / 100 - .04) if len(loud) else lo
        b = min(hi, lo + loud[-1] / 100 + .1) if len(loud) else hi
        seg = y[int(a * sr):int(b * sr)].copy(); f = int(.008 * sr)
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        out[k] = (seg / peak * .89).astype(np.float32), sr
    return out

segs = take(S["lines"], "take-clean")
text = dict(S["lines"])
for k, x in S.get("extra", {}).items():
    segs[k] = take([[x["after"], text[x["after"]]], [k, x["text"]], [x["before"], text[x["before"]]]], f"take-{k}")[k]
    os.remove(os.path.join(vo, f"take-{k}.wav")); text[k] = x["text"]
for k, (y, sr) in segs.items(): sf.write(os.path.join(vo, f"{k}.wav"), y, sr)
json.dump({k: TAG.sub("", t) for k, t in text.items()}, open(os.path.join(vo, "lines.json"), "w"), indent=1, ensure_ascii=False)
json.dump({k: round(len(y) / sr, 3) for k, (y, sr) in segs.items()}, open(os.path.join(vo, "durations.json"), "w"), indent=0)
print(len(segs), "lines. Listen to vo/take-clean.wav before rendering.")
