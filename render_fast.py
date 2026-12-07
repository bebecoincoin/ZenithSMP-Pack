"""Rendu des .bbmodel avec Blender (blender -b -P render.py -- <sortie> <fichiers...>).

Reproduit la géométrie Blockbench (rotation Euler ZYX en degrés autour de l'origine du cube,
UV par face, conventions Minecraft) pour vérifier les modèles et faire des images boutique.
"""
import base64
import json
import math
import os
import sys
import tempfile

import bpy
from mathutils import Euler, Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
FILES = argv[1:]
os.makedirs(OUT, exist_ok=True)


def bb_to_bl(v):
    # Blockbench : Y en haut ; Blender : Z en haut (on garde un repère direct)
    return Vector((v[0], -v[2], v[1])) / 16.0


def rot_matrix(r):
    rx, ry, rz = (math.radians(a) for a in r)
    Rx = Matrix.Rotation(rx, 3, "X")
    Ry = Matrix.Rotation(ry, 3, "Y")
    Rz = Matrix.Rotation(rz, 3, "Z")
    return Rz @ Ry @ Rx      # ordre ZYX de three.js


# coins de chaque face : (haut-gauche, haut-droite, bas-droite, bas-gauche) vus de l'extérieur
def face_corners(f, a, b):
    x0, y0, z0 = a
    x1, y1, z1 = b
    return {
        "north": [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)],
        "south": [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)],
        "east":  [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)],
        "west":  [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)],
        "up":    [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
        "down":  [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)],
    }[f]


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build(path):
    data = json.load(open(path))
    res_w, res_h = data["resolution"]["width"], data["resolution"]["height"]
    src = data["textures"][0]["source"].split(",", 1)[1]
    tmp = os.path.join(tempfile.gettempdir(), os.path.basename(path) + ".png")
    open(tmp, "wb").write(base64.b64decode(src))
    img = bpy.data.images.load(tmp)

    mat = bpy.data.materials.new("tex")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 0.6
    try:
        mat.blend_method = "HASHED"
    except Exception:
        pass

    verts, faces, uvs = [], [], []
    for el in data["elements"]:
        a, b = el["from"], el["to"]
        o = Vector(el["origin"])
        R = rot_matrix(el.get("rotation", [0, 0, 0]))
        # rotation de groupe facultative appliquée après (ex. couvercle qui pivote sur sa charnière)
        post = el.get("post")
        PR = rot_matrix(post["rotation"]) if post else None
        PO = Vector(post["origin"]) if post else None
        for f, fd in el["faces"].items():
            if fd.get("texture") is None:
                continue
            u0, v0, u1, v1 = fd["uv"]
            base = len(verts)
            for c in face_corners(f, a, b):
                p = R @ (Vector(c) - o) + o
                if PR is not None:
                    p = PR @ (p - PO) + PO
                verts.append(bb_to_bl(p))
            faces.append((base + 3, base + 2, base + 1, base))  # ordre pour une normale sortante
            uvs.append([(u0 / res_w, 1 - v1 / res_h), (u1 / res_w, 1 - v1 / res_h), (u1 / res_w, 1 - v0 / res_h), (u0 / res_w, 1 - v0 / res_h)])

    me = bpy.data.meshes.new("m")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    uvl = me.uv_layers.new()
    for i, poly in enumerate(me.polygons):
        for j, li in enumerate(poly.loop_indices):
            uvl.data[li].uv = uvs[i][j]
    me.materials.append(mat)
    ob = bpy.data.objects.new("model", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, verts


def render(path):
    clear()
    scene = bpy.context.scene
    ob, verts = build(path)
    xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
    center = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2))
    size = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))

    # le devant des modèles est au nord (-Z Blockbench = +Y Blender)
    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    d = size * (2.05 if "box_" in path else 1.75)
    cam.location = center + Vector((d * 0.55, d * 0.75, d * 0.55))
    direction = center - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 2.2
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Euler((math.radians(50), math.radians(10), math.radians(150)))
    scene.collection.objects.link(so)
    fill = bpy.data.lights.new("fill", "SUN")
    fill.energy = 0.5
    fo = bpy.data.objects.new("fill", fill)
    fo.rotation_euler = Euler((math.radians(60), 0, math.radians(-60)))
    scene.collection.objects.link(fo)

    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.35, 0.4, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    scene.world = world

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 12
    scene.render.resolution_x = 256
    scene.render.resolution_y = 256
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = os.path.join(OUT, os.path.basename(path).replace(".bbmodel", ".png"))
    bpy.ops.render.render(write_still=True)


for f in FILES:
    render(f)
    print("RENDU", f)
