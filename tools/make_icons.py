"""Genera los iconos de la app (placa radiográfica estilizada)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
BG, FG = (11, 15, 20), (76, 196, 216)


def draw(size, pad_ratio):
    s = size * 4
    im = Image.new("RGB", (s, s), BG)
    d = ImageDraw.Draw(im)
    p = int(s * pad_ratio)
    w = s - 2 * p
    lw = max(2, int(w * 0.07))
    # marco de la placa
    d.rounded_rectangle([p, p, p + w, p + w], radius=int(w * 0.16), outline=FG, width=lw)
    # columna y costillas
    cx = s // 2
    d.line([cx, p + w * 0.2, cx, p + w * 0.8], fill=FG, width=lw)
    for i, half in enumerate((0.20, 0.26, 0.22)):
        y = p + w * (0.34 + i * 0.16)
        d.arc([cx - w * half, y - w * 0.10, cx + w * half, y + w * 0.10], 180, 360, fill=FG, width=lw)
    return im.resize((size, size), Image.LANCZOS)


for size, pad in ((180, 0.2), (192, 0.2), (512, 0.22)):
    draw(size, pad).save(out / f"icon-{size}.png")

(out / "icon.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0b0f14"/>'
    '<g fill="none" stroke="#4cc4d8" stroke-width="3" stroke-linecap="round">'
    '<rect x="13" y="13" width="38" height="38" rx="7"/><path d="M32 21v22"/>'
    '<path d="M24.5 27a7.5 4 0 0 1 15 0M22 33a10 4 0 0 1 20 0M23.5 39a8.5 4 0 0 1 17 0"/></g></svg>',
    encoding="utf-8",
)
print("ok")
