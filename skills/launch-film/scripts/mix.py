"""Music + voice-over mix.

usage: python mix.py <film_dir> <cut>   ->  <film_dir>/out/audio-<cut>.wav

film.json "music":
  file        path to the recording, relative to the film dir
  start       where in the recording the film starts (s), when no swell is set
  swell_at    time in the recording where it builds (s). Optional.
  swell_scene scene id the swell should land on (usually the reveal)
  seam_after  seconds after that scene starts to cross into the second part
  restart_at  where in the recording the second part starts (a calm passage)
  crossfade   seconds
  clean       ffmpeg filters for old recordings (hiss, rumble)
  volume      music level before ducking (default 0.9)
The voice ducks the music (sidechain), then the mix is normalised to -16 LUFS.
"""
import json, os, subprocess, sys

film, cut = sys.argv[1], sys.argv[2]
F = json.load(open(os.path.join(film, "film.json")))
M = F["music"]
T = json.load(open(os.path.join(film, "timing.json")))[cut]
total = sum(s["d"] for s in T)
start = {s["id"]: s["s"] for s in T}
clean = (M.get("clean") + "," if M.get("clean") else "") + "aresample=48000,aformat=channel_layouts=stereo"
vol = M.get("volume", 0.9)
fade_out = f"afade=t=out:st={total - 4.5:.3f}:d=4.5,volume={vol}"
if "swell_at" in M:
    land = start[M.get("swell_scene", "reveal")]
    off = M["swell_at"] - land                 # recording time at film 0
    seam = land + M.get("seam_after", 8.6)
    B, xf = M.get("restart_at", 0.0), M.get("crossfade", 3.0)
    rest = total - seam + xf + 1
    music = (f"[0:a]atrim={off:.3f}:{off + seam:.3f},asetpts=PTS-STARTPTS,{clean},afade=t=in:d=1.8[m1];"
             f"[0:a]atrim={B}:{B + rest:.3f},asetpts=PTS-STARTPTS,{clean}[m2];"
             f"[m1][m2]acrossfade=d={xf}:c1=tri:c2=tri,atrim=0:{total:.3f},{fade_out}[mus]")
else:
    off = M.get("start", 0.0)
    music = (f"[0:a]atrim={off:.3f}:{off + total:.3f},asetpts=PTS-STARTPTS,{clean},"
             f"afade=t=in:d=1.8,{fade_out}[mus]")
cues = [(k, s["s"] + c["at"]) for s in T for k, c in s["cues"].items()]
inputs = ["-i", os.path.join(film, M["file"])]
parts = []
for i, (k, t) in enumerate(cues):
    inputs += ["-i", os.path.join(film, f"vo/{k}.wav")]
    ms = int(round(t * 1000))
    parts.append(f"[{i + 1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]")
vo = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(cues))) + \
    f"amix=inputs={len(cues)}:normalize=0:dropout_transition=0,apad,atrim=0:{total:.3f}[vo]"
graph = (music + ";" + vo + ";[vo]asplit=2[vo1][vo2];"
         "[mus][vo1]sidechaincompress=threshold=0.025:ratio=6:attack=20:release=420:makeup=1[duck];"
         "[duck][vo2]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
os.makedirs(os.path.join(film, "out"), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", graph, "-map", "[out]",
                "-ar", "48000", os.path.join(film, f"out/audio-{cut}.wav")], check=True)
print(cut, "total", round(total, 2), "s, music starts at", round(off, 2), "s, cues", len(cues))
