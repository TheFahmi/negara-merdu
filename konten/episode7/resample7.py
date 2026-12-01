#!/usr/bin/env python3
"""Resample frame capture Alienware Ep7 (frames_aw + meta.json) ke kisi 24fps
per blok dengan nearest-timestamp (duplikasi murni, tanpa interpolasi).
meta.json format: [seg, idx, rel_detik_dari_startAnim, ts_screencast].
Frame dengan rel < 0.12 dibuang (sisa frame view default pipa compositor).

Blok final (total 38,7 dtk):
  s1 6,00 (dari rekam s1)   a1 7,85   a2 7,85
  b1 3,70 (jendela terbaik dari rekam b1 — bus di hub, dari poslog)
  t1 3,70 (jendela terbaik dari rekam t1 — KRL di stasiun, dari poslog)
  m1 3,60 (jendela dari rekam m1 — dipilih via WIN_M1 di bawah)
  p1 6,00
Menulis frames7r/<blok>_r_%04d.jpg + resample7_stats.json.
"""
import json, os, shutil, sys

BASE = os.path.expanduser("~/workspace/pinarak/konten/episode7")
SRC = os.path.join(BASE, "frames_aw")
OUT = os.path.join(BASE, "frames7r")
os.makedirs(OUT, exist_ok=True)
FPS = 24

# Jendela m1 (mobil) — diisi setelah inspeksi contact sheet rekam m1.
WIN_M1 = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0

meta = json.load(open(os.path.join(BASE, "meta.json")))
poslog = json.load(open(os.path.join(BASE, "poslog.json")))
per = {}
for seg, idx, rel, ts in meta:
    per.setdefault(seg, []).append((idx, rel))


def jendela_tetap(seg, dur):
    rows = sorted(per.get(seg, []), key=lambda r: r[1])
    return [r for r in rows if 0.12 <= r[1] <= dur], 0.12


def skor_bus(entries):
    n = 0
    for j, i, x, z, v in entries:
        if j == "b" and abs(x - 463) <= 55 and abs(z - 931) <= 18:
            n += 1
    return n


def skor_krl(entries):
    n = 0
    for j, i, x, z, v in entries:
        if j == "k" and abs(z - 931) <= 9 and abs(x - 385) <= 80:
            n += 1
    return n


def jendela_kejadian(seg, dur_out, skor_fn):
    """Pilih awal jendela dur_out detik dengan skor poslog tertinggi."""
    rows = sorted(per.get(seg, []), key=lambda r: r[1])
    win = [r for r in rows if r[1] >= 0.12]
    if not win:
        return [], 0.12
    t_max = win[-1][1]
    logs = [(rel, ent) for (label, rel, ent) in poslog if label == seg]
    kandidat = [r[1] for r in win if r[1] + dur_out <= t_max + 0.05]
    if not kandidat:
        kandidat = [win[0][1]]
    terbaik, skor_terbaik = kandidat[0], -1
    for t0 in kandidat:
        s = sum(skor_fn(ent) for (rel, ent) in logs if t0 <= rel <= t0 + dur_out)
        if s > skor_terbaik:
            skor_terbaik, terbaik = s, t0
    sel = [r for r in win if terbaik - 0.02 <= r[1] <= terbaik + dur_out]
    return sel, terbaik


BLOK = [
    ("s1", 6.00, "tetap", None),
    ("a1", 7.85, "tetap", None),
    ("a2", 7.85, "tetap", None),
    ("b1", 3.70, "kejadian", skor_bus),
    ("t1", 3.70, "kejadian", skor_krl),
    ("m1", 3.60, "geser", None),
    ("p1", 6.00, "tetap", None),
]

hasil = {}
for nama, dur, mode, skor_fn in BLOK:
    if mode == "tetap":
        win, t0 = jendela_tetap(nama, dur)
    elif mode == "kejadian":
        win, t0 = jendela_kejadian(nama, dur, skor_fn)
    else:  # geser: rekam lebih panjang, ambil jendela mulai WIN_M1
        rows = sorted(per.get(nama, []), key=lambda r: r[1])
        win = [r for r in rows if WIN_M1 <= r[1] <= WIN_M1 + dur]
        t0 = WIN_M1
    if not win:
        print(nama, "KOSONG!")
        continue
    n_out = round(dur * FPS)
    used = []
    for k in range(n_out):
        target = t0 + (k + 0.5) / FPS if mode != "tetap" else (k + 0.5) / FPS
        best = min(win, key=lambda r: abs(r[1] - target))
        used.append(best[0])
        src = os.path.join(SRC, "%s_%04d.jpg" % (nama, best[0]))
        dst = os.path.join(OUT, "%s_r_%04d.jpg" % (nama, k))
        shutil.copyfile(src, dst)
    uniq = len(set(used))
    hasil[nama] = {
        "durasi": dur, "jendela_mulai": round(t0, 2), "frame_jendela": len(win),
        "frame_keluar": n_out, "unik_dipakai": uniq, "fps_unik": round(uniq / dur, 1),
    }
    print("%s: mulai %.2f, jendela %d frame, keluar %d, unik %d (%.1f fps unik)" % (
        nama, t0, len(win), n_out, uniq, uniq / dur))

json.dump(hasil, open(os.path.join(BASE, "resample7_stats.json"), "w"), indent=1)
print("stats tersimpan")
