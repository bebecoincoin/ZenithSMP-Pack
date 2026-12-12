"""Contrôle des blocs Bedrock : au plus 16 valeurs par propriété, modèles dans 30x30x30, fichiers présents.

    python3 bedrock_check.py [image.png]      (image : planche des modèles Bedrock)
"""
import glob
import itertools
import json
import math
import os
import sys

from PIL import Image

H = os.path.dirname(os.path.abspath(__file__))
B = f"{H}/out/ZenithPack-bedrock"


def turn(p, o, rot):
    # sens de rotation de Bedrock, dans ses propres axes (x en miroir de Java)
    rx, ry, rz = -math.radians(rot[0]), math.radians(rot[1]), -math.radians(rot[2])
    x, y, z = (p[i] - o[i] for i in range(3))
    y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
    x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
    x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
    return x + o[0], y + o[1], z + o[2]


bad, shapes, geos = [], {}, set()
for f in sorted(glob.glob(f"{B}/models/blocks/*.json")):
    g = json.load(open(f))["minecraft:geometry"][0]
    geos.add(g["description"]["identifier"])
    name, faces = os.path.basename(f)[:-9], []
    for b in g["bones"]:
        for c in b.get("cubes", []):
            a, s = c["origin"], c["size"]
            q = {k: turn([a[i] + k[i] * s[i] for i in range(3)], b["pivot"], b.get("rotation", [0, 0, 0]))
                 for k in itertools.product((0, 1), repeat=3)}
            # coins : haut-gauche, haut-droite, bas-gauche de la face vue de dehors (nord = -z, x en miroir)
            for face, ks in {"north": ((0, 1, 0), (1, 1, 0), (0, 0, 0)), "south": ((1, 1, 1), (0, 1, 1), (1, 0, 1)),
                             "east": ((0, 1, 1), (0, 1, 0), (0, 0, 1)), "west": ((1, 1, 0), (1, 1, 1), (1, 0, 0)),
                             "up": ((0, 1, 1), (1, 1, 1), (0, 1, 0))}.items():
                if face in c["uv"]:
                    faces.append((face, [q[k] for k in ks], c["uv"][face]))
            shapes.setdefault(name, []).extend(q.values())
    shapes[name] = (shapes[name], faces)
    P = shapes[name][0]
    lo, hi = [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]
    if min(lo[0], lo[2]) < -15 or max(hi[0], hi[2]) > 15 or lo[1] < -.01 or hi[1] > 30:
        bad.append(f"{name} trop grand {[round(v, 1) for v in lo + hi]}")
ov = json.load(open(f"{H}/out/geyser_blocks_zenith.json"))["blocks"]["minecraft:note_block"]["state_overrides"]
tt = json.load(open(f"{B}/textures/terrain_texture.json"))["texture_data"]
vals = {}
for st, o in ov.items():
    for p in st.split(","):
        k, v = p.split("=")
        vals.setdefault(k, set()).add(v)
    if o["geometry"] not in geos:
        bad.append("modèle absent " + o["geometry"])
    t = o["material_instances"]["*"]["texture"]
    if t not in tt or not os.path.exists(f"{B}/{tt[t]['textures']}.png"):
        bad.append("texture absente " + t)
bad += [f"{k} : {len(v)} valeurs (max 16)" for k, v in vals.items() if len(v) > 16]
print("blocs Bedrock :", len(shapes), "états", len(ov), {k: len(v) for k, v in vals.items()}, "| problèmes :", len(bad), *bad, sep="\n  " if bad else " ")

if len(sys.argv) > 1:
    import numpy as np
    S, N = 170, 8
    names = [n for n in shapes if n.startswith("crate_")] + sys.argv[2:]
    sheet = Image.new("RGB", (S * N, S * -(-len(names) // N)), (90, 110, 90))
    for i, n in enumerate(names):
        tex = np.asarray(Image.open(f"{B}/textures/zenith/blocks/{n}.png").convert("RGBA"))
        img, zb = np.full((S, S, 3), (90, 110, 90), float), np.full((S, S), 1e9)
        cy, sy, cp, sp = math.cos(math.radians(25)), math.sin(math.radians(25)), math.cos(math.radians(25)), math.sin(math.radians(25))

        def cam(p):   # caméra au nord, un peu au-dessus
            x, y, z = p[0], p[1] - 13, p[2]
            x, z = x * cy + z * sy, -x * sy + z * cy
            return np.array([S / 2 + x * 4.1, S / 2 - (y * cp + -z * -sp) * 4.1, z * cp - y * sp])
        for face, (a, b, c), uv in shapes[n][1]:
            a, b, c = cam(a), cam(b), cam(c)
            k = int(max(np.hypot(*(b - a)[:2]), np.hypot(*(c - a)[:2])) * 1.6) + 2
            s, t = [v.ravel() for v in np.meshgrid((np.arange(k) + .5) / k, (np.arange(k) + .5) / k)]
            p = a + np.outer(s, b - a) + np.outer(t, c - a)
            for _ in range(int(uv.get("uv_rotation", 0)) // 90):
                s, t = t, 1 - s
            u = np.clip((uv["uv"][0] + s * uv["uv_size"][0]) / 16 * tex.shape[1], 0, tex.shape[1] - 1).astype(int)
            v = np.clip((uv["uv"][1] + t * uv["uv_size"][1]) / 16 * tex.shape[0], 0, tex.shape[0] - 1).astype(int)
            col = tex[v, u]
            for x, y, z, q in zip(p[:, 0].astype(int), p[:, 1].astype(int), p[:, 2], col):
                if 0 <= x < S and 0 <= y < S and q[3] > 127 and z < zb[y, x]:
                    zb[y, x] = z
                    img[y, x] = q[:3] * {"up": 1, "north": .85, "south": .85}.get(face, .7)
        sheet.paste(Image.fromarray(img.astype("uint8")), (i % N * S, i // N * S))
    sheet.save(sys.argv[1])
sys.exit(bool(bad))
