import json, os, sys, re
import commons as C, find_candidates as F
sys.stdout.reconfigure(encoding="utf-8")
cache = json.load(open(F.CACHE, encoding="utf-8"))
n = int(os.environ.get("N", "6")); args = sys.argv[1:]
for k, qs in F.Q.items():
    if args and not any(k.startswith(a) for a in args): continue
    seen, items = set(), []
    for q in qs:
        for i, it in enumerate(cache.get(q, [])):
            if it["title"] in seen or not C.license_ok(it["license"]) or it["mime"] not in ("image/jpeg", "image/png"): continue
            if min(it["w"], it["h"]) < 500: continue
            seen.add(it["title"]); it["_o"] = i; items.append(it)
    flt = os.environ.get("F")
    if flt: items = [it for it in items if re.search(flt, it["title"] + " " + it["desc"], re.I)]
    items.sort(key=lambda it: (-F.score(it), it["_o"]))
    if not items: continue
    print("##", k, len(items))
    for it in items[:n]:
        print(f' {it["title"][5:]} | {it["w"]}x{it["h"]} | {it["license"]} | {it["author"][:9]} | {it["desc"][:50]}')
