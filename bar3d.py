"""Meubles de bar ZenithSMP, dessinés ici de zéro (formes et textures) : à nous, peuvent aller sur GitHub.

Même format que furn_achats.furniture(). Avant du meuble = nord (les clients), 16 = un bloc. Une seule planche de textures.
    python3 bar3d.py sortie.png     image de présentation
"""
import math
import random

from PIL import Image, ImageDraw

UP = [[0, 1, 0]]
T = {}            # nom -> (colonne, ligne) dans la planche
ATLAS = None
N = 8             # 8 x 8 cases de 16 px


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
def lum(c, k): return tuple(max(0, min(255, round(v * k))) for v in c)


def _tiles():
    R = random.Random(8)
    out = {}

    def tile(name, f, w=16, h=16):
        im = Image.new("RGBA", (w, h))
        for y in range(h):
            for x in range(w):
                c = f(x, y)
                im.putpixel((x, y), c if len(c) == 4 else c + (255,))
        out[name] = im
        return im

    def wood(base, dark, vertical=True):
        tone = [R.uniform(.9, 1.1) for _ in range(4)]
        line = [[R.uniform(.93, 1.07) for _ in range(16)] for _ in range(16)]
        def f(x, y):
            a, b = (x, y) if vertical else (y, x)
            if a % 4 == 3: return rgb(dark)
            return lum(rgb(base), tone[a // 4] * line[a][(b // 5) % 16] * (1.1 if a % 4 == 0 else 1))
        return f
    tile("bois", wood("5A3A35", "3A2226"))
    tile("bois_h", wood("6B4740", "472B2C", False))
    tile("bois_clair", wood("9A6A4C", "744A36", False))
    tile("sombre", lambda x, y: lum(rgb("2E1D22"), R.uniform(.92, 1.08)))

    # cuir capitonné bordeaux, boutons dorés
    def cuir(x, y):
        a, b = (x + y) % 8, (x - y) % 8
        if a == 0 and b == 0: return rgb("F2B85A")
        d = min(a, 8 - a, b, 8 - b)
        return lum(rgb("8E2234"), {0: .55, 1: .82, 2: 1.0, 3: 1.14, 4: 1.2}[d])
    tile("cuir", cuir)
    # panneau de façade : cadre bois, filet laiton, cuir
    def pan(x, y):
        d = min(x, 15 - x, y, 15 - y)
        if d == 0: return rgb("4A2C2E")
        if d == 1: return rgb("6E4841") if y < 8 else rgb("56352F")
        if d == 2: return rgb("E2A24C") if x + y < 16 else rgb("A86A2C")
        return cuir(x, y)
    tile("panneau", pan)
    tile("laiton", lambda x, y: [rgb("FFD98A"), rgb("F0B45A"), rgb("D9953F"), rgb("B87430")][(x + y // 3) % 4])
    tile("laiton_h", lambda x, y: [rgb("FFD98A"), rgb("F0B45A"), rgb("D9953F"), rgb("B87430")][y % 4])
    tile("chrome", lambda x, y: [rgb("E9EEF4"), rgb("C3CBD6"), rgb("98A2B0"), rgb("77818F")][(x + y // 5) % 4])
    tile("chrome_h", lambda x, y: [rgb("E9EEF4"), rgb("B9C2CE"), rgb("98A2B0"), rgb("7C8694")][y % 4])
    tile("noir", lambda x, y: lum(rgb("24222B"), 1.25 if x == 0 or y == 0 else R.uniform(.95, 1.05)))
    # marbre noir veiné d'or
    vein = {}
    for s in range(2):
        x, y = 3 + s * 8, 0
        while y < 16:
            vein[(x % 16, y)] = R.choice(["8A6A3C", "5E4A38", "4A3C38", "4A3C38"])
            x += R.choice([0, 1, 1]); y += 1
    tile("marbre", lambda x, y: rgb(vein[(x, y)]) if (x, y) in vein else lum(rgb("25212B"), R.uniform(.9, 1.15)))
    # miroir et verre
    tile("miroir", lambda x, y: mix(rgb("6F8196"), rgb("D6E4EE"), (.75 if (x + y) % 13 in (3, 4, 6) else .28 - y * .012)))
    tile("verre", lambda x, y: rgb("DDEFF5") if x in (0, 15) or y in (0, 15) else rgb("F6FDFF") if x in (3, 4) and 3 < y < 9 else (0, 0, 0, 0))
    # liquides et bouteilles
    for n, c in dict(vert="2F7A46", brun="7A4522", rouge="A52A3A", bleu="3A6FB8", ambre="D98A2B", clair="BFDDE2", violet="6E3C96").items():
        tile("v_" + n, lambda x, y, c=c: lum(rgb(c), 1.55 if x % 4 == 1 and y % 16 < 10 else .72 if x % 4 == 3 else 1))
    tile("bouchon", lambda x, y: lum(rgb("C9A06C"), R.uniform(.85, 1.1)))
    tile("etiquette", lambda x, y: rgb("8E2234") if y % 5 == 2 else rgb("F3E7CB"))
    tile("etiquette_or", lambda x, y: rgb("24222B") if y % 5 == 2 else rgb("F0B45A"))
    tile("biere", lambda x, y: mix(rgb("F6B73C"), rgb("D97F1E"), y / 15) if R.random() > .07 else rgb("FFE39A"))
    tile("mousse", lambda x, y: lum(rgb("FFF6E2"), R.uniform(.93, 1.0)))
    tile("glace", lambda x, y: lum(rgb("CFEAF5"), R.choice([.86, 1, 1, 1.08])))
    tile("ampoule", lambda x, y: mix(rgb("FFF6C8"), rgb("FFCB5C"), min(1, math.hypot(x % 8 - 3.5, y % 8 - 3.5) / 5)))
    tile("serviette", lambda x, y: lum(rgb("F4EFE6"), .9 if (x + y) % 4 == 0 else 1))
    # frigo : 3 rangées de bouteilles éclairées (14 x 26, sur deux cases)
    cols = ["2F7A46", "D98A2B", "A52A3A", "3A6FB8", "7A4522", "BFDDE2", "6E3C96"]
    def frigo(x, y):
        r, yy = y // 10, y % 10
        if yy == 9: return rgb("AEB9C6")
        k, xx = x // 4, x % 4
        c = rgb(cols[(k * 3 + r * 2) % 7])
        if xx < 3 and yy >= 4: return rgb("F3E7CB") if yy == 6 and xx < 3 else lum(c, 1.4 if xx == 0 else .8 if xx == 2 else 1)
        if xx == 1 and yy >= 2: return lum(c, 1.1)
        return mix(rgb("EAFBFF"), rgb("8FC4DA"), yy / 10)
    tile("frigo", frigo, 16, 32)
    # enseigne BAR en néon (32 x 16)
    L = {"B": ["1110", "1001", "1001", "1110", "1001", "1001", "1110"], "A": ["0110", "1001", "1001", "1111", "1001", "1001", "1001"], "R": ["1110", "1001", "1001", "1110", "1010", "1001", "1001"]}
    on = {(7 + i * 7 + x, 4 + y) for i, ch in enumerate("BAR") for y, l in enumerate(L[ch]) for x, v in enumerate(l) if v == "1"}
    def ens(x, y):
        if (x, y) in on: return rgb("FFF1D0")
        if any((x + a, y + b) in on for a in (-1, 0, 1) for b in (-1, 0, 1)): return rgb("FF8A3C") if any((x + a, y + b) in on for a, b in ((0, 1), (1, 0), (-1, 0), (0, -1))) else rgb("A43A2C")
        return lum(rgb("3A1822"), R.uniform(.92, 1.08))
    tile("enseigne", ens, 32, 16)
    return out


def atlas():
    global ATLAS
    if ATLAS is not None: return ATLAS
    ATLAS = Image.new("RGBA", (N * 16, N * 16), (0, 0, 0, 0))
    tiles = _tiles()
    T["enseigne"], T["frigo"] = (0, 0), (2, 0)
    free = [(x, y) for y in range(N) for x in range(N) if (x, y) not in ((0, 0), (1, 0), (2, 0), (2, 1))]
    for n in tiles:
        if n not in T: T[n] = free.pop(0)
        ATLAS.paste(tiles[n], (T[n][0] * 16, T[n][1] * 16))
    return ATLAS


# ------------------------------------------------------------------ formes

AX = {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1), "up": (0, 2), "down": (0, 2)}


class Meuble:
    def __init__(self): self.els = []

    def box(self, x0, y0, z0, x1, y1, z1, mat, rot=None, **faces):
        """mat : texture de toutes les faces ; north= etc. pour une face ; None = pas de face ; ('nom', u, v, l, h) = dessin entier"""
        atlas()
        e = {"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": {}}
        if rot: e["rotation"] = {"angle": rot[1], "axis": rot[0], "origin": list(rot[2])}
        for side, (a, b) in AX.items():
            m = faces.get(side, mat)
            if m is None: continue
            if isinstance(m, tuple):
                n, u, v, w, h = m
            else:
                n, lo, hi = m, e["from"], e["to"]
                w, h = min(16, hi[a] - lo[a]), min(16, hi[b] - lo[b])
                u = min(lo[a] % 16, 16 - w)
                v = min((-hi[b] if b == 1 else lo[b]) % 16, 16 - h)
            c, r = T[n]
            k = 16 / (N * 16)
            e["faces"][side] = {"uv": [round((c * 16 + u) * k, 5), round((r * 16 + v) * k, 5), round((c * 16 + u + w) * k, 5), round((r * 16 + v + h) * k, 5)], "texture": "#0"}
        self.els.append(e)
        return self

    def rond(self, x, z, r, y0, y1, mat, **f):
        """cylindre à huit côtés : quatre pavés croisés (angles permis par Java : -45, 0, 45)"""
        if r < 1.2: return self.box(x - r * .9, y0, z - r * .9, x + r * .9, y1, z + r * .9, mat, **f)
        k = r * .4142
        for i, rot in enumerate((None, 45, -45)):
            d = i * .012
            self.box(x - r, y0 + d, z - k, x + r, y1 - d, z + k, mat, rot=rot and ("y", rot, (x, y0, z)), **dict(f, north=None, south=None))
        return self.box(x - k, y0 + .036, z - r, x + k, y1 - .036, z + r, mat, **dict(f, east=None, west=None))

    def bouteille(self, x, y, z, c, h=7.5, r=1.1, eti="etiquette"):
        a = y + h * .58
        self.box(x - r, y, z - r, x + r, a, z + r, "v_" + c)
        self.box(x - r - .06, y + h * .16, z - r - .06, x + r + .06, y + h * .4, z + r + .06, eti, up=None, down=None)
        self.box(x - r * .65, a, z - r * .65, x + r * .65, a + h * .1, z + r * .65, "v_" + c, down=None)
        self.box(x - r * .38, a + h * .1, z - r * .38, x + r * .38, y + h * .92, z + r * .38, "v_" + c, down=None)
        self.box(x - r * .45, y + h * .92, z - r * .45, x + r * .45, y + h, z + r * .45, "bouchon")
        return self

    def chope(self, x, y, z, anse=1):
        self.box(x - 1.5, y, z - 1.5, x + 1.5, y + 3.4, z + 1.5, "biere")
        self.box(x - 1.65, y + 3.4, z - 1.65, x + 1.65, y + 4.2, z + 1.65, "mousse")
        xa = x + 1.5 * anse if anse > 0 else x - 2.5
        self.box(xa, y + .8, z - .4, xa + 1, y + 1.3, z + .4, "chrome").box(xa, y + 2.6, z - .4, xa + 1, y + 3.1, z + .4, "chrome")
        self.box(xa + (1 if anse > 0 else -.5), y + .8, z - .4, xa + (1.5 if anse > 0 else 0), y + 3.1, z + .4, "chrome")
        return self

    def coupe(self, x, y, z, c="v_rouge"):
        self.box(x - 1.1, y, z - 1.1, x + 1.1, y + .3, z + 1.1, "chrome_h").box(x - .25, y + .3, z - .25, x + .25, y + 2.2, z + .25, "chrome")
        self.box(x - 1.1, y + 2.2, z - 1.1, x + 1.1, y + 3.5, z + 1.1, c)
        self.box(x - 1.2, y + 2.1, z - 1.2, x + 1.2, y + 4.8, z + 1.2, ("verre", 0, 0, 16, 16), up=None, down=None)
        return self


def comptoir(m, dessus=True):
    m.box(0, 1.5, 3, 16, 13.2, 13, "bois", up=None, north=("panneau", 0, 0, 16, 16), south="bois_h")
    m.box(0, 0, 4.5, 16, 1.5, 12, "sombre", up=None)
    m.box(0, 13.2, 2.5, 16, 14, 13.4, "laiton_h", up=None)                                   # filet sous le plateau
    m.box(0, 14, 1, 16, 16, 15, "marbre")
    m.box(0, 14.6, .7, 16, 15.4, 1, "laiton_h", south=None)                                  # bord doré côté clients
    m.box(0, 3, .6, 16, 4, 1.6, "laiton_h")                                                  # repose-pieds
    for x in (3, 12): m.box(x, 3.2, 1.6, x + 1, 3.8, 3, "laiton")
    m.box(0, 8, 12.9, 16, 8.5, 13.3, "laiton_h")


def b_comptoir(m): comptoir(m)


def b_angle(m):
    """angle : clients au nord et à l'ouest ; se raccorde au comptoir à l'est et au sud"""
    m.box(3, 1.5, 3, 16, 13.2, 16, "bois", up=None, north=("panneau", 0, 0, 16, 16), west=("panneau", 0, 0, 16, 16))
    m.box(4.5, 0, 4.5, 16, 1.5, 16, "sombre", up=None)
    m.box(2.5, 13.2, 2.5, 16, 14, 16, "laiton_h", up=None)
    m.box(1, 14, 1, 16, 16, 16, "marbre")
    m.box(.7, 14.6, .7, 16, 15.4, 1, "laiton_h").box(.7, 14.6, 1, 1, 15.4, 16, "laiton_h")
    m.box(.6, 3, .6, 16, 4, 1.6, "laiton_h").box(.6, 3, 1.6, 1.6, 4, 16, "laiton_h")
    m.box(12, 3.2, 1.6, 13, 3.8, 3, "laiton").box(1.6, 3.2, 12, 3, 3.8, 13, "laiton")
    m.rond(2, 2, 1.1, 1.5, 14, "laiton")


def b_tireuse(m):
    comptoir(m)
    m.box(3, 16, 4, 13, 16.5, 10, "chrome_h", up="noir")                                     # bac
    for x in (5, 11): m.rond(x, 9, 1.3, 16.5, 24, "laiton")
    m.box(2, 24, 7.6, 14, 27, 10.4, "laiton_h").box(1.6, 23.6, 7.2, 2.6, 27.4, 10.8, "laiton").box(13.4, 23.6, 7.2, 14.4, 27.4, 10.8, "laiton")
    for x, c in ((4.5, "cuir"), (8, "v_vert"), (11.5, "v_ambre")):
        m.box(x - .5, 24.8, 5.6, x + .5, 25.8, 7.6, "chrome").box(x - .4, 23, 5.6, x + .4, 24.8, 6.4, "chrome")
        m.box(x - .6, 25.8, 5.6, x + .6, 30, 6.8, c).box(x - .75, 30, 5.45, x + .75, 31, 6.95, "laiton")
    m.chope(8, 16.5, 6)


def b_etagere(m):
    m.box(0, 0, 6, 16, 11, 16, "bois", up="marbre", north=None).box(0, 11, 5.6, 16, 12, 16, "marbre").box(0, 11.3, 5.4, 16, 11.7, 5.6, "laiton_h")
    for x in (0, 8): m.box(x + .4, .8, 5.6, x + 7.6, 10.4, 6, ("panneau", 0, 0, 16, 16))
    m.box(0, 0, 5.8, 16, 11, 6, "sombre")
    for x in (6.6, 8.6): m.box(x, 5, 5.1, x + .8, 6.6, 5.6, "laiton")
    m.box(1, 12, 15, 15, 30, 16, "miroir", south="bois")
    m.box(0, 12, 8, 1.2, 30, 16, "bois").box(14.8, 12, 8, 16, 30, 16, "bois")
    m.box(1.2, 20.6, 8.6, 14.8, 21.4, 15, "bois_h").box(1.2, 20.7, 8.3, 14.8, 21.3, 8.6, "laiton_h")
    m.box(0, 30, 7, 16, 32, 16, "bois_h").box(0, 30.6, 6.7, 16, 31.4, 7, "laiton_h").box(1.2, 29.5, 9, 14.8, 30, 10, "ampoule")
    for i, (c, h, r, e) in enumerate((("vert", 8, 1.1, "etiquette"), ("ambre", 6.6, 1.3, "etiquette_or"), ("rouge", 8, 1.0, "etiquette"), ("clair", 7.2, 1.2, "etiquette_or"))):
        m.bouteille(3 + i * 3.3, 12, 11.5, c, h, r, e)
    for i, (c, h, r, e) in enumerate((("bleu", 7.2, 1.2, "etiquette"), ("brun", 7.8, 1.1, "etiquette"), ("violet", 6.4, 1.3, "etiquette_or"), ("vert", 7.8, 1.0, "etiquette_or"))):
        m.bouteille(3 + i * 3.3, 21.4, 11.5, c, h, r, e)


def b_frigo(m):
    m.box(1, 1, 3, 15, 31, 15, "noir").box(2, 0, 4, 14, 1, 14, "sombre")
    m.box(1.6, 3, 2.6, 14.4, 28, 3, "chrome", north=("frigo", 0, 0, 16, 30))
    for a in ((1, 2, 2.2, 2, 29, 3), (14, 2, 2.2, 15, 29, 3)): m.box(*a, "chrome")
    m.box(1, 28, 2.2, 15, 31, 3, "cuir").box(1, 27.6, 2, 15, 28.2, 3, "laiton_h").box(1, 2, 2.2, 15, 3, 3, "chrome_h")
    m.box(12.6, 11, 1.2, 13.4, 20, 1.9, "laiton").box(12.6, 11.4, 1.9, 13.4, 12.2, 2.6, "laiton").box(12.6, 18.8, 1.9, 13.4, 19.6, 2.6, "laiton")


def b_table(m):
    m.rond(8, 8, 5, 0, .8, "laiton_h", up="laiton").rond(8, 8, 2.6, .8, 1.8, "laiton").rond(8, 8, 1.2, 1.8, 14, "laiton").rond(8, 8, 3, 13, 14.3, "bois")
    m.rond(8, 8, 7, 14.3, 16, "marbre", north="laiton_h", south="laiton_h", east="laiton_h", west="laiton_h")


def b_verres(m):
    m.box(1.5, 0, 3, 14.5, .6, 13, "laiton_h", up="chrome").box(1.2, .2, 2.7, 14.8, 1, 3, "laiton_h").box(1.2, .2, 13, 14.8, 1, 13.3, "laiton_h").box(1.2, .2, 3, 1.5, 1, 13, "laiton").box(14.5, .2, 3, 14.8, 1, 13, "laiton")
    m.chope(4.2, .6, 6, -1).chope(11.5, .6, 6.2).coupe(7.8, .6, 10.4).coupe(4.2, .6, 10.8, "v_ambre").coupe(11.4, .6, 10.8, "v_violet")


def b_bouteilles(m):
    m.bouteille(4.2, 0, 9, "vert", 11, 1.6).bouteille(8.4, 0, 7, "ambre", 9, 1.9, "etiquette_or").bouteille(12.2, 0, 9.6, "rouge", 11.5, 1.5)
    m.coupe(5.6, 0, 4.6)


def b_champagne(m):
    m.rond(8, 8, 3.2, 0, .8, "laiton_h", up="laiton").rond(8, 8, 4, .8, 7, "chrome_h", up="glace").rond(8, 8, 4.4, 6.6, 7.4, "laiton_h", up="glace")
    for x in (3.2, 11.8): m.box(x, 5, 7, x + 1, 6.2, 9, "laiton")
    m.box(6.8, 4, 6.8, 9.2, 11, 9.2, "v_vert", rot=("z", 22.5, (8, 6, 8))).box(7.3, 11, 7.3, 8.7, 13, 8.7, "etiquette_or", rot=("z", 22.5, (8, 6, 8))).box(7.1, 13, 7.1, 8.9, 14.2, 8.9, "laiton", rot=("z", 22.5, (8, 6, 8)))
    m.box(9.2, 7, 5, 11.4, 8.4, 7.2, "glace", rot=("y", 22.5, (10, 7, 6))).box(4.8, 7, 8.6, 6.6, 8.2, 10.6, "glace")
    m.box(6.6, 2.4, 3.35, 9.4, 7.6, 4.1, "serviette")


def b_enseigne(m):
    m.box(-6, 1, 14, 22, 15, 15.6, "sombre", north=("enseigne", 2, 1, 28, 14))
    for a in ((-7, 0, 13.4, 23, 1, 16), (-7, 15, 13.4, 23, 16, 16), (-7, 1, 13.4, -6, 15, 16), (22, 1, 13.4, 23, 15, 16)): m.box(*a, "laiton_h" if a[4] - a[1] == 1 else "laiton")
    for x in (-4, 0, 4, 8, 12, 16, 20):
        for y in (0, 14.9): m.box(x - .6, y, 12.8, x + .6, y + 1.1, 13.4, "ampoule")


def b_lampe(m):
    m.rond(8, 8, 2, 15, 16, "laiton").box(7.6, 9, 7.6, 8.4, 15, 8.4, "noir")
    m.rond(8, 8, 1.8, 8, 9.2, "laiton").rond(8, 8, 3.4, 6.2, 8, "cuir", down="ampoule").rond(8, 8, 5, 4, 6.2, "cuir", down="ampoule").rond(8, 8, 5.2, 3.6, 4.1, "laiton_h", down="ampoule")
    m.rond(8, 8, 1.6, 2.4, 4, "ampoule")


def b_fut(m):
    m.rond(8, 8, 6, 0, 1.4, "chrome_h").rond(8, 8, 5.4, 1.4, 12.6, "chrome_h").rond(8, 8, 5.8, 4.4, 5.2, "chrome").rond(8, 8, 5.8, 8.8, 9.6, "chrome").rond(8, 8, 6, 12.6, 14, "chrome_h", up="noir")
    m.rond(8, 8, 1.3, 14, 15, "laiton").box(5.9, 5.4, 2.4, 10.1, 8.6, 2.7, "etiquette_or")


TABLE = {
    "bar_comptoir": (b_comptoir, "Comptoir de bar", {}),
    "bar_comptoir_angle": (b_angle, "Angle de comptoir", {}),
    "bar_tireuse": (b_tireuse, "Comptoir avec tireuse à bière", dict(cells=UP)),
    "bar_etagere": (b_etagere, "Étagère à bouteilles", dict(cells=UP, light=7, light_at=[0, 1, -1])),
    "bar_frigo": (b_frigo, "Frigo à boissons", dict(cells=UP, light=7, light_at=[0, 1, -1])),
    "bar_table_haute": (b_table, "Table haute", {}),
    "bar_fut": (b_fut, "Fût de bière", {}),
    "bar_verres": (b_verres, "Plateau de verres", {}),
    "bar_bouteilles": (b_bouteilles, "Bouteilles et verre", {}),
    "bar_champagne": (b_champagne, "Seau à champagne", {}),
    "bar_enseigne": (b_enseigne, "Enseigne BAR", dict(mount="wall", light=12, light_at=[0, 0, 0])),
    "bar_lampe": (b_lampe, "Lampe de bar", dict(mount="ceiling", light=14, light_at=[0, -1, 0])),
}


def furniture():
    import models3d as M
    out = {}
    for fid, (f, name, x) in TABLE.items():
        m = Meuble(); f(m)
        tid = f"zenith:item/furniture/{fid}"
        j = {"credit": "ZenithSMP", "textures": {"0": tid, "particle": tid}, "elements": m.els}
        j["display"] = M.block_display(j)
        info = {"name": name, "category": "bar", "solid": True, "light": x.get("light", 0), "seat": 0, "scale": 1, "offset": [0, 0, 0],
                "cells": x.get("cells", []), "seats": [], "mount": x.get("mount", "floor")}
        if "light_at" in x: info["light_at"] = x["light_at"]
        out[fid] = (atlas(), None, j, info)
    return out


# ------------------------------------------------------------------ image

def rendu(els, path, yaw, pitch, size):
    import base64, io, json, os, soft3d
    b = io.BytesIO(); atlas().save(b, "PNG"); o = []
    for i, e in enumerate(els):
        r = e.get("rotation"); rot = [0, 0, 0]
        if r: rot["xyz".index(r["axis"])] = r["angle"]
        if "y2" in e: rot = [0, e["y2"], 0]
        o.append({"uuid": str(i), "from": e["from"], "to": e["to"], "origin": r["origin"] if r else [8, 8, 8], "rotation": rot, "faces": {k: {"uv": f["uv"], "rotation": f.get("rotation", 0), "texture": 0} for k, f in e["faces"].items()}})
    json.dump({"resolution": {"width": 16, "height": 16}, "elements": o, "outliner": [x["uuid"] for x in o], "textures": [{"uv_width": 16, "uv_height": 16, "source": "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()}]}, open(path + ".bbmodel", "w"))
    soft3d.render(path + ".bbmodel", path, yaw=yaw, pitch=pitch, size=size)
    os.remove(path + ".bbmodel")
    return Image.open(path).convert("RGBA")


if __name__ == "__main__":
    import sys
    from PIL import ImageFont
    dst = sys.argv[1]; tmp = dst + ".tmp.png"
    ft = lambda s: ImageFont.truetype("/usr/share/fonts/google-noto/NotoSans-Bold.ttf", s) if __import__("os").path.exists("/usr/share/fonts/google-noto/NotoSans-Bold.ttf") else ImageFont.truetype("/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf", s)
    W = 4; C = 380; im = Image.new("RGBA", (W * C, 3 * (C + 50) + 20), "#1b2030"); d = ImageDraw.Draw(im)
    for i, (fid, (_, _, j, info)) in enumerate(furniture().items()):
        r = rendu(j["elements"], tmp, 155 if "angle" in fid else 205, 10 if info["mount"] == "ceiling" else 22, C - 40)
        x, y = i % W * C, i // W * (C + 50) + 10
        im.alpha_composite(r, (x + 20, y + 10)); d.text((x + C / 2, y + C + 8), info["name"], font=ft(22), fill="#f3e3b3", anchor="mm")
    im.save(dst); __import__("os").remove(tmp)
