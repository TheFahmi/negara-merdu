#!/usr/bin/env python3
"""Plaza Pusat — Negara Merdu. Box modeling murni (primitif bpy),
gaya low-poly flat Merdu, serasi dengan Istana Negara GLB baru.

Plaza megah 260 x 130 m (tapak live PLAZA_W x PLAZA_D, pusat grup
`pusat` di game): lantai paving berpola, jalur utama sumbu istana
berpita hijau-emas, air mancur bundar berjenjang di tengah sumbu,
taman simetris kiri-kanan, deret lampu klasik, bangku menghadap air
mancur, tugu matahari emas, dua papan informasi posisi live.

Koordinat ditulis dalam koordinat LOKAL plaza game (x timur, z
selatan, istana di utara z negatif); konversi ke Blender: bx = gx,
by = -gz, bz = tinggi. Tapak Istana GLB baru (69,6 x 69,6, kira-kira
x -35..35, z -65..5) dibiarkan kosong dari perabot — hanya lantai.

Jalan: blender -b -P build_plaza.py
Butuh paving.png, papan-plaza.png, papan-rencana.png (dari
buat_tekstur_plaza.py) di folder yang sama.
Hasil di out/: plaza.glb, plaza.blend, preview-*.png.
"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector

SINI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SINI, "out")
os.makedirs(OUT, exist_ok=True)
random.seed(1880)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

KOL = bpy.data.collections.new("Plaza")
scene.collection.children.link(KOL)
lc = bpy.context.view_layer.layer_collection.children["Plaza"]
bpy.context.view_layer.active_layer_collection = lc

# ---------------- material ----------------
MATS = {}


def mat(nama, rgb, alpha=1.0, rough=0.95):
    if nama in MATS:
        return MATS[nama]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    bsdf.inputs["Alpha"].default_value = alpha
    bsdf.inputs["Roughness"].default_value = rough
    if alpha < 1.0:
        try:
            m.blend_method = "BLEND"
        except Exception:
            pass
    MATS[nama] = m
    return m


def hx(v):
    return ((v >> 16 & 255) / 255, (v >> 8 & 255) / 255, (v & 255) / 255)


def mat_teks(nama, berkas):
    if nama in MATS:
        return MATS[nama]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(SINI, berkas))
    nt.links.new(tex.outputs["Color"],
                 nt.nodes["Principled BSDF"].inputs["Base Color"])
    MATS[nama] = m
    return m


BATU = mat("Batu", hx(0xb8a888), rough=0.92)
BATU_T = mat("BatuTerang", hx(0xcabfa5), rough=0.88)
TEPI = mat("TepiSlab", hx(0xa99a80), rough=0.95)
JALUR = mat("JalurTerang", hx(0xe6dcc2), rough=0.9)
POLA_A = mat("PolaA", hx(0xd6c7aa), rough=0.9)
POLA_B = mat("PolaB", hx(0xbfb091), rough=0.9)
HIJAU_PITA = mat("HijauPita", hx(0x2e5d43), rough=0.8)
EMAS = mat("Emas", hx(0xd9a441), rough=0.45)
EMAS_T = mat("EmasTerang", hx(0xf5c249), rough=0.4)
KREM = mat("Krem", hx(0xfdf3d8))
KAYU = mat("KayuCoklat", hx(0x7a4a21))
KAYU_TUA = mat("KayuTua", hx(0x6b4423), rough=0.7)
BESI = mat("BesiGelap", hx(0x26292d), rough=0.55)
AIR1 = mat("AirTerang", hx(0x4fa9c9), rough=0.15)
AIR2 = mat("AirSedang", hx(0x3e9cc4), rough=0.15)
AIR3 = mat("AirDalam", hx(0x2a6f8e), rough=0.2)
AIRJET = mat("AirJet", hx(0xdff4ff), alpha=0.55, rough=0.1)
RUMPUT = mat("Rumput", hx(0x57a047))
HEDGE = mat("Hedge", hx(0x3d7a44))
DAUN = mat("Daun", hx(0x4da653))
DAUN2 = mat("Daun2", hx(0x3f8f4f))
BATANG = mat("Batang", hx(0x7a5030))
TANAH = mat("TanahBed", hx(0x5d4630))
TERAKOTA = mat("Terakota", hx(0xb5533c))
LAMPU = mat("LampuTaman", hx(0xffe2ae), rough=0.35)
GRAVEL = mat("Gravel", hx(0xd9cbb0), rough=1.0)
WARNA_BUNGA = [hx(v) for v in (0xe63946, 0xf2c230, 0xff7eb6,
                               0xffffff, 0xb07cff, 0xff9f1c)]
MATS_BUNGA = [mat("Bunga%d" % i, c, rough=0.7)
              for i, c in enumerate(WARNA_BUNGA)]

# ---------------- helper bentuk (koordinat Blender) ----------------


def box(nama, sx, sy, sz, x, y, z, material, rz=0.0, rx=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    o = bpy.context.active_object
    o.name = nama
    o.dimensions = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = (rx, 0.0, rz)
    if material:
        o.data.materials.append(material)
    return o


def silinder(nama, r, h, x, y, z, material, sisi=14, r_atas=None):
    if r_atas is None:
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=sisi, radius=r, depth=h, location=(x, y, z))
    else:
        bpy.ops.mesh.primitive_cone_add(
            vertices=sisi, radius1=r, radius2=r_atas, depth=h,
            location=(x, y, z))
    o = bpy.context.active_object
    o.name = nama
    if material:
        o.data.materials.append(material)
    return o


def bola(nama, r, x, y, z, material, sub=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r,
                                          location=(x, y, z))
    o = bpy.context.active_object
    o.name = nama
    if material:
        o.data.materials.append(material)
    return o


# ---------------- helper koordinat game ----------------
# game: gx timur, gz selatan, yb alas. Blender: (gx, -gz, tinggi).


def B(nama, sx, sd, h, gx, gz, yb, material, rz=0.0):
    """Kotak dari alas yb setinggi h di posisi game (gx, gz)."""
    return box(nama, sx, sd, h, gx, -gz, yb + h / 2, material, rz=rz)


def SIL(nama, r, h, gx, gz, yb, material, sisi=14, r_atas=None):
    return silinder(nama, r, h, gx, -gz, yb + h / 2, material,
                    sisi=sisi, r_atas=r_atas)


def BOL(nama, r, gx, gz, yc, material, sub=1):
    return bola(nama, r, gx, -gz, yc, material, sub=sub)


def putar(lx, lz, phi):
    """Offset lokal (lx selebar, lz sedalam arah hadap) -> offset game
    untuk objek berotasi rz=phi (hadap = (-sin phi, -cos phi))."""
    return (lx * math.cos(phi) - lz * math.sin(phi),
            -lx * math.sin(phi) - lz * math.cos(phi))


Y0 = 0.325  # puncak lantai plaza model (live 0.32)

# ---------------- lantai plaza ----------------
B("SlabPlaza", 260, 130, 0.3, 0, 0, 0, TEPI)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, Y0))
pl = bpy.context.active_object
pl.name = "LantaiPaving"
pl.dimensions = (260, 130, 0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
uvl = pl.data.uv_layers.active
for loop in uvl.data:
    loop.uv.x *= 32.5   # ubin 8 m: 260/8
    loop.uv.y *= 16.25  # 130/8
pl.data.materials.append(mat_teks("MatPaving", "paving.png"))

# trotoar tepi (bingkai terang keliling slab)
B("TrotoarUtara", 260, 2.2, 0.335, 0, -63.9, 0, BATU_T)
B("TrotoarSelatan", 260, 2.2, 0.335, 0, 63.9, 0, BATU_T)
B("TrotoarBarat", 2.2, 125.6, 0.335, -128.9, 0, 0, BATU_T)
B("TrotoarTimur", 2.2, 125.6, 0.335, 128.9, 0, 0, BATU_T)

# ---------------- jalur utama sumbu istana ----------------
B("JalurUtama", 12, 42, 0.03, 0, 26, Y0, JALUR)          # z 5..47
SIL("PadAirMancur", 13, 0.03, 0, 22, Y0, JALUR, sisi=28)  # alas bundar
SIL("PadTugu", 4.2, 0.03, 0, 42.5, Y0, JALUR, sisi=20)
# strip hijau tepi jalur (terputus di kedua pad)
for sx in (-5.4, 5.4):
    B("StripHijau", 0.55, 4, 0.035, sx, 7, Y0, HIJAU_PITA)      # z 5..9
    B("StripHijau", 0.55, 12, 0.035, sx, 41, Y0, HIJAU_PITA)    # z 35..47
# garis emas tengah strip
for sx in (-5.4, 5.4):
    B("StripEmas", 0.16, 4, 0.038, sx, 7, Y0, EMAS)
    B("StripEmas", 0.16, 12, 0.038, sx, 41, Y0, EMAS)
# pita tengah jalur: strip hijau + garis emas, pola dash
for z0 in (5.5, 35.6):
    B("PitaTengah", 1.5, 2.4, 0.035, 0, z0 + 1.2, Y0, HIJAU_PITA)
    B("PitaEmas", 0.3, 2.4, 0.038, 0, z0 + 1.2, Y0, EMAS)


def cincin(nama, cx, cz, r, n, material, lebar=0.8, panjang=3.2):
    """Segmen-segmen kotak membentuk cincin pola di lantai."""
    for i in range(n):
        a = i / n * math.pi * 2
        gx, gz = cx + r * math.sin(a), cz + r * math.cos(a)
        # sumbu panjang kotak dibuat tangensial terhadap lingkaran
        B(nama, lebar, panjang, 0.035, gx, gz, Y0, material,
          rz=a - math.pi / 2)


cincin("CincinAir", 0, 22, 13.6, 28, HIJAU_PITA)
cincin("CincinTugu", 0, 42.5, 4.8, 12, HIJAU_PITA, lebar=0.6, panjang=2.2)

# ---------------- bidang pola catur (apron) ----------------


def bidang_catur(gx0, gx1, gz0, gz1, sel=7.0, lewati=None):
    i = 0
    gx = gx0
    while gx + sel <= gx1 + 0.01:
        j = 0
        gz = gz0
        while gz + sel <= gz1 + 0.01:
            cx, cz = gx + sel / 2, gz + sel / 2
            if not (lewati and lewati(cx, cz)):
                m = POLA_A if ((i + j) % 2 == 0) else POLA_B
                B("PolaCatur", sel - 0.15, sel - 0.15, 0.025, cx, cz, Y0, m)
            gz += sel
            j += 1
        gx += sel
        i += 1


# pita tengah barat-timur (z -7..7), di luar tapak istana
bidang_catur(40, 124, -7, 7)
bidang_catur(-124, -40, -7, 7)
# apron selatan papan informasi (x 14..44, z 8..44), hindari kaki papan
bidang_catur(14, 44, 8, 44, lewati=lambda cx, cz: abs(cx - 34) < 8 and abs(cz - 26) < 9)
bidang_catur(-44, -14, 8, 44, lewati=lambda cx, cz: abs(cx + 34) < 8 and abs(cz - 26) < 9)

# ---------------- air mancur utama (0, 22) ----------------
# Bak & mangkuk dibangun dari SEGMEN DINDING melingkar (bukan silinder
# padat) — tutup silinder padat akan menutupi cakram air di dalamnya.


def dinding_bundar(nama, r, tebal, h, gx, gz, yb, material, n):
    seg = 2 * math.pi * r / n * 1.04
    for i in range(n):
        a = i / n * math.pi * 2
        B(nama, tebal, seg, h, gx + r * math.sin(a), gz + r * math.cos(a),
          yb, material, rz=a - math.pi / 2)


FC, FZ = 0, 22
dinding_bundar("BakAir", 9, 0.7, 0.95, FC, FZ, Y0, BATU, 20)
dinding_bundar("BibirBak", 9.05, 1.05, 0.22, FC, FZ, Y0 + 0.95, BATU_T, 20)
SIL("AirLuar", 8.68, 0.05, FC, FZ, Y0 + 0.8, AIR1, sisi=24)
SIL("AirSedang", 6.5, 0.05, FC, FZ, Y0 + 0.845, AIR3, sisi=20)
SIL("AirTengah", 5.5, 0.05, FC, FZ, Y0 + 0.89, AIR2, sisi=20)
SIL("KakiTengah", 1.15, 1.0, FC, FZ, Y0 + 0.9, BATU_T, sisi=12)   # pedestal
dinding_bundar("Mangkuk2", 4.3, 0.55, 0.55, FC, FZ, Y0 + 1.85, BATU, 16)
dinding_bundar("Bibir2", 4.32, 0.85, 0.15, FC, FZ, Y0 + 2.4, BATU_T, 16)
SIL("Air2", 4.05, 0.05, FC, FZ, Y0 + 2.27, AIR1, sisi=20)
SIL("Kolom2", 0.55, 0.85, FC, FZ, Y0 + 2.4, BATU_T, sisi=10)
dinding_bundar("Mangkuk3", 1.9, 0.4, 0.4, FC, FZ, Y0 + 3.25, BATU, 12)
SIL("Air3", 1.74, 0.05, FC, FZ, Y0 + 3.5, AIR1, sisi=16)
SIL("TiangPuncak", 0.16, 0.6, FC, FZ, Y0 + 3.6, BATU_T, sisi=8)
BOL("BolaPuncak", 0.42, FC, FZ, Y0 + 4.5, EMAS_T)
# pancuran statis: jet tengah + 8 jet kecil di mangkuk 2
SIL("JetTengah", 0.34, 1.15, FC, FZ, Y0 + 3.6, AIRJET, sisi=8, r_atas=0.13)
for i in range(8):
    a = i / 8 * math.pi * 2
    SIL("JetKecil", 0.2, 0.7, FC + 3.5 * math.sin(a), FZ + 3.5 * math.cos(a),
        Y0 + 2.35, AIRJET, sisi=6, r_atas=0.08)

# ---------------- pohon, lampu, bangku, pot ----------------


def pohon(gx, gz, s=1.0, alas=Y0):
    SIL("Batang", 0.55 * s, 2.6 * s, gx, gz, alas, BATANG, sisi=7, r_atas=0.4 * s)
    BOL("DaunPohon", 2.6 * s, gx, gz, alas + 4.4 * s, DAUN)
    BOL("DaunPohon2", 1.8 * s, gx + 1.1 * s, gz + 0.6 * s, alas + 5.5 * s, DAUN2)


def pohon_besar(gx, gz):
    """Beringin besar (pola plazaRamai): batang kotak + 4 gumpalan daun."""
    B("BatangBesar", 1.1, 1.1, 4.0, gx, gz, Y0, BATANG)
    for dx, dy, dz, r in ((0, 6.0, 0, 3.6), (2.4, 5.2, 1, 2.6),
                          (-2.3, 5.4, -0.8, 2.6), (0.5, 7.6, -0.5, 2.4)):
        BOL("DaunBesar", r, gx + dx, gz + dz, Y0 + dy, DAUN2)


def lampu(gx, gz):
    SIL("KakiLampu", 0.16, 0.3, gx, gz, Y0, BESI, sisi=8)
    SIL("TiangLampu", 0.07, 3.9, gx, gz, Y0 + 0.3, BESI, sisi=8)
    BOL("KepalaLampu", 0.42, gx, gz, Y0 + 4.45, LAMPU)
    topi = SIL("TopiLampu", 0.5, 0.32, gx, gz, Y0 + 4.8, BESI, sisi=4,
               r_atas=0.02)
    topi.rotation_euler = (0, 0, math.radians(45))


def bangku(gx, gz, phi):
    """Bangku taman kayu+besi; hadap = (-sin phi, -cos phi)."""
    for lx in (-1.05, 1.05):  # rangka samping besi
        ox, oz = putar(lx, 0, phi)
        B("RangkaBangku", 0.12, 0.55, 0.55, gx + ox, gz + oz, Y0, BESI, rz=phi)
    for lz in (-0.18, 0.02, 0.22):  # bilah dudukan
        ox, oz = putar(0, lz, phi)
        B("DudukBangku", 2.4, 0.17, 0.06, gx + ox, gz + oz, Y0 + 0.55, KAYU, rz=phi)
    for dy in (0.95, 1.25):  # bilah sandaran (di belakang, lz negatif)
        ox, oz = putar(0, -0.30, phi)
        B("SandarBangku", 2.4, 0.17, 0.06, gx + ox, gz + oz, Y0 + dy, KAYU, rz=phi)
    for lx in (-1.05, 1.05):  # tiang sandaran
        ox, oz = putar(lx, -0.30, phi)
        B("TiangSandar", 0.1, 0.08, 0.8, gx + ox, gz + oz, Y0 + 0.55, BESI, rz=phi)


def pohon_pot(gx, gz):
    SIL("Pot", 0.42, 0.8, gx, gz, Y0, TERAKOTA, sisi=8, r_atas=0.55)
    SIL("BatangPot", 0.2, 1.4, gx, gz, Y0 + 0.8, BATANG, sisi=6, r_atas=0.14)
    BOL("DaunPot", 1.25, gx, gz, Y0 + 2.9, DAUN)


def meja_piknik(gx, gz, phi):
    for lz in (-0.78, 0.78):  # bangku panjang menyatu
        ox, oz = putar(0, lz, phi)
        B("BangkuPiknik", 2.2, 0.35, 0.07, gx + ox, gz + oz, Y0 + 0.48, KAYU, rz=phi)
    B("MejaPiknik", 2.2, 1.05, 0.08, gx, gz, Y0 + 0.78, KAYU, rz=phi)
    for lx in (-0.85, 0.85):
        ox, oz = putar(lx, 0, phi)
        B("KakiPiknik", 0.12, 0.95, 0.78, gx + ox, gz + oz, Y0, KAYU_TUA, rz=phi)

# lampu: ring air mancur
for i in range(8):
    a = i / 8 * math.pi * 2 + math.pi / 8
    lampu(14.5 * math.sin(a), 22 + 14.5 * math.cos(a))
# lampu: sumbu + tepi taman
for gx, gz in ((7.5, 8), (-7.5, 8), (7.5, 42), (-7.5, 42),
               (52, -9), (-52, -9), (86, -9), (-86, -9), (118, -9), (-118, -9),
               (52, 7), (-52, 7), (86, 7), (-86, 7), (118, 7), (-118, 7),
               (72, 0), (-72, 0), (112, 0), (-112, 0)):
    lampu(gx, gz)
# bangku: ring menghadap air mancur
for i in range(8):
    a = i / 8 * math.pi * 2
    bangku(11.8 * math.sin(a), 22 + 11.8 * math.cos(a), a)
# bangku posisi live BANGKU_PLAZA + tepi jalur
bangku(24, 28, 0)
bangku(-24, 28, 0)
bangku(24, 2, math.pi)
bangku(-24, 2, math.pi)
bangku(-9.8, 8, -math.pi / 2)
bangku(9.8, 8, math.pi / 2)
bangku(-9.8, 42, -math.pi / 2)
bangku(9.8, 42, math.pi / 2)
# pohon pot posisi live
for gx, gz in ((52, 28), (-52, 28), (52, 2), (-52, 2)):
    pohon_pot(gx, gz)

# ---------------- taman simetris ----------------


def taman(gx0, gx1, gz0, gz1, celah_sisi, seed):
    """Petak rumput berhedge simetris: jalan gravel silang, bed bunga
    di dua sisi panjang, semak bulat. celah_sisi: 'S'/'N' sisi panjang
    yang diberi celah masuk di tengah."""
    rnd = random.Random(seed)
    w, d = gx1 - gx0, gz1 - gz0
    cx, cz = (gx0 + gx1) / 2, (gz0 + gz1) / 2
    B("Rumput", w, d, 0.06, cx, cz, Y0, RUMPUT)
    # hedge keliling (tebal 0.45, tinggi 0.55), inset 0.5
    hx0, hx1, hz0, hz1 = gx0 + 0.5, gx1 - 0.5, gz0 + 0.5, gz1 - 0.5
    for gz_h, sisi in ((hz0, "N"), (hz1, "S")):
        if celah_sisi == sisi:
            seg = (hx1 - hx0) / 2 - 2.0
            B("Hedge", seg, 0.45, 0.55, hx0 + seg / 2, gz_h, Y0 + 0.06, HEDGE)
            B("Hedge", seg, 0.45, 0.55, hx1 - seg / 2, gz_h, Y0 + 0.06, HEDGE)
        else:
            B("Hedge", hx1 - hx0, 0.45, 0.55, cx, gz_h, Y0 + 0.06, HEDGE)
    B("Hedge", 0.45, hz1 - hz0, 0.55, hx0, cz, Y0 + 0.06, HEDGE)
    B("Hedge", 0.45, hz1 - hz0, 0.55, hx1, cz, Y0 + 0.06, HEDGE)
    # jalan gravel silang
    B("GravelX", w - 2, 1.8, 0.03, cx, cz, Y0 + 0.06, GRAVEL)
    B("GravelZ", 1.8, d - 2, 0.03, cx, cz, Y0 + 0.06, GRAVEL)
    # bed bunga + bunga di sepanjang dua sisi panjang (di dalam hedge)
    bi = 0
    for gz_b in (hz0 + 1.15, hz1 - 1.15):
        B("BedBunga", hx1 - hx0 - 3, 1.3, 0.16, cx, gz_b, Y0 + 0.06, TANAH)
        fx = hx0 + 2.2
        while fx < hx1 - 2.0:
            BOL("Bunga", 0.21, fx, gz_b + (0.3 if bi % 2 else -0.3),
                Y0 + 0.38, MATS_BUNGA[bi % len(MATS_BUNGA)], sub=0)
            fx += 1.5
            bi += 1
    # semak bulat: sudut + tepi jalan silang + gugus tengah
    for sx, sz in ((hx0 + 2.6, hz0 + 2.6), (hx1 - 2.6, hz0 + 2.6),
                   (hx0 + 2.6, hz1 - 2.6), (hx1 - 2.6, hz1 - 2.6),
                   (cx - 4.5, cz - 3.2), (cx + 4.5, cz - 3.2),
                   (cx - 4.5, cz + 3.2), (cx + 4.5, cz + 3.2),
                   (cx, cz - 5.5), (cx, cz + 5.5)):
        BOL("Semak", 0.9, sx, sz, Y0 + 0.75, DAUN if (bi % 2 == 0) else DAUN2)
        bi += 1
    return rnd


# taman utara (celah di sisi selatan, menghadap pita tengah)
taman(48, 124, -58, -12, "S", 11)
taman(-124, -48, -58, -12, "S", 12)
# taman selatan (celah di sisi utara)
taman(48, 124, 10, 44, "N", 13)
taman(-124, -48, 10, 44, "N", 14)
# meja piknik di taman selatan
meja_piknik(70, 20, 0)
meja_piknik(-70, 20, 0)
meja_piknik(100, 34, math.pi / 2)
meja_piknik(-100, 34, math.pi / 2)
# pohon di dalam taman (posisi mengikuti pohon live, digeser ke petak)
for gx, gz in ((60, -45), (-60, -45), (95, -45), (-95, -45),
               (60, 42), (-60, 42), (95, 42), (-95, 42)):
    pohon(gx, gz, alas=Y0 + 0.06)
pohon_besar(120, 34)
pohon_besar(-120, 34)
# pohon peneduh tepi plaza
for gx in (48, -48, 84, -84, 120, -120):
    pohon(gx, -61.5)
    pohon(gx, 61.5)
for gz in (-30, 0, 30):
    pohon(-126.5, gz)
    pohon(126.5, gz)

# ---------------- tugu matahari emas (0, 42.5) ----------------
TC, TZ = 0, 42.5
SIL("DasarTugu", 3.2, 0.4, TC, TZ, Y0, BATU_T, sisi=20)
SIL("AnakTugu", 2.4, 0.35, TC, TZ, Y0 + 0.4, BATU, sisi=20)
ob = SIL("Obelisk", 1.5, 6.5, TC, TZ, Y0 + 0.75, KREM, sisi=4, r_atas=0.85)
ob.rotation_euler = (0, 0, math.radians(45))
sab = SIL("SabukTugu", 1.48, 0.5, TC, TZ, Y0 + 2.2, TERAKOTA, sisi=4,
          r_atas=1.38)
sab.rotation_euler = (0, 0, math.radians(45))
SIL("TiangMatahari", 0.09, 1.7, TC, TZ, Y0 + 7.25, EMAS, sisi=8)
# cakram matahari emas menghadap utara-selatan + 8 sinar + bola pusat
cak = SIL("CakramMatahari", 1.15, 0.18, TC, TZ, Y0 + 8.81, EMAS_T, sisi=20)
cak.rotation_euler = (math.radians(90), 0, 0)
for i in range(8):
    a = i / 8 * math.pi * 2
    r_ = bpy.ops.mesh.primitive_cube_add(
        size=1, location=(TC + 1.62 * math.sin(a), -TZ, Y0 + 8.9 + 1.62 * math.cos(a)))
    o = bpy.context.active_object
    o.name = "SinarMatahari"
    o.dimensions = (0.3, 0.14, 0.95)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = (0, a, 0)
    o.data.materials.append(EMAS_T)
BOL("PusatMatahari", 0.38, TC, TZ, Y0 + 8.9, EMAS)

# ---------------- papan informasi (posisi live) ----------------


def papan_besar(gx, gz, phi, berkas, nama_tex, tiang_h, panel_w, panel_h,
                panel_y, tiang_dx, balok=False):
    """Papan kayu dua tiang + panel bertekstur di wajah depan.
    hadap = (-sin phi, -cos phi) seperti bangku/papan live."""
    for lx in (-tiang_dx, tiang_dx):
        ox, oz = putar(lx, 0, phi)
        B("TiangPapan", 0.5, 0.5, tiang_h, gx + ox, gz + oz, Y0, KAYU, rz=phi)
    if balok:
        B("BalokPapan", panel_w + 0.8, 0.7, 0.35, gx, gz, Y0 + tiang_h - 0.05,
          KAYU, rz=phi)
    B("PanelPapan", panel_w, 0.3, panel_h, gx, gz, Y0 + panel_y - panel_h / 2,
      KAYU, rz=phi)
    ox, oz = putar(0, 0.17, phi)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(gx + ox, -(gz + oz),
                                                       Y0 + panel_y))
    p_ = bpy.context.active_object
    p_.name = "MukaPapan"
    p_.dimensions = (panel_w - 0.4, panel_h - 0.4, 0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    # rotasi dua tahap supaya pasti: tegakkan dulu (hadap +Y), terapkan,
    # baru putar terhadap sumbu tegak sebesar phi
    p_.rotation_euler = (math.radians(-90), 0, 0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    p_.rotation_euler = (0, 0, phi)
    uvl = p_.data.uv_layers.active
    for loop in uvl.data:
        loop.uv.x = 1.0 - loop.uv.x
        loop.uv.y = 1.0 - loop.uv.y
    p_.data.materials.append(mat_teks(nama_tex, berkas))


# papan raksasa timur (34, 26), hadap barat-laut (pola live rotY pi+0.45)
papan_besar(34, 26, 0.45, "papan-plaza.png", "MatPapanPlaza",
            6.0, 13.5, 7.6, 7.4, 5.4)
# papan rencana barat (-34, 26), hadap timur-laut (pola live rotY pi-0.45)
papan_besar(-34, 26, -0.45, "papan-rencana.png", "MatPapanRencana",
            7.6, 12.6, 7.0, 3.9, 6.2, balok=True)

# ---------------- statistik + ekspor ----------------
objek = [o for o in KOL.objects if o.type == "MESH"]
tris = 0
for o in objek:
    for p in o.data.polygons:
        tris += p.loop_total - 2
print("STATS objek=%d tris=%d" % (len(objek), tris))

bpy.ops.object.select_all(action="DESELECT")
for o in objek:
    o.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=os.path.join(OUT, "plaza.glb"),
    export_format="GLB", use_selection=True, export_apply=True)
print("EXPORT_OK")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "plaza.blend"))
print("SAVE_OK")

# ---------------- rig render (tidak ikut diekspor) ----------------
bpy.context.view_layer.active_layer_collection = \
    bpy.context.view_layer.layer_collection
# massa kasar Istana GLB baru sebagai konteks (RENDER SAJA, bukan aset)
box("KonteksIstana", 44, 36, 13, 0, 36, 6.5, KREM)
pyr = silinder("KonteksAtap", 1.0, 6, 0, 36, 16, HIJAU_PITA, sisi=4,
               r_atas=0.01)
pyr.rotation_euler = (0, 0, math.radians(45))
pyr.scale = (24, 20, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
box("KonteksBusway", 260, 14, 0.06, 0, -54, Y0 + 0.01,
    mat("AspalMerahRender", hx(0x8a3a30)))
silinder("TanahRender", 320, 0.01, 0, 0, -0.03,
         mat("TanahRender", (0.55, 0.62, 0.45)), sisi=32)
bpy.ops.object.light_add(type="SUN", location=(60, -40, 90))
sun = bpy.context.active_object
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
world = bpy.data.worlds.new("Dunia")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.80, 0.87, 0.95, 1.0)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.55

bpy.ops.object.camera_add()
cam = bpy.context.active_object
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.device = "CPU"
scene.render.resolution_x = 1400
scene.render.resolution_y = 1000


def potret(pos, target, berkas, lens=35):
    cam.data.lens = lens
    cam.location = pos
    arah = Vector(target) - Vector(pos)
    cam.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, berkas)
    bpy.ops.render.render(write_still=True)
    print("RENDER_OK", berkas)


# udara miring dari tenggara (game) = Blender (x, -z selatan, tinggi)
potret((105, -95, 85), (0, 5, 0), "preview-udara.png", lens=32)
# dari tanah di jalur utama menghadap istana (air mancur di tengah);
# kamera di antara pad air mancur & pad tugu — BUKAN di sumbu persis
# (tugu berdiri di sumbu z 42.5)
potret((0, -36.5, 1.7), (0, -5, 3.5), "preview-jalur.png", lens=38)
# 3/4 rendah dari barat-daya
potret((-70, -58, 12), (0, 0, 2), "preview-34.png", lens=35)
# cek muka papan raksasa dari depan (teks tidak boleh cermin)
potret((16, -42, 3.2), (34, -26, 7.2), "preview-papan.png", lens=40)
print("SELESAI")
