#!/usr/bin/env python3
"""Resample frame capture Alienware video Usulan Terbanyak (frames_aw + meta.json)
ke kisi 24fps per blok dengan nearest-timestamp (duplikasi murni, tanpa interpolasi).
meta.json format: [seg, idx, rel_detik_dari_startAnim, ts_screencast].
Frame dengan rel < 0.12 dibuang (sisa frame view default pipa compositor).

Blok final diisi dari BLOK di bawah (nama_blok, seg_sumber, durasi, geser_mulai).
Menulis frames_utr/<blok>_r_%04d.jpg + resample_ut_stats.json.
"""
import json, os, shutil, sys

BASE = os.path.expanduser("~/workspace/pinarak/konten/usulan-terbanyak")
SRC = os.path.join(BASE, "frames_aw")
OUT = os.path.join(BASE, "frames_utr")
os.makedirs(OUT, exist_ok=True)
FPS = 24

# (nama_blok_keluar, seg_sumber, durasi_detik, mulai_detik_dari_rekam)
BLOK = json.load(open(os.path.join(BASE, "blok.json")))

meta = json.load(open(os.path.join(BASE, "meta.json")))
per = {}
for seg, idx, rel, ts in meta:
    per.setdefault(seg, []).append((idx, rel))

hasil = {}
for nama, seg, dur, mulai in BLOK:
    rows = sorted(per.get(seg, []), key=lambda r: r[1])
    win = [r for r in rows if mulai <= r[1] <= mulai + dur]
    if not win:
        print(nama, "KOSONG!")
        continue
    n_out = round(dur * FPS)
    used = []
    for k in range(n_out):
        target = mulai + (k + 0.5) / FPS
        best = min(win, key=lambda r: abs(r[1] - target))
        used.append(best[0])
        src = os.path.join(SRC, "%s_%04d.jpg" % (seg, best[0]))
        dst = os.path.join(OUT, "%s_r_%04d.jpg" % (nama, k))
        shutil.copyfile(src, dst)
    uniq = len(set(used))
    hasil[nama] = {
        "seg": seg, "durasi": dur, "jendela_mulai": mulai,
        "frame_jendela": len(win), "frame_keluar": n_out,
        "unik_dipakai": uniq, "fps_unik": round(uniq / dur, 1),
    }
    print("%s (dari %s): mulai %.2f, jendela %d frame, keluar %d, unik %d (%.1f fps unik)" % (
        nama, seg, mulai, len(win), n_out, uniq, uniq / dur))

json.dump(hasil, open(os.path.join(BASE, "resample_ut_stats.json"), "w"), indent=1)
print("stats tersimpan")
