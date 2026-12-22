"""Make a synthetic reference voice for vo_cb.py from one of Kokoro's built-in speakers.

usage: python ref_voice.py <kokoro_voice> <out.wav> [pitch=0.89]
  e.g. am_onyx (deep American), am_fenrir (warm American), bm_george (older British)
pitch < 1 lowers the voice (0.89 is about two semitones). No real person's voice is used.
"""
import os, subprocess, sys
import soundfile as sf
from kokoro_onnx import Kokoro
voice, out = sys.argv[1], sys.argv[2]; pitch = float(sys.argv[3]) if len(sys.argv) > 3 else 0.89
d = os.environ.get("KOKORO_DIR", os.path.expanduser("~/.cache/launch-film/kokoro"))
k = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
text = ("Every morning the town woke slowly. The baker lit the ovens, the barber swept his step, "
        "and the river carried on, the way it always had. Nobody hurried. There was time for all of it.")
y, sr = k.create(text, voice=voice, speed=0.85, lang="en-gb" if voice[0] == "b" else "en-us")
tmp = out + ".raw.wav"; sf.write(tmp, y, sr)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                f"asetrate={sr}*{pitch},aresample={sr},atempo={min(2, 1 / pitch * 0.94):.3f}", out], check=True)
os.remove(tmp); print(out)
