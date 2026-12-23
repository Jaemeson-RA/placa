"""Capa "ligamentos" del atlas a partir de Z-Anatomy (CC BY-SA 4.0).

1. Exportar desde Blender:  blender -b --disable-autoexec Startup.blend --python tools/za_export.py -- model-src/zanatomy/export
2. python tools/build_joints.py
Alinea las mallas con el modelo BodyParts3D ya convertido (web/model/index.json) usando las cajas de
los huesos comunes, simplifica y escribe web/model/ligamentos.bin + la capa en index.json.
OJO: build_model.py reescribe index.json; hay que volver a correr este script después.
"""
import json, os, re, sys
import numpy as np
import fast_simplification

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(R, "model-src", "zanatomy", "export")
OUT = os.path.join(R, "web", "model")
BUDGET = 175000
MIN_TRIS = 160
SKIP = re.compile(r"\.g$|^Triradiate cartilage", re.I)
ORD = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth"]
REG = {"C": "cervical", "T": "thoracic", "L": "lumbar"}


def bone_key(n):
    side = ""
    if n.endswith(".l"): side, n = "left ", n[:-2]
    elif n.endswith(".r"): side, n = "right ", n[:-2]
    m = re.match(r"Vertebra ([CTL])(\d+)$", n)
    if m:
        return ["%s %s vertebra" % (ORD[int(m.group(2)) - 1], REG[m.group(1)])]
    n = re.sub(r"\s*\(.*?\)", "", n).lower().strip()
    return [side + n, side + n.replace(" bone", ""), side + n + " bone"]


def system(name):
    n = name.lower()
    if "intervertebral disc" in n: return "disco"
    if re.search(r"menisc|labrum|disc|cartilage|symphysis", n): return "cartilago"
    return "ligamento"


def main():
    d = json.load(open(os.path.join(EXP, "joints.json"), encoding="utf-8"))
    raw = open(os.path.join(EXP, "joints.bin"), "rb").read()
    ip = os.path.join(OUT, "index.json")
    index = json.load(open(ip, encoding="utf-8"))
    ours = {}
    for p in index["layers"]["esqueleto"]:
        mn = np.array(p["mn"]); ours[p["en"].lower()] = (mn, mn + np.array(p["sz"]))

    conv = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], axis=1)  # ZA (x, y post, z arriba) -> (x, y arriba, z ant)
    A, B, names = [], [], []
    for n, (lo, hi) in d["bones"].items():
        k = next((x for x in bone_key(n) if x in ours), None)
        if not k: continue
        c = conv(np.array([lo, hi])); zlo, zhi = c.min(0), c.max(0)
        A.append([zlo, zhi]); B.append(list(ours[k])); names.append(n)
    A, B = np.array(A), np.array(B)
    sc, of = np.zeros(3), np.zeros(3)
    for i in range(3):
        sc[i], of[i] = np.polyfit(A[:, :, i].ravel(), B[:, :, i].ravel(), 1)
    res = B - (A * sc + of)                       # residuo por hueso (lo, hi)
    ok = np.abs(res).max(axis=(1, 2)) < 0.008     # descarta huesos definidos distinto (sacro, esternón)
    cen = (A[ok].mean(1) * sc + of)               # centros ya alineados
    half = (A[ok, 1] - A[ok, 0]) * sc / 2
    corr = res[ok].mean(1)                        # corrección local = traslación media del hueso
    print("huesos comunes", len(names), "usados", int(ok.sum()), "escala", sc.round(4), "rms mm", (1000 * res[ok].std()).round(2))

    def align(v):
        p = conv(v) * sc + of
        out = np.empty_like(p)
        for s in range(0, len(p), 4000):
            q = p[s:s + 4000]
            dist = np.linalg.norm(np.maximum(np.abs(q[:, None, :] - cen[None]) - half[None], 0), axis=2)  # punto-caja
            nn = np.argsort(dist, axis=1)[:, :3]
            w = 1.0 / (np.take_along_axis(dist, nn, 1) + 0.004) ** 2
            w /= w.sum(1, keepdims=True)
            out[s:s + 4000] = q + (corr[nn] * w[:, :, None]).sum(1)
        return out

    parts = [m for m in d["joints"] if not SKIP.search(m["name"])]
    total = sum(m["nt"] for m in parts)
    ratio = BUDGET / total
    for _ in range(4):
        est = sum(min(m["nt"], max(MIN_TRIS, m["nt"] * ratio)) for m in parts)
        ratio *= BUDGET / est
    blob = bytearray(); entries = []
    for m in parts:
        v = np.frombuffer(raw, "<f4", 3 * m["nv"], m["o"]).reshape(-1, 3).astype(np.float64)
        f = np.frombuffer(raw, "<u4", 3 * m["nt"], m["o"] + 12 * m["nv"]).reshape(-1, 3)
        v = align(v).astype(np.float32)
        target = int(min(m["nt"], max(MIN_TRIS, m["nt"] * ratio)))
        if m["nt"] > target * 1.15:
            v, f = fast_simplification.simplify(v, f.astype(np.uint32), target_count=target, agg=7)
            v = np.asarray(v, np.float32); f = np.asarray(f, np.uint32)
        a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        f = f[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-10]
        if not len(f): continue
        used = np.unique(f); remap = np.full(len(v), -1, np.int64); remap[used] = np.arange(len(used))
        v = v[used]; f = remap[f]
        mn, mx = v.min(0), v.max(0); size = np.maximum(mx - mn, 1e-6)
        q = np.round((v - mn) / size * 65535).astype("<u2")
        wide = len(v) > 65535
        off = len(blob); blob += q.tobytes(); blob += f.astype("<u4" if wide else "<u2").tobytes()
        name = m["name"]; side = ""
        if name.endswith(".l"): side, name = "left ", name[:-2]
        elif name.endswith(".r"): side, name = "right ", name[:-2]
        en = side + name[0].lower() + name[1:]
        entries.append({"id": "ZA_" + re.sub(r"[^A-Za-z0-9]+", "_", m["name"]).strip("_"), "en": en, "s": system(name),
                        "o": off, "nv": int(len(v)), "nt": int(len(f)), "w": 1 if wide else 0,
                        "mn": [round(float(x), 5) for x in mn], "sz": [round(float(x), 5) for x in size]})
    assert len({e["id"] for e in entries}) == len(entries)
    open(os.path.join(OUT, "ligamentos.bin"), "wb").write(blob)
    index["layers"]["ligamentos"] = entries
    index["credit"] = ("BodyParts3D, (c) The Database Center for Life Science, CC BY-SA 2.1 Japan. "
                       "Ligamentos y articulaciones: Z-Anatomy, CC BY-SA 4.0"
                       + (". Órganos femeninos: HuBMAP CCF 3D Reference Object Library, CC BY 4.0" if "mujer" in index["layers"] else ""))
    json.dump(index, open(ip, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("ligamentos", len(entries), "piezas", sum(e["nt"] for e in entries), "tri", round(len(blob) / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
