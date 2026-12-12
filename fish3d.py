"""Poissons rares de ZenithPeche : modèles 3D dessinés par code (objets paper, modèle zenith:poisson_<id>).

    python3 fish3d.py      ajoute les modèles au pack Java, les icônes et objets au pack Bedrock
                           (ensuite : ui_update.py puis bedrock_update.py)

Le poisson regarde à gauche (x petit = tête). Chaque cube a ses faces peintes pixel par pixel (2 px par unité)
avec la couleur du dessin à cet endroit : dos foncé, ventre clair, écailles, rayures.
"""
import base64
import io
import json
import math
import os
import random

from PIL import Image

D = 2          # pixels par unité
TEX = 128


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, f):
    f = max(0, min(1, f))
    return tuple(round(a[i] * (1 - f) + b[i] * f) for i in range(3))


# profil : (x, bas, haut, demi-épaisseur) ; on coupe en tranches de 1 unité entre les points
F = {
    "sardine": dict(prof=[(1, 7.4, 8.8, .7), (3, 6.6, 9.6, 1.1), (7, 6.2, 10, 1.3), (11, 7, 9.2, .9), (13, 7.6, 8.6, .5)],
                    back="3E6C8E", side="C3D6E4", belly="F4FAFF", fin="8FB0C8", tail=3.2),
    "perche": dict(prof=[(1, 7, 8.6, .8), (3, 5.8, 10, 1.3), (6, 5, 11.4, 1.6), (9, 5.6, 10.6, 1.3), (12, 7, 9, .7), (13, 7.2, 8.8, .5)],
                   back="4D6B2A", side="9CBF56", belly="F0E8B8", fin="E0662E", tail=3.4, bands=("2F4A1C", 2.6, 1.0), dorsal=2.2),
    "clown": dict(prof=[(1.5, 6.6, 9, .9), (3, 5.4, 10.4, 1.5), (6, 4.6, 11.2, 1.9), (9, 5.2, 10.6, 1.5), (11.5, 6.6, 9.2, .8), (12.5, 7, 8.8, .6)],
                  back="E0601A", side="FF8A2A", belly="FFB055", fin="FF9A3A", tail=2.6, white=[(3.6, 5), (7.4, 8.8), (11.2, 12.2)], dorsal=1.6, edge="1B1B22"),
    "piranha": dict(prof=[(1, 5.4, 8.6, 1.2), (2.5, 4.4, 10.2, 1.8), (6, 3.8, 11.6, 2), (9, 4.8, 10.6, 1.5), (12, 6.6, 9, .7), (13, 7, 8.6, .5)],
                    back="3A4450", side="7C2A2A", belly="E8382C", fin="A32020", tail=3, dorsal=2, teeth=True),
    "lune": dict(prof=[(2.5, 6, 9.6, 1), (4, 4, 11.6, 1.5), (7, 2.8, 13, 1.8), (10, 3.4, 12.4, 1.5), (12, 4.6, 11.2, .9)],
                 back="8E98A0", side="CFCDBC", belly="F2EFE0", fin="9AA3A8", tail=0, tallfins=True, spots="B3B2A4"),
    "espadon": dict(prof=[(4, 7.2, 8.8, .8), (5.5, 6.4, 9.8, 1.2), (8, 6, 10, 1.4), (11, 6.8, 9.4, .9), (13.5, 7.6, 8.6, .5)],
                    back="1F3F78", side="5A8FD8", belly="E6F0FA", fin="1B3766", tail=4.4, sail=4.6, bill=5.5),
    "requin": dict(prof=[(1, 7, 8.8, 1), (3, 6, 10, 1.6), (6.5, 5.6, 10.4, 1.9), (10, 6.4, 9.6, 1.3), (13, 7.4, 8.8, .7), (14, 7.6, 8.6, .5)],
                   back="56636F", side="8A99A8", belly="F2F5F7", fin="5F6D7A", tail=4.4, shark=True, teeth=True),
    "abysse": dict(prof=[(1.5, 4.4, 10, 1.8), (3, 3.6, 11.2, 2.4), (6, 3.6, 11.4, 2.6), (9, 5, 10.2, 1.8), (11.5, 6.6, 9, .9), (12.5, 7, 8.6, .6)],
                   back="0E2230", side="1B4456", belly="2B6A78", fin="123244", tail=2.8, lamp="7CFFF0", teeth=True, spots="3FE0D0", eye="BFFFF6"),
    "dore": dict(prof=[(1, 6.8, 9, 1), (3, 5.6, 10.4, 1.6), (6.5, 5, 11, 1.9), (10, 6, 10, 1.3), (12.5, 7.2, 9, .7)],
                 back="C98412", side="FFC928", belly="FFF0A0", fin="FFDE6A", tail=4.6, dorsal=2.6, scales="E8A616", crown=("FFF4B8", "E33B4B")),
    "zenith": dict(prof=[(1, 6.8, 9, 1), (3, 5.4, 10.6, 1.6), (6.5, 4.8, 11.2, 1.9), (10, 6, 10, 1.3), (12.5, 7.2, 9, .7)],
                   back="5B17B0", side="A020F0", belly="FFD700", fin="FFD700", tail=5, dorsal=3.4, scales="C56BFF", crown=("FFD700", "3FE0D0"), star=True),
}


class Model:
    def __init__(self, fid, f):
        self.f, self.els, self.rnd = f, [], random.Random(fid)
        self.tex = Image.new("RGBA", (TEX, TEX), (0, 0, 0, 0))
        self.x = self.y = self.row = 0

    def face(self, w, h, paint):
        pw, ph = max(1, round(w * D)), max(1, round(h * D))
        if self.x + pw > TEX:
            self.x, self.y, self.row = 0, self.y + self.row, 0
        assert self.y + ph <= TEX, "texture pleine"
        for i in range(pw):
            for j in range(ph):
                self.tex.putpixel((self.x + i, self.y + j), tuple(paint((i + .5) / pw, (j + .5) / ph)) + (255,))
        uv = [self.x * 16 / TEX, self.y * 16 / TEX, (self.x + pw) * 16 / TEX, (self.y + ph) * 16 / TEX]
        self.x += pw
        self.row = max(self.row, ph)
        return uv

    def cube(self, a, b, color, skip=()):
        """color(x, y, z) -> (r, g, b)"""
        (x0, y0, z0), (x1, y1, z1) = a, b
        L = lambda u, p, q: p + (q - p) * u
        sides = {
            "north": (x1 - x0, y1 - y0, lambda u, v: color(L(u, x1, x0), L(v, y1, y0), z0)),
            "south": (x1 - x0, y1 - y0, lambda u, v: color(L(u, x0, x1), L(v, y1, y0), z1)),
            "east": (z1 - z0, y1 - y0, lambda u, v: color(x1, L(v, y1, y0), L(u, z1, z0))),
            "west": (z1 - z0, y1 - y0, lambda u, v: color(x0, L(v, y1, y0), L(u, z0, z1))),
            "up": (x1 - x0, z1 - z0, lambda u, v: color(L(u, x0, x1), y1, L(v, z0, z1))),
            "down": (x1 - x0, z1 - z0, lambda u, v: color(L(u, x0, x1), y0, L(v, z1, z0))),
        }
        faces = {k: {"uv": self.face(w, h, c), "texture": "#0"} for k, (w, h, c) in sides.items() if k not in skip and w > 0 and h > 0}
        self.els.append({"from": [round(v, 3) for v in a], "to": [round(v, 3) for v in b], "faces": faces})


def at(prof, x):
    for p, q in zip(prof, prof[1:]):
        if p[0] <= x <= q[0]:
            t = (x - p[0]) / (q[0] - p[0])
            t = t * t * (3 - 2 * t)
            return [p[i] + (q[i] - p[i]) * t for i in (1, 2, 3)]
    return list(prof[-1][1:] if x > prof[-1][0] else prof[0][1:])


def build_fish(fid):
    f = F[fid]
    m = Model(fid, f)
    prof = f["prof"]
    back, side, belly, fin = (rgb(f[k]) for k in ("back", "side", "belly", "fin"))
    noise = {}

    def grain(x, y, amt=.06):
        k = (round(x * D), round(y * D))
        if k not in noise:
            noise[k] = m.rnd.uniform(-amt, amt)
        return noise[k]

    def body(x, y, z):
        lo, hi, _ = at(prof, x)
        t = (y - lo) / max(.1, hi - lo)
        c = mix(belly, side, t / .42) if t < .42 else mix(side, back, (t - .55) / .35)
        px, py = round(x * D), round(y * D)
        if "bands" in f:
            col, step, w = f["bands"]
            if (x - prof[0][0] - 2) % step < w and t > .3 and x > 4:
                c = mix(c, rgb(col), .75)
        for a, b in f.get("white", ()):
            if a <= x <= b:
                c = (250, 250, 250)
            elif a - .5 <= x < a or b < x <= b + .5:
                c = rgb(f["edge"])
        if "scales" in f and x > 4 and .2 < t < .85 and (px + (py // 2 % 2) * 2) % 4 == 0:
            c = mix(c, rgb(f["scales"]), .7)
        if "spots" in f and (px * 7 + py * 13) % 23 == 0 and t > .25:
            c = rgb(f["spots"])
        g = grain(x, y)
        return tuple(max(0, min(255, round(v * (1 + g)))) for v in c)

    def finc(x, y, z):
        c = mix(fin, back, .35) if round((x + y) * D) % 3 == 0 else fin
        if "edge" in f and round(y * D) % 5 == 0:
            c = rgb(f["edge"])
        return tuple(max(0, min(255, round(v * (1 + grain(x + 40, y))))) for v in c)

    flat = lambda h: (lambda x, y, z: rgb(h))
    # corps : deux épaisseurs par tranche (centre plein, dos et ventre plus minces) pour l'arrondi
    x0, x1 = prof[0][0], prof[-1][0]
    n = max(6, round(x1 - x0))
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        lo, hi, th = at(prof, (a + b) / 2)
        h = hi - lo
        m.cube((a, lo + h * .2, 8 - th), (b, hi - h * .2, 8 + th), body)
        m.cube((a, lo, 8 - th * .6), (b, hi, 8 + th * .6), body)
    lo, hi, th = at(prof, x0 + 1.6)
    # yeux
    ex, ey = x0 + 1.7, lo + (hi - lo) * .62
    s = .7 if fid in ("sardine", "espadon") else .9
    eye = at(prof, ex)[2] + .12
    white = f.get("eye", "FFFFFF")
    for z0, z1, zz in ((8 - eye - .1, 8 - eye + .3, -1), (8 + eye - .3, 8 + eye + .1, 1)):
        m.cube((ex - s / 2, ey - s / 2, z0), (ex + s / 2, ey + s / 2, z1), flat(white))
        p = s * .3
        pz = z0 - .08 if zz < 0 else z1 - .1
        m.cube((ex - p - .05, ey - p, pz), (ex + p - .05, ey + p, pz + .18), flat("101018"))
    if f.get("teeth"):
        l2, h2, t2 = at(prof, x0 + .3)
        my = l2 + (h2 - l2) * .28
        m.cube((x0 - .15, my - .12, 8 - t2 * .9), (x0 + 1.3, my + .12, 8 + t2 * 1.04), flat("2A0D12"))
        for k in range(4):
            z = 8 - t2 * .8 + k * t2 * 1.6 / 3
            m.cube((x0 - .3, my - .1, z - .14), (x0, my + .55, z + .14), flat("F7F7EE"))
    # queue en éventail
    T = f["tail"]
    if T:
        cy = sum(at(prof, x1)[:2]) / 2
        for k in range(4):
            hh = T * (.35 + .65 * k / 3)
            gap = 0 if k < 2 else T * .18 * (k - 1)
            xa = x1 - .2 + k * .8
            if f.get("shark"):
                m.cube((xa, cy - hh * .45 if k < 3 else cy + gap, 7.8), (xa + .8, cy + hh, 8.2), finc)
            elif gap:
                m.cube((xa, cy + gap, 7.8), (xa + .8, cy + hh, 8.2), finc)
                m.cube((xa, cy - hh, 7.8), (xa + .8, cy - gap, 8.2), finc)
            else:
                m.cube((xa, cy - hh, 7.8), (xa + .8, cy + hh, 8.2), finc)
    # nageoires du dos et du ventre
    def ridge(a, b, h, top=True, shape=lambda t: math.sin(math.pi * (t * .8 + .15))):
        k = max(3, round((b - a) / .9))
        for i in range(k):
            xa, xb = a + (b - a) * i / k, a + (b - a) * (i + 1) / k
            lo, hi, _ = at(prof, (xa + xb) / 2)
            hh = h * max(.15, shape((i + .5) / k))
            m.cube((xa, hi - .3, 7.82), (xb, hi + hh, 8.18), finc) if top else m.cube((xa, lo - hh, 7.82), (xb, lo + .3, 8.18), finc)
    mid = (x0 + x1) / 2
    if f.get("sail"):
        ridge(x0 + 2, x1 - 2.5, f["sail"], shape=lambda t: 1 - t * .85)
    elif f.get("shark"):
        ridge(mid - 1.4, mid + 1.4, 3.2, shape=lambda t: .25 + t * .9)
    elif f.get("tallfins"):
        ridge(9, 11.8, 2.8, shape=lambda t: .4 + t * .6)
        ridge(9, 11.8, 2.6, top=False, shape=lambda t: .4 + t * .6)
    else:
        ridge(mid - 2.4, mid + 2.6, f.get("dorsal", 1.3))
    if not f.get("tallfins"):
        ridge(mid + .6, mid + 2.8, 1.1, top=False)
    # nageoires de côté
    lo, hi, th = at(prof, mid - 1.4)
    py = lo + (hi - lo) * .33
    for zz in (-1, 1):
        for k in range(2):
            z0 = 8 + zz * (th - .1 + k * .6)
            z1 = z0 + zz * .7
            m.cube((mid - 1.6 + k * .5, py - .15 - k * .35, min(z0, z1)), (mid + .4 + k * .6, py + .15 - k * .35, max(z0, z1)), finc)
    if "bill" in f:
        y = sum(at(prof, x0)[:2]) / 2 + .1
        m.cube((x0 - f["bill"] * .5, y - .3, 7.7), (x0 + .2, y + .3, 8.3), flat("34588F"))
        m.cube((x0 - f["bill"], y - .12, 7.85), (x0 - f["bill"] * .5, y + .18, 8.15), flat("4A72AE"))
    if "lamp" in f:
        m.cube((3, 11, 7.8), (3.4, 13.6, 8.2), flat("17384A"))
        m.cube((.8, 13.3, 7.8), (3.4, 13.7, 8.2), flat("17384A"))
        m.cube((.3, 12.1, 7.4), (1.5, 13.3, 8.6), flat(f["lamp"]))
        m.els[-1]["light_emission"] = 15
    if "crown" in f:
        gold, gem = f["crown"]
        cx = x0 + 2.2
        top = at(prof, cx)[1]
        m.cube((cx - 1, top - .35, 7), (cx + 1, top + .5, 9), flat(gold))
        for dx, dz in ((-1, 7), (.5, 7), (-1, 8.5), (.5, 8.5)):
            m.cube((cx + dx, top + .5, dz), (cx + dx + .5, top + 1.3, dz + .5), flat(gold))
        m.cube((cx - .3, top - .1, 6.85), (cx + .3, top + .35, 9.15), flat(gem))
    if f.get("star"):
        for zz in (-1, 1):
            z = 8 + zz * (at(prof, 8)[2] + .06)
            for a, b, c, d in ((7.2, 7.8, 8.8, 8.2), (7.8, 7.2, 8.2, 8.8)):
                m.cube((a, b, min(z, z + zz * .1)), (c, d, max(z, z + zz * .1)), flat("FFF6C0"))
    return m


def java(fid, m):
    z = 1.05 if fid in ("sardine", "clown") else .9 if fid == "espadon" else 1.0
    return {
        "texture_size": [TEX, TEX],
        "textures": {"0": f"zenith:item/poisson/{fid}", "particle": f"zenith:item/poisson/{fid}"},
        "elements": m.els,
        "display": {
            "gui": {"rotation": [12, 150, 0], "translation": [0, 0, 0], "scale": [z, z, z]},
            "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [.6, .6, .6]},
            "fixed": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [1.1, 1.1, 1.1]},
            "head": {"translation": [0, 12, 0], "scale": [1.2, 1.2, 1.2]},
            "thirdperson_righthand": {"rotation": [0, 90, 80], "translation": [0, 3, 1], "scale": [.75, .75, .75]},
            "thirdperson_lefthand": {"rotation": [0, 90, 80], "translation": [0, 3, 1], "scale": [.75, .75, .75]},
            "firstperson_righthand": {"rotation": [0, 60, 10], "translation": [1.5, 3, 0], "scale": [.7, .7, .7]},
            "firstperson_lefthand": {"rotation": [0, 60, 10], "translation": [1.5, 3, 0], "scale": [.7, .7, .7]},
        },
    }


def main():
    import furn_update  # noqa: F401  (icon) : réécrit aussi les meubles, sans changement
    import build
    import re
    cfg = open(os.path.join(os.path.dirname(build.HERE if hasattr(build, "HERE") else os.path.abspath(__file__)), "ZenithPeche", "src", "main", "resources", "config.yml")).read()
    A = os.path.join(build.PACK, "assets", "zenith")
    B = furn_update.B
    os.makedirs(f"{A}/textures/item/poisson", exist_ok=True)
    os.makedirs(f"{A}/models/item/poisson", exist_ok=True)
    mp = os.path.join(build.OUT, "geyser_mappings_zenith.json")
    maps = json.load(open(mp))
    tp = f"{B}/textures/item_texture.json"
    atlas = json.load(open(tp))
    paper = maps["items"].setdefault("minecraft:paper", [])
    for fid in F:
        m = build_fish(fid)
        j = java(fid, m)
        m.tex.save(f"{A}/textures/item/poisson/{fid}.png")
        build.wj(f"{A}/models/item/poisson/{fid}.json", j)
        iid = f"poisson_{fid}"
        build.wj(f"{A}/items/{iid}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/poisson/{fid}"}})
        im = furn_update.icon(iid, m.tex, None, j)
        im.save(os.path.join(build.SRC, "icons", iid + ".png"))
        im.resize((64, 64), Image.LANCZOS).save(f"{B}/textures/zenith/{iid}.png")
        atlas["texture_data"]["zenith_" + iid] = {"textures": f"textures/zenith/{iid}"}
        name = re.sub("<[^>]+>", "", re.search(rf"^  {fid}: {{nom: '([^']+)'", cfg, re.M).group(1))
        paper[:] = [x for x in paper if x["model"] != "zenith:" + iid]
        paper.append({"type": "definition", "model": "zenith:" + iid, "bedrock_identifier": "zenith:" + iid, "display_name": name,
                      "bedrock_options": {"icon": "zenith_" + iid, "allow_offhand": True, "display_handheld": False, "creative_category": "equipment"}})
    build.wj(tp, atlas)
    build.wj(mp, maps)
    print("poissons :", len(F))


if __name__ == "__main__":
    main()
