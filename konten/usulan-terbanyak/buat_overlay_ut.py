#!/usr/bin/env python3
"""Overlay teks video Usulan Terbanyak Negara Merdu (720x1280, transparan).
Pola sama dengan buat_overlay8.py. Hook tampil sejak frame pertama (atas, besar).
Fakta: mekanik baru — komentar like terbanyak dibangun, pengusul jadi pemilik;
preseden Toko Pancing @drennvanzz_; warga ke-50 = kavling terakhir Blok 1881."""
from PIL import Image, ImageDraw, ImageFont
import os

OUT = os.path.expanduser("~/workspace/pinarak/konten/usulan-terbanyak/overlay")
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


# HOOK — frame pertama, huruf paling besar, posisi atas
kartu([("KOMENTAR LIKE TERBANYAK", 40, True, EMAS),
       ("DIBANGUN", 66, True, PUTIH),
       ("Bangunan berikutnya, kalian yang tentukan", 27, False, KREM)], "o1_hook.png", "atas")
# Label Toko Pancing (shot S2)
kartu([("@drennvanzz_", 36, True, PUTIH),
       ("Pemilik Toko Pancing — usulan warga", 28, False, KREM)], "o2_toko.png", "bawah")
# Aturan 3 langkah (shot S3 montage)
kartu([("ATURAN MAINNYA", 36, True, EMAS),
       ("1. Tulis usulanmu di komentar", 30, True, PUTIH),
       ("2. Like usulan yang kamu dukung", 30, True, PUTIH),
       ("3. Like terbanyak dibangun", 30, True, PUTIH),
       ("pengusulnya jadi pemiliknya", 28, False, KREM)], "o3_aturan.png", "bawah")
# Warga ke-50 (shot S4)
kartu([("WARGA KE-50", 52, True, EMAS),
       ("Kavling terakhir di Blok 1881", 32, True, PUTIH)], "o4_warga50.png", "bawah")
# CTA penutup (shot S5)
kartu([("KOMENTAR: RUMAH", 52, True, EMAS),
       ("+ USULANMU", 52, True, PUTIH),
       ("Yang follow bukan penonton — tapi warga.", 29, True, KREM)], "o5_cta.png", "tengah")
print("selesai")
