"""Probe TCIA series: fetch a few single images and print geometry (no bulk download)."""
import sys, json, io, urllib.request
import pydicom

UA = {"User-Agent": "placa-study-app/1.0"}
B = "https://services.cancerimagingarchive.net/nbia-api/services/v1/"


def get(url):
    import subprocess
    return subprocess.run(["curl", "-s", "-f", "-A", UA["User-Agent"], url], capture_output=True, check=True).stdout


for uid in sys.argv[1:]:
    sops = [x["SOPInstanceUID"] for x in json.loads(get(B + "getSOPInstanceUIDs?SeriesInstanceUID=" + uid + "&format=json"))]
    zs = []
    for s in (sops[0], sops[len(sops) // 2], sops[-1]):
        ds = pydicom.dcmread(io.BytesIO(get(B + "getSingleImage?SeriesInstanceUID=" + uid + "&SOPInstanceUID=" + s)), stop_before_pixels=True)
        zs.append(float(ds.ImagePositionPatient[2]))
    print(uid[-12:], len(sops), "thick", ds.get("SliceThickness"), "px", ds.get("PixelSpacing"), "z samples", zs,
          "kernel", ds.get("ConvolutionKernel"), "contrast", ds.get("ContrastBolusAgent"), "sex/age", ds.get("PatientSex"), ds.get("PatientAge"),
          "desc", ds.get("SeriesDescription"), "pos", ds.get("PatientPosition"))
