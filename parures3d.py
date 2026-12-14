"""Parures portées (ailes d'ange, ailes de démon, auréole), dessinées ici de zéro : à nous.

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
IDS = ("aile_ange", "aile_demon", "aureole")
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
    """aile d'archange : trois rangées de plumes épaisses (trois pavés chacune, de plus en plus étroits), bras blanc, or aux bouts"""
    m, R = Modele(), random.Random(5)
    def plume(clair, bas, bout):                         # dessin 24 x 6 : racine à gauche, pointe à droite, arête au milieu
        def f(x, y):
            t = x / 23
            c = mix(rgb(clair), rgb(bas), t ** 1.6 * .8)
            if bout and t > .78 + .03 * (y % 2): c = mix(rgb(bout), rgb("C98A24"), max(0, (t - .85) * 2.5))
            return lum(c, (1.04, 1., .9, 1., .97, .84)[y] * R.uniform(.985, 1.01))
        return f
    P = [m.zone(0, i * 7, 24, 6, plume(*c)) for i, c in enumerate((("FFFFFF", "C3D3EC", "F4C65A"), ("FFFFFF", "CEDCF1", ""), ("FFFDF6", "E6E9F2", ""), ("FFF8E4", "F3DCA0", "")))]
    T = [m.zone(26, i * 7, 6, 6, lambda x, y, c=c: lum(rgb(c), R.uniform(.95, 1.02))) for i, c in enumerate(("DDE6F4", "E6EDF8", "F2F2F2", "F0D48C"))]
    blanc = m.zone(36, 0, 16, 6, lambda x, y: lum(rgb("FFFFFF"), (1, 1, .97, .94, .9, .84)[y] * R.uniform(.985, 1)))
    orr = m.zone(36, 8, 8, 8, lambda x, y: lum(rgb("F7C957"), (1.15, 1.08, 1, .97, .92, .86, .8, .7)[y]))
    def penne(x, y, z, l, w, an, d, ep):
        """trois pavés emboîtés : racine fine, milieu large, pointe"""
        u, v = P[d], T[d]
        for k, (a, b, h, e) in enumerate(((0, .3, .8, .8), (.28, .88, 1, 1), (.86, 1, .72, .8))):
            m.box((x + l * a, y - w * h / 2, z - ep * e / 2), (x + l * b, y + w * h / 2, z + ep * e / 2), (u[0] + 24 * a, u[1], u[0] + 24 * b, u[3]), an, (x, y, z), bord=v)
    S_, C, W = (8, 8), (12.2, 16.8), (18.6, 20.2)        # épaule, coude, poignet
    def bras(t):                                         # 0 épaule, 1 coude, 2 poignet
        a, b, t = (S_, C, t) if t < 1 else (C, W, t - 1)
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
    # rémiges : du poignet (longues, presque à l'horizontale) à l'épaule (pendantes)
    n = 13
    for i in range(n):
        t = i / (n - 1); x, y = bras(2 - 1.75 * t); pli = min(1, t * 1.9)
        penne(x, y - .5, 9.3 + (i % 2) * .42, 13.2 - 1.2 * pli - 4.8 * max(0, t - .35), 2.9, 4 - 92 * pli ** .8 - 6 * t, 0 if i < 7 else 1, .62)
    for i in range(9):                                   # couvertures
        t = i / 8; x, y = bras(1.96 - 1.62 * t)
        penne(x, y - .2, 8.35 + (i % 2) * .3, 8.2 - 2.4 * t, 2.7, -8 - 84 * min(1, t * 1.7) ** .8, 2, .55)
    for i in range(8):                                   # petites plumes dorées
        t = i / 7; x, y = bras(1.9 - 1.5 * t)
        penne(x, y, 7.6 + (i % 2) * .24, 4.6 - 1.2 * t, 2.3, -22 - 72 * min(1, t * 1.6) ** .8, 3, .5)
    for a, b, e in ((S_, C, 2.3), (C, W, 2.0)):          # bras
        l = math.hypot(b[0] - a[0], b[1] - a[1]); an = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        m.box((a[0] - .5, a[1] - e / 2, 6.9), (a[0] + l + .5, a[1] + e / 2, 9.2), blanc, an, (*a, 8), bord=blanc)
    m.box((C[0] - 1.4, C[1] - 1.4, 6.7), (C[0] + 1.4, C[1] + 1.4, 9.4), blanc, 45, (*C, 8), bord=blanc)
    m.box((W[0] - .9, W[1] - 1.2, 6.8), (W[0] + 1.5, W[1] + 1.2, 9.3), blanc, 12, (*W, 8), bord=blanc)
    x, y = bras(.55); m.box((x - .6, y - 1.45, 6.6), (x + .6, y + 1.45, 9.5), orr, 64, (x, y, 8), bord=orr)      # anneaux d'or
    x, y = bras(1.5); m.box((x - .5, y - 1.3, 6.65), (x + .5, y + 1.3, 9.45), orr, 28, (x, y, 8), bord=orr)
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


def aureole():
    """auréole fine et lumineuse : anneau clair, liseré d'or"""
    m = Modele()
    a = m.zone(0, 0, 16, 4, lambda x, y: [rgb("FFFEF2"), rgb("FFF7CF"), rgb("FFEFA8"), rgb("FFE27A")][y])
    o = m.zone(0, 6, 8, 4, lambda x, y: [rgb("FFD866"), rgb("F7C957"), rgb("E9AC38"), rgb("C98A24")][y])
    n, r = 24, 5.2
    for q, h, e, z in ((r, .32, .3, a), (r + .42, .2, .16, o)):
        w = 2 * (q + e) * math.tan(math.pi / n) + .04
        for i in range(n): m.box((8 - w / 2, 8 - h, 8 - q - e), (8 + w / 2, 8 + h, 8 - q + e), (i % 8, z[1], i % 8 + 4, z[3]), 360 * i / n, (8, 8, 8), "y", 15, bord=(0, z[1], 4, z[1] + 2))
    return m


def build(pack, wj):
    a = f"{pack}/assets/zenith"
    os.makedirs(f"{a}/textures/item", exist_ok=True)
    for nom in IDS:
        m = globals()[nom]()
        m.im.save(f"{a}/textures/item/parure_{nom}.png")
        for cle, mm in ((nom, m), (nom + "_g", m.miroir())) if nom.startswith("aile") else ((nom, m),):
            j = mm.json(nom)
            if nom == "aureole": j["display"] = dict(j.get("display", {}), gui={"rotation": [38, 0, 0], "scale": [1.25, 1.25, 1.25]})     # menu : vue de trois quarts
            wj(f"{a}/models/item/parure_{cle}.json", j)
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
