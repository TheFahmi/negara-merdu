#!/usr/bin/env python3
"""Zip HANYA frame Episode 7 (prefix s1/a1/a2/b1/t1/m1/p1) + meta.json +
poslog.json dari ep7cap\frames — folder itu berisi sisa frame produksi lain,
jangan ikut dibungkus."""
import glob, os, zipfile

BASE = r"C:\Users\alienware\ep7cap"
PREFIX = ("s1_", "a1_", "a2_", "b1_", "t1_", "m1_", "p1_")
out = os.path.join(BASE, "full_ep7.zip")
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
    for f in sorted(glob.glob(os.path.join(BASE, "frames", "*.jpg"))):
        if os.path.basename(f).startswith(PREFIX):
            z.write(f, "frames_aw/" + os.path.basename(f))
            n += 1
    for nama in ("meta.json", "poslog.json"):
        p = os.path.join(BASE, nama)
        if os.path.exists(p):
            z.write(p, nama)
print("zip selesai:", out, os.path.getsize(out), "bytes,", n, "frame")
