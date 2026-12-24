# Traducción de contenidos: funciones compartidas (extracción y armado).
import json, io, glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WEB = os.path.join(ROOT, 'web')
HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = set("id s licenseUrl topic file image cat region group href links base focus type modality bone defect short grade w source license author match en citation credit".split())
CODE = re.compile(r'^[A-Z0-9_]{1,}$')
WORD = re.compile(r'[A-Za-zÁÉÍÓÚáéíóúñÑ]{2}')

def sources():
    out = [(f, 'content/' + os.path.basename(f)) for f in sorted(glob.glob(os.path.join(WEB, 'content', '*.json')))]
    out.append((os.path.join(WEB, 'model', 'landmarks.json'), 'content/landmarks.json'))
    out.append((os.path.join(WEB, 'vol', 'index.json'), 'content/vol_index.json'))
    return out

def translatable(s, key):
    if key in SKIP: return False
    if not WORD.search(s): return False
    if CODE.match(s): return False
    if s.startswith('File:') or s.startswith('http'): return False
    return True

def walk(o, key, fn):
    """Devuelve una copia de o con fn aplicado a cada cadena traducible."""
    if isinstance(o, str):
        return fn(o) if translatable(o, key) else o
    if isinstance(o, list):
        return [walk(x, key, fn) for x in o]
    if isinstance(o, dict):
        return {k: walk(v, k, fn) for k, v in o.items()}
    return o

def load(p):
    with io.open(p, encoding='utf-8') as f: return json.load(f)

def dump(o, p, indent=None):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(o, f, ensure_ascii=False, indent=indent, separators=None if indent else (',', ':'))
