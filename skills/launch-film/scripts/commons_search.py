# usage: commons.py titles "A.jpg|B.jpg" out.json   |   commons.py search "query" out.json [filetype: bitmap|video|audio]
import json, sys, time, urllib.parse, urllib.request, urllib.error, re
mode, q, out = sys.argv[1:4]; ft = sys.argv[4] if len(sys.argv) > 4 else None
P = {"action":"query","prop":"imageinfo","iiprop":"url|extmetadata|size|mime","iiurlwidth":1600,"format":"json","formatversion":2}
if mode == "titles": P["titles"] = "|".join("File:" + t for t in q.split("|"))
else:
  P.update({"generator":"search","gsrnamespace":6,"gsrlimit":40,"gsrsearch": q + (f" filetype:{ft}" if ft else "")})
url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(P)
for i in range(8):
  try:
    d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"launch-film-skill/1.0 (archive search)"}), timeout=40)); break
  except urllib.error.HTTPError as e:
    wait = int(e.headers.get("retry-after") or 30) + 3; print("429, waiting", wait, file=sys.stderr); time.sleep(wait)
else: sys.exit("gave up")
res = []
for p in d.get("query", {}).get("pages", []):
  if "imageinfo" not in p: res.append({"t": p["title"], "missing": True}); continue
  ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
  strip = lambda v: re.sub("<[^>]+>", "", v or "")[:90]
  res.append({"t": p["title"][5:], "w": ii.get("width"), "h": ii.get("height"), "mime": ii.get("mime"), "lic": m.get("LicenseShortName", {}).get("value", ""),
              "url": ii["url"], "thumb": ii.get("thumburl"), "date": strip(m.get("DateTimeOriginal", {}).get("value")), "artist": strip(m.get("Artist", {}).get("value"))})
json.dump(res, open(out, "w"), indent=1)
for r in res:
  print("MISSING" if r.get("missing") else f'{r["w"]}x{r["h"]} {r["mime"][:10]:10} {r["lic"][:16]:16} {r["date"][:12]:12}', "|", r["t"][:95])
