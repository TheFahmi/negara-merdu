#!/usr/bin/env python3
"""Warung Madura — Negara Merdu. Box modeling murni (primitif bpy),
gaya low-poly flat Merdu. Satuan = meter game (patokan gedung Toko
Pancing fasilitas.js: krem 0xf3e9d2, papan canvas, menghadap -z game).
Di Blender: depan toko = +Y (hasil ekspor glTF: depan jadi -Z, sama
seperti fasilitas lain). Tanah di z=0.

Jalan: blender -b -P build_warung_madura.py
Hasil (folder out/ di sebelah skrip): warung-madura.glb,
warung-madura.blend, preview-depan.png, preview-34.png.
Butuh papan.png (dari buat_tekstur_papan.py) di folder yang sama."""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector

SINI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SINI, "out")
os.makedirs(OUT, exist_ok=True)
random.seed(49)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

KOL = bpy.data.collections.new("WarungMadura")
scene.collection.children.link(KOL)
lc = bpy.context.view_layer.layer_collection.children["WarungMadura"]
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


KREM = mat("DindingKrem", (0.953, 0.914, 0.824))
HIJAU = mat("HijauMadura", (0.043, 0.42, 0.20))
HIJAU_TUA = mat("HijauTua", (0.05, 0.30, 0.15))
MERAH = mat("MerahAksen", (0.83, 0.19, 0.15))
KUNING = mat("KuningAksen", (0.98, 0.76, 0.16))
GENTENG = mat("GentengTerakota", (0.66, 0.31, 0.21))
KAYU = mat("KayuCoklat", (0.48, 0.30, 0.15))
KAYU_TUA = mat("KayuTua", (0.36, 0.22, 0.11))
BETON = mat("BetonLantai", (0.76, 0.74, 0.69))
TANAH = mat("TanahPasir", (0.85, 0.77, 0.56))
KACA = mat("FlatGlass", (0.62, 0.84, 0.90), alpha=0.30, rough=0.12)
LPG = mat("GasLPG", (0.22, 0.68, 0.33), rough=0.6)
LPG2 = mat("GasLPG2", (0.18, 0.60, 0.29), rough=0.6)
GALON = mat("GalonBiru", (0.15, 0.40, 0.78), rough=0.35)
KARUNG = mat("KarungBeras", (0.78, 0.68, 0.48))
KARDUS = mat("Kardus", (0.66, 0.52, 0.34))
GELAP = mat("BesiGelap", (0.16, 0.16, 0.17), rough=0.6)
PUTIH = mat("PutihBarang", (0.95, 0.95, 0.92))

WARNA_BARANG = [
    (0.85, 0.15, 0.12), (0.95, 0.60, 0.10), (0.95, 0.80, 0.15),
    (0.20, 0.60, 0.25), (0.15, 0.35, 0.80), (0.60, 0.20, 0.70),
    (0.95, 0.95, 0.92), (0.90, 0.45, 0.60), (0.10, 0.65, 0.70),
    (0.55, 0.35, 0.20),
]
MATS_BARANG = [mat("Barang%d" % i, c, rough=0.8) for i, c in enumerate(WARNA_BARANG)]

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


def barang(nama, sx, sy, sz, x, y, z):
    return box(nama, sx, sy, sz, x, y, z, random.choice(MATS_BARANG))


# ---------------- tanah & lantai ----------------
box("AlasTanah", 11.0, 8.6, 0.12, 0, 0.35, 0.06, TANAH)
box("Lantai", 9.9, 5.9, 0.14, 0, -0.5, 0.13, BETON)        # y -3.45..2.45
box("LantaiTeras", 9.9, 2.3, 0.12, 0, 3.3, 0.12, BETON)    # y 2.15..4.45

# ---------------- dinding (gedung x -4.5..4.5, y -3..2, tinggi s/d 3.14) ----------------
box("DindingBelakang", 9.0, 0.15, 3.0, 0, -2.925, 1.64, KREM)
box("DindingKiri", 0.15, 5.0, 3.0, -4.425, -0.5, 1.64, KREM)
# kanan: ada pintu samping di y -0.6..0.6
box("DindingKananDepan", 0.15, 1.4, 3.0, 4.425, 1.3, 1.64, KREM)
box("DindingKananBelakang", 0.15, 2.4, 3.0, 4.425, -1.8, 1.64, KREM)
box("LintelPintuSamping", 0.15, 1.2, 0.84, 4.425, 0, 2.72, KREM)
box("PintuSamping", 0.08, 1.05, 2.05, 4.44, 0, 1.17, KAYU_TUA)
box("GagangPintu", 0.07, 0.07, 0.07, 4.38, -0.36, 1.15, KUNING)
box("AnakTanggaSamping", 0.55, 1.2, 0.12, 4.8, 0, 0.06, BETON)
# depan (bidang y=2): etalase x -4.3..1.6, kaca z 0.9..2.5
box("PilarDepanKiri", 0.2, 0.15, 3.0, -4.4, 1.925, 1.64, KREM)
box("DindingDepanKanan", 2.9, 0.15, 3.0, 3.05, 1.925, 1.64, KREM)
box("BawahEtalase", 5.9, 0.15, 0.76, -1.35, 1.925, 0.52, HIJAU)
box("BalokAtasEtalase", 5.9, 0.15, 0.64, -1.35, 1.925, 2.82, KREM)
# jendela kecil di dinding depan kanan
box("BingkaiJendela", 1.3, 0.1, 1.0, 3.05, 2.0, 1.95, HIJAU_TUA)
box("KacaJendela", 1.14, 0.06, 0.84, 3.05, 2.0, 1.95, KACA)
box("PalangJendelaV", 0.05, 0.08, 0.84, 3.05, 2.02, 1.95, HIJAU_TUA)
box("PalangJendelaH", 1.14, 0.08, 0.05, 3.05, 2.02, 1.95, HIJAU_TUA)

# ---------------- atap pelana (puncak y=-0.5, z 4.26; eave z 3.10) ----------------
segitiga_prisma("GableDepan", 4.42, 0.16,
                [(-3.0, 3.14), (2.0, 3.14), (-0.5, 4.26)], KREM)
segitiga_prisma("GableBelakang", -4.42, 0.16,
                [(-3.0, 3.14), (2.0, 3.14), (-0.5, 4.26)], KREM)
box("AtapDepan", 9.9, 3.45, 0.09, 0, 1.025, 3.68, GENTENG, rx=2.779)
box("AtapBelakang", 9.9, 3.45, 0.09, 0, -2.025, 3.68, GENTENG, rx=0.363)
box("NokAtap", 9.9, 0.32, 0.1, 0, -0.5, 4.3, KAYU_TUA)

# ---------------- papan nama (tekstur canvas) ----------------
img = bpy.data.images.load(os.path.join(SINI, "papan.png"))
mpapan = bpy.data.materials.new("PapanNama")
mpapan.use_nodes = True
nt = mpapan.node_tree
nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = img
nt.links.new(tex.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
box("PapanNamaBesar", 8.6, 0.14, 0.86, 0, 2.20, 2.54, HIJAU_TUA)
# muka papan = plane bertekstur (UV plane lurus; UV kubus bawaan miring)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 2.272, 2.54))
pl = bpy.context.active_object
pl.name = "PapanNamaDepan"
pl.dimensions = (8.6, 0.86, 0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
pl.rotation_euler = (math.radians(-90), 0, 0)
uvl = pl.data.uv_layers.active
for loop in uvl.data:
    loop.uv.x = 1.0 - loop.uv.x  # cermin U: teks terbaca benar dari depan
    loop.uv.y = 1.0 - loop.uv.y
pl.data.materials.append(mpapan)
box("BraketPapanKiri", 0.08, 0.26, 0.4, -3.4, 2.06, 2.45, GELAP)
box("BraketPapanKanan", 0.08, 0.26, 0.4, 3.4, 2.06, 2.45, GELAP)

# ---------------- etalase: interior, rak, barang, kaca ----------------
box("PanelDalamEtalase", 5.9, 0.06, 2.3, -1.35, 1.56, 1.55, mat("DindingDalam", (0.80, 0.72, 0.58)))
box("MejaEtalase", 5.9, 0.55, 0.06, -1.35, 1.68, 0.93, KAYU)
for j, rz_rak in enumerate((1.12, 1.57, 2.02)):
    box("Rak%d" % j, 5.7, 0.3, 0.05, -1.35, 1.68, rz_rak, KAYU)
    x = -4.05
    while x < 1.25:
        if random.random() > 0.16:
            lebar = random.uniform(0.26, 0.4)
            tinggi = random.uniform(0.3, 0.46)
            barang("BarangRak", lebar, 0.2, tinggi,
                   x + lebar / 2, 1.68, rz_rak + 0.025 + tinggi / 2)
            x += lebar + random.uniform(0.03, 0.1)
        else:
            x += 0.3
# barang di meja etalase (bawah kaca)
x = -4.0
while x < 1.2:
    lebar = random.uniform(0.3, 0.45)
    tinggi = random.uniform(0.22, 0.34)
    barang("BarangMeja", lebar, 0.24, tinggi, x + lebar / 2, 1.68, 0.96 + tinggi / 2)
    x += lebar + random.uniform(0.04, 0.12)
# kaca + bingkai etalase
box("KacaEtalase", 5.9, 0.04, 1.6, -1.35, 1.95, 1.7, KACA)
for i, fx in enumerate((-4.3, -2.82, -1.35, 0.12, 1.6)):
    box("TiangKaca%d" % i, 0.08, 0.09, 1.6, fx, 1.95, 1.7, HIJAU_TUA)
box("RelKacaAtas", 5.9, 0.09, 0.08, -1.35, 1.95, 2.5, HIJAU_TUA)
box("RelKacaBawah", 5.9, 0.09, 0.08, -1.35, 1.95, 0.9, HIJAU_TUA)
# rak rokok kecil di ujung kanan meja etalase (samping kasir)
box("RakRokok", 0.8, 0.3, 0.95, 1.15, 1.66, 1.44, KAYU_TUA)
box("KacaRakRokok", 0.7, 0.03, 0.8, 1.15, 1.83, 1.44, KACA)
for r in range(3):
    for c in range(4):
        box("BungkusRokok", 0.13, 0.05, 0.2, 0.88 + c * 0.18, 1.7,
            1.13 + r * 0.3, random.choice(MATS_BARANG))

# ---------------- tenda / awning teras ----------------
box("Tenda", 9.5, 2.5, 0.06, 0, 3.18, 1.92, MERAH, rx=-0.1686)
box("LisTenda", 9.5, 0.07, 0.24, 0, 4.36, 1.76, HIJAU)
silinder("TiangTendaKiri", 0.045, 1.63, -4.35, 4.22, 0.94, HIJAU_TUA, sisi=8)
silinder("TiangTendaKanan", 0.045, 1.63, 4.35, 4.22, 0.94, HIJAU_TUA, sisi=8)

# ---------------- rentengan snack ----------------
def rentengan(x, y, z_atas, jumlah):
    panjang = jumlah * 0.245 + 0.1
    box("StripRentengan", 0.2, 0.03, panjang, x, y, z_atas - panjang / 2 + 0.05, GELAP)
    for i in range(jumlah):
        box("Sachet", 0.17, 0.025, 0.22, x, y + 0.038,
            z_atas - 0.14 - i * 0.245, random.choice(MATS_BARANG))


for sx in (-3.6, -2.7, -1.8, 0.9, 1.8):
    rentengan(sx, 4.12, 1.70, 6)      # gantung di tepi tenda
for sx in (-3.3, -0.5, 1.0):
    rentengan(sx, 2.12, 2.02, 4)      # menempel di depan etalase (di bawah papan)

# ---------------- tabung gas LPG 3 kg (teras kiri) ----------------
def tabung_gas(x, y, z_dasar, m):
    silinder("TabungGas", 0.155, 0.42, x, y, z_dasar + 0.21, m)
    silinder("LeherGas", 0.055, 0.09, x, y, z_dasar + 0.46, m, sisi=8)
    box("PeganganGas", 0.17, 0.05, 0.05, x, y, z_dasar + 0.5, m)


for i, dx in enumerate((-0.34, 0.0, 0.34)):
    tabung_gas(-3.9 + dx, 3.15, 0.18, LPG if i % 2 == 0 else LPG2)
for dx in (-0.17, 0.17):
    tabung_gas(-3.9 + dx, 3.15, 0.60, LPG)

# ---------------- galon air (teras kanan) ----------------
for i in range(4):
    gx = 2.9 + i * 0.45
    silinder("Galon", 0.155, 0.46, gx, 3.2, 0.41, GALON)
    silinder("LeherGalon", 0.05, 0.09, gx, 3.2, 0.68, GALON, sisi=8)

# ---------------- kursi plastik + meja teras ----------------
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


kursi(-2.3, 3.55, 0.35, mat("KursiHijau", (0.10, 0.55, 0.30), rough=0.5))
kursi(0.7, 3.95, -0.25, mat("KursiMerah", (0.80, 0.16, 0.14), rough=0.5))
kursi(2.75, 3.6, 2.6, mat("KursiBiru", (0.15, 0.35, 0.80), rough=0.5))
box("MejaTeras", 0.75, 0.55, 0.05, 1.7, 3.7, 0.72, KAYU)
for px, py in ((-0.32, -0.22), (0.32, -0.22), (-0.32, 0.22), (0.32, 0.22)):
    box("KakiMeja", 0.05, 0.05, 0.58, 1.7 + px, 3.7 + py, 0.41, KAYU_TUA)
box("GelasDiMeja", 0.09, 0.09, 0.14, 1.55, 3.62, 0.82, KUNING)
box("PiringDiMeja", 0.2, 0.2, 0.03, 1.85, 3.78, 0.76, PUTIH)

# ---------------- karung beras & kardus ----------------
def karung(x, y, z_dasar, rz=0.0):
    box("KarungBeras", 0.55, 0.4, 0.72, x, y, z_dasar + 0.36, KARUNG, rz=rz)
    box("LipatanKarung", 0.44, 0.3, 0.12, x, y, z_dasar + 0.78, KARUNG, rz=rz)


karung(-4.15, 2.75, 0.18)
karung(-3.5, 2.62, 0.18, rz=0.4)
karung(-4.0, 1.35, 0.2)  # di dalam, terlihat dari etalase bawah kiri
box("Kardus1", 0.62, 0.5, 0.45, 4.3, 2.75, 0.4, KARDUS, rz=0.15)
box("Kardus2", 0.5, 0.42, 0.38, 4.28, 2.72, 0.81, KARDUS, rz=-0.1)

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
    filepath=os.path.join(OUT, "warung-madura.glb"),
    export_format="GLB", use_selection=True, export_apply=True)
print("EXPORT_OK")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "warung-madura.blend"))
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
potret((0, 8.5, 2.7), (0, 1.2, 2.2), "preview-papan.png")
print("SELESAI")
