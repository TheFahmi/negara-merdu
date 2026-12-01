#!/usr/bin/env python3
"""Tekstur Plaza — digambar dengan PIL, meniru canvas live:
- paving.png       : ubin paving 8x8 m (4x4 batu) — pola buatKanvasPlaza
                     di web/game/istana.js: nat #a99a80, palet batu krem,
                     highlight tepi atas + bayangan tepi bawah tiap batu.
- papan-plaza.png  : papan raksasa timur (34,26) — gaya teksturPapan di
                     plazaPagar.js: latar merah tua #7a1f1f, lis emas,
                     judul krem "PLAZA NEGARA MERDU", sub emas.
- papan-rencana.png: papan rencana barat (-34,26) — latar hijau Merdu
                     #2e5d43, "RENCANA PEMBANGUNAN".
"""
import os
from PIL import Image, ImageDraw, ImageFont

SINI = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def fit(d, teks, lebar_maks, ukuran_awal):
    u = ukuran_awal
    while u > 10:
        f = ImageFont.truetype(FONT, u)
        if d.textbbox((0, 0), teks, font=f)[2] <= lebar_maks:
            return f
        u -= 2
    return ImageFont.truetype(FONT, 10)


def teks_tengah(d, teks, y, font, fill, W):
    bb = d.textbbox((0, 0), teks, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - w) / 2 - bb[0], y - bb[1]), teks, font=font, fill=fill)
    return h


def paving():
    S = 512  # 8 m x 8 m, 4x4 batu
    img = Image.new("RGB", (S, S), (169, 154, 128))  # nat #a99a80
    d = ImageDraw.Draw(img, "RGBA")
    PALET = [(221, 208, 182), (214, 199, 170), (227, 216, 193),
             (207, 191, 159), (217, 203, 176)]

    def hashint(n):
        x = (n * 2654435761) & 0xFFFFFFFF
        x = ((x >> 16) ^ x) & 0xFFFFFFFF
        return (x % 10000) / 10000.0

    sel = S // 4
    nat = 4
    for yy in range(4):
        for xx in range(4):
            h = hashint(xx * 17 + yy * 5 + 11)
            d.rectangle([xx * sel + nat, yy * sel + nat,
                         (xx + 1) * sel - nat - 1, (yy + 1) * sel - nat - 1],
                        fill=PALET[int(h * len(PALET)) % len(PALET)])
            d.rectangle([xx * sel + nat, yy * sel + nat,
                         (xx + 1) * sel - nat - 1, yy * sel + nat + 4],
                        fill=(255, 255, 255, 46))
            d.rectangle([xx * sel + nat, (yy + 1) * sel - nat - 5,
                         (xx + 1) * sel - nat - 1, (yy + 1) * sel - nat - 1],
                        fill=(80, 60, 30, 26))
    out = os.path.join(SINI, "paving.png")
    img.save(out)
    print("PAVING_OK", out)


def papan(nama, latar, judul, sub):
    W, H = 1024, 576
    img = Image.new("RGB", (W, H), latar)
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, W - 15, H - 15], outline=(242, 194, 48), width=10)
    d.rectangle([34, 34, W - 35, H - 35], outline=(242, 194, 48), width=3)
    f1 = fit(d, judul, 880, 96)
    h1 = teks_tengah(d, judul, 190, f1, (253, 243, 216), W)
    f2 = fit(d, sub, 820, 54)
    teks_tengah(d, sub, 190 + h1 + 55, f2, (242, 194, 48), W)
    out = os.path.join(SINI, nama)
    img.save(out)
    print("PAPAN_OK", out)


if __name__ == "__main__":
    paving()
    papan("papan-plaza.png", (122, 31, 31),
          "PLAZA NEGARA MERDU", "Alun-Alun Istana - Selamat Datang")
    papan("papan-rencana.png", (46, 93, 67),
          "RENCANA PEMBANGUNAN", "Dibangun dari Kas Negara")
