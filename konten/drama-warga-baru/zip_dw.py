#!/usr/bin/env python3
"""Zip hasil capture Drama Warga Baru SAJA (frames_dw + meta_dw + events_dw.json)
untuk ditarik ke sandbox. Folder ep8cap berisi sisa produksi lama — jangan ikutkan.
Pakai: python.exe zip_dw.py"""
import glob, os, zipfile

BASE = r"C:\Users\alienware\ep8cap"
out = os.path.join(BASE, "dw_only.zip")
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
    for f in sorted(glob.glob(os.path.join(BASE, "frames_dw", "*.jpg"))):
        z.write(f, "frames_aw/" + os.path.basename(f))
        n += 1
    for f in sorted(glob.glob(os.path.join(BASE, "meta_dw", "*.json"))):
        z.write(f, "meta_aw/" + os.path.basename(f))
    p = os.path.join(BASE, "events_dw.json")
    if os.path.exists(p):
        z.write(p, "events_dw.json")
print("zip selesai:", out, os.path.getsize(out), "bytes,", n, "frame")
