import json, sys
sys.stdout.reconfigure(encoding="utf-8")
c = json.load(open("_tmp/cands.json", encoding="utf-8")); idx = {}
for v in c.values():
    for it in v: idx[it["title"][5:]] = it
L = int(sys.argv[1])
for t in sys.stdin.read().splitlines():
    t = t.strip()
    if not t: continue
    it = idx.get(t)
    print("-", t[:40], "|", (it["license"] + " | " + it["author"][:30] + " | " + it["desc"][:L]) if it else "ABSENT")
