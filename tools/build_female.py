"""Capa "mujer" del atlas: órganos femeninos de la HuBMAP CCF 3D Reference Object Library (CC BY 4.0).

Fuente: https://github.com/hubmapconsortium/ccf-3d-reference-object-library  (archivos VH_F_*.glb en model-src/hra/)
    python -I tools/build_female.py
Los órganos pélvicos se alinean con la pelvis del modelo (ajuste afín por eje entre las cajas de la pelvis
femenina HRA y la de BodyParts3D); las mamas se apoyan sobre el pectoral mayor.
OJO: build_model.py reescribe index.json; volver a correr build_joints.py y este script después.
"""
import json, os, re, sys
import numpy as np
import trimesh
import fast_simplification

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(R, "model-src", "hra")
OUT = os.path.join(R, "web", "model")
PELVIC = ["VH_F_Uterus", "VH_F_Ovary_L", "VH_F_Ovary_R", "VH_F_Fallopian_Tube_L", "VH_F_Fallopian_Tube_R",
          "VH_F_Vagina", "VH_F_Ligaments_Uterus_Ovaries", "VH_F_Blood_Vasculature_Uterus", "VH_F_Urinary_Bladder"]
BREAST = ["VH_F_mammary_gland_L", "VH_F_mammary_gland_R"]
SKIP = re.compile(r"uterovesical_pouch|areolar_tubercles|ureteral_orifice")
ORGAN_SCALE = np.array([0.92, 0.95, 0.82])
PELVIC_SHIFT = np.array([0.0, 0.008, -0.015])   # la vejiga queda detrás de la sínfisis, como la del modelo base
BUDGET = {"fat": 5000, "mammary_lobes": 30000, "main_lactiferous_ducts": 14000, "main_lactiferous_sinuses": 4000,
          "suspensory_ligaments": 10000, "areola": 1500, "nipple": 1200, "broad_ligament": 6000}


def load(name):
    sc = trimesh.load(os.path.join(SRC, name + ".glb"), process=False)
    out = []
    for n in sc.graph.nodes_geometry:
        T, g = sc.graph[n]
        m = sc.geometry[g]
        v = trimesh.transformations.transform_points(np.asarray(m.vertices, np.float64), T)
        out.append((re.sub(r"^VH_F_", "", g), v, np.asarray(m.faces, np.uint32)))
    return out


def decode(layer, index, pred):
    buf = open(os.path.join(OUT, layer + ".bin"), "rb").read()
    vs = []
    for e in index["layers"][layer]:
        if pred(e["en"].lower()):
            q = np.frombuffer(buf, "<u2", e["nv"] * 3, e["o"]).reshape(-1, 3) / 65535.0
            vs.append(q * np.array(e["sz"]) + np.array(e["mn"]))
    return np.concatenate(vs)


def system(n):
    if re.search(r"bladder", n): return "urinario"
    if re.search(r"artery", n): return "arteria"
    if re.search(r"vein", n): return "vena"
    if re.search(r"ligament|mesovarium|mesosalpinx", n): return "ligamento"
    if re.search(r"mammary|lactiferous|areola|nipple|fat", n): return "mama"
    return "genital"


def english(n, cx):
    side = ""
    m = re.search(r"_(L|R)$", n)
    if m: side, n = "x", n[:-2]
    m = re.match(r"(left|right)_(.*)", n)
    if m: side, n = "x", m.group(2)
    if side: side = "left " if cx > 0 else "right "   # el lado se decide por la posición (hay rótulos cruzados en la fuente)
    n = n.replace("_", " ")
    if n == "fat": n = "breast fat"
    return side + n


def main():
    ip = os.path.join(OUT, "index.json")
    index = json.load(open(ip, encoding="utf-8"))
    # --- pelvis: ajuste afín por eje (coxales + sacro, sin cóccix)
    hp = np.concatenate([v for n, v, f in load("VH_F_Pelvis") if not re.search(r"coccyx", n)])
    op = decode("esqueleto", index, lambda n: "hip bone" in n or n == "sacrum")
    hlo, hhi, olo, ohi = hp.min(0), hp.max(0), op.min(0), op.max(0)
    sc = (ohi - olo) / (hhi - hlo); of = olo - hlo * sc
    print("pelvis HRA", hlo.round(3), hhi.round(3), "modelo", olo.round(3), ohi.round(3), "escala", sc.round(3))
    core = np.concatenate([v for src in ("VH_F_Uterus", "VH_F_Vagina") for n, v, f in load(src)])
    c0 = (core.min(0) + core.max(0)) / 2
    pel = lambda v: (c0 * sc + of) + PELVIC_SHIFT + (v - c0) * ORGAN_SCALE   # posición por la pelvis, tamaño casi real
    # --- mamas: altura por proporción de la piel, apoyadas en el pectoral mayor
    hs = np.concatenate([v for n, v, f in load("VH_F_skin")])
    ky = index["height"] / (hs[:, 1].max() - hs[:, 1].min()); y0 = hs[:, 1].min()
    xm = (hlo[0] + hhi[0]) / 2                     # plano medio HRA
    glands = {g: load(g) for g in BREAST}
    pec = decode("musculos", index, lambda n: "pectoralis major" in n)
    place = {}
    for g, parts in glands.items():
        allv = np.concatenate([v for n, v, f in parts])
        c = (allv.min(0) + allv.max(0)) / 2
        cx, cy = (c[0] - xm) * ky, (c[1] - y0) * ky
        near = pec[(np.abs(pec[:, 0] - cx) < 0.035) & (np.abs(pec[:, 1] - cy) < 0.04)]
        front = np.percentile(near[:, 2], 90)
        back = np.percentile(allv[:, 2], 4) * ky
        place[g] = front - back - 0.004
        print(g, "centro", round(cx, 3), round(cy, 3), "pectoral z", round(front, 3), "dz", round(place[g], 3))
    dz = min(place.values())
    place = {g: dz for g in place}                 # las dos mamas a la misma profundidad

    def brs(g):
        return lambda v: np.stack([(v[:, 0] - xm) * ky, (v[:, 1] - y0) * ky, v[:, 2] * ky + place[g]], axis=1)

    jobs = [(n, pel(v), f) for src in PELVIC for n, v, f in load(src)]
    jobs += [(n, brs(g)(v), f) for g in BREAST for n, v, f in glands[g]]
    blob = bytearray(); entries = []
    for n, v, f in jobs:
        if SKIP.search(n): continue
        base = re.sub(r"_(L|R)$", "", n)
        target = BUDGET.get(base, 4000)
        v = v.astype(np.float32)
        if len(f) > target * 1.15:
            v, f = fast_simplification.simplify(v, f, target_count=target, agg=7)
            v = np.asarray(v, np.float32); f = np.asarray(f, np.uint32)
        a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        f = f[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-11]
        used = np.unique(f); remap = np.full(len(v), -1, np.int64); remap[used] = np.arange(len(used))
        v = v[used]; f = remap[f]
        mn, mx = v.min(0), v.max(0); size = np.maximum(mx - mn, 1e-6)
        q = np.round((v - mn) / size * 65535).astype("<u2")
        wide = len(v) > 65535
        off = len(blob); blob += q.tobytes(); blob += f.astype("<u4" if wide else "<u2").tobytes()
        en = english(n, float(mn[0] + mx[0]) / 2)
        entries.append({"id": "HRA_" + re.sub(r"^(left|right)_|_(L|R)$", "", n) + ("_L" if en.startswith("left ") else "_R" if en.startswith("right ") else ""), "en": en, "s": system(n), "o": off, "nv": int(len(v)), "nt": int(len(f)),
                        "w": 1 if wide else 0, "mn": [round(float(x), 5) for x in mn], "sz": [round(float(x), 5) for x in size]})
    assert len({e["id"] for e in entries}) == len(entries)
    open(os.path.join(OUT, "mujer.bin"), "wb").write(blob)
    index["layers"]["mujer"] = entries
    if "HuBMAP" not in index["credit"]:
        index["credit"] += ". Órganos femeninos: HuBMAP CCF 3D Reference Object Library, CC BY 4.0"
    json.dump(index, open(ip, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    for e in entries: print(e["id"], "|", e["en"], "|", e["s"], e["nt"], [round(a, 3) for a in e["mn"]], [round(a + b, 3) for a, b in zip(e["mn"], e["sz"])])
    print("mujer", len(entries), "piezas", sum(e["nt"] for e in entries), "tri", round(len(blob) / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
