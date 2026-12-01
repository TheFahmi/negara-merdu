#!/usr/bin/env python3
"""Zip frame capture Ep8 SAJA (prefix segmen s1/a1/b1/t1/m1/p1) + meta/poslog.
Folder frames di ep8cap berisi sisa frame produksi lama — jangan ikutkan.
Pakai: python.exe zip_aw8b.py"""
import glob, os, zipfile

BASE = r"C:\Users\alienware\ep8cap"
out = os.path.join(BASE, "ep8_only.zip")
PREFIX = ("s1_", "a1_", "b1_", "t1_", "m1_", "p1_")
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
    for f in sorted(glob.glob(os.path.join(BASE, "frames", "*.jpg"))):
        if os.path.basename(f).startswith(PREFIX):
            z.write(f, "frames_aw/" + os.path.basename(f))
            n += 1
    for f in ("meta.json", "poslog.json"):
        p = os.path.join(BASE, f)
        if os.path.exists(p):
            z.write(p, f)
print("zip selesai:", out, os.path.getsize(out), "bytes,", n, "frame")
