#!/usr/bin/env python3
"""Overlay teks video Voting Usulan Negara Merdu (720x1280, transparan).
Pola sama dengan buat_overlay_ut.py. Hook sejak frame pertama (atas, besar).
Isi: S1 VOTING DIBUKA — PILIH SATU; S2-S4 nomor + nama kandidat;
S5 LIKE KOMENTAR PILIHANMU DI VIDEO SEBELUMNYA."""
from PIL import Image, ImageDraw, ImageFont
import os

OUT = os.path.expanduser("~/workspace/pinarak/konten/voting-usulan/overlay")
os.makedirs(OUT, exist_ok=True)
W, H = 720, 1280
BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
EMAS = (255, 205, 84)
PUTIH = (255, 255, 255)
KREM = (245, 238, 214)


def teks(draw, cx, y, s, font, fill=PUTIH):
    bbox = draw.textbbox((0, 0), s, font=font)
    w = bbox[2] - bbox[0]
    draw.text((cx - w / 2 - bbox[0], y), s, font=font, fill=fill)
    return bbox[3] - bbox[1]


def kartu(lines, nama, posisi="bawah"):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fonts = []
    total_h = 0
    for s, uk, b, warna in lines:
        f = ImageFont.truetype(BOLD if b else REG, uk)
        fonts.append((s, f, warna))
        total_h += uk + 14
    total_h -= 14
    pad = 26
    box_w = 0
    for s, f, _ in fonts:
        box_w = max(box_w, d.textbbox((0, 0), s, font=f)[2])
    box_w += pad * 2
    box_h = total_h + pad * 2
    if posisi == "atas":
        y0 = 84
    elif posisi == "tengah":
        y0 = (H - box_h) // 2
    else:
        y0 = H - box_h - 150
    x0 = (W - box_w) // 2
    d.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=22, fill=(10, 10, 10, 158))
    y = y0 + pad
    for s, f, warna in fonts:
        teks(d, W // 2, y, s, f, warna)
        y += f.size + 14
    img.save(os.path.join(OUT, nama))
    print("overlay:", nama)


# HOOK — frame pertama, posisi atas
kartu([("VOTING DIBUKA", 64, True, EMAS),
       ("PILIH SATU", 52, True, PUTIH),
       ("Tiga usulan, like-nya seri 1-1-1", 28, False, KREM)], "o1_hook.png", "atas")
# Kandidat 1 — Warung Madura
kartu([("KANDIDAT 1", 32, True, EMAS),
       ("WARUNG MADURA", 50, True, PUTIH),
       ("Usulan Agam — dia yang jadi penjualnya", 27, False, KREM)], "o2_madura.png", "bawah")
# Kandidat 2 — Warteg & Sekolah
kartu([("KANDIDAT 2", 32, True, EMAS),
       ("WARTEG & SEKOLAH", 46, True, PUTIH),
       ("Usulan warga — dua bangunan sekaligus", 27, False, KREM)], "o3_warteg.png", "bawah")
# Kandidat 3 — Kolam Galatama
kartu([("KANDIDAT 3", 32, True, EMAS),
       ("KOLAM GALATAMA", 48, True, PUTIH),
       ("Usulan @drennvanzz_", 30, True, PUTIH),
       ("Pemilik Toko Pancing", 27, False, KREM)], "o4_galatama.png", "bawah")
# Cara voting + penutup
kartu([("LIKE KOMENTAR PILIHANMU", 40, True, EMAS),
       ("DI VIDEO SEBELUMNYA", 40, True, PUTIH),
       ("Komentar RUMAH — follow, rumahmu dibangun", 27, False, KREM)], "o5_cara.png", "tengah")
print("selesai")
