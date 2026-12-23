# -*- coding: utf-8 -*-
"""Planches-contact de controle (4 images / planche 800x800) depuis _tmp/prev. Usage: sheets.py id1 id2 ... | --new"""
import os, sys, json
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); TMP = os.path.join(HERE, "_tmp"); PREV = os.path.join(TMP, "prev")
seenf = os.path.join(TMP, "reviewed.json")
seen = json.load(open(seenf)) if os.path.exists(seenf) else []
ids = sys.argv[1:]
if ids == ["--new"]: ids = sorted(f[:-4] for f in os.listdir(PREV) if f[:-4] not in seen)
n0 = len([f for f in os.listdir(TMP) if f.startswith("sheet_")])
for i in range(0, len(ids), 4):
    sheet = Image.new("RGB", (800, 800), (40, 40, 70)); dr = ImageDraw.Draw(sheet)
    for j, id_ in enumerate(ids[i:i+4]):
        im = Image.open(os.path.join(PREV, id_ + ".jpg")).convert("RGB"); im.thumbnail((396, 380))
        x, y = (j % 2) * 400 + 2, (j // 2) * 400 + 18
        sheet.paste(im, (x, y)); dr.text((x, y - 14), id_, fill=(255, 255, 0))
    p = os.path.join(TMP, f"sheet_{n0 + i//4:02d}.jpg"); sheet.save(p, quality=82); print(p, ids[i:i+4])
json.dump(sorted(set(seen) | set(ids)), open(seenf, "w"))
