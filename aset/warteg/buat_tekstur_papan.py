#!/usr/bin/env python3
"""Tekstur papan Warteg — digambar dengan PIL (pola canvas, sama seperti
papan Warung Madura): papan biru khas Warteg Bahari, judul putih besar
"WARTEG", sub kuning "BAHARI", strip putih "NASI RAMES - SEDIA 24 JAM".
Sekalian papan menu & harga (menu.png) untuk di samping etalase.
Output: papan.png + menu.png di folder yang sama dengan skrip ini."""
import os
from PIL import Image, ImageDraw, ImageFont

SINI = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------------- papan nama utama ----------------
W, H = 1024, 288
img = Image.new("RGB", (W, H), (24, 92, 158))  # biru papan Bahari
d = ImageDraw.Draw(img)
d.rectangle([8, 8, W - 9, H - 9], outline=(255, 214, 64), width=6)  # lis kuning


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


tengah("WARTEG", fit("WARTEG", 900, 170), 78, (255, 255, 255))
tengah("B A H A R I", fit("B A H A R I", 700, 64), 168, (255, 214, 64))
d.rectangle([8, 208, W - 9, H - 9], fill=(245, 245, 240))  # strip putih bawah
tengah("NASI RAMES - SEDIA 24 JAM", fit("NASI RAMES - SEDIA 24 JAM", 800, 56),
       244, (24, 92, 158))

out = os.path.join(SINI, "papan.png")
img.save(out)
print("PAPAN_OK", out, img.size)

# ---------------- papan menu & harga ----------------
MW, MH = 512, 680
m = Image.new("RGB", (MW, MH), (250, 246, 230))  # krem terang
dm = ImageDraw.Draw(m)
dm.rectangle([0, 0, MW - 1, 84], fill=(24, 92, 158))
dm.rectangle([6, 6, MW - 7, MH - 7], outline=(24, 92, 158), width=4)


def tengah_m(teks, font, cy, warna):
    bb = dm.textbbox((0, 0), teks, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    dm.text(((MW - w) / 2 - bb[0], cy - h / 2 - bb[1]), teks, font=font, fill=warna)


tengah_m("MENU & HARGA", ImageFont.truetype(FONT, 44), 42, (255, 255, 255))

MENU = [
    ("NASI RAMES", "10.000"),
    ("AYAM GORENG", "12.000"),
    ("RENDANG SAPI", "15.000"),
    ("TELOR BALADO", "8.000"),
    ("SAYUR ASEM", "5.000"),
    ("TEMPE OREK", "5.000"),
    ("ES TEH MANIS", "3.000"),
    ("KOPI HITAM", "4.000"),
]
f_item = ImageFont.truetype(FONT, 30)
f_harga = ImageFont.truetype(FONT, 30)
y = 128
for nama, harga in MENU:
    dm.text((28, y), nama, font=f_item, fill=(40, 40, 40))
    bb = dm.textbbox((0, 0), harga, font=f_harga)
    dm.text((MW - 28 - (bb[2] - bb[0]), y), harga, font=f_harga, fill=(176, 30, 28))
    dm.line([28, y + 48, MW - 28, y + 48], fill=(210, 200, 170), width=2)
    y += 62
tengah_m("MURAH - ENAK - KENYANG", ImageFont.truetype(FONT, 26), MH - 42, (24, 92, 158))

out2 = os.path.join(SINI, "menu.png")
m.save(out2)
print("MENU_OK", out2, m.size)
