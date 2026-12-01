#!/usr/bin/env python3
"""Toko Pancing — Negara Merdu (Blok 1882, owner @drennvanzz_).
Box modeling murni (primitif bpy), gaya low-poly flat Merdu.
Replika model prosedural live di web/game/fasilitas.js (toko_pancing):
gedung krem + papan TOKO PANCING + kanopi + etalase joran + papan
harga + papan owner + kolam pancing & dermaga di sisi timur blok.

Konvensi (sama seperti Warung Madura): satuan = meter game; di
Blender depan toko (utara game, -z) = +Y, tanah di z=0; ekspor glTF
membuat depan jadi -Z game. Helper kotak()/silinder() menerima
koordinat GAME (x timur, z selatan, y tinggi-pusat) dan mengonversi.

Jalan: blender -b -P build_toko_pancing.py
Butuh papan-*.png (dari buat_tekstur_papan.py) di folder yang sama.
Hasil di out/: toko-pancing.glb, toko-pancing.blend, preview-*.png.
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
random.seed(1882)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

KOL = bpy.data.collections.new("TokoPancing")
scene.collection.children.link(KOL)
lc = bpy.context.view_layer.layer_collection.children["TokoPancing"]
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


KREM = mat("DindingKrem", hx(0xf3e9d2))
GENTENG = mat("GentengTerakota", (0.66, 0.31, 0.21))  # arahan brief (live: hijau 0x2f7a63)
KAYU = mat("KayuCoklat", hx(0x7a4a21))
KAYU_TUA = mat("KayuTua", (0.36, 0.22, 0.11))
DERMAGA = mat("KayuDermaga", hx(0xa9743f))
DERMAGA_GELAP = mat("KayuDermagaGelap", hx(0x8a5a30))
JORAN = mat("Joran", hx(0x9c6a38))
REEL = mat("Reel", hx(0x37474f), rough=0.6)
KANOPI = mat("KanopiMerah", hx(0xe86a5e))
KANOPI_TUA = mat("KanopiMerahTua", hx(0xc9503f))
KACA = mat("FlatGlass", hx(0xbfe8f5), alpha=0.35, rough=0.12)
PASIR = mat("TanahPasir", hx(0xd9c58f))
RUMPUT = mat("RumputBlok", hx(0x57a047))
SEMAK = mat("Semak", hx(0x3f8a45))
AIR1 = mat("AirDangkal", hx(0x8fd0df), rough=0.15)
AIR2 = mat("AirTengah", hx(0x4fa9c9), rough=0.15)
AIR3 = mat("AirDalam", hx(0x2f86ad), rough=0.15)
TERATAI = mat("Teratai", hx(0x3f8f4f), rough=0.6)
BUNGA = mat("BungaTeratai", (0.95, 0.55, 0.65), rough=0.6)
EMBER_M = mat("EmberMerah", hx(0xe86a5e), rough=0.6)
EMBER_K = mat("EmberKuning", hx(0xf2b13d), rough=0.6)
EMBER_B = mat("EmberBiru", hx(0x57b7d6), rough=0.6)
PUTIH = mat("Putih", (0.97, 0.97, 0.96), rough=0.7)
KURSI = mat("KursiPancing", hx(0x2f7a63), rough=0.6)
BATU = mat("Batu", hx(0x9e9e9e))
BATANG = mat("Batang", hx(0x7a5030))
ILALANG = mat("Ilalang", hx(0x5da24a))
IKAN = mat("Ikan", hx(0xf2a33a), rough=0.6)
EKOR = mat("IkanEkor", hx(0xe0782a), rough=0.6)
WARNA_DAUN = [hx(v) for v in (0x4da653, 0x3f8f4f, 0x5fae4a, 0x6aa84f, 0x2f7d4a)]
MATS_DAUN = [mat("Daun%d" % i, c) for i, c in enumerate(WARNA_DAUN)]

# ---------------- helper bentuk ----------------
# Semantik GAME: (gx = x timur, gz = z selatan, gy = tinggi pusat).
# Konversi Blender: lokasi (gx, -gz, gy); yaw game -> rotation.z sama;
# rot.x game -> rotation.x sama; rot.z game -> rotation.y dibalik.


def _rapikan(o, material):
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    return o


def kotak(nama, sx, sd, h, gx, gz, gy, material, yaw=0.0, rx=0.0, rzg=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(gx, -gz, gy))
    o = bpy.context.active_object
    o.name = nama
    o.dimensions = (sx, sd, h)
    _rapikan(o, material)
    o.rotation_euler = (rx, -rzg, yaw)
    return o


def silinder(nama, r, h, gx, gz, gy, material, sisi=10, r_atas=None,
             yaw=0.0, rx=0.0, rzg=0.0):
    if r_atas is None:
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=sisi, radius=r, depth=h, location=(gx, -gz, gy))
    else:
        bpy.ops.mesh.primitive_cone_add(
            vertices=sisi, radius1=r, radius2=r_atas, depth=h,
            location=(gx, -gz, gy))
    o = bpy.context.active_object
    o.name = nama
    if material:
        o.data.materials.append(material)
    o.rotation_euler = (rx, -rzg, yaw)
    return o


def cakram(nama, rx, rz_, h, gx, gz, gy, material, sisi=36):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=sisi, radius=1, depth=h, location=(gx, -gz, gy))
    o = bpy.context.active_object
    o.name = nama
    o.scale = (rx, rz_, 1)
    _rapikan(o, material)
    return o


def bola(nama, r, gx, gz, gy, material, sub=1):
    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=sub, radius=r, location=(gx, -gz, gy))
    o = bpy.context.active_object
    o.name = nama
    if material:
        o.data.materials.append(material)
    return o


def segitiga_prisma(nama, xc, tebal, titik, material):
    """Prisma segitiga sejajar sumbu X (koordinat Blender langsung).
    titik = [(y, z) x3]."""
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


def mat_papan(berkas):
    img = bpy.data.images.load(os.path.join(SINI, berkas))
    m = bpy.data.materials.new("Tex" + berkas)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    tex = m.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    m.node_tree.links.new(tex.outputs["Color"],
                          m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def bidang_papan(nama, lebar, tinggi, bx, by, bz, yaw_z, material):
    """Plane bertekstur menghadap +Y Blender, lalu di-yaw yaw_z.
    UV dibalik U & V (pola Warung Madura) agar teks terbaca benar."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(bx, by, bz))
    pl = bpy.context.active_object
    pl.name = nama
    pl.dimensions = (lebar, tinggi, 0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    pl.rotation_euler = (math.radians(-90), 0, yaw_z)
    uvl = pl.data.uv_layers.active
    for loop in uvl.data:
        loop.uv.x = 1.0 - loop.uv.x
        loop.uv.y = 1.0 - loop.uv.y
    pl.data.materials.append(material)
    return pl


def papan(nama, gx, gz, alas, theta, dx_tiang, h_tiang, r_tiang,
          p_lebar, p_tinggi, p_cy, berkas):
    """Papan nama berdiri (pola buatPapanNama live): 2 tiang + panel
    kayu + bidang bertekstur di sisi depan (lokal +z). theta = rotasi
    Y game seperti live."""
    ct, st = math.cos(theta), math.sin(theta)
    psi = theta - math.pi  # yaw Blender untuk bagian-bagiannya

    def dunia(lx, lz):
        return (gx + lx * ct + lz * st, gz - lx * st + lz * ct)

    for sgn in (-1, 1):
        wx, wz = dunia(sgn * dx_tiang, 0)
        kotak(nama + "Tiang", r_tiang * 2, r_tiang * 2, h_tiang,
              wx, wz, alas + h_tiang / 2, KAYU, yaw=psi)
    kotak(nama + "Panel", p_lebar, 0.16, p_tinggi, gx, gz, alas + p_cy,
          KAYU, yaw=psi)
    wx, wz = dunia(0, 0.095)
    bidang_papan(nama + "Muka", p_lebar, p_tinggi, wx, -wz, alas + p_cy,
                 psi, mat_papan(berkas))


# ---------------- tanah blok ----------------
kotak("AlasRumput", 69.6, 69.6, 0.1, 0, 0, 0.0, RUMPUT)
kotak("AlasPasir", 34, 26, 0.09, 0, 2, 0.095, PASIR)  # z -11..15, atas 0.14

# ---------------- gedung toko (x -7..7, z 6..14, dinding s/d 4.74) ----------------
kotak("Gedung", 14, 8, 4.6, 0, 10, 2.44, KREM)
kotak("Pintu", 1.8, 0.14, 3.0, -4.5, 5.93, 1.64, KAYU)
kotak("Jendela1", 2, 0.14, 1.6, 0.8, 5.93, 2.9, KACA)
kotak("Jendela2", 2, 0.14, 1.6, 4.6, 5.93, 2.9, KACA)
# atap pelana terakota: bubungan sepanjang X di z=10, alas 4.74, puncak 6.94
for xc in (-7.92, 7.92):
    segitiga_prisma("Gable", xc, 0.16,
                    [(-15, 4.74), (-5, 4.74), (-10, 6.94)], KREM)
_kemiring = math.pi - math.atan2(2.44, 5.4)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -7.3, 5.77))
_atap = bpy.context.active_object
_atap.name = "AtapDepan"
_atap.dimensions = (16.4, 6.0, 0.09)
_rapikan(_atap, GENTENG)
_atap.rotation_euler = (_kemiring, 0, 0)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -12.7, 5.77))
_atap2 = bpy.context.active_object
_atap2.name = "AtapBelakang"
_atap2.dimensions = (16.4, 6.0, 0.09)
_rapikan(_atap2, GENTENG)
_atap2.rotation_euler = (-_kemiring, 0, 0)
kotak("NokAtap", 16.4, 0.32, 0.1, 0, 10, 6.99, KAYU_TUA)
# papan nama toko (tekstur live: ikon ikan + TOKO PANCING)
kotak("PapanTokoPanel", 9.5, 0.15, 1.9, 0, 5.9, 3.55, KAYU)
bidang_papan("PapanTokoMuka", 9.5, 1.9, 0, -5.815, 3.55, 0.0,
             mat_papan("papan-toko.png"))
# papan kecil BUKA di dinding, antara pintu dan jendela
kotak("PapanBukaPanel", 0.95, 0.06, 0.55, -1.9, 5.9, 2.2, KAYU)
bidang_papan("PapanBukaMuka", 0.95, 0.55, -1.9, -5.865, 2.2, 0.0,
             mat_papan("papan-buka.png"))

# ---------------- kanopi tinggi (di atas papan nama) ----------------
kotak("TiangKanopi1", 0.16, 0.16, 4.78, -6.5, 2.15, 2.39, KAYU)
kotak("TiangKanopi2", 0.16, 0.16, 4.78, 6.3, 2.15, 2.39, KAYU)
kotak("Kanopi", 13.6, 4.2, 0.14, -0.1, 3.95, 4.85, KANOPI)
kotak("LisKanopi", 13.6, 0.1, 0.24, -0.1, 1.88, 4.76, KANOPI_TUA)

# ---------------- etalase joran (rak terbuka, pola live) ----------------
kotak("RakTiang1", 0.18, 0.18, 1.5, -1.5, 4.3, 0.89, KAYU)
kotak("RakTiang2", 0.18, 0.18, 1.5, 5, 4.3, 0.89, KAYU)
kotak("RakPalang", 6.8, 0.14, 0.14, 1.75, 4.3, 1.58, KAYU)
for i in range(6):
    jx = -0.9 + i * 1.15
    silinder("JoranEtalase", 0.04, 3.3, jx, 4.3, 1.78, JORAN, sisi=6, rzg=0.16)
    kotak("ReelEtalase", 0.16, 0.1, 0.22, jx + 0.14, 4.3, 0.95, REEL)
for lx, miring in ((-6.4, -0.15), (-5.85, -0.11)):
    silinder("JoranSandar", 0.04, 3.3, lx, 4.9, 1.6, JORAN, sisi=6,
             rx=0.3, rzg=miring)
# ember umpan warna-warni + kotak es
silinder("Ember1", 0.33, 0.62, -6.4, 3.4, 0.45, EMBER_M, sisi=12, r_atas=0.42)
silinder("Ember2", 0.33, 0.62, -5.45, 4.15, 0.45, EMBER_K, sisi=12, r_atas=0.42)
silinder("Ember3", 0.33, 0.62, -6.15, 2.55, 0.45, EMBER_B, sisi=12, r_atas=0.42)
kotak("KotakEs", 1.7, 0.95, 0.8, 6.9, 3.9, 0.54, PUTIH)
kotak("TutupEs", 1.8, 1.05, 0.16, 6.9, 3.9, 1.02, EMBER_B)

# ---------------- papan harga & owner (pola live) ----------------
papan("Harga", 9.8, 1.2, 0.14, math.pi - 0.3, 2.73, 1.86, 0.075,
      6.82, 1.98, 1.80, "papan-harga.png")
papan("Owner", -11, -3, 0.14, math.pi + 0.25, 3.2, 2.2, 0.1,
      7.6, 1.7, 1.8, "papan-owner.png")

# ---------------- payung barat ----------------
silinder("TiangPayung", 0.07, 2.6, -8.5, -6, 1.44, KAYU, sisi=8)
silinder("Payung", 2.3, 0.75, -8.5, -6, 2.85, KANOPI, sisi=8, r_atas=0.0)

# ---------------- kursi pancing ----------------
def kursi_pancing(gx, gz, theta, alas):
    ct, st = math.cos(theta), math.sin(theta)

    def dunia(lx, lz):
        return (gx + lx * ct + lz * st, gz - lx * st + lz * ct)

    wx, wz = dunia(0, 0)
    kotak("KursiDuduk", 0.95, 0.85, 0.1, wx, wz, alas + 0.55, KURSI, yaw=theta)
    wx, wz = dunia(0, 0.44)
    kotak("KursiSandaran", 0.95, 0.1, 0.95, wx, wz, alas + 1.02, KURSI, yaw=theta)
    for sgn in (-1, 1):
        wx, wz = dunia(sgn * 0.4, 0)
        kotak("KursiKaki", 0.09, 0.8, 0.55, wx, wz, alas + 0.27, KAYU, yaw=theta)
    wx, wz = dunia(0.78, -0.55)
    silinder("KursiJoran", 0.035, 3.0, wx, wz, alas + 1.3, JORAN, sisi=6,
             yaw=theta, rx=-0.5, rzg=0.1)


kursi_pancing(-4, -17, 0.0, 0.05)
kursi_pancing(0.5, -18.5, 0.0, 0.05)
kursi_pancing(5, -17, 0.0, 0.05)
silinder("EmberKursi", 0.33, 0.62, 1.9, -18.2, 0.36, EMBER_K, sisi=12, r_atas=0.42)

# ---------------- kolam pancing (sisi timur) ----------------
KX = 24.8
cakram("PasirKolam", 9.0, 12.9, 0.07, KX, 0, 0.085, PASIR)
cakram("Air1", 7.6, 10.6, 0.04, KX, 0, 0.12, AIR1)
cakram("Air2", 6.23, 8.69, 0.04, KX, 0, 0.135, AIR2)
cakram("Air3", 4.18, 5.83, 0.04, KX, 0, 0.15, AIR3)
for i, (tx, tz) in enumerate(((22, 3), (27, -4), (25, 6), (28, 2), (21, -6))):
    silinder("Teratai", 0.32, 0.03, tx, tz, 0.18, TERATAI, sisi=10)
    if i in (0, 2):
        silinder("BungaTeratai", 0.12, 0.18, tx, tz, 0.27, BUNGA,
                 sisi=6, r_atas=0.02)
# dermaga kayu dari tepi barat menjorok ke air
kotak("DekDermaga", 6.8, 2.4, 0.16, 19.2, 0, 0.26, DERMAGA)
kotak("BalokDermaga1", 6.8, 0.18, 0.12, 19.2, -1.16, 0.2, DERMAGA_GELAP)
kotak("BalokDermaga2", 6.8, 0.18, 0.12, 19.2, 1.16, 0.2, DERMAGA_GELAP)
for px in (16.2, 19.2, 22.3):
    for pz in (-1.0, 1.0):
        silinder("TiangDermaga", 0.09, 0.5, px, pz, 0.02, KAYU, sisi=8)
silinder("EmberDermaga", 0.33, 0.62, 21.6, 0.78, 0.65, EMBER_B, sisi=12, r_atas=0.42)
for jz in (-0.72, 0.05):
    silinder("JoranDermaga", 0.035, 3.1, 22.75, jz, 1.05, JORAN, sisi=6, rzg=-0.85)
# kursi di tepi kolam + papan KOLAM PANCING
kursi_pancing(16.2, -4.6, -math.pi / 2, 0.14)
kursi_pancing(16.4, 6.2, -math.pi / 2, 0.14)
kursi_pancing(24.8, 13.9, 0.0, 0.05)
papan("Kolam", 13.2, -5.6, 0.14, math.pi - 0.35, 2.73, 1.86, 0.075,
      6.82, 1.98, 1.80, "papan-kolam.png")
# batu & ilalang tepi kolam
for bx, bz, br in ((18.3, -8.2, 0.55), (31.5, -8.8, 0.45), (33.0, 3.5, 0.6),
                   (20.5, 11.6, 0.5), (28.5, 12.1, 0.4), (18.0, 6.8, 0.42)):
    b = bola("Batu", br, bx, bz, br * 0.45, BATU)
    b.scale = (1, 1, 0.62)


def ilalang(gx, gz):
    for ox, oz, tj in ((0, 0, 0.95), (0.28, 0.12, 0.75), (-0.24, 0.16, 0.8)):
        silinder("Ilalang", 0.13, tj, gx + ox, gz + oz, tj / 2 + 0.05,
                 ILALANG, sisi=5, r_atas=0.0, rzg=-ox * 0.5)


for ix, iz in ((19.5, -10.2), (30.6, -10.4), (33.2, -2.6),
               (21.8, -12.4), (29.8, 10.4), (18.6, 9.8)):
    ilalang(ix, iz)
# ikan meloncat + riak
for fx, fz, rot in ((26, -4, 0.6), (22, 5, 2.2)):
    ik = bpy.ops.mesh.primitive_uv_sphere_add(
        segments=10, ring_count=6, radius=0.3, location=(fx, -fz, 0.75))
    o = bpy.context.active_object
    o.name = "IkanLoncat"
    o.scale = (0.6, 1.4, 0.6)
    o.rotation_euler = (0.5, rot, 0)
    o.data.materials.append(IKAN)
    silinder("EkorIkan", 0.2, 0.3, fx - math.sin(rot) * 0.45,
             fz - math.cos(rot) * 0.45, 0.6, EKOR, sisi=4, r_atas=0.05,
             rx=-0.6 - math.pi / 2, yaw=rot)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.55, minor_radius=0.06, major_segments=20,
        minor_segments=6, location=(fx, -fz, 0.18))
    rk = bpy.context.active_object
    rk.name = "Riak"
    rk.scale = (1, 1, 0.3)
    rk.data.materials.append(PUTIH)

# ---------------- pohon, pagar semak, meja piknik ----------------
def pohon(gx, gz, s, idx):
    silinder("Batang", 0.34, 2.2, gx, gz, 1.1 + 0.05, BATANG, sisi=8)
    c1 = MATS_DAUN[idx % len(MATS_DAUN)]
    c2 = MATS_DAUN[(idx * 3 + 1) % len(MATS_DAUN)]
    for ox, oy, oz, r, cc in ((0, 3.0, 0, 1.9, c1), (0.9, 2.5, 0.5, 1.3, c2),
                              (-0.8, 2.6, -0.4, 1.35, c2), (0.1, 4.1, -0.1, 1.25, c1)):
        bola("Daun", r * s, gx + ox * s, gz + oz * s, oy * s + 0.05, cc)


pohon(15, -12, 0.9, 0)
pohon(-15.5, -13, 1.05, 1)
for i, (tx, tz, sk) in enumerate(((-30, -28, 1.1), (-30, -16, 0.95), (-30, -4, 1.05),
                                  (-30, 8, 0.95), (-30, 20, 1.1), (-30, 30, 1.0),
                                  (-20, 30, 1.0), (-8, 30, 0.95), (6, 30, 1.05),
                                  (18, 29, 0.9), (31, 22, 1.0), (-22, -26, 0.9),
                                  (12, -28, 1.0), (30, -28, 1.05))):
    pohon(tx, tz, sk, i + 2)
# pagar semak keliling (L 33.6; celah utara x -9..3, timur z -14..14)
kotak("SemakU1", 24.6, 1.0, 1.15, -21.3, -33.6, 0.58, SEMAK)
kotak("SemakU2", 30.6, 1.0, 1.15, 18.3, -33.6, 0.58, SEMAK)
kotak("SemakS", 67.2, 1.0, 1.15, 0, 33.6, 0.58, SEMAK)
kotak("SemakB", 1.0, 67.2, 1.15, -33.6, 0, 0.58, SEMAK)
kotak("SemakT1", 1.0, 19.6, 1.15, 33.6, -23.8, 0.58, SEMAK)
kotak("SemakT2", 1.0, 19.6, 1.15, 33.6, 23.8, 0.58, SEMAK)
# meja piknik
for mx, mz in ((-20, 6), (-20, 20), (-8, 22)):
    kotak("MejaPiknik", 2.6, 1.3, 0.12, mx, mz, 0.95, DERMAGA)
    for dz in (-1.0, 1.0):
        kotak("BangkuPiknik", 2.6, 0.45, 0.1, mx, mz + dz, 0.55, DERMAGA_GELAP)
    for dx in (-1.0, 1.0):
        kotak("KakiPiknik", 0.14, 1.2, 0.95, mx + dx, mz, 0.47, KAYU)

# ---------------- statistik + ekspor ----------------
objek = [o for o in KOL.objects if o.type == "MESH"]
tris = 0
for o in objek:
    dg = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = dg.to_mesh()
    me.calc_loop_triangles()
    tris += len(me.loop_triangles)
    dg.to_mesh_clear()
print("STATS objek=%d tris=%d" % (len(objek), tris))

bpy.ops.object.select_all(action="DESELECT")
for o in objek:
    o.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=os.path.join(OUT, "toko-pancing.glb"),
    export_format="GLB", use_selection=True, export_apply=True)
print("EXPORT_OK")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "toko-pancing.blend"))
print("SAVE_OK")

# kaca lebih bening khusus render preview (di game FlatGlass diatur loader)
KACA.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.15

# ---------------- rig render (tidak ikut diekspor) ----------------
bpy.context.view_layer.active_layer_collection = \
    bpy.context.view_layer.layer_collection
silinder("LantaiRender", 1, 0.01, 0, 0, -0.08,
         mat("TanahRender", (0.45, 0.58, 0.38)), sisi=32)
_lr = bpy.context.active_object
_lr.scale = (62, 62, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.object.light_add(type="SUN", location=(6, -8, 12))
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
cam.data.lens = 38
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.device = "CPU"
scene.render.resolution_x = 1200
scene.render.resolution_y = 900


def potret(pos, target, berkas):
    cam.location = pos
    arah = Vector(target) - Vector(pos)
    cam.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, berkas)
    bpy.ops.render.render(write_still=True)
    print("RENDER_OK", berkas)


# depan: dari utara (Blender +Y) — toko di kanan, kolam di kiri frame
potret((4, 56, 25), (2, -2, 0.8), "preview-depan.png")
# 3/4: dari timur laut tinggi — dermaga & kolam jelas, toko di belakang
potret((47, 43, 31), (4, -2, 0.5), "preview-34.png")
# dekat: papan toko, etalase joran, kanopi
potret((0.5, 7.5, 4.0), (0, -6.5, 2.3), "preview-toko.png")
print("SELESAI")
