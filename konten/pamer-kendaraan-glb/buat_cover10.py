#!/usr/bin/env python3
"""Cover reel: frame capture + pita hijau tua (46,93,67) 30% bawah + lis emas
(217,164,65) + kicker emas + judul putih + sub krem. Teks diukur fit <= lebar-96px.
Pakai: buat_cover10.py <frame_sumber.jpg> [judul] [sub]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
HIJAU = (46, 93, 67)
EMAS = (217, 164, 65)
PUTIH = (255, 255, 255)
KREM = (245, 238, 214)
FONTB = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONTR = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"

sumber = sys.argv[1]
judul = sys.argv[2] if len(sys.argv) > 2 else "SEMUA KENDARAAN SEKARANG 3D"
sub = sys.argv[3] if len(sys.argv) > 3 else "Bus · KRL · Mobil · Motor · Becak"
kicker = "NEGARA MERDU"

img = Image.open(sumber).convert("RGB")
# crop tengah ke 720x1280
w, h = img.size
skala = max(720 / w, 1280 / h)
img = img.resize((int(w * skala + 0.5), int(h * skala + 0.5)), Image.LANCZOS)
x = (img.size[0] - 720) // 2
y = (img.size[1] - 1280) // 2
img = img.crop((x, y, x + 720, y + 1280))
d = ImageDraw.Draw(img)

band_h = int(1280 * 0.30)
y0 = 1280 - band_h
d.rectangle([0, y0, 720, 1280], fill=HIJAU)
d.rectangle([0, y0, 720, y0 + 8], fill=EMAS)

maks = 720 - 96


def pas(teks, font_path, mulai, minimum):
    u = mulai
    while u > minimum:
        f = ImageFont.truetype(font_path, u)
        if d.textlength(teks, font=f) <= maks:
            return f, u
        u -= 2
    return ImageFont.truetype(font_path, minimum), minimum


fk, uk = pas(kicker, FONTB, 34, 20)
w = d.textlength(kicker, font=fk)
d.text(((720 - w) / 2, y0 + 34), kicker, font=fk, fill=EMAS)

# judul bisa 2 baris: pecah manual pada kata
kata = judul.split()
baris, cur = [], ""
for k in kata:
    coba = (cur + " " + k).strip()
    f_sementara = ImageFont.truetype(FONTB, 54)
    if d.textlength(coba, font=f_sementara) <= maks or not cur:
        cur = coba
    else:
        baris.append(cur)
        cur = k
if cur:
    baris.append(cur)
fj, uj = pas(max(baris, key=len), FONTB, 54, 28)
ty = y0 + 34 + uk + 22
for b in baris:
    w = d.textlength(b, font=fj)
    d.text(((720 - w) / 2, ty), b, font=fj, fill=PUTIH)
    ty += uj + 8

fs, us = pas(sub, FONTR, 32, 20)
w = d.textlength(sub, font=fs)
d.text(((720 - w) / 2, ty + 12), sub, font=fs, fill=KREM)

keluar = os.path.join(BASE, "cover_teks.jpg")
img.save(keluar, quality=92)
print("cover:", keluar, "judul font", uj, "baris", len(baris))
