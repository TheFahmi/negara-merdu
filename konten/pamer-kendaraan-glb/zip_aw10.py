#!/usr/bin/env python3
"""Zip frame hasil capture (bukan prob_) + meta + events untuk ditarik ke sandbox."""
import glob, os, zipfile

BASE = r"C:\Users\alienware\ep10cap"
out = os.path.join(BASE, "frames_pk.zip")
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
    for f in sorted(glob.glob(os.path.join(BASE, "frames", "*.jpg"))):
        if os.path.basename(f).startswith("prob_"):
            continue
        z.write(f, "frames_aw/" + os.path.basename(f))
        n += 1
    for f in sorted(glob.glob(os.path.join(BASE, "meta_*.json"))):
        z.write(f, "meta_aw/" + os.path.basename(f))
    for ekstra in ("events.json", "recon.json"):
        p = os.path.join(BASE, ekstra)
        if os.path.exists(p):
            z.write(p, ekstra)
print("zip selesai:", out, os.path.getsize(out), "bytes,", n, "frame")
