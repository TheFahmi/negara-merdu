#!/usr/bin/env python3
"""Overlay teks Drama "Warga Baru Keliling Negara" Negara Merdu (720x1280, transparan).
Formula baru: judul + hook CTA tampil sejak frame pertama.
Fakta: #49 @prat.of.adn4n Blok 1881 Kav 24; bus 9 unit 3 koridor; KRL Merdu - Merdu Utara.
Pola sama dengan buat_overlay8.py."""
from PIL import Image, ImageDraw, ImageFont
import os

OUT = os.path.expanduser("~/workspace/pinarak/konten/drama-warga-baru/overlay")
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


# JUDUL — frame pertama, posisi atas
kartu([("WARGA BARU KELILING NEGARA", 40, True, PUTIH),
       ("@prat.of.adn4n — Warga No. 49", 30, False, KREM)], "o1_judul.png", "atas")
# HOOK CTA — frame pertama juga, posisi bawah, tampil 0-6 dtk
kartu([("KOMENTAR 'RUMAH'", 56, True, EMAS),
       ("rumahmu langsung dibangun", 32, True, PUTIH)], "o1_hook.png", "bawah")
# Label sambutan Presiden (shot S2)
kartu([("PAK PRESIDEN MENYAMBUT", 30, True, EMAS),
       ("warga baru No. 49", 30, False, PUTIH)], "o2_sambut.png", "bawah")
# Label bus (shot S3)
kartu([("BUS TRANS MERDU", 38, True, EMAS),
       ("9 bus · 3 koridor · gratis untuk warga", 29, False, PUTIH)], "o3_bus.png", "bawah")
# Label KRL (shot S4)
kartu([("KRL MERDU", 38, True, EMAS),
       ("Stasiun Merdu ke Stasiun Merdu Utara", 29, False, PUTIH)], "o4_krl.png", "bawah")
# CTA penutup (shot S5)
kartu([("KOMENTAR: RUMAH", 52, True, EMAS),
       ("Yang follow bukan penonton — tapi warga.", 29, True, PUTIH)], "o5_cta.png", "tengah")
print("selesai")
