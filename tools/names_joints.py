"""Nombres en español de la capa ligamentos (columna Español de TA2.csv de Z-Anatomy) -> web/content/names_es.json"""
import json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ta = {}
for line in open(os.path.join(R, "model-src", "zanatomy", "TA2.csv"), encoding="utf-8-sig"):
    f = line.strip().strip('"').split(";")
    if len(f) >= 5 and f[1] and f[4]: ta.setdefault(f[1].lower(), f[4].strip())
FIX = [(r"\bfibula\b", "fíbula"), (r"\bhumero\b", "húmero"), ("Capsula", "Cápsula"), ("articulacion ", "articulación "), ("capsula", "cápsula"), (" art. ", " articulación ")]
EXTRA = {"frenula capsulae": "Frenillos capsulares (retináculos)"}
FEM = re.compile(r"^(c[aá]psulas?|membranas?|s[ií]nfisis|zona|articulaci[oó]n|articulaciones|sindesmosis|sutura|bolsa|fibras|banda|cuerda|porci[oó]n|parte)\b", re.I)
PLUR = re.compile(r"^\w+s\b(?<!sínfisis)(?<!sindesmosis)", re.I)
idx = json.load(open(os.path.join(R, "web", "model", "index.json"), encoding="utf-8"))
np_ = os.path.join(R, "web", "content", "names_es.json")
es = json.load(open(np_, encoding="utf-8"))
miss = []
for p in idx["layers"]["ligamentos"]:
    m = re.match(r"^(left|right) (.*)$", p["en"]); side, base = (m.group(1), m.group(2)) if m else ("", p["en"])
    n = EXTRA.get(base.lower()) or ta.get(base.lower())
    if not n: miss.append(base); n = base
    for a, b in FIX: n = re.sub(a, b, n)
    n = n[0].upper() + n[1:]
    if side:
        first = n.split()[0]
        fem = bool(FEM.match(n)); pl = first.lower().endswith("s") and first.lower() not in ("sínfisis", "sindesmosis")
        w = {"left": "izquierd", "right": "derech"}[side] + ("a" if fem else "o") + ("s" if pl else "")
        n = "%s %s" % (n, w) if "(" not in n else re.sub(r"\s*\(", " %s (" % w, n, 1)
    es[p["id"]] = n
json.dump(es, open(np_, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print(len(idx["layers"]["ligamentos"]), "nombres; sin traducción:", sorted(set(miss)))
