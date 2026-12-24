# Arma los contenidos traducidos: web/content/<idioma>/*.json a partir de los trozos traducidos (out/<idioma>/)
# y el diccionario de la interfaz web/i18n/<idioma>.json a partir de ui/*.json.
# Lo que no tenga traducción queda en español.
import os, glob, re
# armonización entre traductores
FIX = {'en': [(r'[Nn]ose-forehead view', 'Caldwell view'), (r'[Cc]hin-nose view', 'Waters view')]}
from common import *
for lang in ('fr', 'en'):
    mp = os.path.join(HERE, lang + '.map.json')
    m = load(mp) if os.path.exists(mp) else {}
    for c in sorted(glob.glob(os.path.join(HERE, 'chunks', '*.json'))):
        o = os.path.join(HERE, 'out', lang, os.path.basename(c))
        if not os.path.exists(o): continue
        src, tr = load(c), load(o)
        for k, s in src.items():
            v = tr.get(k)
            if isinstance(v, str) and v.strip(): m[s] = v.strip() if s == s.strip() else v
    for a, b in FIX.get(lang, []):
        for k in m: m[k] = re.sub(a, b, m[k])
    dump(m, mp, indent=0)
    miss = [0]
    def fn(s):
        if s in m: return m[s]
        miss[0] += 1; return s
    for src, dst in sources():
        dump(walk(load(src), 'ROOT', fn), os.path.join(WEB, 'content', lang, os.path.basename(dst)))
    ui = {}
    for f in sorted(glob.glob(os.path.join(HERE, 'ui', '*.json'))):
        for k, v in load(f).get('dict', {}).items():
            if k in ('I', 'D'): continue
            if isinstance(v, dict) and v.get(lang) and v[lang] != k: ui[k] = v[lang]
    dump(ui, os.path.join(WEB, 'i18n', lang + '.json'), indent=0)
    print(lang, 'cadenas traducidas', len(m), 'sin traducir', miss[0], 'interfaz', len(ui))
