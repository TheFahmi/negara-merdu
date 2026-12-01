#!/usr/bin/env python3
"""Warteg (Warung Tegal) Bahari — Negara Merdu. Box modeling murni
(primitif bpy), gaya low-poly flat Merdu. Satuan = meter game (patokan
Warung Madura: gedung 9x5 m, tapak 11x8,6 m, menghadap -z game).
Di Blender: depan warung = +Y (hasil ekspor glTF: depan jadi -Z).
Tanah di z=0. Ciri utama: etalase kaca besar 3 tingkat berisi nampan
lauk warna-warni di depan, papan biru "WARTEG BAHARI", meja + bangku
panjang, papan menu & harga.

Jalan: blender -b -P build_warteg.py
Hasil (folder out/ di sebelah skrip): warteg.glb, warteg.blend,
preview-depan.png, preview-34.png, preview-etalase.png.
Butuh papan.png + menu.png (dari buat_tekstur_papan.py) di folder sama."""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector

SINI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SINI, "out")
os.makedirs(OUT, exist_ok=True)
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

KOL = bpy.data.collections.new("Warteg")
scene.collection.children.link(KOL)
lc = bpy.context.view_layer.layer_collection.children["Warteg"]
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


PUTIH = mat("DindingPutih", (0.96, 0.95, 0.90))
KREM = mat("KremDalam", (0.93, 0.89, 0.78))
BIRU = mat("BiruBahari", (0.10, 0.36, 0.62))
BIRU_MUDA = mat("BiruMuda", (0.35, 0.62, 0.85))
BIRU_TUA = mat("BiruTua", (0.05, 0.22, 0.42))
SENG = mat("SengAtap", (0.42, 0.52, 0.62), rough=0.7)
KAYU = mat("KayuCoklat", (0.48, 0.30, 0.15))
KAYU_TUA = mat("KayuTua", (0.36, 0.22, 0.11))
BETON = mat("BetonLantai", (0.76, 0.74, 0.69))
TANAH = mat("TanahPasir", (0.85, 0.77, 0.56))
KACA = mat("FlatGlass", (0.62, 0.84, 0.90), alpha=0.30, rough=0.12)
BESI = mat("BesiTerang", (0.75, 0.76, 0.78), rough=0.35)
GELAP = mat("BesiGelap", (0.16, 0.16, 0.17), rough=0.6)
PUTIH_BARANG = mat("PutihBarang", (0.95, 0.95, 0.92))
GALON = mat("GalonBiru", (0.15, 0.40, 0.78), rough=0.35)
KARUNG = mat("KarungBeras", (0.78, 0.68, 0.48))
KAIN = mat("KainTirai", (0.85, 0.45, 0.13), rough=1.0)
KAIN_TUA = mat("KainTiraiTua", (0.65, 0.32, 0.08), rough=1.0)
TEH = mat("TehGelas", (0.85, 0.55, 0.15), rough=0.3)
GELAS_PLASTIK = mat("GelasPlastik", (0.75, 0.88, 0.95), rough=0.3)

# warna lauk di nampan etalase (pekat supaya terbaca dari jauh)
LAUK = {
    "rendang": mat("LaukRendang", (0.30, 0.13, 0.05), rough=0.7),
    "ayam": mat("LaukAyam", (0.92, 0.38, 0.05), rough=0.7),
    "sayur": mat("LaukSayur", (0.15, 0.50, 0.12), rough=0.8),
    "sambal": mat("LaukSambal", (0.85, 0.08, 0.05), rough=0.6),
    "ikan": mat("LaukIkan", (0.50, 0.28, 0.10), rough=0.7),
    "tempe": mat("LaukTempe", (0.72, 0.48, 0.22), rough=0.8),
    "mie": mat("LaukMie", (0.98, 0.72, 0.15), rough=0.8),
    "tahu": mat("LaukTahu", (0.94, 0.90, 0.78), rough=0.8),
    "perkedel": mat("LaukPerkedel", (0.55, 0.32, 0.10), rough=0.8),
    "telur": mat("LaukTelur", (0.95, 0.75, 0.15), rough=0.5),
}

# ---------------- helper bentuk ----------------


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


def silinder(nama, r, h, x, y, z, material, sisi=14):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=sisi, radius=r, depth=h, location=(x, y, z))
    o = bpy.context.active_object
    o.name = nama
    if material:
        o.data.materials.append(material)
    return o


def bola(nama, r, x, y, z, material):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=10, ring_count=6, radius=r, location=(x, y, z))
    o = bpy.context.active_object
    o.name = nama
    if material:
        o.data.materials.append(material)
    return o


def segitiga_prisma(nama, xc, tebal, titik, material):
    """Prisma segitiga tipis sejajar sumbu X. titik = [(y,z) x3]."""
    x0, x1 = xc - tebal / 2, xc + tebal / 2
    verts = [(x0, y, z) for (y, z) in titik] + [(x1, y, z) for (y, z) in titik]
    faces = [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
    me = bpy.data.meshes.new(nama)
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nama, me)
    KOL.objects.link(o)
    if material:
        me.materials.append(material)
    return o


# ---------------- tanah & lantai ----------------
box("AlasTanah", 11.0, 8.6, 0.12, 0, 0.35, 0.06, TANAH)
box("Lantai", 9.9, 5.9, 0.14, 0, -0.5, 0.13, BETON)        # y -3.45..2.45
box("LantaiTeras", 9.9, 2.3, 0.12, 0, 3.3, 0.12, BETON)    # y 2.15..4.45

# ---------------- dinding (gedung x -4.5..4.5, y -3..2, tinggi s/d 3.14) ----------------
box("DindingBelakang", 9.0, 0.15, 3.0, 0, -2.925, 1.64, PUTIH)
box("DindingKiri", 0.15, 5.0, 3.0, -4.425, -0.5, 1.64, PUTIH)
# kanan: ada pintu samping di y -0.6..0.6
box("DindingKananDepan", 0.15, 1.4, 3.0, 4.425, 1.3, 1.64, PUTIH)
box("DindingKananBelakang", 0.15, 2.4, 3.0, 4.425, -1.8, 1.64, PUTIH)
box("LintelPintuSamping", 0.15, 1.2, 0.84, 4.425, 0, 2.72, PUTIH)
box("PintuSamping", 0.08, 1.05, 2.05, 4.44, 0, 1.17, KAYU_TUA)
box("GagangPintu", 0.07, 0.07, 0.07, 4.38, -0.36, 1.15, BIRU_MUDA)
box("AnakTanggaSamping", 0.55, 1.2, 0.12, 4.8, 0, 0.06, BETON)
# depan terbuka: pilar + balok biru (etalase x -4.3..2.2, area makan x 2.2..4.5)
for px in (-4.4, 2.2, 4.4):
    box("PilarDepan", 0.2, 0.15, 3.0, px, 1.925, 1.64, PUTIH)
    box("KakiPilarBiru", 0.24, 0.19, 0.9, px, 1.925, 0.65, BIRU)
box("BalokAtasDepan", 9.0, 0.15, 0.64, 0, 1.925, 2.82, BIRU)
# lis biru muda keliling bawah dinding luar (khas Bahari)
box("LisBawahKiri", 0.17, 5.0, 0.5, -4.425, -0.5, 0.45, BIRU_MUDA)
box("LisBawahBelakang", 9.0, 0.17, 0.5, 0, -2.925, 0.45, BIRU_MUDA)
box("LisBawahKanan", 0.17, 5.0, 0.5, 4.425, -0.5, 0.45, BIRU_MUDA)

# ---------------- atap pelana seng (puncak y=-0.5, z 4.26; eave z 3.10) ----------------
segitiga_prisma("GableDepan", 4.42, 0.16,
                [(-3.0, 3.14), (2.0, 3.14), (-0.5, 4.26)], PUTIH)
segitiga_prisma("GableBelakang", -4.42, 0.16,
                [(-3.0, 3.14), (2.0, 3.14), (-0.5, 4.26)], PUTIH)
box("AtapDepan", 9.9, 3.45, 0.09, 0, 1.025, 3.68, SENG, rx=2.779)
box("AtapBelakang", 9.9, 3.45, 0.09, 0, -2.025, 3.68, SENG, rx=0.363)
box("NokAtap", 9.9, 0.32, 0.1, 0, -0.5, 4.3, BIRU_TUA)
box("LisAtapDepan", 9.9, 0.1, 0.22, 0, 2.32, 3.04, BIRU)

# ---------------- papan nama (tekstur canvas) ----------------
def material_tekstur(nama, berkas):
    img = bpy.data.images.load(os.path.join(SINI, berkas))
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def plane_teks(nama, lebar, tinggi, x, y, z, material):
    """Plane bertekstur menghadap +Y; UV dicerminkan supaya teks terbaca
    benar dari depan (pola Warung Madura)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z))
    pl = bpy.context.active_object
    pl.name = nama
    pl.dimensions = (lebar, tinggi, 0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    pl.rotation_euler = (math.radians(-90), 0, 0)
    uvl = pl.data.uv_layers.active
    for loop in uvl.data:
        loop.uv.x = 1.0 - loop.uv.x
        loop.uv.y = 1.0 - loop.uv.y
    pl.data.materials.append(material)
    return pl


mpapan = material_tekstur("PapanNama", "papan.png")
box("PapanNamaBesar", 8.6, 0.14, 0.86, 0, 2.20, 2.69, BIRU_TUA)
plane_teks("PapanNamaDepan", 8.6, 0.86, 0, 2.272, 2.69, mpapan)
box("BraketPapanKiri", 0.08, 0.26, 0.4, -3.4, 2.06, 2.60, GELAP)
box("BraketPapanKanan", 0.08, 0.26, 0.4, 3.4, 2.06, 2.60, GELAP)

# ---------------- etalase kaca besar (x -4.3..2.2, muka y=2.05) ----------------
EX = -1.05  # tengah etalase
box("KonterDasar", 6.5, 0.62, 0.82, EX, 1.74, 0.61, BIRU)
box("KonterAtas", 6.6, 0.7, 0.05, EX, 1.74, 1.045, PUTIH_BARANG)
box("PanelDalamEtalase", 6.4, 0.05, 1.5, EX, 1.44, 1.79, KREM)
RAK_Z = (1.12, 1.56, 2.00)
for j, rz_rak in enumerate(RAK_Z):
    box("RakEtalase%d" % j, 6.3, 0.5, 0.04, EX, 1.73, rz_rak, KAYU)

# susunan lauk per rak (8 nampan per rak)
SUSUNAN = [
    ["rendang", "ayam", "sayur", "ikan", "tempe", "mie", "tahu", "sambal"],
    ["telur", "rendang", "ayam", "perkedel", "sayur", "ikan", "mie", "tempe"],
    ["sambal", "telur", "tahu", "ayam", "rendang", "sayur", "tempe", "ikan"],
]
for j, rz_rak in enumerate(RAK_Z):
    for i, jenis in enumerate(SUSUNAN[j]):
        tx = -4.14 + i * 0.775 + 0.31
        tz = rz_rak + 0.02
        box("Nampan", 0.62, 0.40, 0.05, tx, 1.73, tz + 0.025, BESI)
        box("Lauk_" + jenis, 0.54, 0.33, 0.11, tx, 1.73, tz + 0.105, LAUK[jenis])
        if jenis == "telur":
            for ex in (-0.15, 0.0, 0.15):
                bola("TelurBulatan", 0.048, tx + ex, 1.73, tz + 0.185, LAUK["telur"])
        elif jenis == "ayam":
            box("PotonganAyam", 0.17, 0.12, 0.09, tx - 0.1, 1.73, tz + 0.20,
                LAUK["ayam"], rz=0.4)
            box("PotonganAyam", 0.15, 0.11, 0.08, tx + 0.12, 1.73, tz + 0.195,
                LAUK["ayam"], rz=-0.3)
        else:
            box("GundukLauk", 0.40, 0.24, 0.05, tx, 1.73, tz + 0.185, LAUK[jenis])
# tumpukan piring di ujung kiri atas konter (di dalam kaca)
for k in range(6):
    silinder("TumpukPiring", 0.11, 0.018, -3.95, 1.74, 1.085 + k * 0.02,
             PUTIH_BARANG, sisi=12)
# kaca + bingkai etalase
box("KacaEtalaseDepan", 6.5, 0.03, 1.5, EX, 2.045, 1.79, KACA)
box("KacaEtalaseAtas", 6.5, 0.6, 0.03, EX, 1.74, 2.555, KACA)
box("KacaEtalaseKiri", 0.03, 0.56, 1.5, -4.285, 1.75, 1.79, KACA)
box("KacaEtalaseKanan", 0.03, 0.56, 1.5, 2.185, 1.75, 1.79, KACA)
for i, fx in enumerate((-4.3, -2.675, -1.05, 0.575, 2.2)):
    box("TiangKaca%d" % i, 0.07, 0.07, 1.54, fx, 2.03, 1.79, BIRU)
box("RelKacaAtas", 6.5, 0.08, 0.07, EX, 2.03, 2.56, BIRU)
box("RelKacaBawah", 6.5, 0.08, 0.07, EX, 2.03, 1.02, BIRU)

# ---------------- tirai kain separuh (ujung kanan etalase) ----------------
rod = silinder("BatangTirai", 0.02, 1.0, 1.70, 2.10, 2.58, GELAP, sisi=8)
rod.rotation_euler = (0, math.radians(90), 0)
box("TiraiKain", 0.9, 0.03, 1.25, 1.70, 2.10, 1.94, KAIN)
box("TiraiLipatan1", 0.06, 0.045, 1.25, 1.32, 2.10, 1.94, KAIN_TUA)
box("TiraiLipatan2", 0.06, 0.045, 1.25, 2.08, 2.10, 1.94, KAIN_TUA)
box("TiraiBawah", 0.9, 0.035, 0.08, 1.70, 2.10, 1.34, KAIN_TUA)

# ---------------- papan menu & harga (kanan etalase) ----------------
mmenu = material_tekstur("PapanMenu", "menu.png")
box("PapanMenuBelakang", 0.95, 0.05, 1.25, 2.78, 2.03, 1.80, BIRU_TUA)
plane_teks("PapanMenuDepan", 0.95, 1.25, 2.78, 2.058, 1.80, mmenu)

# ---------------- dapur terbuka (belakang etalase) ----------------
# kompor + panci besar (kiri)
box("Kompor", 1.1, 0.55, 0.56, -3.6, 0.7, 0.48, GELAP)
silinder("PanciBesar", 0.26, 0.30, -3.85, 0.7, 0.91, BESI)
silinder("TutupPanci", 0.27, 0.04, -3.85, 0.7, 1.08, BESI)
silinder("PanciKedua", 0.20, 0.24, -3.35, 0.7, 0.88, BESI)
# meja dapur panjang
box("MejaDapurAtas", 4.9, 0.6, 0.05, -0.45, 0.75, 0.945, KAYU)
for px, py in ((-2.35, -0.24), (2.35, -0.24), (-2.35, 0.24), (2.35, 0.24)):
    box("KakiMejaDapur", 0.06, 0.06, 0.72, -0.45 + px, 0.75 + py, 0.56, KAYU_TUA)
# rice cooker + wajan + panci di meja dapur
silinder("RiceCooker", 0.21, 0.26, 0.6, 0.75, 1.10, PUTIH_BARANG)
silinder("TutupRiceCooker", 0.22, 0.05, 0.6, 0.75, 1.255, PUTIH_BARANG)
box("TombolRiceCooker", 0.06, 0.03, 0.05, 0.6, 0.97, 1.10, GELAP)
silinder("Wajan", 0.18, 0.12, -1.6, 0.75, 1.03, GELAP)
silinder("PanciMeja", 0.15, 0.18, -2.2, 0.75, 1.06, BESI)
# rak bumbu di dinding belakang
box("RakBumbu", 2.4, 0.25, 0.04, -1.2, -2.78, 1.9, KAYU)
WARNA_BUMBU = [(0.85, 0.15, 0.12), (0.95, 0.60, 0.10), (0.20, 0.60, 0.25),
               (0.95, 0.80, 0.15), (0.60, 0.20, 0.70), (0.15, 0.35, 0.80)]
for i, c in enumerate(WARNA_BUMBU):
    box("BotolBumbu", 0.16, 0.14, 0.3, -2.15 + i * 0.38, -2.78, 2.07,
        mat("Bumbu%d" % i, c, rough=0.6))
silinder("Ember", 0.16, 0.3, 1.8, 0.9, 0.35, BIRU_MUDA)

# ---------------- stasiun minum (dalam kanan) ----------------
box("MejaMinumAtas", 0.8, 0.45, 0.04, 3.45, 1.5, 0.79, KAYU)
for px, py in ((-0.34, -0.17), (0.34, -0.17), (-0.34, 0.17), (0.34, 0.17)):
    box("KakiMejaMinum", 0.05, 0.05, 0.58, 3.45 + px, 1.5 + py, 0.49, KAYU_TUA)
box("Dispenser", 0.34, 0.34, 0.55, 3.28, 1.5, 1.085, PUTIH_BARANG)
silinder("GalonDispenser", 0.145, 0.42, 3.28, 1.5, 1.57, GALON)
silinder("TekoTeh", 0.10, 0.17, 3.62, 1.42, 0.895, BESI)
box("RakGelas", 0.4, 0.26, 0.03, 3.5, 1.62, 0.825, KAYU_TUA)
for gx in (-0.12, 0.0, 0.12):
    silinder("GelasPlastik", 0.035, 0.09, 3.5 + gx, 1.62, 0.885, GELAS_PLASTIK, sisi=10)

# ---------------- meja panjang + bangku panjang ----------------
def meja_bangku(cx, cy):
    box("MejaPanjang", 1.8, 0.7, 0.05, cx, cy, 0.745, KAYU)
    for px, py in ((-0.8, -0.28), (0.8, -0.28), (-0.8, 0.28), (0.8, 0.28)):
        box("KakiMejaPanjang", 0.06, 0.06, 0.52, cx + px, cy + py, 0.46, KAYU_TUA)
    for sisi_b in (-0.55, 0.55):
        box("BangkuPanjang", 1.7, 0.3, 0.04, cx, cy + sisi_b, 0.62, KAYU)
        for px in (-0.7, 0.7):
            box("KakiBangku", 0.06, 0.24, 0.4, cx + px, cy + sisi_b, 0.40, KAYU_TUA)


meja_bangku(-2.0, 3.45)   # set teras
meja_bangku(3.3, 0.3)     # set dalam kanan
# piring + gelas teh di meja teras
silinder("PiringMeja", 0.10, 0.02, -2.45, 3.30, 0.78, PUTIH_BARANG, sisi=12)
silinder("PiringMeja", 0.10, 0.02, -1.55, 3.60, 0.78, PUTIH_BARANG, sisi=12)
silinder("GelasTeh", 0.04, 0.10, -2.10, 3.62, 0.82, TEH, sisi=10)
silinder("GelasTeh", 0.04, 0.10, -1.85, 3.28, 0.82, TEH, sisi=10)
silinder("TekoMeja", 0.08, 0.14, -2.0, 3.45, 0.84, BESI)
# piring + gelas di meja dalam
silinder("PiringMejaDalam", 0.10, 0.02, 3.05, 0.18, 0.78, PUTIH_BARANG, sisi=12)
silinder("GelasTehDalam", 0.04, 0.10, 3.55, 0.42, 0.82, TEH, sisi=10)

# ---------------- kursi plastik ----------------
def kursi(x, y, rz, material):
    c, s = math.cos(rz), math.sin(rz)

    def putar(px, py):
        return (x + px * c - py * s, y + px * s + py * c)

    for px, py in ((-0.18, -0.16), (0.18, -0.16), (-0.18, 0.16), (0.18, 0.16)):
        wx, wy = putar(px, py)
        box("KakiKursi", 0.05, 0.05, 0.44, wx, wy, 0.34, material, rz=rz)
    wx, wy = putar(0, 0)
    box("DudukKursi", 0.44, 0.42, 0.05, wx, wy, 0.585, material, rz=rz)
    wx, wy = putar(0, -0.185)
    box("SandaranKursi", 0.44, 0.05, 0.5, wx, wy, 0.84, material, rz=rz, rx=-0.1)


kursi(-3.7, 3.95, 0.5, mat("KursiBiru", (0.15, 0.35, 0.80), rough=0.5))
kursi(0.3, 4.05, -0.4, mat("KursiPutih", (0.92, 0.92, 0.90), rough=0.5))
kursi(1.15, 3.6, 2.8, mat("KursiBiruMuda", (0.35, 0.62, 0.85), rough=0.5))

# ---------------- karung beras & galon (sudut) ----------------
def karung(x, y, z_dasar, rz=0.0):
    box("KarungBeras", 0.55, 0.4, 0.72, x, y, z_dasar + 0.36, KARUNG, rz=rz)
    box("LipatanKarung", 0.44, 0.3, 0.12, x, y, z_dasar + 0.78, KARUNG, rz=rz)


karung(-4.15, 2.75, 0.18)
karung(-3.5, 2.62, 0.18, rz=0.4)
for i in range(3):
    gx = 3.35 + i * 0.45
    silinder("Galon", 0.155, 0.46, gx, 3.25, 0.41, GALON)
    silinder("LeherGalon", 0.05, 0.09, gx, 3.25, 0.68, GALON, sisi=8)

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
    filepath=os.path.join(OUT, "warteg.glb"),
    export_format="GLB", use_selection=True, export_apply=True)
print("EXPORT_OK")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "warteg.blend"))
print("SAVE_OK")

# kaca dibuat lebih bening khusus render preview (GLB sudah diekspor
# dengan alpha 0.30; di game material "FlatGlass" diatur transparan)
KACA.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.10

# ---------------- rig render (tidak ikut diekspor) ----------------
bpy.context.view_layer.active_layer_collection = \
    bpy.context.view_layer.layer_collection
silinder("LantaiRender", 30, 0.01, 0, 0, -0.02, mat("TanahRender", (0.55, 0.62, 0.45)), sisi=32)
bpy.ops.object.light_add(type="SUN", location=(6, -8, 12))
sun = bpy.context.active_object
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
# lampu isi etalase khusus preview (matahari rig ada di belakang gedung,
# jadi muka lauk gelap; lampu titik ini di dalam kabinet etalase, di depan
# nampan — TIDAK ikut tersimpan/terekspor ke GLB)
bpy.ops.object.light_add(type="POINT", location=(-1.05, 1.95, 1.60))
pl2 = bpy.context.active_object
pl2.name = "LampuEtalase"
pl2.data.energy = 8.0
pl2.data.color = (1.0, 0.95, 0.85)
world = bpy.data.worlds.new("Dunia")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.80, 0.87, 0.95, 1.0)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.55

bpy.ops.object.camera_add()
cam = bpy.context.active_object
scene.camera = cam
cam.data.lens = 40
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.device = "CPU"
scene.render.resolution_x = 1000
scene.render.resolution_y = 1000


def potret(pos, target, berkas):
    cam.location = pos
    arah = Vector(target) - Vector(pos)
    cam.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, berkas)
    bpy.ops.render.render(write_still=True)
    print("RENDER_OK", berkas)


potret((0, 14.5, 3.2), (0, 0.3, 1.5), "preview-depan.png")
potret((10.5, 11.0, 6.8), (0, 0.2, 1.3), "preview-34.png")
potret((0.8, 6.2, 2.1), (-1.1, 2.0, 1.75), "preview-etalase.png")
print("SELESAI")
