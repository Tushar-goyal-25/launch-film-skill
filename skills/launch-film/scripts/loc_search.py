"""Library of Congress search, for public-domain pictures, film and sound.

usage:
  python loc_search.py <photos|film-and-videos|audio|search> "<query>" [count=25]
  python loc_search.py item <item id or URL>     # rights + downloadable files

Always open the item and read its rights line before using anything. "No known
restrictions on publication" is the line you want. Credit the item in the film.
"""
import json, sys, time, urllib.parse, urllib.request

UA = {"User-Agent": "launch-film-skill/1.0 (archive search)"}

def get(url):
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except Exception as e:  # LOC sometimes drops a request; wait and retry
            print("retrying:", e, file=sys.stderr); time.sleep(5 + 5 * i)
    sys.exit("LOC did not answer")

mode, q = sys.argv[1], sys.argv[2]
if mode == "item":
    iid = q.rstrip("/").split("/")[-1]
    d = get(f"https://www.loc.gov/item/{iid}/?fo=json")
    it = d.get("item", {})
    print("title:", it.get("title"))
    print("date:", it.get("date"))
    print("rights:", " ".join(it.get("rights_advisory") or it.get("rights") or ["(none given: check the item page)"]))
    for r in d.get("resources", []):
        for group in r.get("files", []):
            for f in group:
                if f.get("url"):
                    print(f.get("mimetype", "?"), f.get("width", ""), f.get("height", ""), f["url"])
else:
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 25
    path = "search" if mode == "search" else mode
    d = get(f"https://www.loc.gov/{path}/?" + urllib.parse.urlencode({"q": q, "fo": "json", "c": n, "at": "results"}))
    for r in d.get("results", []):
        img = (r.get("image_url") or [""])[-1]
        print(f'{str(r.get("date", ""))[:10]:10} | {r.get("title", "")[:90]} | {r.get("id", "")} | {img}')
