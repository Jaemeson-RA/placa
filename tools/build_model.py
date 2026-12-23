"""Convierte las piezas STL de BodyParts3D en capas binarias livianas para la app.

Salida: web/model/<capa>.bin + web/model/index.json
Ejes de salida (three.js): x = izquierda del paciente, y = arriba, z = anterior. Metros, pies en y=0.
Uso: python tools/build_model.py
"""
import csv, json, os, struct, sys, collections
from multiprocessing import Pool
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "model-src", "bp3d", "assets", "BodyParts3D_data")
OUT = os.path.join(ROOT, "web", "model")

BUDGET = {"piel": 46000, "musculos": 330000, "esqueleto": 640000,
          "organos": 95000, "vasos": 64000, "nervioso": 72000}
MIN_TRIS = 360
MIN_LAYER = {"esqueleto": 1600}   # los huesos chicos (carpo, falanges, dientes) conservan su forma
SKIP = {"set of head hairs", "set of pubic hairs", "set of eyebrows"}


def load_tables():
    names = {}
    for r in csv.reader(open(os.path.join(D, "parts_list_e.txt"), encoding="utf-8"), delimiter="\t"):
        if len(r) >= 2:
            names[r[0]] = r[1]
    parents = collections.defaultdict(set)
    for r in csv.reader(open(os.path.join(D, "conventional_part_of.txt"), encoding="utf-8"), delimiter="\t"):
        if len(r) >= 4 and r[0] != "id":
            parents[r[2]].add(r[0])
    return names, parents


def systems(i, names, parents):
    seen = set()
    stack = [i]
    while stack:
        for p in parents.get(stack.pop(), ()):
            if p not in seen:
                seen.add(p)
                stack.append(p)
    return {names.get(x, "") for x in seen if "FMA20394" in parents.get(x, ())}


def classify(name, sy):
    """-> (capa, sistema)"""
    n = name
    has = lambda s: (s + " system") in sy
    if n in ("skin", "ear", "labial part of mouth, nsn"):
        return "piel", "piel"
    if "tooth" in n:
        return "esqueleto", "diente"
    if "gingiva" in n:
        return "organos", "digestivo"
    if has("nervous") or n == "pineal body":
        return "nervioso", "encefalo"
    if has("cardiovascular"):
        if n == "pulmonary artery":
            return "vasos", "vena"       # sangre desoxigenada: se pinta azul
        if n == "pulmonary vein":
            return "vasos", "arteria"
        if "artery" in n or "aorta" in n or "arter" in n:
            return "vasos", "arteria"
        if "vein" in n or "vena" in n or "sinus" in n:
            return "vasos", "vena"
        return "vasos", "corazon"
    if "cartilage" in n:
        return "esqueleto", "cartilago"
    if has("skeletal"):
        if n == "eyeball":
            return "organos", "sentidos"
        if "disk" in n or "disc" in n:
            return "esqueleto", "disco"
        if "ligament" in n or "membrane" in n:
            return "esqueleto", "ligamento"
        return "esqueleto", "hueso"
    if has("muscular"):
        return "musculos", "musculo"
    if has("respiratory"):
        return "organos", "respiratorio"
    if has("alimentary"):
        return "organos", "digestivo"
    if has("urinary"):
        return "organos", "urinario"
    if has("genital"):
        return "organos", "genital"
    if has("endocrine"):
        return "organos", "endocrino"
    if has("lymphoid"):
        return "organos", "linfatico"
    if has("sense organ"):
        return "organos", "sentidos"
    return "organos", "otro"


def work(job):
    pid, target = job
    import trimesh, fast_simplification
    m = trimesh.load(os.path.join(D, "stl", pid + ".stl"), process=True)
    v = np.asarray(m.vertices, dtype=np.float32)
    f = np.asarray(m.faces, dtype=np.uint32)
    n0 = len(f)
    if n0 > target * 1.15:
        v, f = fast_simplification.simplify(v, f, target_count=int(target), agg=7)
        v = np.asarray(v, dtype=np.float32)
        f = np.asarray(f, dtype=np.uint32)
    # quita triángulos degenerados y vértices sueltos
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    f = f[area > 1e-7]
    used = np.unique(f)
    remap = np.full(len(v), -1, dtype=np.int64)
    remap[used] = np.arange(len(used))
    v = v[used]
    f = remap[f].astype(np.uint32)
    # ejes: BP3D (X izq, Y posterior+, Z arriba, mm) -> (x, z, -y) m
    out = np.stack([v[:, 0], v[:, 2], -v[:, 1]], axis=1) / 1000.0
    return pid, n0, out.astype(np.float32), f


def main():
    names, parents = load_tables()
    ids = sorted(f[:-4] for f in os.listdir(os.path.join(D, "stl")) if f.endswith(".stl"))
    parts = []
    for i in ids:
        n = names[i]
        if n in SKIP:
            continue
        layer, sysname = classify(n, systems(i, names, parents))
        tris = (os.path.getsize(os.path.join(D, "stl", i + ".stl")) - 84) // 50
        parts.append({"id": i, "en": n, "layer": layer, "sys": sysname, "tris": tris})

    # reparto del presupuesto por capa
    jobs = []
    for layer, budget in BUDGET.items():
        ps = [p for p in parts if p["layer"] == layer]
        total = sum(p["tris"] for p in ps)
        ratio = budget / max(total, 1)
        mn = MIN_LAYER.get(layer, MIN_TRIS)
        for _ in range(4):  # compensa los mínimos
            est = sum(min(p["tris"], max(mn, p["tris"] * ratio)) for p in ps)
            ratio *= budget / est
        for p in ps:
            p["target"] = int(min(p["tris"], max(mn, p["tris"] * ratio)))
            jobs.append((p["id"], p["target"]))
        print(layer, len(ps), "piezas", total, "->", sum(p["target"] for p in ps))

    jobs.sort(key=lambda j: -next(p["tris"] for p in parts if p["id"] == j[0]))
    res = {}
    with Pool(max(2, (os.cpu_count() or 4) - 2)) as pool:
        for k, (pid, n0, v, f) in enumerate(pool.imap_unordered(work, jobs, chunksize=4)):
            res[pid] = (v, f)
            if k % 100 == 0:
                print("  ", k, "/", len(jobs), flush=True)

    allv = np.concatenate([v for v, _ in res.values()])
    lo, hi = allv.min(0), allv.max(0)
    shift = np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2], dtype=np.float32)
    print("bbox", lo, hi)

    os.makedirs(OUT, exist_ok=True)
    index = {"credit": "BodyParts3D, (c) The Database Center for Life Science, CC BY-SA 2.1 Japan",
             "height": float(hi[1] - lo[1]),
             "shift": [round(float(x), 6) for x in shift], "layers": {}}
    for layer in BUDGET:
        blob = bytearray()
        entries = []
        for p in parts:
            if p["layer"] != layer:
                continue
            v, f = res[p["id"]]
            v = v - shift
            mn, mx = v.min(0), v.max(0)
            size = np.maximum(mx - mn, 1e-6)
            q = np.round((v - mn) / size * 65535).astype("<u2")
            wide = len(v) > 65535
            idx = f.astype("<u4" if wide else "<u2")
            off = len(blob)
            blob += q.tobytes()
            blob += idx.tobytes()
            entries.append({"id": p["id"], "en": p["en"], "s": p["sys"], "o": off,
                            "nv": int(len(v)), "nt": int(len(f)), "w": 1 if wide else 0,
                            "mn": [round(float(x), 5) for x in mn],
                            "sz": [round(float(x), 5) for x in size]})
        with open(os.path.join(OUT, layer + ".bin"), "wb") as fh:
            fh.write(blob)
        index["layers"][layer] = entries
        print(layer, len(entries), "piezas", sum(e["nt"] for e in entries), "tri", round(len(blob) / 1e6, 2), "MB")
    with open(os.path.join(OUT, "index.json"), "w", encoding="utf-8") as fh:
        json.dump(index, fh, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
