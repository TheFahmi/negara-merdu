#!/usr/bin/env python3
"""Resample frame screencast -> video segmen 24fps (duplikasi murni, TANPA interpolasi).
Pakai: resample10.py <seg> <dur_detik> [mulai_detik]
Baca: frames_aw/<seg>_*.jpg + meta_aw/meta_<seg>.json (timestamp dtk sejak seg mulai).
Tulis: seg_<seg>.mp4 (720x1280, 24fps, tanpa audio); mencetak fps unik segmen."""
import json, os, shutil, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
seg, dur = sys.argv[1], float(sys.argv[2])
mulai = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
meta = json.load(open(os.path.join(BASE, "meta_aw", "meta_%s.json" % seg)))
frames = sorted(({"t": m[2], "file": "%s_%04d.jpg" % (seg, m[1])} for m in meta),
                key=lambda m: m["t"])
if not frames:
    print("TIDAK ADA FRAME:", seg)
    sys.exit(1)
outdir = os.path.join(BASE, "resampled", seg)
os.makedirs(outdir, exist_ok=True)
for f in os.listdir(outdir):
    os.unlink(os.path.join(outdir, f))
n_out = int(round(dur * 24))
j = 0
terpilih = set()
for i in range(n_out):
    t = mulai + i / 24.0
    while j + 1 < len(frames) and abs(frames[j + 1]["t"] - t) <= abs(frames[j]["t"] - t):
        j += 1
    terpilih.add(j)
    src = os.path.join(BASE, "frames_aw", frames[j]["file"])
    dst = os.path.join(outdir, "f%05d.jpg" % i)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copyfile(src, dst)
out = os.path.join(BASE, "seg_%s.mp4" % seg)
subprocess.run(["ffmpeg", "-y", "-framerate", "24", "-i", os.path.join(outdir, "f%05d.jpg"),
                "-vf", "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "24", out],
               check=True, capture_output=True)
rentang = max(frames[-1]["t"] - frames[0]["t"], 0.01)
print("%s: %d frame sumber (%.1f dtk rekaman), %d keluaran, unik terpilih %d -> fps unik %.1f"
      % (seg, len(frames), rentang, n_out, len(terpilih), len(terpilih) / dur))
