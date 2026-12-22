"""Cut source films into JPEG frame sequences for montages, and register them in seq.js.

usage: python clips.py <film_dir> [clip_id ...]

Reads <film_dir>/clips.json: {"m_bake": {"src": "url.mp4 or a path relative to the film", "start": 35, "dur": 3,
"fps": 15, "crop": "auto" | "crop=w:h:x:y"}, ...}. Black borders are found with cropdetect
unless a crop is given. Frames go to <film_dir>/seq/<id>/001.jpg..., 900 px wide.
Archive film reads best at 15 fps; a screen recording can take 15 or 30.
Look at the first, middle and last frame of every clip before using it: archive reels
often open on a title card or a black frame (scripts/sheet.sh helps).
"""
import json, os, re, subprocess, sys

film = sys.argv[1]
C = json.load(open(os.path.join(film, "clips.json")))
seqp = os.path.join(film, "seq.js")
seq = json.loads(open(seqp).read().split("=", 1)[1].rstrip(";\n")) if os.path.exists(seqp) else {}
for k in sys.argv[2:] or [k for k in C if not k.startswith("_")]:
    c = C[k]; src = c["src"]
    if "://" not in src and not os.path.isabs(src): src = os.path.join(film, src)   # relative to the film
    ss, d, fps = str(c["start"]), str(c["dur"]), str(c.get("fps", 15))
    cf = c.get("crop", "auto")
    if cf == "auto":
        err = subprocess.run(["ffmpeg", "-ss", ss, "-t", d, "-i", src, "-vf", "cropdetect=24:2:0", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        found = re.findall(r"crop=(\d+:\d+:\d+:\d+)", err); cf = "crop=" + found[-1] if found else "null"
    out = os.path.join(film, "seq", k); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", ss, "-t", d, "-i", src, "-vf", f"{cf},fps={fps},scale=900:-2",
                    "-q:v", "4", os.path.join(out, "%03d.jpg")], check=True)
    seq[k] = [f"seq/{k}/{f}" for f in sorted(os.listdir(out))]
    print(k, cf, len(seq[k]), "frames")
open(seqp, "w").write("window.SEQ=" + json.dumps(seq) + ";\n")
