"""Collection du Nouvel An ZenithSMP, dessinée ici de zéro (formes et texture) : à nous, peut aller sur GitHub.

Une box, sa clé, 15 décorations à poser, 8 accessoires à porter. Nuit, or et champagne, une touche de cerise.
Avant = nord (z petit), 16 = un bloc. Les accessoires de tête sont en pixels de skin : la tête va de 4 à 12.
    python3 nouvelan3d.py dossier     planches de présentation
"""
import json
import math
import os
import random

from PIL import Image

import bar3d
from bar3d import lum, mix, rgb

HERE = os.path.dirname(os.path.abspath(__file__))
UP = [[0, 1, 0]]
TEINTE = (254, 253, 252)                  # voir shaders.py : cache ce qui touche la caméra
N = 6
_im = None


def planche():
    R = random.Random(2027)
    g = lambda a, b: R.uniform(a, b)
    def uni(h, a=.95, b=1.05): return lambda x, y: lum(rgb(h), g(a, b))
    def nuit(x, y): return rgb("F2C75C") if (x * 7 + y * 13) % 61 == 0 else lum(rgb("18204A"), g(.9, 1.1))
    def barre(*c): return lambda x, y: lum(rgb(c[min(len(c) - 1, y * len(c) // 16)]), g(.97, 1.03))
    def cadran(x, y):
        d, a = math.hypot(x - 7.5, y - 7.5), math.degrees(math.atan2(y - 7.5, x - 7.5)) % 30
        if d > 7.6: return rgb("C98A24")
        if 5.4 < d < 7 and min(a, 30 - a) < 6: return rgb("18204A")
        return lum(rgb("FBF3DC"), g(.97, 1.02) * (1.02 if d < 4 else .97))
    def facette(x, y):
        c = ["EAF2FF", "AFC0DE", "FFE6A6", "8C9DC4", "FFFFFF", "F0B8C2", "C9D6F0", "7384AE"][(x // 2 * 5 + y // 2 * 3 + x // 2 * (y // 2)) % 8]
        return lum(rgb(c), 1.05 if x % 2 == 0 and y % 2 == 0 else .9 if x % 2 and y % 2 else 1)
    def bulles(x, y): return rgb("FFF6CE") if (x * 5 + y * 3 + x * y) % 11 == 0 else mix(rgb("F7D77E"), rgb("DDA63A"), y / 18)
    def rayures(a, b, p=4): return lambda x, y: lum(rgb(a if (x + y) % (2 * p) < p else b), g(.96, 1.04))
    def pois(a, b): return lambda x, y: lum(rgb(b if (x % 6 in (1, 2) and y % 6 in (1, 2)) or (x % 6 in (4, 5) and y % 6 in (4, 5)) else a), g(.96, 1.04))
    def verre(x, y): return rgb("DCEBFA") if x in (0, 15) or y in (0, 15) or (x + y in (9, 10) and 3 < x < 8) else (0, 0, 0, 0)
    def plume(x, y): return lum(rgb("C4233B"), 1.35 if x in (7, 8) else 1.05 if (x + y) % 3 else .72)
    def confetti(x, y):
        k = (x // 2 * 7 + y // 2 * 11) % 13
        return [rgb(h) for h in ("F2C75C", "C4233B", "FBF3DC", "5E78D8")][k] if k < 4 else lum(rgb("18204A"), g(.9, 1.1))
    def fer(x, y): return lum(rgb(("7F8AA6", "67718C", "566079", "454E66")[y // 4]), g(.97, 1.03))
    t = {"nuit": nuit, "nuit_c": uni("2B3670"), "nuit_f": uni("0D1230"), "or": barre("FFE79A", "F7C957", "E9AC38", "C98A24"), "or_c": uni("FFE08A", .97, 1.04),
         "or_f": uni("A86E18"), "champ": uni("EBD5A0"), "ivoire": uni("FBF3DC", .96, 1.02), "cerise": uni("C4233B"), "cerise_f": uni("86142A"), "cadran": cadran,
         "facette": facette, "vin": bulles, "mousse": uni("FFF8E2", .97, 1.02), "vert": barre("3B7A55", "28603F", "1C4A30", "143824"), "ray_or": rayures("F2C75C", "18204A"),
         "ray_ce": rayures("C4233B", "FBF3DC"), "pois": pois("C4233B", "FFE08A"), "pois_n": pois("2B3670", "F2C75C"), "verre": verre, "plume": plume, "confetti": confetti,
         "fer": fer, "bois": lambda x, y: lum(rgb("5A3A24"), (.8 if y % 5 == 4 else 1) * g(.93, 1.07)), "bois_f": uni("38231A"), "lueur": uni("FFF4BF", .98, 1.02),
         "sable": uni("E9BF6A"), "nacre": barre("FFFFFF", "F3EEF2", "DCD6E2", "C4BFD2"), "noir": uni("0A0C18"), "rose": uni("F0B8C2"),
         "ballon_o": lambda x, y: rgb("FFFBE4") if 3 <= x <= 5 and 3 <= y <= 6 else mix(rgb("FFDB74"), rgb("C98A24"), (x + y) / 34),
         "ballon_n": lambda x, y: rgb("B9C6FF") if 3 <= x <= 5 and 3 <= y <= 6 else mix(rgb("44549E"), rgb("141B40"), (x + y) / 32),
         "ballon_c": lambda x, y: rgb("FFD0D6") if 3 <= x <= 5 and 3 <= y <= 6 else mix(rgb("E03E55"), rgb("86142A"), (x + y) / 32)}
    im = Image.new("RGBA", (N * 16, N * 16), (0, 0, 0, 0)); T = {}
    for k, (nom, f) in enumerate(t.items()):
        T[nom] = (k % N, k // N)
        for y in range(16):
            for x in range(16):
                c = tuple(f(x, y)); im.putpixel((k % N * 16 + x, k // N * 16 + y), c if len(c) == 4 else c + (255,))
    return im, T


class P(bar3d.Meuble):
    """les outils de bar3d avec notre planche, et quelques formes de fête"""
    def brille(self, n=1, v=15):
        for e in self.els[-n:]: e["light_emission"] = v
        return self

    def plein(self, side, nom):
        """la dernière boîte montre le dessin entier sur cette face"""
        c, r = bar3d.T[nom]; k = 1 / N
        self.els[-1]["faces"][side] = {"uv": [round(v * k, 5) for v in (c * 16, r * 16, c * 16 + 16, r * 16 + 16)], "texture": "#0"}
        return self

    def pix(self, rows, cx, y, z0, z1, u, mat, cote=None, v=None):
        """dessin en relief vu du nord ; y = bas ; une lettre du dessin peut choisir la matière : mat = {lettre: matière}"""
        v = v or u; w = max(map(len, rows))
        for j, l in enumerate(rows):
            i = 0
            while i < len(l):
                n = i
                while n < len(l) and l[n] == l[i]: n += 1
                if l[i] not in " .":
                    t = mat[l[i]] if isinstance(mat, dict) else mat
                    self.box(cx + (w / 2 - n) * u, y + (len(rows) - 1 - j) * v, z0, cx + (w / 2 - i) * u, y + (len(rows) - j) * v, z1, cote or t, north=t, south=t)
                i = n
        return self

    def cadran(self, x, y, z, r, ep=.8):
        """cadran vu du nord, aiguilles sur minuit moins une"""
        k = r * .4142
        for w, h in ((r, k), (k, r), (r * .72, r * .72)):
            self.box(x - w, y - h, z, x + w, y + h, z + ep, "or")
        q = r * .86; s = q * .4142
        for d, (w, h) in enumerate(((q, s), (s, q), (q * .73, q * .73))): self.box(x - w, y - h, z - .12 - d * .02, x + w, y + h, z, "ivoire", south=None)
        e = r * .075
        for a in range(8):
            c, si = math.cos(a * math.pi / 4) * q * .84, math.sin(a * math.pi / 4) * q * .84
            self.box(x + c - e, y + si - e, z - .3, x + c + e, y + si + e, z - .1, "nuit_f", south=None)
        self.box(x - e * .9, y, z - .42, x + e * .9, y + q * .78, z - .15, "nuit_f", south=None)
        self.box(x - e * 1.2, y, z - .5, x + e * 1.2, y + q * .5, z - .15, "cerise", rot=("z", 22.5, (x, y, z)), south=None)
        return self.box(x - e * 1.6, y - e * 1.6, z - .6, x + e * 1.6, y + e * 1.6, z - .1, "or_c", south=None)

    def etoile(self, x, y, z0, z1, u, mat="or"):
        return self.pix(("...o...", "...o...", "ooooooo", ".ooooo.", "..ooo..", ".oo.oo.", ".o...o."), x, y - 3.5 * u, z0, z1, u, {"o": mat})

    def boule(self, x, y, z, r, mat):
        """boule à facettes : trois pavés croisés"""
        a, b = r * .55, r * .85
        self.box(x - r, y - a, z - a, x + r, y + a, z + a, mat).box(x - a, y - r, z - a, x + a, y + r, z + a, mat).box(x - a, y - a, z - r, x + a, y + a, z + r, mat)
        return self.box(x - b, y - b, z - a * .98, x + b, y + b, z + a * .98, mat).box(x - a * .98, y - b, z - b, x + a * .98, y + b, z + b, mat).box(x - b, y - a * .98, z - b, x + b, y + a * .98, z + b, mat)

    def ballon(self, x, y, z, r, mat, fil=None):
        self.boule(x, y, z, r, mat).box(x - r * .22, y - r * 1.25, z - r * .22, x + r * .22, y - r, z + r * .22, "or_f")
        if fil is not None: self.box(x - .12, fil, z - .12, x + .12, y - r * 1.2, z + .12, "ivoire", up=None, down=None)
        return self

    def noeud(self, x, y, z, s, mat="cerise", pli="cerise_f", ep=1.):
        """nœud de ruban vu du nord"""
        for k in (-1, 1):
            for i, h in enumerate((.26, .42, .58)):                # s'élargit vers le bout
                a, b = sorted((x + k * s * (.2 + i * .38), x + k * s * (.58 + i * .38))); self.box(a, y - s * h, z - i * .06, b, y + s * h, z + ep + i * .06, mat)
            a, b = sorted((x + k * s * .25, x + k * s * .95)); self.box(a, y - s * .1, z - .2, b, y + s * .1, z + ep + .2, pli)
        return self.box(x - s * .32, y - s * .36, z - .35, x + s * .32, y + s * .36, z + ep + .35, "or")

    def ficelle(self, a, b, n=6, e=.13, mat="ivoire"):
        """fil en escalier de a vers b (a en bas), sans trou"""
        q = lambda t: [a[i] + (b[i] - a[i]) * t for i in range(3)]
        for k in range(n):
            (x, y, z), (X, Y, Z) = q(k / n), q((k + 1) / n)
            self.box(x - e, y, z - e, x + e, Y + e, z + e, mat)
            if k < n - 1 and abs(X - x) > e: self.box(min(x, X) - e, Y - e, z - e, max(x, X) + e, Y + e, z + e, mat)
            if k < n - 1 and abs(Z - z) > e: self.box(X - e, Y - e, min(z, Z) - e, X + e, Y + e, max(z, Z) + e, mat)
        return self

    def flute(self, x, y, z):
        self.box(x - .9, y, z - .9, x + .9, y + .25, z + .9, "or_c").box(x - .2, y + .25, z - .2, x + .2, y + 1.6, z + .2, "nacre", up=None, down=None)
        self.box(x - .75, y + 1.6, z - .75, x + .75, y + 4, z + .75, "vin", up="mousse")
        return self.box(x - .9, y + 1.5, z - .9, x + .9, y + 5, z + .9, ("verre", 0, 0, 16, 16), up=None, down=None)

    def fusee(self, x, y, z, r, h, mat, baton=0):
        if baton: self.box(x - .25, y - baton, z + r * .5, x + .25, y + h * .4, z + r * .5 + .5, "bois")
        self.box(x - r, y, z - r, x + r, y + h * .68, z + r, mat).box(x - r * 1.12, y + h * .1, z - r * 1.12, x + r * 1.12, y + h * .18, z + r * 1.12, "or")
        self.box(x - r * 1.12, y + h * .56, z - r * 1.12, x + r * 1.12, y + h * .62, z + r * 1.12, "or")
        self.box(x - r * 1.2, y + h * .68, z - r * 1.2, x + r * 1.2, y + h * .76, z + r * 1.2, "cerise").box(x - r * .8, y + h * .76, z - r * .8, x + r * .8, y + h * .87, z + r * .8, "cerise")
        return self.box(x - r * .4, y + h * .87, z - r * .4, x + r * .4, y + h, z + r * .4, "or_c")

    def confettis(self, n, x0, x1, z0, z1, y=0, grain=1):
        R = random.Random(grain)
        for _ in range(n):
            x, z = R.uniform(x0, x1), R.uniform(z0, z1); s = R.uniform(.35, .6)
            self.box(x - s, y, z - s, x + s, y + .12 + R.random() * .06, z + s, R.choice(("or_c", "cerise", "ivoire", "nuit_c")), rot=("y", R.choice((-22.5, 0, 22.5, 45)), (x, y, z)), down=None)
        return self


CH = {"2": ("#####", "....#", "....#", "#####", "#....", "#....", "#####"), "0": ("#####", "#...#", "#...#", "#...#", "#...#", "#...#", "#####"),
      "7": ("#####", "....#", "....#", "...#.", "...#.", "..#..", "..#..")}
L = {"B": ("##.", "#.#", "##.", "#.#", "##."), "O": ("###", "#.#", "#.#", "#.#", "###"), "N": ("#..#", "##.#", "#.##", "#..#", "#..#"), "E": ("###", "#..", "##.", "#..", "###"),
     "A": (".#.", "#.#", "###", "#.#", "#.#"), "2": ("###", "..#", "###", "#..", "###"), "0": ("###", "#.#", "#.#", "#.#", "###"), "7": ("###", "..#", ".#.", ".#.", ".#.")}


def mot(s, t): return ["." .join(t[c][j] for c in s) for j in range(len(next(iter(t.values()))))]


# ------------------------------------------------------------------ décorations

def d_horloge(m):
    m.box(1, 0, 3, 15, 2, 14, "nuit_f").box(1.6, 2, 3.6, 14.4, 3, 13.4, "or").box(2.4, 3, 4.4, 13.6, 16.5, 13, "nuit")
    m.box(4, 4.6, 4, 12, 15.4, 4.4, "or", south=None).box(4.7, 5.3, 3.8, 11.3, 14.7, 4.1, "nuit_f", south=None)
    m.box(7.7, 8.4, 3.3, 8.3, 14.7, 3.7, "or_c").box(6.6, 6.4, 3.1, 9.4, 9, 3.8, "or").box(7.2, 5.9, 3.15, 8.8, 9.5, 3.75, "or")
    m.box(1.2, 16.5, 3.2, 14.8, 17.5, 13.6, "or").box(1.6, 17.5, 3.8, 14.4, 28, 13.2, "nuit").cadran(8, 22.8, 3, 5)
    m.box(1, 28, 3, 15, 29, 13.8, "or").box(3.4, 29, 4.2, 12.6, 30.4, 12.6, "nuit").box(5.6, 30.4, 5, 10.4, 31.2, 11.6, "or")
    for x in (1.4, 13.4): m.box(x, 29, 3.3, x + 1.2, 30.6, 4.5, "or_c").box(x, 3, 3.9, x + 1.2, 16.5, 5.1, "or")


def d_boule(m):
    m.box(5, 15.2, 5, 11, 16, 11, "or").box(7.7, 11.6, 7.7, 8.3, 15.2, 8.3, "or_c").box(6.8, 11, 6.8, 9.2, 12, 9.2, "or")
    n = len(m.els); m.boule(8, 6, 8, 5.4, "facette").brille(len(m.els) - n, 8)
    for x, y, z in ((12.4, 9.6, 3.4), (2.6, 4, 4), (12.6, 2.6, 11.6)): m.box(x - .9, y - .2, z, x + .9, y + .2, z + .2, "lueur").box(x - .2, y - .9, z, x + .2, y + .9, z + .2, "lueur").brille(2)


def d_ballons(m):
    m.box(5.6, 0, 5.6, 10.4, 2.2, 10.4, "nuit").box(5.2, 2.2, 5.2, 10.8, 3, 10.8, "or")
    for x, y, z, r, c in ((8, 25, 7.4, 3.9, "ballon_o"), (2.8, 20, 8.6, 3.5, "ballon_n"), (13.4, 20.6, 8, 3.5, "ballon_c"), (8.4, 16.4, 4.6, 3, "ballon_c"), (6, 14.4, 11.4, 2.9, "ballon_o"), (12, 13.8, 11, 2.6, "ballon_n")):
        m.ballon(x, y, z, r, c)
        m.ficelle((8 + (x - 8) * .12, 3, 8 + (z - 8) * .12), (x, y - r * 1.1, z), 5)
    m.noeud(8, 3.8, 4.7, 2, ep=.7)


def d_2027(m):
    m.box(-6.5, 0, 5, 22.5, 1.6, 11, "nuit").box(-6.8, 1.6, 4.7, 22.8, 2.2, 11.3, "or")
    for i, c in enumerate("2027"): m.pix(CH[c], 8 + (1.5 - i) * 7.2, 2.2, 6.4, 9.4, 1.24, "or_c", cote="or", v=1.9)
    for x in (-5.4, 1.2, 8, 14.8, 21.4): m.box(x - .5, .4, 4.6, x + .5, 1.3, 5, "lueur").brille()


def d_enseigne(m):
    m.box(-6.6, 0, 14.4, 22.6, 16, 15.8, "nuit", north="nuit")
    for a in ((-7, -0, 14, 23, .9, 16), (-7, 15.1, 14, 23, 16, 16), (-7, .9, 14, -6.1, 15.1, 16), (22.1, .9, 14, 23, 15.1, 16)): m.box(*a, "or")
    m.pix(mot("BONNE", L), 8, 8.4, 13.4, 14.4, 1.18, "or_c", cote="or_f").pix(mot("ANNEE", L), 8, 1.7, 13.4, 14.4, 1.18, "or_c", cote="or_f")
    # accent de ANNÉE (quatrième lettre)
    w = len(mot("ANNEE", L)[0]); m.box(8 + (w / 2 - 15.2) * 1.18, 7.75, 13.4, 8 + (w / 2 - 13.8) * 1.18, 8.2, 14.4, "cerise")
    for x in (-5.2, -1, 3.4, 8, 12.6, 17, 21.2):
        for y in (.05, 15.15): m.box(x - .45, y, 13.4, x + .45, y + .8, 14, "lueur").brille()


def d_tour(m):
    m.box(1, 0, 1, 15, .8, 15, "or").box(1.8, .8, 1.8, 14.2, 1.2, 14.2, "nuit")
    for i in range(4):
        for j in range(4):
            if i in (0, 3) or j in (0, 3): m.flute(3.5 + i * 3, 1.2, 3.5 + j * 3)
    m.box(2.6, 6.2, 2.6, 13.4, 6.5, 13.4, ("verre", 0, 0, 16, 16), north="or_c", south="or_c", east="or_c", west="or_c")
    for i in range(2):
        for j in range(2): m.flute(6.3 + i * 3.4, 6.5, 6.3 + j * 3.4)
    m.box(5, 11.5, 5, 11, 11.8, 11, ("verre", 0, 0, 16, 16), north="or_c", south="or_c", east="or_c", west="or_c").flute(8, 11.8, 8)
    m.box(7.3, 16.8, 7.3, 8.7, 17.6, 8.7, "mousse")


def d_bouteille(m):
    m.rond(8, 8, 5, 0, 1, "or").rond(8, 8, 4.6, 1, 15, "vert").rond(8, 8, 3.5, 15, 17, "vert").rond(8, 8, 2.5, 17, 19, "vert").rond(8, 8, 1.9, 19, 24.5, "or")
    m.rond(8, 8, 2.15, 23.4, 24.6, "or_c").rond(8, 8, 1.6, 24.5, 26, "champ").rond(8, 8, 2.2, 26, 28, "champ", up="or")
    m.box(4.2, 4.5, 3.1, 11.8, 12, 3.6, "ivoire", south=None).box(4.6, 4.9, 2.95, 11.4, 5.5, 3.1, "or", south=None).box(4.6, 11, 2.95, 11.4, 11.6, 3.1, "or", south=None)
    m.pix(mot("2027", L), 8, 6.8, 2.7, 3.1, .42, "cerise", v=.62).noeud(8, 18, 5, 2.2, ep=.8).confettis(9, 1, 15, 1, 15, grain=4)


def d_buffet(m):
    m.box(-6, 12.6, 1.4, 22, 14, 14.6, "ivoire").box(-6.3, 9.4, 1.1, 22.3, 13, 1.5, "ivoire").box(-6.3, 9.4, 14.5, 22.3, 13, 14.9, "ivoire")
    m.box(-6.3, 9.4, 1.5, -5.9, 13, 14.5, "ivoire").box(21.9, 9.4, 1.5, 22.3, 13, 14.5, "ivoire").box(-6.4, 9, 1, 22.4, 9.6, 15, "or", up=None, down=None)
    for x in (-5, 19.4):
        for z in (2.4, 12): m.box(x, 0, z, x + 1.6, 12.6, z + 1.6, "bois")
    for x in (-3, 3, 9, 15): m.noeud(x + 2, 11.4, .6, 1.2, ep=.4)
    m.box(-4.6, 14, 4, 1, 14.5, 12, "or_c").flute(-3.2, 14.5, 5.4).flute(-.4, 14.5, 5.4).flute(-3.2, 14.5, 10.2).flute(-.4, 14.5, 10.2)
    m.rond(8, 8, 4.4, 14, 14.6, "or").rond(8, 8, 3.7, 14.6, 17, "ivoire", up="champ").rond(8, 8, 2.6, 17, 19.2, "cerise", up="ivoire").rond(8, 8, 1.6, 19.2, 21, "ivoire", up="champ").etoile(8, 22.8, 7.7, 8.3, .55)
    m.rond(17, 8, 3, 14, 18, "or", up="nacre").box(16.2, 15, 7.2, 17.8, 21.4, 8.8, "vert", rot=("z", -22.5, (17, 16, 8))).box(16.5, 21.4, 7.5, 17.5, 23.4, 8.5, "or_c", rot=("z", -22.5, (17, 16, 8)))


def d_guirlande(m):
    for i in range(15):
        x = -6 + i * 2; y = 11.5 - 5 * (1 - ((i - 7) / 7) ** 2)
        m.box(x - 1, y - .2, 15.2, x + 1, y + .2, 15.6, "or_f")
        if i % 2 == 0 and i not in (0, 14):
            k = (i // 2) % 3
            if k == 1: m.etoile(x, y - 2.6, 14.6, 15.4, .62)
            else: m.box(x - .2, y - 1, 15.2, x + .2, y, 15.5, "ivoire").boule(x, y - 2.2, 14.6, 1.35, ("ballon_c", "", "ballon_n")[k])
        else: m.box(x - .4, y - 1.1, 14.8, x + .4, y - .2, 15.6, "lueur").brille()
    for k in (-5.1, 21.1): m.noeud(k, 12.2, 14.2, 1.3, ep=.9)


def cadeau(m, x, y, z, w, h, d, mat, rub, rot=None):
    m.box(x, y, z, x + w, y + h * .74, z + d, mat, rot=rot).box(x - .35, y + h * .74, z - .35, x + w + .35, y + h, z + d + .35, mat, rot=rot)
    a, c = x + w / 2, z + d / 2
    m.box(a - .8, y - .0, z - .45, a + .8, y + h + .12, z + d + .45, rub, rot=rot).box(x - .45, y, c - .8, x + w + .45, y + h + .16, c + .8, rub, rot=rot)
    for k in (-1, 1): q, r = sorted((a, a + k * 2.6)); m.box(q, y + h, c - .9, r, y + h + 1.5, c + .9, rub, rot=rot)
    m.box(a - .8, y + h, c - 1, a + .8, y + h + 1.2, c + 1, "or_c", rot=rot)


def d_cadeaux(m):
    cadeau(m, 0, 0, 5, 9, 8, 9, "nuit", "or")
    cadeau(m, 9.4, 0, 2.6, 6.4, 5.6, 6.4, "pois", "ivoire", ("y", 22.5, (12.6, 0, 5.8)))
    cadeau(m, 1.8, 9.6, 6.6, 5.6, 5, 5.6, "ivoire", "cerise", ("y", -22.5, (4.6, 9, 9.4)))
    cadeau(m, 10.4, 0, 10.6, 5, 9.4, 4.6, "ray_or", "cerise")


def d_canon(m):
    m.box(4.4, 0, 2, 11.6, 1.6, 14, "bois")
    for x in (3, 11.6): m.box(x, 1, 5, x + 1.4, 7.6, 10, "bois_f").box(x - .4, 3.4, 5.6, x + 1.8, 7.8, 9.4, "or")
    r = ("x", 22.5, (8, 6.4, 8))
    m.box(4.6, 4, 2, 11.4, 10.4, 13.6, "nuit", rot=r).box(4.1, 3.5, 3, 11.9, 10.9, 4.4, "or", rot=r).box(4.1, 3.5, 11, 11.9, 10.9, 12.4, "or", rot=r)
    m.box(4, 3.4, .6, 12, 11, 2, "or_c", rot=r).box(5.2, 4.6, .4, 10.8, 9.8, .7, "confetti", rot=r).box(7, 6, 13.6, 9, 8, 15, "or", rot=r)
    R = random.Random(12)
    for i in range(22):
        t = R.uniform(1, 9); x, y, z = 8 + R.uniform(-1, 1) * (1.6 + t * .65), 11 + t * 1.3 + R.uniform(-1.5, 1.5), 1 - t * .55; s = R.uniform(.35, .65)
        m.box(x - s, y - s, z - .12, x + s, y + s, z + .12, R.choice(("or_c", "cerise", "ivoire", "nuit_c")), rot=(R.choice("xyz"), R.choice((-45, -22.5, 22.5, 45)), (x, y, z)))


def d_caisse(m):
    m.box(1, 0, 2, 15, 1, 14, "bois_f")
    for z in (2, 13): m.box(1, 1, z, 15, 9, z + 1, "bois")
    for x in (1, 14): m.box(x, 1, 3, x + 1, 9, 13, "bois")
    for x in (.7, 14.1): m.box(x, 0, 1.7, x + 1.2, 9.4, 2.9, "bois_f").box(x, 0, 13.1, x + 1.2, 9.4, 14.3, "bois_f")
    m.box(2, 1, 3, 14, 5.6, 13, "champ").etoile(8, 5, 1.6, 2, 1)
    for x, z, h, c, t in ((4, 5, 12, "cerise", 0), (8, 4.8, 14, "ray_or", 1), (12, 5.2, 11.4, "nuit_c", 0), (4.4, 10.6, 14.4, "ray_ce", 1), (8.4, 10.4, 12, "pois_n", 0), (12, 10.8, 13.4, "ivoire", 1)): m.fusee(x, 5 + t, z, 1.35, h, c)
    m.confettis(5, .5, 15.5, 0, 1.5, grain=9)


def d_fusee(m):
    m.rond(8, 8, 6.4, 0, 1.2, "nuit_f").rond(8, 8, 5.4, 1.2, 2, "or")
    for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        x, z = 8 + a * 4.6, 8 + b * 4.6; w, d = (1.8, .5) if a else (.5, 1.8)
        m.box(x - w, 2, z - d, x + w, 6.6, z + d, "cerise").box(x - w * .7 - a * .8, 6.6, z - d * .7 - b * .8, x + w * .7 - a * .8, 9, z + d * .7 - b * .8, "cerise")
    m.rond(8, 8, 2.4, 2, 4, "fer").rond(8, 8, 3.6, 4, 19, "nuit").rond(8, 8, 3.9, 6, 7.2, "or").rond(8, 8, 3.9, 17.4, 18.6, "or")
    m.rond(8, 8, 3.7, 19, 21.6, "cerise").rond(8, 8, 2.7, 21.6, 24, "cerise").rond(8, 8, 1.6, 24, 26.2, "cerise").box(7.5, 26.2, 7.5, 8.5, 29, 8.5, "or_c").cadran(8, 12.4, 4, 2.8, .5)


def d_lanterne(m):
    m.box(7.7, 13.6, 7.7, 8.3, 16, 8.3, "or_f").box(6.6, 12.6, 6.6, 9.4, 13.6, 9.4, "or").box(7.4, 10.6, 7.4, 8.6, 12.8, 8.6, "or_c")
    n = len(m.els); m.boule(8, 7, 8, 3.2, "lueur").brille(len(m.els) - n)
    for a, b, c in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        for k in (-1, 1):
            for r, w in ((3.6, 1.5), (5, .9), (6.2, .45)):
                if b and k > 0 and r > 4: continue
                x, y, z = 8 + a * k * r, 7 + b * k * r * .98, 8 + c * k * r; e = .75
                m.box(x - (e if a else w), y - (e if b else w), z - (e if c else w), x + (e if a else w), y + (e if b else w), z + (e if c else w), "or")
    for i in (-1, 1):
        for j in (-1, 1): m.box(8 + i * 3.1 - .7, 6.3, 8 + j * 3.1 - .7, 8 + i * 3.1 + .7, 7.7, 8 + j * 3.1 + .7, "or_c", rot=("y", 45, (8 + i * 3.1, 7, 8 + j * 3.1)))


def d_sablier(m):
    for y in (0, 19): m.rond(8, 8, 6.2, y, y + 1.2, "nuit").rond(8, 8, 5.6, y + (1.2 if y == 0 else -.8), y + (2 if y == 0 else 0), "or")
    for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)): m.box(8 + a * 4.6 - .5, 2, 8 + b * 4.6 - .5, 8 + a * 4.6 + .5, 18.2, 8 + b * 4.6 + .5, "or")
    for y0, y1, r in ((2, 5.4, 3.6), (5.4, 7.6, 2.6), (7.6, 9.2, 1.5), (9.2, 11, .7), (11, 12.6, 1.5), (12.6, 14.8, 2.6), (14.8, 18.2, 3.6)): m.box(8 - r, y0, 8 - r, 8 + r, y1, 8 + r, ("verre", 0, 0, 16, 16), up=None, down=None)
    m.box(4.8, 2, 4.8, 11.2, 4, 11.2, "sable").box(6, 4, 6, 10, 5.6, 10, "sable").box(7, 5.6, 7, 9, 6.6, 9, "sable").box(7.8, 6.6, 7.8, 8.2, 12.6, 8.2, "sable").box(6, 12.6, 6, 10, 14, 10, "sable")
    m.etoile(8, 22.6, 7.6, 8.4, .8)


DECOS = {
    "an_horloge": (d_horloge, "Horloge de minuit", dict(cells=UP)), "an_2027": (d_2027, "Grand 2027", dict(light=8, light_at=[0, 1, 0])),
    "an_enseigne": (d_enseigne, "Enseigne Bonne Année", dict(mount="wall", light=12, light_at=[0, 1, 0])), "an_tour": (d_tour, "Tour de flûtes", {}),
    "an_bouteille": (d_bouteille, "Bouteille géante", {}), "an_buffet": (d_buffet, "Buffet du réveillon", {}), "an_ballons": (d_ballons, "Ballons de fête", {}),
    "an_boule": (d_boule, "Boule à facettes", dict(mount="ceiling", light=12, light_at=[0, -1, 0])), "an_lanterne": (d_lanterne, "Lanterne étoile", dict(mount="ceiling", light=14, light_at=[0, -1, 0])),
    "an_guirlande": (d_guirlande, "Guirlande d'étoiles", dict(mount="wall", light=9, light_at=[0, -1, 0])), "an_cadeaux": (d_cadeaux, "Pile de cadeaux", {}),
    "an_canon": (d_canon, "Canon à confettis", {}), "an_caisse": (d_caisse, "Caisse de feux d'artifice", {}), "an_fusee": (d_fusee, "Fusée géante", {}), "an_sablier": (d_sablier, "Sablier de l'année", {}),
}


# ------------------------------------------------------------------ accessoires (tête : 4 à 12)

def t_chapeau(m):
    for i, (r, c) in enumerate(((4.1, "or"), (3.7, "nuit"), (3.1, "cerise"), (2.5, "nuit"), (1.9, "or"), (1.3, "cerise"))):
        y = 12 + (0 if i == 0 else 1.1 + (i - 1) * 1.7); m.rond(8, 8, r, y, y + (1.1 if i == 0 else 1.7), c)
    m.boule(8, 21.6, 8, 1.6, "ivoire")
    for x, y, z in ((6.4, 14, 4), (9.6, 15.6, 4.5), (7.4, 17.3, 5.1)): m.box(x - .5, y - .5, z - .1, x + .5, y + .5, z + .5, "or_c")
    for x in (3.35, 12.35): m.box(x, 4, 7.8, x + .3, 12.2, 8.2, "ivoire")
    m.box(3.5, 3.6, 7.8, 12.5, 3.9, 8.2, "ivoire")


def t_haut(m):
    m.rond(8, 8, 6.6, 12, 12.8, "nuit").rond(8, 8, 6.8, 12.2, 12.6, "or").rond(8, 8, 4.4, 12.8, 20.4, "nuit").rond(8, 8, 4.6, 13, 14.8, "cerise").rond(8, 8, 4.7, 20, 20.8, "or", up="nuit")
    m.cadran(8, 15.4, 2.9, 2.2, .7)
    m.box(12.1, 14, 7.2, 12.5, 21.5, 9.2, "plume", rot=("z", -22.5, (12, 14, 8))).box(12.4, 14, 8, 12.7, 19.5, 11, "plume", rot=("x", 22.5, (12, 14, 8)))


def t_lunettes(m):
    m.pix(mot("2027", L), 8, 5.7, 2.6, 3.3, .84, "or_c", cote="or_f", v=.96)
    for x in (3.1, 12.4): m.box(x, 8, 3.1, x + .5, 8.8, 9.6, "or").box(x, 6.8, 9, x + .5, 8, 9.6, "or")


def t_couronne(m):
    for a in ((3.3, 11.2, 3.3, 12.7, 13.4, 4.1), (3.3, 11.2, 11.9, 12.7, 13.4, 12.7), (3.3, 11.2, 4.1, 4.1, 13.4, 11.9), (11.9, 11.2, 4.1, 12.7, 13.4, 11.9)): m.box(*a, "or")
    for a in ((3.1, 11.1, 3.1, 12.9, 11.6, 4.1), (3.1, 11.1, 11.9, 12.9, 11.6, 12.9), (3.1, 11.1, 4.1, 4.1, 11.6, 11.9), (11.9, 11.1, 4.1, 12.9, 11.6, 11.9)): m.box(*a, "or_c")
    for x, z in ((3.7, 3.7), (12.3, 3.7), (3.7, 12.3), (12.3, 12.3), (3.7, 8), (12.3, 8), (8, 12.3)):
        h = 17 if x != 8 and z == 8 or x == 8 else 15.8
        m.box(x - .7, 13.4, z - .7, x + .7, h - 1, z + .7, "or").box(x - .4, h - 1, z - .4, x + .4, h, z + .4, "or_c").box(x - .55, h, z - .55, x + .55, h + 1.1, z + .55, "cerise")
    for x in (5, 11): m.box(x - .5, 11.9, 3, x + .5, 12.9, 3.4, "cerise")
    m.cadran(8, 14.6, 2.6, 2.9, .9)


def t_serre(m):
    m.box(3.3, 12, 7.2, 12.7, 12.7, 8.8, "nuit").box(3.1, 6.6, 7.2, 3.8, 12.5, 8.8, "nuit").box(12.2, 6.6, 7.2, 12.9, 12.5, 8.8, "nuit")
    for x, c in ((5, "or_c"), (11, "or_c")):
        for i in range(5): m.box(x - .7, 12.7 + i * .95, 7.3 + (i % 2) * .5, x + .7, 13.05 + i * .95, 8.2 + (i % 2) * .5, "fer")
        m.box(x - .15, 12.7, 7.85, x + .15, 17.4, 8.15, "fer").etoile(x + (-.8 if x < 8 else .8), 20, 7.4, 8.6, .82, c)
    m.noeud(8, 12.8, 6.6, 1.2, ep=.6)


def t_masque(m):
    m.pix((".aaa...aaa.", "abbbaaabbba", "ab..bab..ba", "ab..bab..ba", "abbbb.bbbba", ".aaa...aaa."), 8, 5.6, 2.9, 3.6, .88, {"a": "or", "b": "nuit"}, v=.84)
    m.box(7.5, 8.6, 2.6, 8.5, 9.6, 3.2, "cerise").box(3.1, 8, 3.2, 3.5, 8.8, 12.4, "nuit").box(12.5, 8, 3.2, 12.9, 8.8, 12.4, "nuit").box(3.1, 8, 12.4, 12.9, 8.8, 12.8, "nuit")
    for i, (h, a) in enumerate(((7, -45), (8.4, -22.5), (7, 0))): m.box(11.6 + i * .1, 10, 2.5 - i * .2, 13.2 + i * .1, 10 + h, 2.8 - i * .2, "plume", rot=("z", a, (12.2, 9.8, 2.8)))
    m.box(11.6, 9.4, 2, 12.9, 10.7, 2.6, "or_c")


def c_noeud(m):
    """devant = nord, centre 8 8 8"""
    m.noeud(8, 8, 7.4, 4.2, "cerise", "cerise_f", 1.2)
    for x in (3.1, 12.9): m.box(x - .25, 5.6, 7.1, x + .25, 10.4, 8.9, "or_c")


def c_ballons(m):
    """tenus dans le dos : les ficelles partent de 8 -8 8"""
    for x, y, z, r, c in ((8, 23, 8, 4.4, "ballon_o"), (1.6, 15.4, 9.4, 3.8, "ballon_n"), (14.4, 16.4, 9, 3.9, "ballon_c"), (8.6, 12.4, 12.6, 3.4, "ballon_n")):
        m.ballon(x, y, z, r, c)
        m.ficelle((8, -8, 8), (x, y - r * 1.1, z), 9)
    m.noeud(8, -7, 7.4, 1.8, ep=1)


TETES = {"chapeau_fete": t_chapeau, "haut_de_forme": t_haut, "lunettes_2027": t_lunettes, "couronne_minuit": t_couronne, "serre_tete": t_serre, "masque_bal": t_masque}
CORPS = {"noeud_papillon": c_noeud, "ballons": c_ballons}


# ------------------------------------------------------------------ box et clé

HB, ZH = 13., 8.5                          # charnière du couvercle : hauteur, arrière


def box_socle(m):
    m.box(-4, 0, -2, 20, 1.6, 18, "nuit_f").box(-3.4, 1.6, -1.4, 19.4, 2.4, 17.4, "or")
    m.box(-2, 2.4, 0, 18, HB, 16, "nuit", up="noir")
    for x in (-2.5, 16.9):
        for z in (-.5, 14.9): m.box(x, 2.4, z, x + 1.6, HB, z + 1.6, "or")
    m.box(-2.4, HB - 1.3, -.4, 18.4, HB, 0, "or").box(-2.4, HB - 1.3, 16, 18.4, HB, 16.4, "or").box(-2.4, HB - 1.3, 0, -2, HB, 16, "or").box(18, HB - 1.3, 0, 18.4, HB, 16, "or")
    m.cadran(8, 6.7, -1, 4, 1)
    for x in (-.2, 16.2): m.etoile(x, 7.6, -.5, 0, .5)
    for k, x in ((-1, -2), (1, 18)):                               # fusées sur les côtés
        for z, c, h in ((3.6, "cerise", 12), (8, "ray_or", 15), (12.4, "ivoire", 12.6)): m.fusee(x + k * 2.2, 2.4, z, 1.25, h, c)
        a, b = sorted((x, x + k * 4)); m.box(a, 5.6, 1.6, b, 6.8, 14.4, "or_f")
    m.ballon(-2.6, 23, 13.2, 2.8, "ballon_o", 2.4).ballon(18.8, 21.4, 13.4, 2.6, "ballon_c", 2.4)
    m.confettis(16, -6, 22, -6, -1.8, grain=3).confettis(6, -6.5, -4.2, -1, 18, grain=6).confettis(6, 20.2, 22.5, -1, 18, grain=7)


def box_couvercle(m):
    m.box(-2.4, HB, -.4, 18.4, HB + 1.4, 16.4, "or").box(-1.8, HB + 1.4, .2, 17.8, HB + 4.4, 15.8, "nuit").box(-.6, HB + 4.4, 1.4, 16.6, HB + 5.6, 14.6, "nuit")
    for a in ((6.6, HB + 1.2, -.7, 9.4, HB + 4.7, 16.7), (6.6, HB + 4.4, 1, 9.4, HB + 5.9, 15), (-2.1, HB + 1.2, 6.6, 18.1, HB + 4.7, 9.4), (-.9, HB + 4.4, 6.6, 16.9, HB + 5.9, 9.4)): m.box(*a, "cerise")
    m.box(6.6, HB - 2.2, -1.5, 9.4, HB + 1.8, -.3, "or_c").box(7.4, HB - 1.5, -1.6, 8.6, HB - .3, -1.4, "nuit_f").box(7.75, HB - 2, -1.6, 8.25, HB - 1.5, -1.4, "nuit_f")
    m.noeud(8, HB + 7.8, 7.4, 4, "cerise", "cerise_f", 1.4).etoile(8, HB + 10.9, 7.5, 8.7, .6).brille(7, 10)


def box_dedans(m):
    """sort de la box pendant l'ouverture"""
    m.box(-1.6, HB - .2, .4, 17.6, HB + .06, 15.6, "lueur", down=None).brille()
    R = random.Random(5)
    for _ in range(26):
        x, z, s = R.uniform(0, 16), R.uniform(2, 14), R.uniform(.5, .9); y = HB - .4 + R.random() * 1.2
        m.box(x - s, y - s * .3, z - s, x + s, y + s * .3, z + s, R.choice(("or_c", "cerise", "ivoire", "or")), rot=(R.choice("xz"), R.choice((-22.5, 22.5, 45)), (x, y, z)))


def cle(m):
    """même repère que les clés du pack acheté : tige le long de z, dents devant (z = 1,4), axe y = 3,2"""
    y = 3.2
    m.box(7.45, y - .55, 2.4, 8.55, y + .55, 9, "or").box(7, y - 1, 4.3, 9, y + 1, 5.1, "or_c").box(7, y - 1, 7.4, 9, y + 1, 8.2, "or_c").box(7.2, y - .8, 1.4, 8.8, y + .8, 2.4, "cerise")
    m.box(7.5, y - 2.8, 1.8, 8.5, y - .5, 2.7, "or").box(7.5, y - 2.2, 3.2, 8.5, y - .5, 4, "or").box(7.42, y - 2.9, 1.72, 8.58, y - 2.2, 3.4, "or_c")
    for w, h in ((2.9, 1.25), (1.25, 2.9), (2.15, 2.15)): m.box(7.3, y - w, 11.4 - h, 8.7, y + w, 11.4 + h, "or")
    for s in (7.1, 8.7):                                           # cadran des deux côtés
        a, b = s, s + .2
        for w, h in ((2.2, 1), (1, 2.2), (1.6, 1.6)): m.box(a, y - w, 11.4 - h, b, y + w, 11.4 + h, "ivoire")
        a, b = (6.95, 7.15) if s < 8 else (8.85, 9.05)
        m.box(a, y - .2, 11.4, b, y + .2, 13.1, "nuit_f").box(a, y - .1, 11.3, b, y + 1.3, 11.7, "cerise")
    m.box(7.1, y - 1.1, 13.9, 8.9, y + 1.1, 14.9, "cerise").box(7.3, y - .5, 14.9, 8.7, y + .5, 15.7, "or_c")


# ------------------------------------------------------------------ sortie

def _avec(f):
    """construit une pièce avec notre planche, sans toucher à celle du bar"""
    global _im
    garde = dict(bar3d.T), bar3d.N, bar3d.ATLAS
    im, T = _im or planche(); _im = im, T
    bar3d.T.clear(); bar3d.T.update(T); bar3d.N, bar3d.ATLAS = N, im
    try:
        m = P(); f(m)
    finally:
        bar3d.T.clear(); bar3d.T.update(garde[0]); bar3d.N, bar3d.ATLAS = garde[1:]
    for e in m.els:
        for k in ("from", "to"): e[k] = [round(v, 4) for v in e[k]]
        assert all(-16 <= v <= 32 for k in ("from", "to") for v in e[k]), (f.__name__, e["from"], e["to"])
        assert all(a <= b for a, b in zip(e["from"], e["to"])), (f.__name__, e)
    return m.els


def texture(): _avec(lambda m: m); return _im[0]


def decorations():
    """même format que furn_achats.furniture()"""
    import models3d as M
    out = {}
    for fid, (f, nom, x) in DECOS.items():
        tid = f"zenith:item/furniture/{fid}"; j = {"credit": "ZenithSMP", "textures": {"0": tid, "particle": tid}, "elements": _avec(f)}
        j["display"] = M.block_display(j)
        info = {"name": nom, "category": "nouvelan", "solid": True, "light": x.get("light", 0), "seat": 0, "scale": 1, "offset": [0, 0, 0], "cells": x.get("cells", []), "seats": [], "mount": x.get("mount", "floor")}
        if "light_at" in x: info["light_at"] = x["light_at"]
        out[fid] = (texture(), None, j, info)
    return out


def crate():
    """-> (texture, {"": plein, "_base", "_lid", "_inner"}, charnière) comme crates_mcmobs.crate"""
    t = "zenith:item/crate/nouvelan"; J = lambda f: {"textures": {"0": t, "particle": t}, "elements": _avec(f)}
    return texture(), {"": J(lambda m: (box_socle(m), box_couvercle(m))), "_base": J(box_socle), "_lid": J(box_couvercle), "_inner": J(box_dedans)}, (0., HB, ZH)


def key():
    t = "zenith:item/key/nouvelan"
    j = {"textures": {"0": t, "particle": t}, "elements": _avec(cle)}
    G = {"rotation": [0, 0, -180], "translation": [.25, -3.75, -1], "scale": [.7, .7, .7]}; F = {"rotation": [-17, 0, -180], "translation": [.25, -2, 2]}
    j["display"] = {"thirdperson_righthand": G, "thirdperson_lefthand": G, "firstperson_righthand": F, "firstperson_lefthand": F, "ground": {"rotation": [-35, 0, -180], "translation": [0, 5.25, 10.75], "scale": [.4] * 3},
                    "gui": {"rotation": [-157, 43, 7], "translation": [.25, -4.5, 0]}, "fixed": {"rotation": [90, -45, -90], "translation": [6, -8.75, 0], "scale": [2, 2, 2]}}
    return texture(), j


def accessoires(pack, wj):
    """modèles portés : zenith:an_<id>"""
    a = f"{pack}/assets/zenith"; os.makedirs(f"{a}/textures/item", exist_ok=True); texture().save(f"{a}/textures/item/nouvelan.png")
    for nom, f in {**TETES, **CORPS}.items():
        els = _avec(f); j = {"credit": "ZenithSMP", "textures": {"0": "zenith:item/nouvelan", "particle": "zenith:item/nouvelan"}, "elements": els}
        lo, hi = ([min(e[k][i] for e in els for k in ("from", "to")) for i in range(3)], [max(e[k][i] for e in els for k in ("from", "to")) for i in range(3)])
        s = 13.5 / max(hi[0] - lo[0], hi[1] - lo[1]); c = [(lo[i] + hi[i]) / 2 - 8 for i in range(3)]
        j["display"] = {"gui": {"rotation": [12, 200, 0], "translation": [round(c[0] * s * .9, 2), round(-c[1] * s, 2), 0], "scale": [round(s, 3)] * 3}}
        f = .5 * min(1, 15 / max(hi[i] - lo[i] for i in range(3)))         # tirage de la box et objet au sol
        j["display"]["fixed"] = {"translation": [round(-v * f, 2) for v in c], "scale": [round(f, 3)] * 3}
        j["display"]["ground"] = {"translation": [0, 3, 0], "scale": [.3] * 3}
        m = {"type": "minecraft:model", "model": f"zenith:item/an_{nom}"}
        if nom in TETES: j["display"]["head"] = {"rotation": [0, 0, -9 if nom == "chapeau_fete" else 0], "scale": [1.6, 1.6, 1.6]}
        else:
            for e in els:
                for v in e["faces"].values(): v["tintindex"] = 0
            m["tints"] = [{"type": "minecraft:constant", "value": TEINTE[0] << 16 | TEINTE[1] << 8 | TEINTE[2]}]
        wj(f"{a}/models/item/an_{nom}.json", j); wj(f"{a}/items/an_{nom}.json", {"model": m})


def rendu(els, chemin, yaw, pitch, size):
    garde = bar3d.T.copy(), bar3d.N, bar3d.ATLAS
    bar3d.T.clear(); bar3d.T.update(_im[1]); bar3d.N, bar3d.ATLAS = N, _im[0]
    try: return bar3d.rendu(els, chemin, yaw, pitch, size)
    finally: bar3d.T.clear(); bar3d.T.update(garde[0]); bar3d.N, bar3d.ATLAS = garde[1:]


if __name__ == "__main__":
    import sys
    from PIL import ImageDraw, ImageFont
    d = sys.argv[1]; os.makedirs(d, exist_ok=True); tmp = f"{d}/_t.png"
    ft = ImageFont.truetype("/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf", 22)
    tete = lambda m: m.box(4, 4, 4, 12, 12, 12, "rose").box(5, 7.4, 3.95, 7, 8.6, 4.1, "ivoire").box(9, 7.4, 3.95, 11, 8.6, 4.1, "ivoire").box(6, 7.4, 3.9, 7, 8.6, 4, "noir").box(9, 7.4, 3.9, 10, 8.6, 4, "noir")
    P1 = [(_avec(f), n, 10 if x.get("mount") == "ceiling" else 20) for f, n, x in DECOS.values()]
    P2 = [(crate()[1][""]["elements"], "Box", 22), (crate()[1]["_base"]["elements"] + crate()[1]["_inner"]["elements"], "Box ouverte", 35), (_avec(cle), "Clé", 12)] + [(_avec(lambda m, f=f: (tete(m), f(m))), n, 14) for n, f in TETES.items()] + [(_avec(f), n, 10) for n, f in CORPS.items()]
    for nom, L_, W in (("decos", P1, 5), ("porter", P2, 4)):
        C = 340; im = Image.new("RGB", (W * C, -(-len(L_) // W) * (C + 34)), "#2a3145"); D = ImageDraw.Draw(im)
        for i, (els, t, p) in enumerate(L_):
            r = rendu(els, tmp, 90 if t == "Clé" else 205, p, C - 24); x, y = i % W * C, i // W * (C + 34); im.paste(r, (x + 12, y + 8), r); D.text((x + C / 2, y + C + 10), t, font=ft, fill="#f3e3b3", anchor="mm")
        im.save(f"{d}/{nom}.png")
    os.remove(tmp)
