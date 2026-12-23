"""Re-read web/vol/*.vol (gunzip + cumulative deltas), check dims/ranges, write preview PNGs.

Run:  python -I tools/verify_volumes.py <png_out_dir>
"""
import gzip
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOL = os.path.join(ROOT, "web", "vol")
out_dir = sys.argv[1]
os.makedirs(out_dir, exist_ok=True)


def win(a, c, w):
    return (np.clip((a - (c - w / 2)) / w, 0, 1) * 255).astype(np.uint8)


def panel(v, sp, c, w, frac=(0.5, 0.5, 0.5)):
    nz, ny, nx = v.shape
    ax = v[int(nz * frac[0])]                       # rows y (ant->post), cols x (R->L)
    co = v[::-1, int(ny * frac[1]), :]              # rows sup->inf, cols x
    sa = v[::-1, :, int(nx * frac[2])]              # rows sup->inf, cols y (ant->post)
    ims = []
    for a, (sw, sh) in ((ax, (sp[0], sp[1])), (co, (sp[0], sp[2])), (sa, (sp[1], sp[2]))):
        im = Image.fromarray(win(a.astype(np.float32), c, w))
        im = im.resize((max(1, int(a.shape[1] * sw / sp[0])), max(1, int(a.shape[0] * sh / sp[0]))), Image.BILINEAR)
        ims.append(im)
    W, H = sum(i.width for i in ims), max(i.height for i in ims)
    canvas = Image.new("L", (W, H), 0)
    x = 0
    for i in ims:
        canvas.paste(i, (x, 0))
        x += i.width
    k = min(1.0, 600.0 / max(W, H))
    return canvas.resize((int(W * k), int(H * k)), Image.LANCZOS)


raw = open(os.path.join(VOL, "index.json"), "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf"), "BOM present"
idx = json.loads(raw.decode("utf-8"))
ok = True
for e in idx["volumes"]:
    path = os.path.join(VOL, e["file"])
    size = os.path.getsize(path)
    nx, ny, nz = e["dims"]
    d = np.frombuffer(gzip.decompress(open(path, "rb").read()), dtype="<i2")
    good = d.size == nx * ny * nz and size == e["bytes"]
    v = np.cumsum(d.reshape(nz, ny, nx), axis=2, dtype=np.int16)
    lo, hi = int(v.min()), int(v.max())
    lim = (-1024, 3071) if e["modality"] == "tc" else (0, 4095)
    good = good and [lo, hi] == e["range"] and lo >= lim[0] and hi <= lim[1] and nx <= 256 and ny <= 256 and nz <= 185
    ok = ok and good
    print(e["id"], "dims", e["dims"], "spacing", e["spacing"], "bytes", size, "range", lo, hi,
          "p99.5", float(np.percentile(v, 99.5)), "OK" if good else "FAIL")
    fracs = [(0.5, 0.5, 0.5)] + [tuple(float(x) for x in a.split(",")) for a in sys.argv[2:]]
    for n, fr in enumerate(fracs):
        tag = "" if n == 0 else "_%d" % n
        if e["modality"] == "tc":
            panel(v, e["spacing"], 40, 400, fr).save(os.path.join(out_dir, e["id"] + tag + "_soft.png"))
            panel(v, e["spacing"], -600, 1500, fr).save(os.path.join(out_dir, e["id"] + tag + "_lung.png"))
        else:
            panel(v, e["spacing"], 1750, 3500, fr).save(os.path.join(out_dir, e["id"] + tag + ".png"))
print("ALL OK" if ok else "SOME FAILED")
