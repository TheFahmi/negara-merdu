#!/usr/bin/env python3
"""Tekstur papan Toko Pancing Negara Merdu — digambar dengan PIL,
meniru persis canvas di web/game/fasilitas.js (teksturPapanNama &
teksturPapanTokoPancing): papan kayu coklat #7a4a21, lis #5d3717,
judul krem #fff7e0, subjudul kuning #ffd98a, ikon ikan emas digambar
sendiri (tanpa emoji).

Output di folder yang sama:
- papan-toko.png  : ikon ikan + "TOKO PANCING" (512x160, pola live)
- papan-harga.png : "HARGA UMPAN" / "Rp5.000 / cup" (data live)
- papan-owner.png : "Owner: @drennvanzz_" (pola live)
- papan-kolam.png : "KOLAM PANCING"
- papan-buka.png  : "BUKA" (papan kecil di dinding toko)
"""
import os
from PIL import Image, ImageDraw, ImageFont

SINI = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H = 512, 160
KAYU = (122, 74, 33)        # #7a4a21
LIS = (93, 55, 23)          # #5d3717
KREM = (255, 247, 224)      # #fff7e0
KUNING = (255, 217, 138)    # #ffd98a


def fit(d, teks, lebar_maks, ukuran_awal):
    u = ukuran_awal
    while u > 10:
        f = ImageFont.truetype(FONT, u)
        if d.textbbox((0, 0), teks, font=f)[2] <= lebar_maks:
            return f
        u -= 2
    return ImageFont.truetype(FONT, 10)


def dasar():
    img = Image.new("RGB", (W, H), KAYU)
    d = ImageDraw.Draw(img)
    d.rectangle([5, 5, W - 6, H - 6], outline=LIS, width=10)
    return img, d


def tengah(d, teks, font, cy, warna):
    bb = d.textbbox((0, 0), teks, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - w) / 2 - bb[0], cy - h / 2 - bb[1]), teks, font=font, fill=warna)


def papan_umum(besar, kecil, berkas):
    img, d = dasar()
    if kecil:
        tengah(d, besar, fit(d, besar, 472, 50), 60, KREM)
        tengah(d, kecil, fit(d, kecil, 472, 29), 118, KUNING)
    else:
        tengah(d, besar, fit(d, besar, 472, 50), 80, KREM)
    out = os.path.join(SINI, berkas)
    img.save(out)
    print("PAPAN_OK", out)


def papan_toko():
    img, d = dasar()
    # ikan emas menghadap kiri (pola canvas live): badan elips,
    # ekor segitiga, sirip atas, mata, garis insang
    d.ellipse([36, 55, 128, 105], fill=KUNING)
    d.polygon([(120, 80), (152, 56), (152, 104)], fill=KUNING)
    d.polygon([(70, 60), (92, 42), (98, 62)], fill=KUNING)
    d.ellipse([51, 69, 61, 79], fill=KAYU)               # mata
    d.arc([61, 65, 91, 95], start=-52, end=52, fill=KAYU, width=4)  # insang
    teks = "TOKO PANCING"
    f = fit(d, teks, 322, 54)
    bb = d.textbbox((0, 0), teks, font=f)
    d.text((172 - bb[0], 84 - (bb[3] - bb[1]) / 2 - bb[1]), teks, font=f, fill=KREM)
    out = os.path.join(SINI, "papan-toko.png")
    img.save(out)
    print("PAPAN_OK", out)


papan_toko()
papan_umum("HARGA UMPAN", "Rp5.000 / cup", "papan-harga.png")
papan_umum("Owner: @drennvanzz_", None, "papan-owner.png")
papan_umum("KOLAM PANCING", None, "papan-kolam.png")
papan_umum("BUKA", None, "papan-buka.png")
