"""Parures portées (ailes d'ange, ailes de démon, anneau des abysses, auréole), dessinées ici de zéro : à nous.

ZenithCosmetics les affiche en ItemDisplay accrochés au joueur. Une aile = un modèle, charnière en (8, 8, 8), qui part vers +x.
Toutes les faces ont la teinte TEINTE : le shader (shaders.py) la reconnaît et n'affiche pas la parure collée à la caméra.
    python3 parures3d.py sortie.png     planche de présentation
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

TEINTE = (254, 253, 252)
IDS = ("aile_ange", "aile_demon", "anneau_abysse", "aureole")
S = 64                                            # planche de 64 x 64


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
def lum(c, k): return tuple(max(0, min(255, round(v * k))) for v in c)


class Modele:
    def __init__(self):
        self.im, self.els = Image.new("RGBA", (S, S), (0, 0, 0, 0)), []

    def zone(self, x, y, w, h, f):
        for j in range(h):
            for i in range(w):
                c = f(i, j)
                if c is not None: self.im.putpixel((x + i, y + j), tuple(c[:3]) + (c[3] if len(c) > 3 else 255,))
        return x, y, x + w, y + h

    def box(self, a, b, uv, angle=0, o=None, axe="z", lueur=0, faces="north south east west up down", bord=None):
        """uv : zone (px) des grandes faces ; bord : zone des autres"""
        k = 16 / S
        g = [round(v * k, 4) for v in uv]
        t = [round(v * k, 4) for v in (bord or (uv[0], uv[1], uv[0] + 1, uv[1] + 1))]
        e = {"from": [round(v, 3) for v in a], "to": [round(v, 3) for v in b],
             "faces": {f: {"uv": g if f in ("north", "south") else t, "texture": "#0", "tintindex": 0} for f in faces.split()}}
        if "north" in e["faces"]: e["faces"]["north"]["uv"] = [g[2], g[1], g[0], g[3]]      # même dessin des deux côtés
        if angle: e["rotation"] = {"angle": round(angle, 2), "axis": axe, "origin": [round(v, 3) for v in (o or a)]}
        if lueur: e["light_emission"] = lueur
        self.els.append(e)
        return self

    def miroir(self):
        """la même pièce vue dans un miroir (aile gauche) : pas d'échelle négative, le jeu cacherait les mauvaises faces"""
        m = Modele(); m.im = self.im
        for e in self.els:
            a, b, f = e["from"], e["to"], dict(e["faces"])
            f = {{"east": "west", "west": "east"}.get(k, k): {**v, "uv": [v["uv"][2], v["uv"][1], v["uv"][0], v["uv"][3]]} for k, v in f.items()}
            n = {**e, "from": [round(16 - b[0], 3), *a[1:]], "to": [round(16 - a[0], 3), *b[1:]], "faces": f}
            if "rotation" in e:
                r = e["rotation"]
                n["rotation"] = {**r, "angle": -r["angle"], "origin": [round(16 - r["origin"][0], 3), *r["origin"][1:]]}
            m.els.append(n)
        return m

    def json(self, nom):
        return {"texture_size": [S, S], "textures": {"0": f"zenith:item/parure_{nom}", "particle": f"zenith:item/parure_{nom}"}, "elements": self.els}


def aile_ange():
    m, R = Modele(), random.Random(5)
    # plumes : 4 dessins (rémiges claires, bouts bleutés ou dorés), 20 x 5 px, la pointe à droite
    P = []
    for n, (base, bout) in enumerate((("FFFFFF", "B9D3F2"), ("FBFDFF", "C9DDF6"), ("F2F7FF", "DCE8FA"), ("FFFDF4", "F3DFA6"))):
        def f(x, y, base=base, bout=bout):
            if (x >= 19 and y != 2) or (x >= 18 and y in (0, 4)): return None
            c = mix(rgb(base), rgb(bout), max(0, (x - 8) / 11) ** 1.4)
            return lum(c, {0: 1.0, 1: 1.0, 2: .9, 3: .95, 4: .7}[y] * (.8 if x >= 18 else 1))
        P.append(m.zone(0, n * 6, 20, 5, f))
    os_ = m.zone(24, 0, 12, 4, lambda x, y: lum(rgb("FFFFFF"), [1, .97, .93, .85][y] * R.uniform(.97, 1)))
    orr = m.zone(24, 6, 4, 4, lambda x, y: [rgb("FFE9A8"), rgb("F6C95C"), rgb("DDA23A")][(x + y) % 3])
    bras = lambda t: (8 + 10.5 * t, 8 + 9.5 * math.sin(t * math.pi * .56) - .6 * t)         # courbe du bras

    def rang(n, l0, l1, a0, a1, w, z, dessin, t0=0., t1=1., ep=.35):
        for i in range(n):
            t = i / (n - 1)
            x, y = bras(t0 + (t1 - t0) * t)
            lo, an = l0 + (l1 - l0) * t ** .8, a0 + (a1 - a0) * t ** 1.25
            zz = z + (i % 2) * .22
            m.box((x, y - w / 2, zz), (x + lo, y + w / 2, zz + ep), P[dessin(i)], an, (x, y, zz))
    rang(11, 8, 13.4, -104, -8, 3.1, 8.1, lambda i: i % 2)                        # rémiges
    rang(8, 5.2, 8.2, -100, -20, 3, 7.5, lambda i: 2, 0, .97)                    # couvertures
    rang(7, 2.8, 4.4, -96, -30, 2.6, 6.95, lambda i: 3, .05, .95)                # petites plumes dorées
    pts = [bras(i / 6) for i in range(7)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):                                  # bras
        l = math.hypot(x1 - x0, y1 - y0)
        m.box((x0, y0 - .85, 7), (x0 + l + .35, y0 + .85, 8.9), os_, math.degrees(math.atan2(y1 - y0, x1 - x0)), (x0, y0, 8), bord=(24, 0, 36, 4))
    x, y = bras(.5)
    m.box((x - .7, y - 1.15, 6.8), (x + .7, y + 1.15, 9.1), orr, 18, (x, y, 8), bord=orr)      # bague dorée
    return m


def aile_demon():
    m, R = Modele(), random.Random(6)
    racine, coude, poignet = (8, 8), (13, 15.5), (18.5, 17.5)
    doigts = [(30, 12), (27, 3.5), (20.5, -1), (13, .5)]
    # membrane : 46 x 46 px pour 23 x 23 unités, de (7.5, 19) vers le bas à droite
    X0, Y1, K = 7.5, 19, 2
    q = lambda p: ((p[0] - X0) * K, (Y1 - p[1]) * K)
    g = Image.new("L", (46 * 4, 46 * 4), 0)
    d = ImageDraw.Draw(g)
    def creux(a, b, c, f):                                  # bord arrondi entre deux doigts, tiré vers le poignet
        return [tuple(((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * (((a[k] + b[k]) / 2) * (1 - f) + c[k] * f) + t * t * b[k]) for k in (0, 1)) for t in [i / 10 for i in range(11)]]
    bord = []
    for a, b in zip(doigts, doigts[1:]): bord += creux(a, b, poignet, .55)
    bord += creux(doigts[-1], (8, 5.5), coude, .4)
    d.polygon([tuple(v * 4 for v in q(p)) for p in [racine, coude, poignet, *bord]], fill=255)
    g = g.resize((46, 46), Image.BOX)
    def memb(x, y):
        if g.getpixel((x, y)) < 120: return None
        px, py = X0 + x / K, Y1 - y / K
        dp = math.hypot(px - poignet[0], py - poignet[1]) / 15
        an = math.atan2(py - poignet[1], px - poignet[0])
        dd = min(abs(an - math.atan2(b - poignet[1], a - poignet[0])) for a, b in doigts)     # près d'un doigt : plus sombre
        c = mix(rgb("C8202F"), rgb("4A0712"), min(1, dp * .95))
        lim = any(not (0 <= x + i < 46 and 0 <= y + j < 46) or g.getpixel((x + i, y + j)) < 120 for i, j in ((1, 0), (-1, 0), (0, 1)))
        if lim: return rgb("2A030A")
        if (x * 7 + y * 3 + x * y) % 23 == 0: return lum(c, 1.35)                              # veines
        return lum(c, (.7 + min(.4, dd * 1.6)) * R.uniform(.95, 1.05))
    z = m.zone(0, 0, 46, 46, memb)
    m.box((X0, Y1 - 23, 8), (X0 + 23, Y1, 8.02), z, faces="north south")
    cuir = m.zone(48, 0, 14, 4, lambda x, y: lum(rgb("3A0A12"), [1.5, 1.15, .95, .7][y] * R.uniform(.92, 1.06)))
    os_ = m.zone(48, 6, 14, 3, lambda x, y: lum(rgb("55121C"), [1.35, 1, .75][y] * R.uniform(.94, 1.04)))
    corne = m.zone(48, 12, 8, 4, lambda x, y: mix(rgb("E8D9BC"), rgb("6C5540"), x / 8))
    def barre(a, b, e, zone, p=None):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        p = p or e
        m.box((a[0], a[1] - e / 2, 8 - p / 2), (a[0] + l, a[1] + e / 2, 8 + p / 2), zone, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), (*a, 8), bord=zone)
    barre(racine, coude, 2, cuir); barre(coude, poignet, 1.7, cuir)
    for p in doigts:
        mi = ((poignet[0] * .45 + p[0] * .55) + .4, (poignet[1] * .45 + p[1] * .55) + .4)      # doigt plié
        barre(poignet, mi, .95, os_); barre(mi, p, .6, os_)
    barre(poignet, (poignet[0] + 1.2, poignet[1] + 4), 1, corne); barre((poignet[0] + 1.2, poignet[1] + 4), (poignet[0] + 3, poignet[1] + 5.4), .6, corne)
    barre(coude, (coude[0] - 1.2, coude[1] + 2.2), .8, corne)
    return m


def anneau_abysse():
    m = Modele()
    a = m.zone(0, 0, 16, 4, lambda x, y: mix(rgb("B8FFF5"), rgb("1FB9B0"), (y + x % 3) / 5))
    b = m.zone(0, 6, 16, 4, lambda x, y: mix(rgb("35A9C9"), rgb("0B3F59"), (y + x % 4) / 6))
    o = m.zone(0, 12, 4, 4, lambda x, y: rgb("F2FFFD") if (x, y) in ((1, 1), (2, 1), (1, 2)) else rgb("7FF3E6"))
    n = 28
    for (r, ph, h, e, zone, lu) in ((12.6, 0, 1.5, .9, a, 15), (11.4, math.pi, 1.5, .7, b, 10)):
        w = 2 * r * math.tan(math.pi / n) + .25
        for i in range(n):
            an = 2 * math.pi * i / n
            y = 8 + math.sin(an * 2 + ph) * 3
            x, z = 8, 8 - r
            m.box((x - w / 2, y - h / 2, z - e / 2), (x + w / 2, y + h / 2, z + e / 2), (zone[0] + i % 12, zone[1], zone[0] + i % 12 + 4, zone[3]), math.degrees(an), (8, y, 8), "y", lu, bord=(zone[0], zone[1], zone[0] + 4, zone[3]))
    for i in range(6):
        an = 2 * math.pi * i / 6 + .3
        x, z, y = 8 + math.cos(an) * 13.2, 8 + math.sin(an) * 13.2, 8 + math.sin(i * 2.3) * 4.5
        t = .55 + (i % 3) * .2
        m.box((x - t, y - t, z - t), (x + t, y + t, z + t), o, 45, (x, y, z), "y", 15, bord=o)
    return m


def aureole():
    m = Modele()
    a = m.zone(0, 0, 16, 4, lambda x, y: [rgb("FFFBE0"), rgb("FFEFA0"), rgb("FFDD6A"), rgb("F2BC3C")][y])
    n, r = 16, 5.4
    w = 2 * r * math.tan(math.pi / n) + .3
    for i in range(n):
        m.box((8 - w / 2, 7.45, 8 - r - .55), (8 + w / 2, 8.55, 8 - r + .55), (i % 8, 0, i % 8 + 4, 4), 360 * i / n, (8, 8, 8), "y", 15, bord=(0, 0, 4, 2))
    return m


def build(pack, wj):
    a = f"{pack}/assets/zenith"
    os.makedirs(f"{a}/textures/item", exist_ok=True)
    for nom in IDS:
        m = globals()[nom]()
        m.im.save(f"{a}/textures/item/parure_{nom}.png")
        for cle, mm in ((nom, m), (nom + "_g", m.miroir())) if nom.startswith("aile") else ((nom, m),):
            wj(f"{a}/models/item/parure_{cle}.json", mm.json(nom))
            wj(f"{a}/items/parure_{cle}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/parure_{cle}",
                                                           "tints": [{"type": "minecraft:constant", "value": TEINTE[0] << 16 | TEINTE[1] << 8 | TEINTE[2]}]}})


def bbmodel(m, chemin):
    import base64, io, json
    b = io.BytesIO(); m.im.save(b, "PNG"); els = []
    for k, e in enumerate(m.els):
        r, rot = e.get("rotation"), [0, 0, 0]
        if r: rot["xyz".index(r["axis"])] = r["angle"]
        els.append({"uuid": str(k), "from": e["from"], "to": e["to"], "origin": r["origin"] if r else [8, 8, 8], "rotation": rot,
                    "faces": {f: {"uv": [c * S / 16 for c in v["uv"]], "texture": 0} for f, v in e["faces"].items()}})
    json.dump({"resolution": {"width": S, "height": S}, "elements": els, "outliner": [x["uuid"] for x in els],
               "textures": [{"uv_width": S, "uv_height": S, "source": "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()}]}, open(chemin, "w"))


if __name__ == "__main__":
    import soft3d
    o = Image.new("RGBA", (1640, 440), (58, 64, 78, 255))
    for i, nom in enumerate(IDS):
        t = sys.argv[1] + ".bbmodel"
        bbmodel(globals()[nom](), t)
        soft3d.render(t, sys.argv[1] + ".tmp.png", size=400, gui=[0, 180, 0] if i < 2 else [28, 20, 0])
        r = Image.open(sys.argv[1] + ".tmp.png").convert("RGBA")
        o.alpha_composite(r, (10 + i * 410, 20)); os.remove(t); os.remove(sys.argv[1] + ".tmp.png")
    o.convert("RGB").save(sys.argv[1])
