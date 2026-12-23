"""Fetch N evenly spread single images of TCIA series and write a contact sheet (soft window).

Run: python -I tools/vol_probe_img.py <out_dir> <SeriesInstanceUID>...
"""
import io
import json
import os
import subprocess
import sys

import numpy as np
import pydicom
from PIL import Image

B = "https://services.cancerimagingarchive.net/nbia-api/services/v1/"
N = 6


def get(url):
    return subprocess.run(["curl", "-s", "-f", "-A", "placa-study-app/1.0", url], capture_output=True, check=True).stdout


out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for uid in sys.argv[2:]:
    sops = sorted(x["SOPInstanceUID"] for x in json.loads(get(B + "getSOPInstanceUIDs?SeriesInstanceUID=" + uid + "&format=json")))
    pick = [sops[int(i * (len(sops) - 1) / (N - 1))] for i in range(N)]
    ims = []
    for s in pick:
        ds = pydicom.dcmread(io.BytesIO(get(B + "getSingleImage?SeriesInstanceUID=" + uid + "&SOPInstanceUID=" + s)))
        hu = ds.pixel_array.astype(np.float32) * float(ds.RescaleSlope) + float(ds.RescaleIntercept)
        ims.append((float(ds.ImagePositionPatient[2]), hu))
    ims.sort(key=lambda t: -t[0])
    row = np.concatenate([np.clip((h[::3, ::3] + 160) / 400, 0, 1) for _, h in ims], axis=1)
    Image.fromarray((row * 255).astype(np.uint8)).save(os.path.join(out, uid[-10:] + ".png"))
    print(uid[-10:], len(sops), [round(z) for z, _ in ims])
