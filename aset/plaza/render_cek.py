#!/usr/bin/env python3
"""Render cek Plaza dari plaza.blend tersimpan (tanpa bangun ulang):
- preview-jalur.png : komposisi baru dari jalur utama (air mancur
  tengah frame, massa istana konteks di belakang).
- preview-papan.png : muka papan raksasa (34,26) dari barat-laut —
  teks "PLAZA NEGARA MERDU" harus terbaca & tidak cermin.
- preview-papan2.png: muka papan rencana (-34,26) dari timur-laut.
Jalan di X99: blender -b -P render_cek.py (blend di out/ sebelah).
"""
import bpy
import math
import os
from mathutils import Vector

SINI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SINI, "out")

bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "plaza.blend"))
scene = bpy.context.scene


def mat(nama, rgb, rough=0.95):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    return m


def hx(v):
    return ((v >> 16 & 255) / 255, (v >> 8 & 255) / 255, (v & 255) / 255)


KREM = mat("KremKonteks", hx(0xfdf3d8))
HIJAU = mat("HijauKonteks", hx(0x2e5d43), rough=0.8)

# konteks render saja: massa istana + busway + tanah
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 36, 6.5))
o = bpy.context.active_object
o.name = "KonteksIstana"
o.dimensions = (44, 36, 13)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
o.data.materials.append(KREM)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.0, radius2=0.01,
                                depth=6, location=(0, 36, 16))
o = bpy.context.active_object
o.name = "KonteksAtap"
o.rotation_euler = (0, 0, math.radians(45))
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
o.scale = (24, 20, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
o.data.materials.append(HIJAU)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -54, 0.335))
o = bpy.context.active_object
o.name = "KonteksBusway"
o.dimensions = (260, 14, 0.06)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
o.data.materials.append(mat("AspalMerahKonteks", hx(0x8a3a30)))
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=320, depth=0.01,
                                    location=(0, 0, -0.03))
o = bpy.context.active_object
o.name = "TanahRender"
o.data.materials.append(mat("TanahKonteks", (0.55, 0.62, 0.45)))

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
scene.cycles.samples = 40
scene.cycles.device = "CPU"
scene.render.resolution_x = 1200
scene.render.resolution_y = 900


def potret(pos, target, berkas, lens=38):
    cam.data.lens = lens
    cam.location = pos
    arah = Vector(target) - Vector(pos)
    cam.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, berkas)
    bpy.ops.render.render(write_still=True)
    print("RENDER_OK", berkas)


# jalur utama: dari selatan (game z 40) menghadap utara — air mancur
# di tengah, istana konteks di belakangnya
potret((5.5, -41, 3.2), (0, -20, 2.0), "preview-jalur.png", lens=34)
# muka papan raksasa dari barat-laut
# muka papan rencana dari timur-laut
print("SELESAI")
