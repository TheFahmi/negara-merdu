#!/usr/bin/env python3
"""Zip frame capture ep8cap untuk ditarik ke sandbox.
Pakai: python.exe zip_aw7.py <nama_dir_frame> <nama_zip>
Zip berisi frames_aw/*.jpg + meta/poslog json yang cocok."""
import glob, os, sys, zipfile

BASE = r"C:\Users\alienware\ep8cap"
srcdir = sys.argv[1] if len(sys.argv) > 1 else "frames"
zipname = sys.argv[2] if len(sys.argv) > 2 else "frames_ep8.zip"
out = os.path.join(BASE, zipname)
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
    for f in sorted(glob.glob(os.path.join(BASE, srcdir, "*.jpg"))):
        z.write(f, "frames_aw/" + os.path.basename(f))
        n += 1
    for f in sorted(glob.glob(os.path.join(BASE, "*.json"))):
        z.write(f, os.path.basename(f))
print("zip selesai:", out, os.path.getsize(out), "bytes,", n, "frame")
