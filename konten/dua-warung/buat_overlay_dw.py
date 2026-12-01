#!/usr/bin/env python3
"""Overlay teks video Dua Warung Negara Merdu (720x1280, transparan).
Pola sama dengan buat_overlay_vt.py. Hook sejak frame pertama (atas, besar).
Isi: S1 DUA WARUNG SUDAH BERDIRI — SATU BLOK; S2 WARTEG BAHARI;
S3 WARUNG MADURA; S4 SEKOLAH TERPADU MERDU; S5 VOTING BERIKUTNYA."""
from PIL import Image, ImageDraw, ImageFont
import os

OUT = os.path.expanduser("~/workspace/pinarak/konten/dua-warung/overlay")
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
kartu([("DUA WARUNG", 64, True, EMAS),
       ("SUDAH BERDIRI", 56, True, PUTIH),
       ("Satu blok — hasil voting kalian", 28, False, KREM)], "o1_hook.png", "atas")
# Warteg Bahari
kartu([("WARTEG BAHARI", 52, True, PUTIH),
       ("Usulan warga — pemimpin voting", 28, False, KREM),
       ("Blok 1883", 28, True, EMAS)], "o2_warteg.png", "bawah")
# Warung Madura
kartu([("WARUNG MADURA", 52, True, PUTIH),
       ("Milik Agam — usulan pertama", 28, False, KREM),
       ("Buka 24 jam, sebelah Warteg", 27, False, KREM)], "o3_madura.png", "bawah")
# Sekolah Terpadu
kartu([("SEKOLAH TERPADU MERDU", 42, True, PUTIH),
       ("Sudah ada — TK · SD · SMP · SMA", 28, False, KREM)], "o4_sekolah.png", "bawah")
# Voting berikutnya + penutup
kartu([("VOTING BERIKUTNYA", 44, True, EMAS),
       ("KOLAM GALATAMA", 38, True, PUTIH),
       ("atau RUMAH SAKIT?", 38, True, PUTIH),
       ("Like komentarnya di video usulan", 27, False, KREM)], "o5_voting.png", "tengah")
print("selesai")
