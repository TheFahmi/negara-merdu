#!/usr/bin/env python3
"""Rakit video final Pamer Kendaraan GLB:
potongan (resample timestamp-terdekat 24fps, duplikasi murni) + overlay label +
VO per blok (tanpa atempo; blok selalu >= durasi VO) -> pamer_kendaraan_glb.mp4.
Jalankan sesudah: resample10.py per potongan & buat_overlay10.py."""
import os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("GAGAL:", " ".join(cmd[:6]), "...")
        print(r.stderr[-1200:])
        sys.exit(1)


# potongan: (seg, mulai, dur, label_overlay)
POTONGAN = [
    ("d1", 1.0, 9.0),
    ("bl", None, 6.0),      # mulai diisi sesudah cek frame bl statis
    ("bd", 16.0, 6.0),
    ("kl", 38.0, 6.0),
    ("kd", 6.0, 5.0),
    ("pol", 0.0, 3.8),
    ("sed", 0.0, 3.8),
    ("jip", 0.0, 3.9),
    ("terpal", 0.0, 6.5),
    ("mot", 0.0, 7.0),
    ("p7", 0.5, 12.0),
]
# blok: (daftar indeks potongan, file VO, durasi blok)
BLOK = [
    ([0], "seg1.wav"),
    ([1, 2], "seg2.wav"),
    ([3, 4], "seg3.wav"),
    ([5, 6, 7], "seg4.wav"),
    ([8], "seg5.wav"),
    ([9], "seg6.wav"),
    ([10], "seg7.wav"),
]


def main():
    bl_mulai = float(os.environ.get("BL_MULAI", "0"))
    pot = []
    for seg, mulai, dur in POTONGAN:
        if seg == "bl":
            mulai = bl_mulai
        out = os.path.join(BASE, "seg_%s.mp4" % seg)
        if not os.path.exists(out):
            run([sys.executable, os.path.join(BASE, "resample10.py"), seg, str(dur), str(mulai)])
        # bakar overlay label
        ov = os.path.join(BASE, "overlay", seg + ".png")
        piece = os.path.join(BASE, "piece_%s.mp4" % seg)
        run(["ffmpeg", "-y", "-i", out, "-i", ov,
             "-filter_complex", "[0:v][1:v]overlay=0:0,format=yuv420p",
             "-c:v", "libx264", "-r", "24", "-an", piece])
        pot.append((piece, dur))
        print("potongan siap:", seg, dur)
    # blok: gabung potongan + VO (VO mulai 0.3 dtk, sisa hening)
    blok_files = []
    for i, (idxs, vo) in enumerate(BLOK):
        dur_total = sum(pot[j][1] for j in idxs)
        lst = os.path.join(BASE, "blok%d_list.txt" % i)
        with open(lst, "w") as f:
            for j in idxs:
                f.write("file '%s'\n" % pot[j][0])
        vid = os.path.join(BASE, "blok%d_v.mp4" % i)
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst,
             "-c:v", "libx264", "-r", "24", "-an", vid])
        blk = os.path.join(BASE, "blok%d.mp4" % i)
        run(["ffmpeg", "-y", "-i", vid, "-i", os.path.join(BASE, "voicestudio", vo),
             "-filter_complex",
             "[1:a]adelay=300|300,apad,atrim=0:%.3f,aresample=44100[a]" % dur_total,
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
             "-t", "%.3f" % dur_total, blk])
        blok_files.append(blk)
        print("blok siap:", i, "%.2f dtk" % dur_total)
    lst = os.path.join(BASE, "final_list.txt")
    with open(lst, "w") as f:
        for b in blok_files:
            f.write("file '%s'\n" % b)
    final = os.path.join(BASE, "pamer_kendaraan_glb.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst,
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "24",
         "-c:a", "aac", "-b:a", "160k", final])
    print("FINAL:", final)


if __name__ == "__main__":
    main()
