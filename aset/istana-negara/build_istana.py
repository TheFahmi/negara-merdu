#!/usr/bin/env python3
"""Istana Negara — Negara Merdu. Box modeling murni (primitif bpy),
gaya low-poly flat Merdu. Perintah Fahmi: "Harus bikin sangat megah".

Istana presiden neoklasik (rujukan Istana Negara/Merdeka Jakarta):
badan utama simetris + 2 sayap, portico 8 kolom + pedimen berlambang
matahari emas, menara drum + kubah hijau tua, tangga besar berkarpet
merah, pagar istana + gerbang berpapan nama, 2 tiang bendera, taman
depan simetris, 2 air mancur.

Satuan = meter game, tapak 69,6 x 69,6 m (1 blok fasilitas penuh).
Di Blender: depan istana = +Y (ekspor glTF: depan jadi -Z, sama seperti
aset fasilitas lain), tanah di z=0. Palet mengikuti istana live
(web/game/istana.js): krem 0xfdf3d8, emas 0xd9a441, atap hijau tua
0x26543c, karpet 0xa31f34, bendera hijau 0x2e5d43.

Jalan: blender -b -P build_istana.py
Butuh papan-istana.png & bendera-merdu.png (dari
buat_tekstur_istana.py) di folder yang sama.
Hasil di out/: istana-negara.glb, istana-negara.blend, preview-*.png.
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
random.seed(1881)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

KOL = bpy.data.collections.new("IstanaNegara")
scene.collection.children.link(KOL)
lc = bpy.context.view_layer.layer_collection.children["IstanaNegara"]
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


KREM = mat("DindingKrem", hx(0xfdf3d8))
KREM2 = mat("KremCornice", hx(0xf3e5c3))
PUTIH = mat("PutihKolom", hx(0xfbf8f0), rough=0.7)
EMAS = mat("Emas", hx(0xd9a441), rough=0.45)
EMAS_T = mat("EmasTerang", hx(0xf5c249), rough=0.4)
HIJAU = mat("AtapHijauTua", hx(0x26543c), rough=0.7)
KUBAH = mat("KubahHijau", hx(0x26543c), rough=0.5)
BATU = mat("Batu", hx(0xb8a888), rough=0.92)
BATU_T = mat("BatuTerang", hx(0xcabfa5), rough=0.88)
KAYU = mat("KayuCoklat", hx(0x7a4a21))
KAYU_TUA = mat("KayuTua", hx(0x6b4423), rough=0.7)
BESI = mat("BesiGelap", hx(0x26292d), rough=0.55)
PERAK = mat("TiangPerak", hx(0xd9d9d9), rough=0.5)
KACA = mat("FlatGlass", hx(0x2b475c), alpha=0.30, rough=0.12)
KARPET = mat("KarpetMerah", hx(0xa31f34))
HEDGE = mat("Hedge", hx(0x3d7a44))
DAUN = mat("Daun", hx(0x4da653))
DAUN2 = mat("Daun2", hx(0x3f8f4f))
RUMPUT = mat("RumputBlok", hx(0x57a047))
TANAH = mat("TanahBed", hx(0x5d4630))
TERAKOTA = mat("Terakota", hx(0xb5533c))
AIR = mat("AirMancur", hx(0x4fa9c9), rough=0.15)
LAMPU = mat("LampuTaman", hx(0xffe2ae), rough=0.35)
BATANG = mat("Batang", hx(0x7a5030))
WARNA_BUNGA = [hx(v) for v in (0xe14b5a, 0xf2d13d, 0xf6f0e6, 0xe88bb0)]
MATS_BUNGA = [mat("Bunga%d" % i, c, rough=0.7) for i, c in enumerate(WARNA_BUNGA)]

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


def bola(nama, r, x, y, z, material):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r,
                                          location=(x, y, z))
    o = bpy.context.active_object
    o.name = nama
    if material:
        o.data.materials.append(material)
    return o


def piramida(nama, a, b, h, x, y, z_base, material):
    """Atap piramida alas persegi panjang: setengah-lebar a (x),
    setengah-dalam b (y). Geometri diputar 45 derajat dulu, baru
    diskala sumbu dunia (pola atap istana live ?v=32)."""
    bpy.ops.mesh.primitive_cone_add(
        vertices=4, radius1=1.0, radius2=0.0, depth=h,
        location=(x, y, z_base + h / 2))
    o = bpy.context.active_object
    o.name = nama
    o.rotation_euler = (0, 0, math.radians(45))
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    o.scale = (a * 1.41421356, b * 1.41421356, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    return o


def prisma_pedimen(nama, x1, x2, z1, z2, y1, y2, material):
    """Prisma segitiga: segitiga (x1,z1)-(x2,z1)-(tengah,z2),
    diekstrusi sepanjang y1..y2."""
    xm = (x1 + x2) / 2
    verts = [(x1, y1, z1), (x2, y1, z1), (xm, y1, z2),
             (x1, y2, z1), (x2, y2, z1), (xm, y2, z2)]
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


def kubah(nama, r, x, y, z_base, material, sz=1.25):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24, ring_count=12, radius=r, location=(x, y, z_base))
    o = bpy.context.active_object
    o.name = nama
    o.scale = (1.0, 1.0, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bawah = [v for v in bm.verts if v.co.z < -0.001]
    bmesh.ops.delete(bm, geom=bawah, context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    if material:
        o.data.materials.append(material)
    return o


def mat_teks(nama, berkas):
    if nama in MATS:
        return MATS[nama]
    img = bpy.data.images.load(os.path.join(SINI, berkas))
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"],
                 nt.nodes["Principled BSDF"].inputs["Base Color"])
    MATS[nama] = m
    return m


def papan_teks(nama, berkas, w, h, x, y, z):
    """Plane bertekstur menghadap +Y, teks terbaca benar dari depan
    (pola papan Warung Madura: putar -90 derajat + balik UV)."""
    m = mat_teks("Mat" + nama, berkas)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z))
    pl = bpy.context.active_object
    pl.name = nama
    pl.dimensions = (w, h, 0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    pl.rotation_euler = (math.radians(-90), 0, 0)
    uvl = pl.data.uv_layers.active
    for loop in uvl.data:
        loop.uv.x = 1.0 - loop.uv.x
        loop.uv.y = 1.0 - loop.uv.y
    pl.data.materials.append(m)
    return pl


def jendela(cx, cy, cz, hadap="depan", s=1.0):
    """Jendela tinggi berbingkai emas + kaca FlatGlass + ambang.
    hadap: depan (+Y), belakang (-Y), kanan (+X), kiri (-X)."""
    w, t, h = 1.7 * s, 0.14, 2.6 * s
    gw, gh = 1.38 * s, 2.28 * s
    if hadap in ("depan", "belakang"):
        arah = 1 if hadap == "depan" else -1
        box("JendelaBingkai", w, t, h, cx, cy, cz, EMAS)
        box("JendelaKaca", gw, 0.10, gh, cx, cy + arah * 0.03, cz, KACA)
        box("JendelaPalangV", 0.07, 0.06, gh, cx, cy + arah * 0.08, cz, EMAS)
        box("JendelaPalangH", gw, 0.06, 0.07, cx, cy + arah * 0.08, cz, EMAS)
        box("JendelaAmbang", w + 0.3, 0.34, 0.2, cx, cy + arah * 0.04,
            cz - 1.4 * s, KREM2)
    else:
        arah = 1 if hadap == "kanan" else -1
        box("JendelaBingkai", t, w, h, cx, cy, cz, EMAS)
        box("JendelaKaca", 0.10, gw, gh, cx + arah * 0.03, cy, cz, KACA)
        box("JendelaPalangV", 0.06, 0.07, gh, cx + arah * 0.08, cy, cz, EMAS)
        box("JendelaPalangH", 0.06, gw, 0.07, cx + arah * 0.08, cy, cz, EMAS)
        box("JendelaAmbang", 0.34, w + 0.3, 0.2, cx + arah * 0.04, cy,
            cz - 1.4 * s, KREM2)


# ---------------- tapak, pelataran, podium ----------------
box("AlasRumput", 69.6, 69.6, 0.12, 0, 0, 0.06, RUMPUT)
box("Pelataran", 46, 33.2, 0.24, 0, 17.6, 0.24, BATU_T)      # puncak 0.36
box("Podium", 56, 21, 1.8, 0, -8.5, 0.9, BATU)               # puncak 1.8
box("LisEmasPodium", 56.5, 21.5, 0.16, 0, -8.5, 1.7, EMAS)
box("LantaiPodium", 55, 20, 0.06, 0, -8.5, 1.83, BATU_T)     # puncak 1.86

# ---------------- tangga besar + karpet merah ----------------
for k in range(1, 6):  # 5 undakan menumpuk dari pelataran ke podium
    zt = 0.36 + k * 0.288
    box("AnakTangga", 16, (6 - k) * 1.1, zt, 0, 2 + (6 - k) * 1.1 / 2,
        zt / 2, BATU_T)
    box("KarpetTangga", 4.6, 1.16, 0.04, 0, 2 + (5.5 - k) * 1.1,
        zt + 0.02, KARPET)
box("KarpetPodium", 4.6, 3.9, 0.04, 0, 0.1, 1.89, KARPET)
box("KarpetPelataran", 4.6, 26.5, 0.04, 0, 20.75, 0.385, KARPET)
for sisi in (-1, 1):
    box("LisKarpet", 0.14, 26.5, 0.045, sisi * 2.4, 20.75, 0.385, EMAS)
    # balustrade tangga: pipi miring + tiang berbola emas
    box("PipiTangga", 0.35, 5.6, 0.55, sisi * 8.3, 4.95, 2.05, BATU_T,
        rx=-0.26)
    box("TiangTanggaAtas", 0.55, 0.55, 1.1, sisi * 8.3, 2.6, 2.35, BATU)
    bola("BolaTanggaAtas", 0.3, sisi * 8.3, 2.6, 3.15, EMAS_T)
    box("TiangTanggaBawah", 0.55, 0.55, 1.15, sisi * 8.3, 7.3, 0.93, BATU)
    bola("BolaTanggaBawah", 0.3, sisi * 8.3, 7.3, 1.8, EMAS_T)
    # semak bola pengapit tangga di pelataran
    bola("SemakTangga", 0.95, sisi * 9.6, 8.6, 1.31, HEDGE)

# ---------------- badan utama ----------------
box("PlinthUtama", 36.6, 14.1, 0.7, 0, -8.5, 2.15, KREM2)
box("BadanBawah", 36, 13.5, 6.8, 0, -8.5, 5.2, KREM)         # z 1.8..8.6
box("PitaEmasUtama", 37, 14, 0.16, 0, -8.5, 8.66, EMAS)
box("CorniceUtama", 36.8, 13.9, 0.5, 0, -8.5, 8.93, KREM2)
box("BadanAtas", 28, 11.5, 4.0, 0, -9.0, 11.1, KREM)         # z 9.1..13.1
box("PitaEmasAtas", 28.6, 12.1, 0.14, 0, -9.0, 13.15, EMAS)
box("CorniceAtas", 28.4, 11.9, 0.42, 0, -9.0, 13.36, KREM2)
piramida("AtapUtama", 15.3, 7.1, 4.6, 0, -9.0, 13.5, HIJAU)  # puncak 18.1
# menara drum + kubah + puncak emas
silinder("DrumMenara", 2.7, 3.6, 0, -9.0, 17.5, KREM, sisi=16)
silinder("LisEmasDrum", 2.9, 0.3, 0, -9.0, 19.4, EMAS, sisi=16)
silinder("CincinKubah", 3.5, 0.3, 0, -9.0, 19.65, KREM2, sisi=20)
kubah("Kubah", 3.4, 0, -9.0, 19.8, KUBAH)                    # puncak 24.05
silinder("TiangPuncak", 0.09, 1.8, 0, -9.0, 24.6, EMAS_T, sisi=8)
bola("BolaPuncak", 0.5, 0, -9.0, 25.75, EMAS_T)
jendela(0, -6.22, 17.5, "depan", 0.6)                        # jendela drum

# ---------------- portico: 8 kolom + entablature + pedimen ----------------
for cx in (-15.4, -11.0, -6.6, -2.2, 2.2, 6.6, 11.0, 15.4):
    box("AlasKolom", 1.5, 1.5, 0.5, cx, 0.9, 2.05, BATU_T)
    silinder("Kolom", 0.58, 5.9, cx, 0.9, 5.25, PUTIH, sisi=14, r_atas=0.5)
    box("KapitelKolom", 1.5, 1.5, 0.45, cx, 0.9, 8.42, EMAS)
box("PitaEmasEntablature", 33.4, 4.9, 0.16, 0, 0.55, 8.7, EMAS)
box("Entablature", 33, 4.6, 1.5, 0, 0.55, 9.4, KREM)         # z 8.65..10.15
box("PapanPunggung", 13.3, 0.1, 1.5, 0, 2.83, 9.4, KAYU)
papan_teks("PapanIstana", "papan-istana.png", 13, 1.35, 0, 2.89, 9.4)
prisma_pedimen("Pedimen", -16.5, 16.5, 10.15, 13.35, -1.3, 2.3, KREM)
box("AtapPortico", 27, 4.6, 0.18, 0, -0.55, 12.8, HIJAU, rx=-0.10)
# lambang matahari emas di pedimen (cakram + 8 sinar, pola bendera Merdu)
medali = silinder("MedaliEmas", 1.0, 0.16, 0, 2.36, 11.55, EMAS_T, sisi=20)
medali.rotation_euler = (math.radians(90), 0, 0)
for i in range(8):
    a = i * math.pi / 4
    rx_ = math.cos(a) * 1.52
    rz_ = 11.55 + math.sin(a) * 1.52
    box("SinarEmas", 0.3, 0.14, 0.95, rx_, 2.36, rz_, EMAS_T,
        rz=0.0, rx=0.0).rotation_euler = (0, math.pi / 2 - a, 0)

# ---------------- pintu utama ----------------
box("BingkaiPintu", 4.4, 0.3, 5.2, 0, -1.66, 4.4, EMAS)
for sisi in (-1, 1):
    box("DaunPintu", 1.78, 0.34, 4.8, sisi * 0.91, -1.62, 4.2, KAYU_TUA)
    bola("GagangPintu", 0.1, -sisi * 0.18, -1.38, 4.1, EMAS_T)
box("AmbangPintu", 4.6, 0.8, 0.1, 0, -1.5, 1.9, EMAS)

# ---------------- jendela badan utama ----------------
for wx in (-13.2, -8.8, -4.4, 4.4, 8.8, 13.2):
    jendela(wx, -1.70, 5.0, "depan")
for wz in (-5.0, -9.5, -14.0):
    jendela(18.05, wz, 5.0, "kanan")
    jendela(-18.05, wz, 5.0, "kiri")
for wx in (-12, -6, 6, 12):
    jendela(wx, -15.30, 5.0, "belakang")
for wx in (-11, -6.5, 6.5, 11):
    jendela(wx, -3.20, 11.1, "depan")
for wz in (-6.5, -11.5):
    jendela(14.05, wz, 11.1, "kanan")
    jendela(-14.05, wz, 11.1, "kiri")
for wx in (-11, -6, 6, 11):
    jendela(wx, -14.80, 11.1, "belakang")

# ---------------- balkon lantai atas ----------------
box("SlabBalkon", 5.6, 1.5, 0.22, 0, -2.55, 9.02, KREM2)
box("RelBalkon", 5.6, 0.09, 0.09, 0, -1.85, 9.95, EMAS)
for bx in (-2.6, -1.95, -1.3, -0.65, 0, 0.65, 1.3, 1.95, 2.6):
    silinder("BalusterBalkon", 0.045, 0.75, bx, -1.85, 9.55, PUTIH, sisi=6)
box("BingkaiPintuBalkon", 2.4, 0.14, 3.2, 0, -3.20, 10.75, EMAS)
box("KacaPintuBalkon", 2.0, 0.1, 2.85, 0, -3.16, 10.75, KACA)
box("PalangPintuBalkon", 0.07, 0.06, 2.85, 0, -3.10, 10.75, EMAS)


# ---------------- sayap + galeri penghubung ----------------
for sisi in (-1, 1):
    wx = sisi * 23.25
    box("PlinthSayap", 13.1, 11.1, 0.6, wx, -9.5, 2.1, KREM2)
    box("BadanSayap", 12.5, 10.5, 5.2, wx, -9.5, 4.4, KREM)   # z 1.8..7.0
    box("PitaEmasSayap", 13.1, 11.1, 0.14, wx, -9.5, 7.05, EMAS)
    box("CorniceSayap", 12.9, 10.9, 0.4, wx, -9.5, 7.3, KREM2)
    piramida("AtapSayap", 7.0, 5.9, 2.7, wx, -9.5, 7.5, HIJAU)
    bola("BolaSayap", 0.26, wx, -9.5, 10.35, EMAS_T)
    box("BingkaiPintuSayap", 2.0, 0.26, 3.1, wx, -4.20, 3.35, EMAS)
    box("PintuSayap", 1.6, 0.3, 2.85, wx, -4.18, 3.22, KAYU_TUA)
    box("UndakanSayap", 2.6, 1.1, 0.18, wx, -3.7, 1.95, BATU_T)
    jendela(wx - 3.6, -4.20, 4.6, "depan", 0.9)
    jendela(wx + 3.6, -4.20, 4.6, "depan", 0.9)
    hadap_sayap = "kanan" if sisi > 0 else "kiri"
    jendela(sisi * 29.55, -7.0, 4.6, hadap_sayap, 0.9)
    jendela(sisi * 29.55, -12.0, 4.6, hadap_sayap, 0.9)
    # galeri: atap hijau + kolom ramping di depan sayap
    box("AtapGaleri", 14.5, 3.5, 0.22, sisi * 22.75, -2.55, 5.95, HIJAU)
    for gx in (17.0, 20.5, 24.0, 27.5):
        silinder("KolomGaleri", 0.16, 3.98, sisi * gx, -1.1, 3.85,
                 PUTIH, sisi=8)
        box("KapitelGaleri", 0.5, 0.5, 0.2, sisi * gx, -1.1, 5.9, EMAS)

# ---------------- air mancur kembar ----------------
def air_mancur(x, y):
    silinder("BakMancur", 3.55, 0.7, x, y, 0.71, BATU, sisi=18)
    silinder("BibirMancur", 3.8, 0.18, x, y, 1.1, BATU_T, sisi=18)
    silinder("AirKolam", 3.3, 0.06, x, y, 0.98, AIR, sisi=24)
    silinder("TiangMancur", 0.42, 0.9, x, y, 1.4, BATU_T, sisi=10)
    silinder("MangkukMancur", 0.85, 0.3, x, y, 1.95, BATU_T, sisi=12,
             r_atas=1.25)
    silinder("LeherMancur", 0.14, 0.5, x, y, 2.3, BATU_T, sisi=8)
    bola("BolaMancur", 0.26, x, y, 2.75, EMAS_T)


air_mancur(-13, 16)
air_mancur(13, 16)

# ---------------- pot pengapit pintu utama ----------------
for sisi in (-1, 1):
    silinder("PotPintu", 0.56, 0.95, sisi * 7.5, -0.7, 2.33, TERAKOTA,
             sisi=10, r_atas=0.78)
    bola("SemakPot", 1.1, sisi * 7.5, -0.7, 3.9, DAUN)

# ---------------- lampu taman ----------------
def lampu(x, y, alas):
    silinder("TiangLampu", 0.08, 2.5, x, y, alas + 1.25, BESI, sisi=8)
    box("KepalaLampu", 0.46, 0.46, 0.52, x, y, alas + 2.7, LAMPU)
    topi = silinder("TopiLampu", 0.42, 0.3, x, y, alas + 3.1, BESI,
                    sisi=4, r_atas=0.02)
    topi.rotation_euler = (0, 0, math.radians(45))


for (lx, ly, la) in [(-24, 12, 0.12), (24, 12, 0.12), (-24, 24, 0.12),
                     (24, 24, 0.12), (-7.5, 31, 0.36), (7.5, 31, 0.36)]:
    lampu(lx, ly, la)

# ---------------- taman depan simetris ----------------
def pohon(x, y, alas=0.12):
    silinder("BatangPohon", 0.4, 2.2, x, y, alas + 1.1, BATANG, sisi=8,
             r_atas=0.26)
    bola("DaunPohon", 1.7, x, y, alas + 3.6, DAUN)
    bola("DaunPohon", 1.2, x + 0.9, y + 0.4, alas + 3.0, DAUN2)
    bola("DaunPohon", 1.25, x - 0.85, y - 0.35, alas + 3.1, DAUN)


for sisi in (-1, 1):
    bx = sisi * 28.75
    box("HedgePelataran", 0.8, 20, 0.85, sisi * 21.8, 17, 0.785, HEDGE)
    box("PetakRumput", 9.5, 24, 0.2, bx, 17, 0.22, RUMPUT)
    box("HedgePetak", 0.5, 24, 0.55, bx - 4.5, 17, 0.59, HEDGE)
    box("HedgePetak", 0.5, 24, 0.55, bx + 4.5, 17, 0.59, HEDGE)
    box("HedgePetak", 9.5, 0.5, 0.55, bx, 5.25, 0.59, HEDGE)
    box("HedgePetak", 9.5, 0.5, 0.55, bx, 28.75, 0.59, HEDGE)
    for (ox, oy, r) in [(-1.75, -8, 0.85), (1.75, -3, 1.0),
                        (-1.75, 3, 0.9), (1.75, 8.5, 0.85)]:
        bola("SemakPetak", r, bx + ox, 17 + oy, 0.32 + r * 0.85, DAUN2)
    for i in range(10):
        bola("BungaPetak", 0.2, bx - sisi * 5.6, 7 + i * 2.2, 0.55,
             MATS_BUNGA[i % 4])
    pohon(bx, 24.5, 0.32)
pohon(26, -28)
pohon(-26, -28)

# ---------------- tiang bendera ----------------
def kain(nama, x0, y0, z_top, lebar, tinggi, material):
    nu, nv = 8, 4
    verts, uvs, faces = [], [], []
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu
            gel = 0.30 * math.sin(2.4 * u * lebar - 0.5) * u
            verts.append((x0 + u * lebar, y0 + gel, z_top - v * tinggi))
            uvs.append((u, 1.0 - v))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    me = bpy.data.meshes.new(nama)
    me.from_pydata(verts, [], faces)
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        uvl.data[loop.index].uv = uvs[loop.vertex_index]
    o = bpy.data.objects.new(nama, me)
    KOL.objects.link(o)
    if material:
        me.materials.append(material)
    return o


def tiang_bendera(x, y, jenis):
    silinder("AlasTiang", 0.55, 0.5, x, y, 0.61, BATU, sisi=12)
    silinder("TiangBendera", 0.13, 13, x, y, 7.36, PERAK, sisi=10,
             r_atas=0.07)
    bola("BolaTiang", 0.24, x, y, 14.2, EMAS_T)
    if jenis == "merdu":
        m = mat_teks("MatBendera", "bendera-merdu.png")
    else:
        m = mat("KainEmas", hx(0xd9a441), rough=0.6)
    try:
        m.use_backface_culling = False
    except Exception:
        pass
    kain("Kain" + jenis, x + 0.12, y, 13.77, 3.4, 2.27, m)


tiang_bendera(-8.5, 27, "merdu")
tiang_bendera(8.5, 27, "emas")

# ---------------- pagar istana + gerbang ----------------
def pagar_run(x1, y1, x2, y2):
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    if y1 == y2:
        box("PagarDasar", abs(x2 - x1) + 0.3, 0.3, 0.45, cx, cy, 0.345, BATU_T)
        box("PagarRel", abs(x2 - x1) + 0.3, 0.09, 0.09, cx, cy, 1.58, BESI)
    else:
        box("PagarDasar", 0.3, abs(y2 - y1) + 0.3, 0.45, cx, cy, 0.345, BATU_T)
        box("PagarRel", 0.09, abs(y2 - y1) + 0.3, 0.09, cx, cy, 1.58, BESI)
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 1.35))
    for i in range(n + 1):
        t = i / n
        box("Jeruji", 0.07, 0.07, 1.0, x1 + (x2 - x1) * t,
            y1 + (y2 - y1) * t, 1.05, BESI)


pagar_run(-34, 34, -5.2, 34)
pagar_run(5.2, 34, 34, 34)
pagar_run(-34, -34, 34, -34)
pagar_run(-34, -34, -34, 34)
pagar_run(34, -34, 34, 34)
for px in (-30, -21.5, -13, 13, 21.5, 30):
    for py in (34, -34):
        box("TiangPagar", 0.55, 0.55, 1.75, px, py, 0.99, PUTIH)
        bola("BolaPagar", 0.2, px, py, 2.05, EMAS_T)
for py in (-25.5, -17, -8.5, 0, 8.5, 17, 25.5):
    for px in (34, -34):
        box("TiangPagar", 0.55, 0.55, 1.75, px, py, 0.99, PUTIH)
        bola("BolaPagar", 0.2, px, py, 2.05, EMAS_T)
for px, py in ((34, 34), (-34, 34), (34, -34), (-34, -34)):
    box("TiangPagar", 0.55, 0.55, 1.75, px, py, 0.99, PUTIH)
    bola("BolaPagar", 0.2, px, py, 2.05, EMAS_T)
# gerbang tengah + papan nama gerbang
for sisi in (-1, 1):
    box("TiangGerbang", 0.85, 0.85, 2.35, sisi * 5.4, 34, 1.29, PUTIH)
    bola("BolaGerbang", 0.3, sisi * 5.4, 34, 2.75, EMAS_T)
    box("TiangPapanGerbang", 0.14, 0.14, 0.7, sisi * 5.4, 34, 2.8, BESI)
    # daun gerbang besi + lambang cakram emas
    box("RelGerbang", 4.9, 0.08, 0.09, sisi * 2.55, 34, 0.75, BESI)
    box("RelGerbang", 4.9, 0.08, 0.09, sisi * 2.55, 34, 1.55, BESI)
    for i in range(7):
        box("JerujiGerbang", 0.06, 0.06, 0.85,
            sisi * 2.55 + (i - 3) * 0.7, 34, 1.15, BESI)
    cakram = silinder("CakramGerbang", 0.42, 0.1, sisi * 2.55, 34.07,
                      1.15, EMAS_T, sisi=16)
    cakram.rotation_euler = (math.radians(90), 0, 0)
box("PapanGerbangPunggung", 10.6, 0.12, 1.15, 0, 34.3, 3.05, KAYU)
papan_teks("PapanGerbang", "papan-istana.png", 10.4, 1.05, 0, 34.37, 3.05)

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
    filepath=os.path.join(OUT, "istana-negara.glb"),
    export_format="GLB", use_selection=True, export_apply=True)
print("EXPORT_OK")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "istana-negara.blend"))
print("SAVE_OK")

# kaca dibuat lebih bening khusus render preview (di game material
# "FlatGlass" diatur transparan oleh loader)
KACA.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.12

# ---------------- rig render (tidak ikut diekspor) ----------------
bpy.context.view_layer.active_layer_collection = \
    bpy.context.view_layer.layer_collection
silinder("LantaiRender", 75, 0.01, 0, 0, -0.02,
         mat("TanahRender", (0.55, 0.62, 0.45)), sisi=32)
bpy.ops.object.light_add(type="SUN", location=(30, -20, 60))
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
scene.render.resolution_x = 1000
scene.render.resolution_y = 1000


def potret(pos, target, berkas, lens=35):
    cam.data.lens = lens
    cam.location = pos
    arah = Vector(target) - Vector(pos)
    cam.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, berkas)
    bpy.ops.render.render(write_still=True)
    print("RENDER_OK", berkas)


potret((0, 88, 11), (0, 0, 7.5), "preview-depan.png")
potret((52, 58, 30), (0, -3, 6), "preview-34.png")
potret((10, 26, 10.5), (0, 0, 9.6), "preview-portico.png", lens=42)
print("SELESAI")
