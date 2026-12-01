#!/usr/bin/env python3
"""Tekstur Istana Negara — digambar dengan PIL, meniru canvas live:
- papan-istana.png : papan nama entablature & gerbang (pola canvas di
  web/game/istana.js: kayu #7a4a21, teks krem #fff7e0 "ISTANA NEGARA",
  1024x128).
- bendera-merdu.png: bendera Negara Merdu (pola teksturBenderaMerdu di
  web/game/fasilitas.js: hijau tua #2e5d43, lis emas #d9a441, matahari
  emas 8 sinar, rasio 3:2) digambar 2x (384x256) supaya tajam.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

SINI = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KAYU = (122, 74, 33)         # #7a4a21
LIS = (93, 55, 23)           # #5d3717
KREM = (255, 247, 224)       # #fff7e0
HIJAU = (46, 93, 67)         # #2e5d43
EMAS = (217, 164, 65)        # #d9a441


def fit(d, teks, lebar_maks, ukuran_awal):
    u = ukuran_awal
    while u > 10:
        f = ImageFont.truetype(FONT, u)
        if d.textbbox((0, 0), teks, font=f)[2] <= lebar_maks:
            return f
        u -= 2
    return ImageFont.truetype(FONT, 10)


def papan():
    W, H = 1024, 128
    img = Image.new("RGB", (W, H), KAYU)
    d = ImageDraw.Draw(img)
    d.rectangle([5, 5, W - 6, H - 6], outline=LIS, width=8)
    teks = "ISTANA NEGARA"
    f = fit(d, teks, 940, 62)
    bb = d.textbbox((0, 0), teks, font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - w) / 2 - bb[0], (H - h) / 2 - bb[1]), teks, font=f, fill=KREM)
    out = os.path.join(SINI, "papan-istana.png")
    img.save(out)
    print("PAPAN_OK", out)


def bendera():
    W, H = 384, 256
    img = Image.new("RGB", (W, H), HIJAU)
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 9, H - 9], outline=EMAS, width=10)
    cx, cy = W / 2, H / 2
    for i in range(8):  # 8 sinar segitiga (pola canvas live, skala 2x)
        a = i * math.pi / 4
        a1, a2 = a - 0.16, a + 0.16
        d.polygon([
            (cx + math.cos(a1) * 54, cy + math.sin(a1) * 54),
            (cx + math.cos(a) * 84, cy + math.sin(a) * 84),
            (cx + math.cos(a2) * 54, cy + math.sin(a2) * 54),
        ], fill=EMAS)
    d.ellipse([cx - 48, cy - 48, cx + 48, cy + 48], fill=EMAS)
    out = os.path.join(SINI, "bendera-merdu.png")
    img.save(out)
    print("BENDERA_OK", out)


papan()
bendera()
