#!/usr/bin/env python3
"""Tekstur papan nama Warung Madura — digambar dengan PIL (pola canvas,
sama seperti papan Toko Pancing di fasilitas.js): papan hijau khas
Warung Madura, judul kuning besar, strip merah "BUKA 24 JAM".
Output: papan.png di folder yang sama dengan skrip ini."""
import os
from PIL import Image, ImageDraw, ImageFont

SINI = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H = 1024, 288

img = Image.new("RGB", (W, H), (10, 92, 43))  # hijau papan Madura
d = ImageDraw.Draw(img)
d.rectangle([8, 8, W - 9, H - 9], outline=(232, 184, 75), width=6)  # lis emas


def fit(teks, lebar_maks, ukuran_awal):
    u = ukuran_awal
    while u > 10:
        f = ImageFont.truetype(FONT, u)
        if d.textbbox((0, 0), teks, font=f)[2] <= lebar_maks:
            return f
        u -= 4
    return ImageFont.truetype(FONT, 10)


def tengah(teks, font, cy, warna):
    bb = d.textbbox((0, 0), teks, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - w) / 2 - bb[0], cy - h / 2 - bb[1]), teks, font=font, fill=warna)


tengah("WARUNG MADURA", fit("WARUNG MADURA", 950, 150), 82, (255, 216, 64))
tengah("SEDIA SEMBAKO - ROKOK - PULSA - GAS LPG - GALON",
       fit("SEDIA SEMBAKO - ROKOK - PULSA - GAS LPG - GALON", 900, 40),
       168, (245, 245, 240))
d.rectangle([8, 208, W - 9, H - 9], fill=(176, 30, 28))  # strip merah bawah
tengah("BUKA 24 JAM", fit("BUKA 24 JAM", 470, 62), 244, (255, 255, 255))

out = os.path.join(SINI, "papan.png")
img.save(out)
print("PAPAN_OK", out, img.size)
