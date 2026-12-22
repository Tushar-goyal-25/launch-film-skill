"""Music + voice-over + sound effects.

usage: python mix.py <film_dir> <cut> [version]  ->  <film_dir>/out/audio-<cut>[-<version>].wav
       STEM=1 python mix.py ...  ->  the music alone (…-stem.wav), for scripts/beats.py

film.json "music" is one music config, or {"default": name, "versions": {name: config, ...}}
to make several versions of the same film. A config:
  file        recording, relative to the film dir
  start       where in the recording the film starts (s), when there is no swell
  swell_at    the moment in the recording that should land on swell_scene (s)
  swell_scene scene id it lands on (default "reveal")
  loop_from   when swell_at is too early in the recording to reach back to the film's start, the
              opening plays and then crosses back to this point so the swell still lands on time
  restart_at  after the swell, cross into this calmer point of the same recording ...
  then_file   ... or into this second recording (from then_start, default 0)
  seam_after  seconds after swell_scene starts for that cross (default 8.6, or 2.2 with then_file)
  until       stop the first part here (s in the recording), e.g. a piece's final chord
  crossfade   seconds (default 3)
  clean       ffmpeg filters for old recordings (hiss, rumble)
  volume_db   music level before ducking (default -3)
  lift_db     how far the music rises over the lift_s seconds before the swell (default 4, 7 s)
The voice ducks the music (less while the swell lands), out/sfx-<cut>.wav is added at sfx_db
(film.json "sfx_db", default -7) when present, then the whole mix is set to -16 LUFS and limited.
"""
import json, os, re, subprocess, sys

film, cut = sys.argv[1], sys.argv[2]
F = json.load(open(os.path.join(film, "film.json")))
MU = F["music"]
ver = sys.argv[3] if len(sys.argv) > 3 else MU.get("default")
M = MU["versions"][ver] if "versions" in MU else MU
T = json.load(open(os.path.join(film, "timing.json")))[cut]
total = sum(s["d"] for s in T)
start = {s["id"]: s["s"] for s in T}
xf = M.get("crossfade", 3.0)
clean = (M["clean"] + "," if M.get("clean") else "") + "aresample=48000,aformat=channel_layouts=stereo"

parts = []  # (file, from, to, film_at, fade_in, fade_out)
if "swell_at" in M:
    R = start[M.get("swell_scene", "reveal")]
    off = M["swell_at"] - R                    # recording time = film time + off
    then = M.get("then_file") or M.get("restart_at") is not None
    seam = R + M.get("seam_after", 2.2 if M.get("then_file") else 8.6)
    end = min(M.get("until", 1e9), off + (seam + xf if then else total + 2))
    fo = xf if then or end < off + total else 0
    if off >= 0:
        parts.append((M["file"], off, end, 0.0, 2.5, fo))
    else:                                      # play the opening, then cross back so the swell lands
        lf = M.get("loop_from", xf); t2 = lf - off
        if lf < xf / 2 or t2 + xf / 2 >= R: sys.exit("set loop_from (s) to a point in the opening a few seconds in")
        parts.append((M["file"], 0.0, t2 + xf / 2, 0.0, 2.5, xf))
        parts.append((M["file"], lf - xf / 2, end, t2 - xf / 2, xf, fo))
    if then:
        f2 = M.get("then_file", M["file"]); s2 = M.get("then_start", M.get("restart_at", 0.0))
        parts.append((f2, s2, s2 + total - seam + 2, seam, xf, 0))
else:
    o = M.get("start", 0.0); R = None
    parts.append((M["file"], o, o + total + 2, 0.0, 1.8, 0))

ins, chains = [], []
for i, (f, a, b, at, fi, fo) in enumerate(parts):
    ins += ["-i", os.path.join(film, f)]; ms = int(at * 1000); d = b - a
    c = f"[{i}:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,{clean}"
    if fi: c += f",afade=t=in:d={fi}"
    if fo: c += f",afade=t=out:st={d - fo:.3f}:d={fo}"
    chains.append(c + f",adelay={ms}|{ms}[m{i}]")
music = ";".join(chains) + ";" + "".join(f"[m{i}]" for i in range(len(parts))) + \
    f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{total:.3f},highpass=f=35," \
    f"acompressor=threshold=0.03:ratio=2:attack=300:release=2500:makeup=1.6," \
    f"afade=t=out:st={total - 4.5:.3f}:d=4.5,volume={M.get('volume_db', -3)}dB[mus]"

cues = [(k, s["s"] + c["at"]) for s in T for k, c in s["cues"].items()]
n0 = len(parts); vp = []
for j, (k, t) in enumerate(cues):
    ins += ["-i", os.path.join(film, f"vo/{k}.wav")]; ms = int(round(t * 1000))
    vp.append(f"[{n0 + j}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{j}]")
vo = ";".join(vp) + ";" + "".join(f"[v{j}]" for j in range(len(cues))) + \
    f"amix=inputs={len(cues)}:normalize=0:dropout_transition=0,apad,atrim=0:{total:.3f}[vo]"

key = lift = "anull"
if R is not None:
    G, L = 10 ** (M.get("lift_db", 4) / 20), M.get("lift_s", 7); A0 = R - L
    lift = (f"volume='if(lt(t,{A0:.2f}),1,if(lt(t,{R:.2f}),1+{G - 1:.3f}*pow((t-{A0:.2f})/{L},1.6),"
            f"if(lt(t,{R + 4:.2f}),{G:.3f},if(lt(t,{R + 7:.2f}),{G:.3f}-{G - 1:.3f}*(t-{R + 4:.2f})/3,1))))':eval=frame")
    key = f"volume='if(between(t,{R - 1.5:.2f},{R + 4:.2f}),0.8,1)':eval=frame"
graph = (music + ";" + vo + f";[vo]asplit=2[vk][vo2];[vk]{key}[vo1];"
         f"[mus][vo1]sidechaincompress=threshold=0.05:ratio=2.5:attack=70:release=1300:makeup=1,{lift}[duck]")
if os.environ.get("STEM"):   # the music alone, placed and ducked as in the film: input for scripts/beats.py
    os.makedirs(os.path.join(film, "out"), exist_ok=True)
    stem = os.path.join(film, "out", f"audio-{cut}" + (f"-{ver}" if "versions" in MU else "") + "-stem.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", graph + ";[vo2]anullsink;[duck]anull[out]",
                    "-map", "[out]", "-ar", "48000", stem], check=True)
    sys.exit(print("stem", stem))
sfx = os.path.join(film, f"out/sfx-{cut}.wav")
if os.path.exists(sfx):
    ins += ["-i", sfx]
    graph += f";[{n0 + len(cues)}:a]aresample=48000,volume={F.get('sfx_db', -7)}dB[fx];[duck][vo2][fx]amix=inputs=3:normalize=0[out]"
else:
    graph += ";[duck][vo2]amix=inputs=2:normalize=0[out]"
os.makedirs(os.path.join(film, "out"), exist_ok=True)
name = f"audio-{cut}" + (f"-{ver}" if "versions" in MU else "")
tmp, dst = os.path.join(film, f"out/{name}.pre.wav"), os.path.join(film, f"out/{name}.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", graph, "-map", "[out]", "-ar", "48000", tmp], check=True)
meas = subprocess.run(["ffmpeg", "-i", tmp, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", meas)[-1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                f"volume={-16 - I:.2f}dB,alimiter=limit=0.84:attack=5:release=60:level=false", dst], check=True)
os.remove(tmp)
print(name, f"{total:.2f}s", "music", [(os.path.basename(f), round(a, 1), round(b, 1), round(at, 1)) for f, a, b, at, *_ in parts])
