#!/usr/bin/env python3
"""Overlay label kendaraan per potongan video: pil hijau tua + lis emas, teks kapital
putih Noto Sans Bold, diukur pas. Tanpa emoji. Keluar: overlay/<nama>.png (720x1280)."""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "overlay")
os.makedirs(OUT, exist_ok=True)
HIJAU = (46, 93, 67)
EMAS = (217, 164, 65)
PUTIH = (255, 255, 255)
FONT = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

LABEL = {
    "d1": "ARMADA NEGARA MERDU",
    "bl": "BUS TRANS MERDU",
    "bd": "INTERIOR BUS TRANS MERDU",
    "kl": "KRL MERDU",
    "kb": "BOGIE BARU KRL MERDU",
    "kd": "INTERIOR KRL MERDU",
    "pol": "MOBIL POLISI",
    "sed": "SEDAN",
    "jip": "JIP",
    "bak": "TRUK BAK",
    "terpal": "TRUK TERPAL",
    "mot": "MOTOR",
    "p7": "NEGARA MERDU",
}


def buat(nama, teks):
    img = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ukuran = 40
    while ukuran > 20:
        f = ImageFont.truetype(FONT, ukuran)
        w = d.textlength(teks, font=f)
        if w <= 720 - 160:
            break
        ukuran -= 2
    pad_x, pad_y = 30, 14
    w = d.textlength(teks, font=f)
    x0 = (720 - (w + pad_x * 2)) / 2
    y0 = 84
    x1 = x0 + w + pad_x * 2
    y1 = y0 + ukuran + pad_y * 2
    d.rounded_rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], radius=20, fill=EMAS + (255,))
    d.rounded_rectangle([x0, y0, x1, y1], radius=17, fill=HIJAU + (242,))
    d.text((x0 + pad_x, y0 + pad_y - 2), teks, font=f, fill=PUTIH + (255,))
    img.save(os.path.join(OUT, nama + ".png"))
    print(nama, "->", teks, "(font", ukuran, ")")


for k, v in LABEL.items():
    buat(k, v)
