# Uso: python check.py fr 0 7  -> controla que cada trozo traducido tenga las mismas claves que el original.
import sys, os
from common import *
lang, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bad = 0
for n in range(a, b + 1):
    src = load(os.path.join(HERE, 'chunks', '%03d.json' % n))
    p = os.path.join(HERE, 'out', lang, '%03d.json' % n)
    if not os.path.exists(p): print('%03d FALTA' % n); bad += 1; continue
    try: tr = load(p)
    except Exception as e: print('%03d JSON invalido: %s' % (n, e)); bad += 1; continue
    miss = [k for k in src if k not in tr or not isinstance(tr[k], str) or not tr[k].strip()]
    extra = [k for k in tr if k not in src]
    same = [k for k in src if k in tr and tr[k] == src[k] and len(src[k]) > 40]
    if miss or extra: bad += 1
    print('%03d claves %d faltan %d sobran %d sin_traducir %d %s' % (n, len(src), len(miss), len(extra), len(same), (miss + extra + same)[:6]))
print('OK' if not bad else 'CON ERRORES')
