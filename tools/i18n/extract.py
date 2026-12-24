# Junta las cadenas en español (sin repetir) y las reparte en trozos para traducir.
import os, sys
from common import *
seen, order = set(), []
def add(s):
    if s not in seen: seen.add(s); order.append(s)
    return s
for src, _ in sources():
    walk(load(src), 'ROOT', add)
done = {}
for lang in ('fr', 'en'):
    p = os.path.join(HERE, lang + '.map.json')
    done[lang] = load(p) if os.path.exists(p) else {}
todo = [s for s in order if any(s not in done[l] for l in done)] if '--new' in sys.argv else order
LIMIT = 24000
chunks, cur, size = [], {}, 0
for i, s in enumerate(todo):
    if size + len(s) > LIMIT and cur: chunks.append(cur); cur, size = {}, 0
    cur['k%d' % i] = s; size += len(s) + 12
if cur: chunks.append(cur)
out = os.path.join(HERE, 'chunks')
for n, c in enumerate(chunks): dump(c, os.path.join(out, '%03d.json' % n), indent=0)
print(len(order), 'cadenas,', sum(map(len, order)), 'caracteres,', len(chunks), 'trozos')
