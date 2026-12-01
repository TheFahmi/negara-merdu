#!/usr/bin/env python3
"""Overlay teks Episode 7 Negara Merdu (720x1280, transparan) — FORMULA BARU.
Fakta terverifikasi 27 Nov 2026: 48 warga; #47 @jr.natharaa Blok 1881 Kav 22;
#48 @sintira_sintira Blok 1881 Kav 23; Kas Negara Rp7.340.000.
Hook tampil sejak frame pertama (posisi atas, huruf besar)."""
from PIL import Image, ImageDraw, ImageFont
import os

OUT = os.path.expanduser("~/workspace/pinarak/konten/episode7/overlay")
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
kartu([("KOMENTAR 'RUMAH'", 62, True, EMAS),
       ("rumahmu langsung dibangun", 34, True, PUTIH)], "o1_hook.png", "atas")
# Label rumah warga baru (shot S2)
kartu([("@jr.natharaa", 36, True, PUTIH),
       ("Warga No. 47 — Blok 1881 Kav 22", 29, False, KREM)], "o2_label47.png", "bawah")
kartu([("@sintira_sintira", 36, True, PUTIH),
       ("Warga No. 48 — Blok 1881 Kav 23", 29, False, KREM)], "o3_label48.png", "bawah")
# Panel statistik (shot S3 montage)
kartu([("48 WARGA", 44, True, EMAS),
       ("Kas Negara Rp7.340.000", 34, True, PUTIH),
       ("dari like & share kalian", 28, False, KREM)], "o4_statistik.png", "bawah")
# CTA penutup (shot S4)
kartu([("KOMENTAR: RUMAH", 52, True, EMAS),
       ("Yang follow bukan penonton — tapi warga.", 29, True, PUTIH)], "o5_cta.png", "tengah")
print("selesai")
