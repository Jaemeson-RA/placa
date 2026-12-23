"""Build web/vol/*.vol + index.json from the sources in vol-src/.

Run:  python -I tools/build_volumes.py
Output array order [z][y][x]:  x+ = patient Right->Left, y+ = Anterior->Posterior, z+ = Inferior->Superior.
File format: gzip(level 9) of int16 LE, z,y,x order, each x-row delta-encoded (first voxel raw).
"""
import gzip
import json
import os
import sys

import numpy as np
import nibabel as nib
import pydicom
from nibabel.orientations import axcodes2ornt, io_orientation, ornt_transform, apply_orientation, aff2axcodes
from scipy import ndimage as ndi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "vol-src")
OUT = os.path.join(ROOT, "web", "vol")
MAX_XY, MAX_Z, MAX_BYTES = 256, 180, 8 * 1024 * 1024

VOLUMES = [
    dict(id="tc-torax", kind="dicom", path="tc-torax", modality="tc", title="TC de tórax",
         desc="Tomografía de tórax sin contraste endovenoso, cortes finos: se ven pulmones, mediastino, corazón, caja torácica y el abdomen superior.",
         credit="LIDC-IDRI (caso LIDC-IDRI-0036), The Cancer Imaging Archive",
         license="CC BY 3.0",
         source="https://www.cancerimagingarchive.net/collection/lidc-idri/",
         citation="Armato III, S. G., McLennan, G., Bidaut, L., et al. (2015). Data From LIDC-IDRI [Data set]. The Cancer Imaging Archive. https://doi.org/10.7937/K9/TCIA.2015.LO9QL9SX"),
    dict(id="tc-abdomen", kind="dicom", path="tc-abdomen-ln021", modality="tc", title="TC de abdomen y pelvis",
         desc="Tomografía de abdomen y pelvis con contraste endovenoso (bases pulmonares incluidas): se ven hígado, bazo, páncreas, riñones, aorta, asas intestinales, vejiga, columna y pelvis ósea.",
         credit="CT Lymph Nodes (caso ABD_LYMPH_021), NIH Clinical Center / The Cancer Imaging Archive",
         license="CC BY 3.0",
         source="https://www.cancerimagingarchive.net/collection/ct-lymph-nodes/",
         citation="Roth, H., Lu, L., Seff, A., Cherry, K. M., Hoffman, J., Wang, S., Liu, J., Turkbey, E., & Summers, R. M. (2015). A new 2.5 D representation for lymph node detection in CT [Data set]. The Cancer Imaging Archive. https://doi.org/10.7937/K9/TCIA.2015.AQIIDCNM"),
    dict(id="rm-cerebro-t1", kind="nifti", path=os.path.join("rm-cerebro-t1", "T1w.nii.gz"), modality="rm", title="RM de cerebro T1",
         desc="Resonancia de cerebro ponderada en T1 (MPRAGE 3D, 3 T, sin contraste) de un voluntario sano: sustancia gris más oscura que la blanca y líquido cefalorraquídeo negro.",
         credit="BOLD5000 (sub-CSI1), Chang et al., OpenNeuro ds001499",
         license="CC0",
         source="https://openneuro.org/datasets/ds001499",
         citation="Chang, N., Pyles, J. A., Marcus, A., Gupta, A., Tarr, M. J., & Aminoff, E. M. (2019). BOLD5000, a public fMRI dataset while viewing 5000 visual images. Scientific Data, 6, 49. OpenNeuro ds001499, doi:10.18112/openneuro.ds001499.v1.3.1"),
    dict(id="rm-cerebro-t2", kind="nifti", path=os.path.join("rm-cerebro-t2", "T2w.nii.gz"), modality="rm", title="RM de cerebro T2",
         desc="Resonancia de cerebro ponderada en T2 (SPACE 3D, 3 T) del mismo voluntario sano: el líquido cefalorraquídeo se ve brillante y la sustancia blanca más oscura que la gris.",
         credit="BOLD5000 (sub-CSI1), Chang et al., OpenNeuro ds001499",
         license="CC0",
         source="https://openneuro.org/datasets/ds001499",
         citation="Chang, N., Pyles, J. A., Marcus, A., Gupta, A., Tarr, M. J., & Aminoff, E. M. (2019). BOLD5000, a public fMRI dataset while viewing 5000 visual images. Scientific Data, 6, 49. OpenNeuro ds001499, doi:10.18112/openneuro.ds001499.v1.3.1"),
]


def load_dicom(folder):
    """Return (array indexed [i=col][j=row][k=slice], RAS affine)."""
    items = []
    for name in sorted(os.listdir(folder)):
        if not name.lower().endswith(".dcm"):
            continue
        ds = pydicom.dcmread(os.path.join(folder, name))
        if "ImagePositionPatient" not in ds:
            continue
        items.append(ds)
    iop = np.array(items[0].ImageOrientationPatient, float)
    rowdir, coldir = iop[:3], iop[3:]          # direction of increasing column index / row index
    normal = np.cross(rowdir, coldir)
    items.sort(key=lambda d: float(np.dot(normal, np.array(d.ImagePositionPatient, float))))
    pos = np.array([np.array(d.ImagePositionPatient, float) for d in items])
    steps = np.diff(pos @ normal)
    if len(steps) and (steps.max() - steps.min()) > 0.05:
        print("   WARNING non-uniform slice spacing", steps.min(), steps.max())
    ps = [float(v) for v in items[0].PixelSpacing]   # [row spacing, col spacing]
    data = np.stack([d.pixel_array.astype(np.float32) * float(getattr(d, "RescaleSlope", 1)) + float(getattr(d, "RescaleIntercept", 0)) for d in items])
    arr = data.transpose(2, 1, 0)                    # [col][row][slice]
    aff = np.eye(4)
    aff[:3, 0] = rowdir * ps[1]
    aff[:3, 1] = coldir * ps[0]
    aff[:3, 2] = (pos[-1] - pos[0]) / (len(items) - 1)
    aff[:3, 3] = pos[0]
    aff[:2, :] *= -1                                 # DICOM LPS -> RAS
    print("   dicom: %d slices, IOP %s, px %s, dz %.3f" % (len(items), iop.tolist(), ps, np.linalg.norm(aff[:3, 2])))
    return arr, aff


def to_zyx(arr, aff):
    """Reorient to axis codes (L,P,S) then return [z][y][x] and spacing (sx,sy,sz)."""
    print("   source axcodes:", aff2axcodes(aff))
    tr = ornt_transform(io_orientation(aff), axcodes2ornt(("L", "P", "S")))
    out = apply_orientation(arr, tr)
    new_aff = aff @ nib.orientations.inv_ornt_aff(tr, arr.shape)
    codes = aff2axcodes(new_aff)
    assert codes == ("L", "P", "S"), codes
    sp = np.sqrt((new_aff[:3, :3] ** 2).sum(axis=0))
    cos = [abs(new_aff[i, i]) / sp[i] for i in range(3)]
    print("   reoriented axcodes:", codes, "spacing", np.round(sp, 4).tolist(), "axis cosines", np.round(cos, 4).tolist())
    return np.ascontiguousarray(out.transpose(2, 1, 0)), (float(sp[0]), float(sp[1]), float(sp[2]))


def largest(mask):
    lab, n = ndi.label(mask)
    if n == 0:
        return mask
    sizes = ndi.sum(mask, lab, range(1, n + 1))
    return lab == (1 + int(np.argmax(sizes)))


def body_mask(vol, thr, open_it):
    """Patient mask: threshold, 2D opening (detaches table), largest 3D component, per-slice hole fill."""
    m = vol > thr
    st = ndi.generate_binary_structure(2, 1)[None]
    if open_it:
        m = ndi.binary_opening(m, structure=st, iterations=open_it)
    m = largest(m)
    if open_it:
        m = ndi.binary_dilation(m, structure=st, iterations=open_it + 1)
    for z in range(m.shape[0]):
        m[z] = ndi.binary_fill_holes(m[z])
    return m


def resample(vol, sp, new_sp):
    """Linear resample [z][y][x] from spacing sp=(sx,sy,sz) to new_sp, Gaussian anti-alias when shrinking."""
    f = (new_sp[2] / sp[2], new_sp[1] / sp[1], new_sp[0] / sp[0])     # shrink factor per array axis
    sig = [0.5 * np.sqrt(max(k * k - 1.0, 0.0)) for k in f]
    v = ndi.gaussian_filter(vol, sig, mode="nearest") if max(sig) > 0 else vol
    shape = [max(1, int(round(n / k))) for n, k in zip(vol.shape, f)]
    # sample at voxel centres of the new grid
    coords = [(np.arange(n) + 0.5) * k - 0.5 for n, k in zip(shape, f)]
    grid = np.meshgrid(*coords, indexing="ij")
    return ndi.map_coordinates(v, grid, order=1, mode="nearest").astype(np.float32)


def bbox(mask, margin):
    out = []
    for ax in range(3):
        other = tuple(a for a in range(3) if a != ax)
        idx = np.where(mask.any(axis=other))[0]
        out.append(slice(max(0, idx[0] - margin), min(mask.shape[ax], idx[-1] + 1 + margin)))
    return tuple(out)


def encode(vol16):
    d = vol16.astype("<i2").copy()
    d[..., 1:] = vol16[..., 1:] - vol16[..., :-1]      # int16 wrap-around arithmetic
    return gzip.compress(d.tobytes(), 9)


def process(spec):
    print("==", spec["id"])
    src = os.path.join(SRC, spec["path"])
    if spec["kind"] == "dicom":
        arr, aff = load_dicom(src)
    else:
        img = nib.load(src)
        arr, aff = np.asarray(img.dataobj, dtype=np.float32), img.affine
        if arr.ndim > 3:
            arr = arr[..., 0]
    vol, sp = to_zyx(arr, aff)
    ct = spec["modality"] == "tc"
    print("   full shape zyx", vol.shape)

    # rough crop to the patient at full resolution (mask computed on a 2x decimated copy)
    thr = -400.0 if ct else 0.12 * float(np.percentile(vol, 99.5))
    small = vol[::2, ::2, ::2]
    m = body_mask(small, thr, 3 if ct else 1)
    bb = bbox(m, 3)
    bb = tuple(slice(s.start * 2, min(n, s.stop * 2)) for s, n in zip(bb, vol.shape))
    if ct:
        bb = (slice(0, vol.shape[0]),) + bb[1:]            # keep the whole scanned length
    vol = vol[bb]
    print("   cropped shape zyx", vol.shape)

    scale = 1.0
    while True:
        ext = [vol.shape[2] * sp[0], vol.shape[1] * sp[1], vol.shape[0] * sp[2]]   # mm x,y,z
        sxy = max(sp[0], sp[1], max(ext[0], ext[1]) / (MAX_XY * scale))
        sz = max(sp[2], ext[2] / (MAX_Z * scale))
        new_sp = (sxy, sxy, sz)
        out = resample(vol, sp, new_sp)
        if ct:
            mask = body_mask(out, -400.0, 2)
            out = np.where(mask, out, -1024.0)             # removes table + air noise
            out = np.clip(np.rint(out), -1024, 3071)
            c = bbox(mask, 2)
            out = out[(slice(None),) + c[1:]]
        else:
            p = float(np.percentile(out, 99.5))
            out = out * (3500.0 / p)
            mask = body_mask(out, 0.10 * 3500.0, 1)
            mask = ndi.binary_dilation(mask, iterations=2)
            out = np.where(mask, out, 0.0)
            out = np.clip(np.rint(out), 0, 4095)
            out = out[bbox(mask, 2)]
        out = np.ascontiguousarray(out.astype("<i2"))
        blob = encode(out)
        print("   scale %.2f -> dims xyz %s spacing %s bytes %d" % (scale, out.shape[::-1], np.round(new_sp, 3).tolist(), len(blob)))
        if len(blob) <= MAX_BYTES:
            break
        scale *= 0.92
    fn = spec["id"] + ".vol"
    with open(os.path.join(OUT, fn), "wb") as f:
        f.write(blob)
    return dict(id=spec["id"], title=spec["title"], modality=spec["modality"], desc=spec["desc"],
                dims=[int(out.shape[2]), int(out.shape[1]), int(out.shape[0])],
                spacing=[round(float(s), 3) for s in new_sp], file=fn, bytes=len(blob),
                range=[int(out.min()), int(out.max())], credit=spec["credit"], license=spec["license"],
                source=spec["source"], citation=spec["citation"])


def main():
    os.makedirs(OUT, exist_ok=True)
    only = set(sys.argv[1:])
    idx_path = os.path.join(OUT, "index.json")
    prev = {}
    if only and os.path.exists(idx_path):
        prev = {v["id"]: v for v in json.load(open(idx_path, encoding="utf-8"))["volumes"]}
    vols = []
    for spec in VOLUMES:
        if only and spec["id"] not in only:
            if spec["id"] in prev:
                vols.append(prev[spec["id"]])
            continue
        vols.append(process(spec))
    with open(idx_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"volumes": vols}, f, ensure_ascii=False, indent=1)
    print("index.json written with", [v["id"] for v in vols])


if __name__ == "__main__":
    main()
