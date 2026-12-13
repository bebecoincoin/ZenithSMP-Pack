"""Petit rendu 3D logiciel des .bbmodel (sans Blender) : projection orthographique, faces texturées,
tri par profondeur (suffit pour des modèles en cubes). Sert aux images de vitrine quand Blender manque.

    python3 soft3d.py src/pets/wyverne.bbmodel sortie.png [yaw] [pitch]
"""
import base64
import io
import json
import math
import sys

from PIL import Image

# coins de chaque face dans l'ordre des coins d'UV (u0 v0, u1 v0, u1 v1, u0 v1) ; Y en haut, nord = -Z
FACES = {
    "north": lambda a, b: [(b[0], b[1], a[2]), (a[0], b[1], a[2]), (a[0], a[1], a[2]), (b[0], a[1], a[2])],
    "south": lambda a, b: [(a[0], b[1], b[2]), (b[0], b[1], b[2]), (b[0], a[1], b[2]), (a[0], a[1], b[2])],
    "east": lambda a, b: [(b[0], b[1], b[2]), (b[0], b[1], a[2]), (b[0], a[1], a[2]), (b[0], a[1], b[2])],
    "west": lambda a, b: [(a[0], b[1], a[2]), (a[0], b[1], b[2]), (a[0], a[1], b[2]), (a[0], a[1], a[2])],
    "up": lambda a, b: [(a[0], b[1], a[2]), (b[0], b[1], a[2]), (b[0], b[1], b[2]), (a[0], b[1], b[2])],
    "down": lambda a, b: [(a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (a[0], a[1], a[2])],
}
SHADE = {"up": 1.0, "north": 0.8, "south": 0.8, "east": 0.6, "west": 0.6, "down": 0.5}


def rot(r):
    """Blockbench : Euler ZYX en degrés -> matrice 3x3 (x tourné d'abord)"""
    rx, ry, rz = (math.radians(v) for v in r)
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    Ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    Rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    return mul(Rz, mul(Ry, Rx))


def mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def app(M, v):
    return tuple(sum(M[i][k] * v[k] for k in range(3)) for i in range(3))


def around(p, origin, M):
    q = app(M, (p[0] - origin[0], p[1] - origin[1], p[2] - origin[2]))
    return (q[0] + origin[0], q[1] + origin[1], q[2] + origin[2])


def load(path, group=None):
    """group : nom d'un groupe du haut de l'arbre ; on ne rend que lui, même s'il est masqué"""
    d = json.load(open(path, encoding="utf-8"))
    texs = []
    for t in d["textures"]:
        src = t["source"].split(",", 1)[1]
        im = Image.open(io.BytesIO(base64.b64decode(src))).convert("RGBA")
        texs.append((im, 0, 0))
    els = {e["uuid"]: e for e in d["elements"]}
    chains = {}

    groups = {g["uuid"]: g for g in d.get("groups", [])}    # format 5 : infos des groupes à part

    def info(c):
        g = dict(groups.get(c.get("uuid"), {}))
        g.update({k: v for k, v in c.items() if k != "children"})
        return g

    def walk(node, chain):
        for c in node.get("children", []):
            if isinstance(c, str):
                chains[c] = chain
            elif isinstance(c, dict):
                g = info(c)
                if g.get("visibility") is False and group is None:
                    continue
                walk(c, chain + [(g.get("origin", [0, 0, 0]), g.get("rotation", [0, 0, 0]))])

    roots = d["outliner"]
    if group is not None:
        roots = [c for c in roots if isinstance(c, dict) and info(c).get("name") == group]
        if not roots:
            raise KeyError(group)
        for e in els.values():
            e["visibility"] = True
    walk({"children": roots}, [])
    return d, texs, els, chains


def render(path, out, yaw=-35, pitch=25, size=512, group=None, gui=None):
    """gui : rotation « display.gui » d'un modèle Java (comme dans l'inventaire), à la place de yaw et pitch"""
    d, texs, els, chains = load(path, group)
    # échelle UV : uv exprimées en pixels de la « résolution » du projet
    rw, rh = d["resolution"]["width"], d["resolution"]["height"]
    tex_scale = []
    for t, (im, _, _) in zip(d["textures"], texs):
        uw = t.get("uv_width", rw)
        uh = t.get("uv_height", rh if uw == rw else im.height * uw / im.width)
        tex_scale.append((im, im.width / uw, im.height / uh))
    cam = mul(rot([pitch, 0, 0]), rot([0, yaw, 0]))
    if gui:
        cam = mul(rot([gui[0], 0, 0]), mul(rot([0, gui[1], 0]), rot([0, 0, gui[2]])))
    polys = []
    for uid, e in els.items():
        if e.get("visibility") is False or e.get("type", "cube") != "cube" or uid not in chains:
            continue
        # cube retourné = contour façon Blockbench : toujours derrière les vrais cubes
        shell = any(e["from"][i] > e["to"][i] for i in range(3))
        inf = e.get("inflate", 0)
        a = [min(e["from"][i], e["to"][i]) - inf for i in range(3)]
        b = [max(e["from"][i], e["to"][i]) + inf for i in range(3)]
        Me = rot(e.get("rotation", [0, 0, 0]))
        for face, f in (e.get("faces") or {}).items():
            if f.get("texture") is None or face not in FACES:
                continue
            pts = [around(p, e.get("origin", [0, 0, 0]), Me) for p in FACES[face](a, b)]
            for origin, r in reversed(chains[uid]):
                Mg = rot(r)
                pts = [around(p, origin, Mg) for p in pts]
            u0, v0, u1, v1 = f["uv"]
            uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            k = int(f.get("rotation", 0)) // 90
            uvs = uvs[k:] + uvs[:k]
            cp = [app(cam, p) for p in pts]
            if shell:
                cp = [(p[0], p[1], p[2] - 1e5) for p in cp]
            # normale (vers la caméra = z négatif ici) : faces de dos ignorées
            ax, ay = cp[1][0] - cp[0][0], cp[1][1] - cp[0][1]
            bx, by = cp[3][0] - cp[0][0], cp[3][1] - cp[0][1]
            depth = sum(p[2] for p in cp) / 4
            shade = SHADE[face]
            if gui:                                   # lumière d'en haut à gauche, après la rotation
                az, bz = cp[1][2] - cp[0][2], cp[3][2] - cp[0][2]
                n = (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)
                m = math.sqrt(sum(v * v for v in n)) or 1
                n = [v / m * (1 if n[2] >= 0 else -1) for v in n]
                shade = min(1.0, .62 + max(0, -.25 * n[0] + .35 * n[1] + .3 * n[2]))
            polys.append((depth, cp, uvs, f["texture"], shade, ax * by - ay * bx))
    xs = [p[0] for q in polys for p in q[1]]
    ys = [p[1] for q in polys for p in q[1]]
    span = max(max(xs) - min(xs), max(ys) - min(ys)) or 1
    sc = (size - 8) / span
    ox, oy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    zbuf = [[-1e9] * size for _ in range(size)]
    px = img.load()
    for depth, cp, uvs, ti, shade, area in polys:
        im, kx, ky = tex_scale[ti]
        tp = im.load()
        sp = [((p[0] - ox) * sc + size / 2, -(p[1] - oy) * sc + size / 2, p[2]) for p in cp]
        for tri in ((0, 1, 2), (0, 2, 3)):
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = (sp[i] for i in tri)
            (s0, t0), (s1, t1), (s2, t2) = (uvs[i] for i in tri)
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-9:
                continue
            for yy in range(max(0, int(min(y0, y1, y2))), min(size, int(max(y0, y1, y2)) + 1)):
                for xx in range(max(0, int(min(x0, x1, x2))), min(size, int(max(x0, x1, x2)) + 1)):
                    cx, cy = xx + .5, yy + .5
                    w0 = ((y1 - y2) * (cx - x2) + (x2 - x1) * (cy - y2)) / den
                    w1 = ((y2 - y0) * (cx - x2) + (x0 - x2) * (cy - y2)) / den
                    w2 = 1 - w0 - w1
                    if w0 < -1e-6 or w1 < -1e-6 or w2 < -1e-6:
                        continue
                    z = w0 * z0 + w1 * z1 + w2 * z2
                    if z <= zbuf[yy][xx]:
                        continue
                    u = (w0 * s0 + w1 * s1 + w2 * s2) * kx
                    v = (w0 * t0 + w1 * t1 + w2 * t2) * ky
                    c = tp[min(im.width - 1, max(0, int(u))), min(im.height - 1, max(0, int(v)))]
                    if c[3] < 10:
                        continue
                    zbuf[yy][xx] = z
                    px[xx, yy] = (int(c[0] * shade), int(c[1] * shade), int(c[2] * shade), 255)
    img = img.crop(img.getbbox())
    img.save(out)
    return img


if __name__ == "__main__":
    a = sys.argv[1:]
    render(a[0], a[1], float(a[2]) if len(a) > 2 else -35, float(a[3]) if len(a) > 3 else 25,
           group=a[4] if len(a) > 4 else None)
