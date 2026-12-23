# -*- coding: utf-8 -*-
"""Telecharge les images retenues (selection.json) depuis Wikimedia Commons, les convertit en
JPEG (q82, plus grand cote <= 1400 px) dans web/img/ et ecrit web/content/images.json.
Relancable : les originaux sont caches dans tools/_tmp/orig/.
Usage : python fetch_images.py [--only id1,id2] [--sheets]
"""
import json, os, sys, time, hashlib, argparse
from PIL import Image, ImageDraw
import commons as C
sys.stdout.reconfigure(encoding="utf-8")
Image.MAX_IMAGE_PIXELS = 200_000_000
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = os.path.join(ROOT, "web", "img")
OUT = os.path.join(ROOT, "web", "content", "images.json")
TMP = os.path.join(HERE, "_tmp")
ORIG = os.path.join(TMP, "orig")
PREV = os.path.join(TMP, "prev")
MAXSIDE, QUALITY = 1400, 82

def clean_author(a):
    """Nettoie le credit auteur renvoye par Commons (texte de modele en trop)."""
    import re
    a = re.sub(r"\s+", " ", a or "").strip()
    if a.startswith("Mikael Häggström"): return "Mikael Häggström, M.D."
    m = re.search(r"No machine-readable author provided\. (.+?) assumed", a)
    if m: return m.group(1)
    return re.sub(r"\s*\(talk\)$", "", a)

def download(url, dest):
    """True si le fichier est disponible. Respecte Retry-After ; abandonne (False) apres plusieurs essais."""
    if os.path.exists(dest) and os.path.getsize(dest) > 0: return True
    for attempt in range(5):
        r = C.S.get(url, timeout=120)
        if r.status_code == 200:
            open(dest, "wb").write(r.content); time.sleep(4); return True
        try: wait = int(r.headers.get("Retry-After", 0))
        except ValueError: wait = 0
        print("  [http]", r.status_code, wait, url[-40:], file=sys.stderr, flush=True)
        if r.status_code == 404: return False
        time.sleep(min(max(wait, 20 * (attempt + 1)), 90))
    return False

STEPS = [1920, 1280, 960, 500, 330, 250]
def thumb_url(m):
    """Vignette a une largeur standard Wikimedia (les originaux sont limites en debit pour les clients generiques)."""
    url = m["url"].split("?")[0]
    step = next((x for x in STEPS if x < m["w"]), None)
    if step is None: return url, m["w"]
    name = url.rsplit("/", 1)[1]
    return url.replace("/commons/", "/commons/thumb/", 1) + f"/{step}px-{name}", step

def to_jpeg(src, dest, crop=None):
    im = Image.open(src)
    try: im.seek(0)
    except Exception: pass
    if im.mode in ("I;16", "I;16B", "I;16L", "I", "F"):
        import numpy as np
        a = np.asarray(im).astype("float64"); lo, hi = a.min(), a.max()
        im = Image.fromarray(((a - lo) / max(hi - lo, 1) * 255).astype("uint8"), "L")
    elif im.mode in ("RGBA", "LA", "P"):
        rgba = im.convert("RGBA"); bg = Image.new("RGB", rgba.size, (0, 0, 0)); bg.paste(rgba, mask=rgba.split()[3]); im = bg
    elif im.mode not in ("L", "RGB"):
        im = im.convert("RGB")
    if im.mode == "RGB":
        r, g, b = im.split()
        if r.tobytes() == g.tobytes() == b.tobytes(): im = r  # vrai niveaux de gris
    if crop: im = im.crop(crop)
    if max(im.size) > MAXSIDE:
        k = MAXSIDE / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(dest, "JPEG", quality=QUALITY, optimize=True)
    return im.size

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); ap.add_argument("--sheets", action="store_true")
    a = ap.parse_args()
    for d in (IMG, ORIG, PREV, os.path.dirname(OUT)): os.makedirs(d, exist_ok=True)
    sel = json.load(open(os.path.join(HERE, "selection.json"), encoding="utf-8"))
    only = set(a.only.split(",")) if a.only else None
    metac = os.path.join(TMP, "meta.json")
    meta = json.load(open(metac, encoding="utf-8")) if os.path.exists(metac) else {}
    cc = os.path.join(TMP, "cands.json")
    if os.path.exists(cc):
        for v in json.load(open(cc, encoding="utf-8")).values():
            for it in v: meta.setdefault(it["title"][5:], it)
    need = [s["title"] for s in sel if s["title"] not in meta]
    if need:
        for it in C.titles(["File:" + t for t in need]): meta[it["title"][5:]] = it
        json.dump(meta, open(metac, "w", encoding="utf-8"), ensure_ascii=False)
    out, done = [], []
    for s in sel:
        m = meta.get(s["title"])
        if not m: print("!! introuvable:", s["id"], s["title"]); continue
        if not C.license_ok(m["license"]): print("!! licence refusee:", s["id"], m["license"]); continue
        url, step = thumb_url(m)
        ext = os.path.splitext(url)[1].lower() or ".jpg"
        orig = os.path.join(ORIG, hashlib.md5(s["title"].encode("utf-8")).hexdigest()[:12] + f"_{step}" + ext)
        dest = os.path.join(IMG, s["id"] + ".jpg")
        if not only or s["id"] in only or not os.path.exists(dest):
            if not download(url, orig): print("!! non telecharge:", s["id"], flush=True); continue
            to_jpeg(orig, dest, s.get("crop"))
            im = Image.open(dest); im.thumbnail((700, 700)); im.save(os.path.join(PREV, s["id"] + ".jpg"), quality=80)
            done.append(s["id"])
        w, h = Image.open(dest).size
        out.append({"id": s["id"], "file": "img/" + s["id"] + ".jpg", "w": w, "h": h,
            "modality": s["modality"], "region": s["region"], "normal": s["normal"], "finding": s["finding"],
            "annotated": s["annotated"], "title": m["title"], "author": clean_author(s.get("author") or m["author"]),
            "license": m["license"], "licenseUrl": s.get("licenseUrl") or m["licenseUrl"], "source": m["page"]})
    json.dump({"images": out}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out), "entrees ; traitees:", len(done))
    if a.sheets and done:
        for i in range(0, len(done), 4):
            sheet = Image.new("RGB", (800, 800), (40, 40, 60)); dr = ImageDraw.Draw(sheet)
            for j, id_ in enumerate(done[i:i+4]):
                im = Image.open(os.path.join(PREV, id_ + ".jpg")).convert("RGB"); im.thumbnail((396, 380))
                x, y = (j % 2) * 400 + 2, (j // 2) * 400 + 18
                sheet.paste(im, (x, y)); dr.text((x, y - 14), id_, fill=(255, 255, 0))
            p = os.path.join(TMP, f"sheet_{i//4:02d}.jpg"); sheet.save(p, quality=80); print(p)
if __name__ == "__main__":
    main()
