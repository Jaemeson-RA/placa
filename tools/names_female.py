"""Nombres en español de la capa "mujer" (HuBMAP) -> web/content/names_es.json"""
import json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ES = {  # base en inglés (sin lado) -> (nombre, género)
    "cervix": ("Cuello uterino", "m"), "external cervical os": ("Orificio cervical externo", "m"),
    "internal cervical os": ("Orificio cervical interno", "m"), "anterior wall of uterus": ("Pared anterior del útero", "f"),
    "posterior wall of uterus": ("Pared posterior del útero", "f"), "lower uterine segment": ("Segmento uterino inferior", "m"),
    "cornua": ("Cuernos uterinos", "m"), "fundus of uterus": ("Fondo del útero", "m"), "body of uterus": ("Cuerpo del útero", "m"),
    "abdominal ostium of uterine tube": ("Orificios abdominales de las trompas uterinas", "m"),
    "ovary": ("Ovario", "m"), "uterine tube infundibulum": ("Infundíbulo de la trompa uterina", "f"),
    "fibria of uterine tube": ("Fimbrias de la trompa uterina", "f"), "isthmus of fallopian tube": ("Istmo de la trompa uterina", "f"),
    "ampulla of uterine tube": ("Ampolla de la trompa uterina", "f"), "vagina": ("Vagina", "f"),
    "cervicovaginal junction": ("Unión cervicovaginal", "f"), "broad ligament": ("Ligamento ancho del útero", "m"),
    "mesovarium": ("Mesoovario", "m"), "mesosalpinx": ("Mesosálpinx", "m"), "ovarian ligament": ("Ligamento propio del ovario", "m"),
    "suspensory ligament of ovary": ("Ligamento suspensorio del ovario", "m"),
    "cardinal ligament of uterus": ("Ligamento cardinal (de Mackenrodt)", "m"), "uterosacral ligament": ("Ligamento uterosacro", "m"),
    "round ligament of uterus": ("Ligamento redondo (del útero)", "m"), "uterine vein": ("Vena uterina", "f"),
    "uterine artery": ("Arteria uterina", "f"), "fundus of urinary bladder base": ("Vejiga urinaria (base)", "f"),
    "trigone of urinary bladder": ("Trígono vesical", "m"), "urinary bladder neck smooth muscle": ("Cuello de la vejiga", "m"),
    "fundus of urinary bladder dome": ("Vejiga urinaria (cúpula)", "f"),
    "suspensory ligaments": ("Ligamentos de Cooper de la mama", "f"),
    "main lactiferous sinuses": ("Senos lactíferos", "mp"), "main lactiferous ducts": ("Conductos galactóforos", "mp"),
    "mammary lobes": ("Lóbulos mamarios", "mp"), "areola": ("Aréola", "f"), "nipple": ("Pezón", "m"),
    "breast fat": ("Tejido adiposo de la mama", "f"),
}
SIDE = {("left", "m"): "izquierdo", ("left", "f"): "izquierda", ("left", "mp"): "izquierdos", ("left", "fp"): "izquierdas",
        ("right", "m"): "derecho", ("right", "f"): "derecha", ("right", "mp"): "derechos", ("right", "fp"): "derechas"}
ix = json.load(open(os.path.join(R, "web", "model", "index.json"), encoding="utf-8"))
p = os.path.join(R, "web", "content", "names_es.json")
names = json.load(open(p, encoding="utf-8"))
for e in ix["layers"]["mujer"]:
    m = re.match(r"(left|right) (.*)", e["en"])
    side, base = (m.group(1), m.group(2)) if m else (None, e["en"])
    es, g = ES[base]
    if side:
        k = es.find(" (")
        es = (es[:k] + " " + SIDE[(side, g)] + es[k:]) if k > 0 else es + " " + SIDE[(side, g)]
    names[e["id"]] = es
json.dump(names, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(ix["layers"]["mujer"]), "nombres;", [names[e["id"]] for e in ix["layers"]["mujer"]][10:20], names["HRA_suspensory_ligaments_L"])
