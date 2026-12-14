"""Atelier 3D ZenithSMP : pavés dont chaque face est peinte à part, palettes de 5 teintes (ombre froide -> lumière chaude),
bords nets, aucun bruit. Sert au Nouvel An, aux ailes et aux pets maison.

Repère Java : x est, y haut, z sud ; avant = nord (z petit) ; 16 = un bloc ; 1 px de texture par unité (d pour plus fin).
Une rotation = un seul axe, angle libre : (axe, degrés, origine).
"""
import base64
import io
import json
import math

import numpy as np
from PIL import Image


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


RAMPES = {k: [rgb(c) for c in v.split()] for k, v in {
    "or": "6E3620 A9611F DC9A35 F2C561 FFF0B0", "bronze": "4E2618 8A5222 BC8232 E0AC50 F7D385", "laiton": "3E2018 6E3A22 9C5C28 C98B3C EBC070", "champ": "8C5A36 BE8A4C E3BB7C F6DDAA FFF6DA",
    "nuit": "0B0C22 161B45 24306E 3A4A9C 6E86D8", "ciel": "1B2458 2E4390 4B6CC4 7C9FE6 BFD8FF", "noir": "07070F 11111F 1D1D31 30304C 53537C",
    "cerise": "3E0A24 7A1230 B8253F E24B5C FF9C98", "rose": "6E2444 A63E63 DB6C8C F59DB0 FFD3D6", "ivoire": "9A7F7C C9B19F EADCC2 FBF2DE FFFFFA",
    "bois": "2A141C 4A2628 70402F 9A623F C48C5A", "bois_c": "4E2A26 7E4A32 AE7446 D29C62 EEC48C", "fer": "1E2238 383F5C 5C6686 8C99B8 CBD7EA",
    "vert": "0A2428 12403A 1F6348 43925C 93CC7A", "lueur": "E89A3A FFC85C FFE38E FFF4C2 FFFFF0", "sable": "A0602C CF8F42 EFBE68 FBDD98 FFF3C8",
    "verre": "7FA3C8 A6C6E2 CBE2F4 E8F6FF FFFFFF", "violet": "1E0F3A 3A1C66 5E329A 8C58CC C79BF5", "turq": "0A3A4A 0F6672 1CA39E 4FE0CC C4FFF0",
    "plume": "7384BC A4B4E0 D3DEF6 F3F7FF FFFFFF", "sang": "1C0410 430A1C 7C1526 B8283A F06A5A", "feu": "8E1F18 D2401E F58A28 FFC94A FFF3A8", "roux": "4A1C18 7E3420 B95A2A E08A42 F8BE7A",
    "gris": "2A2C42 474A66 6E7290 9CA2BC D2D8E6", "peau": "6A4038 96604C C08A68 E0B48C F6D8B4", "paille": "7A4C22 B07C34 DDB254 F3D584 FFEFB8", "creme": "B98B6E DDBB98 F6E2C4 FFF5E2 FFFFFF", "choco": "24100F 42201A 663527 8E5238 B97C56",
}.items()}


def bruit(x, y, s=0):
    n = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535


def ton(r, l): return (RAMPES[r] if isinstance(r, str) else r)[max(0, min(4, int(math.floor(l + .5))))]


def niveau(face, x, y, w, h, lisse=False, s=0, taches=True):
    """lumière peinte : haut clair, bas sombre, arête gauche claire, droite sombre, grandes taches nettes sur les grandes faces"""
    l = {"up": 2.7, "down": .9}.get(face, 2.)
    if h >= 3:
        l += 1.1 if y == 0 else -1.1 if y == h - 1 else 0
        if h >= 7 and y >= h * .7 and face not in ("up", "down"): l -= .45
    elif h == 2: l += .75 if y == 0 else -.55
    if not lisse and w >= 3: l += .65 if x == 0 else -.65 if x == w - 1 else 0
    if taches and min(w, h) >= 4 and 0 < x < w - 1 and 0 < y < h - 1:
        b = bruit((x + y // 2) // 3, y // 2, s + w * 7 + h * 13)
        l += .7 if b < .14 else -.7 if b > .86 else 0
    return l


def M(r, lisse=False, s=0, d=0., taches=True):
    """matière unie ; d : décalage de lumière"""
    return lambda f, x, y, w, h: ton(r, niveau(f, x, y, w, h, lisse, s, taches) + d)


def bandes(a, b, p=2, q=None, sens="x", s=0):
    """galon : bandes alternées, comme les cerclages dorés des box"""
    q = q or p
    def f(face, x, y, w, h):
        k = (x if (sens == "x") == (w >= h) else y) if sens in "xl" else (x if sens == "X" else y)
        r = a if (k + s) % (p + q) < p else b
        return ton(r, niveau(face, x, y, w, h, True, s, False) + (.5 if (k + s) % (p + q) == 0 else 0))
    return f


def rayures(a, b, p=3, pente=1, lisse=True):
    return lambda f, x, y, w, h: ton(a if (x + pente * y) % (2 * p) < p else b, niveau(f, x, y, w, h, lisse, 0, False))


def cadre(bord, fond, e=1, faces="north south east west"):
    """panneau : bord en relief, ombre portée, fond (matière)"""
    if isinstance(bord, str): bord = M(bord, taches=False)
    if isinstance(fond, str): fond = M(fond)
    def f(face, x, y, w, h):
        if face not in faces or w < 2 * e + 2 or h < 2 * e + 2: return bord(face, x, y, w, h)
        k = min(x, y, w - 1 - x, h - 1 - y)
        if k < e: return bord(face, x, y, w, h)
        c = fond(face, x - e, y - e, w - 2 * e, h - 2 * e)
        if c is None: return None
        return mix(c, (10, 6, 24), .38) if y == e or x == e else c
    return f


def etoiles(r, o="or", n=23, s=0):
    """nuit étoilée : petites croix et points d'or, jamais au bord"""
    base = M(r, s=s)
    def f(face, x, y, w, h):
        if w >= 5 and h >= 5 and 0 < x < w - 1 and 0 < y < h - 1:
            def ici(a, b): return 1 < a < w - 2 and 1 < b < h - 2 and bruit(a, b, 91 + s + w) < 1 / n and a % 3 == (b // 3) % 3
            if ici(x, y): return RAMPES[o][4]
            if any(ici(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): return RAMPES[o][2]
            if bruit(x, y, 7 + s) < .02: return RAMPES[o][3]
        return base(face, x, y, w, h)
    return f


def pois(r, p, pas=4, s=0):
    base = M(r, taches=False)
    def f(face, x, y, w, h):
        if 0 < x < w - 1 and 0 < y < h - 1 and ((x + s) % (2 * pas), (y + s) % (2 * pas)) in ((1, 1), (1 + pas, 1 + pas)): return ton(p, 3)
        if 0 < x < w - 1 and 0 < y < h - 1 and ((x + s) % (2 * pas), (y + s) % (2 * pas)) in ((2, 1), (1, 2), (2, 2), (2 + pas, 1 + pas), (1 + pas, 2 + pas), (2 + pas, 2 + pas)): return ton(p, 2)
        return base(face, x, y, w, h)
    return f


def planches(r="bois", p=4, s=0):
    def f(face, x, y, w, h):
        a, b = (x, y) if w >= h else (y, x)
        l = 2 + (1 if b % p == 0 else -1.3 if b % p == p - 1 else 0) + (.5 if bruit(b // p, a // 5, s) < .3 else -.4 if bruit(b // p, a // 5, s) > .75 else 0)
        if a in (1, (w if w >= h else h) - 2) and b % p == 1 and max(w, h) > 6: return RAMPES["fer"][3]
        return ton(r, l + (.5 if face == "up" else -.8 if face == "down" else 0))
    return f


def facettes(f_, x, y, w, h):
    """miroirs de boule à facettes"""
    c = [("ciel", 3), ("verre", 2), ("verre", 4), ("champ", 3), ("ciel", 2), ("verre", 1), ("rose", 3), ("nuit", 3)][int(bruit(x // 2, y // 2, w) * 7.99)]
    return ton(c[0], c[1] + (.6 if x % 2 == 0 and y % 2 == 0 else -.6 if x % 2 and y % 2 else 0))


def dessin(rangs, pal, fond=None, faces="north", cale=(0, 0)):
    """petit dessin centré ; pal : lettre -> (rampe, niveau) ou couleur"""
    H, W = len(rangs), max(map(len, rangs))
    def f(face, x, y, w, h):
        if face in faces.split():
            i, j = x - (w - W) // 2 - cale[0], y - (h - H) // 2 - cale[1]
            if 0 <= j < H and 0 <= i < len(rangs[j]) and rangs[j][i] in pal:
                c = pal[rangs[j][i]]
                return ton(*c) if isinstance(c[0], str) or isinstance(c[0], list) else c
        return fond(face, x, y, w, h) if fond else None
    return f


def par_face(defaut, **k): return lambda f, x, y, w, h: k.get(f, defaut)(f, x, y, w, h)


def verre(f, x, y, w, h):
    """verre : arêtes claires, un reflet en biais, le reste vide"""
    if x == 0 or y == 0: return RAMPES["verre"][4]
    if x == w - 1 or y == h - 1: return RAMPES["verre"][1]
    return RAMPES["verre"][4] if (x + y) in (4, 5) and x < w * .6 and h > 4 else None


def cadran_peint(N, fond="ivoire", encre="nuit"):
    """cadran rond peint, N px de côté ; aiguilles sur minuit moins cinq"""
    c = (N - 1) / 2
    def f(face, x, y, w, h):
        X, Y = x - c, y - c; d = math.hypot(X, Y)
        if d > c + .35: return None
        a = math.degrees(math.atan2(X, -Y)) % 360
        if d > c - .7: return ton("or", 3 - 1.6 * (Y / c) - .6 * X / c)
        if d < .8: return ton("cerise", 3)
        if abs(X) < .6 and -c * .74 < Y < 0: return RAMPES[encre][0]                          # grande aiguille
        b = math.radians(-32); px, py = X * math.cos(b) + Y * math.sin(b), -X * math.sin(b) + Y * math.cos(b)
        if abs(px) < .75 and -c * .58 < py < 0: return RAMPES["cerise"][2]
        q = a % 30; q = min(q, 30 - q)
        if c - 2.4 < d < c - 1 and q * math.pi / 180 * d < (.72 if round(a / 30) % 3 == 0 else .5): return RAMPES[encre][1 if round(a / 30) % 3 == 0 else 3]
        return ton(fond, 3 - (.9 if d > c - 1.7 and Y > 0 else 0) + (.8 if d < c * .55 and Y < 0 and X < 0 else 0))
    return f


# ------------------------------------------------------------------ modèle

DIM = {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1), "up": (0, 2), "down": (0, 2)}
F6 = tuple(DIM)


class Modele:
    def __init__(self, d=1):
        self.els, self.tuiles, self.d, self._at = [], {}, d, None

    def box(self, x0, y0, z0, x1, y1, z1, mat, rot=None, glow=0, d=None, faces=None, ombre=True, **par):
        """mat : nom de rampe ou peintre ; north=… pour une face ; None = pas de face"""
        d = d or self.d; a, b = [min(p) for p in zip((x0, y0, z0), (x1, y1, z1))], [max(p) for p in zip((x0, y0, z0), (x1, y1, z1))]
        e = {"from": a, "to": b, "faces": {}}
        if rot and rot[1]: e["rotation"] = {"angle": round(rot[1], 3), "axis": rot[0], "origin": [round(v, 4) for v in rot[2]]}
        if glow: e["light_emission"] = glow
        if not ombre: e["shade"] = False
        for f in (faces.split() if faces else F6):
            m = par.get(f, mat)
            if m is None: continue
            if isinstance(m, str): m = M(m)
            w, h = (max(1, round((b[i] - a[i]) * d)) for i in DIM[f])
            px = tuple(m(f, x, y, w, h) for y in range(h) for x in range(w))
            if not any(px): continue
            self.tuiles.setdefault((w, h, px), None); e["faces"][f] = {"t": (w, h, px), "r": 0, "fx": False}
        self.els.append(e); return self

    def lisse(self, n, v):
        for e in self.els[-n:]: e["light_emission"] = v
        return self

    # --- symétries
    def miroir(self, f, cx=8):
        """f dessine la partie droite ; la gauche est son reflet"""
        i = len(self.els); f()
        for e in list(self.els[i:]):
            n = dict(e, **{"from": [2 * cx - e["to"][0], *e["from"][1:]], "to": [2 * cx - e["from"][0], *e["to"][1:]]})
            n["faces"] = {{"east": "west", "west": "east"}.get(k, k): dict(v, fx=not v["fx"]) for k, v in e["faces"].items()}
            if "rotation" in e:
                r = e["rotation"]; n["rotation"] = dict(r, angle=r["angle"] * (1 if r["axis"] == "x" else -1), origin=[2 * cx - r["origin"][0], *r["origin"][1:]])
            self.els.append(n)
        return self

    def quart(self, f, tours=(1, 2, 3), cx=8, cz=8):
        """f dessine le côté nord ; les autres côtés sont tournés d'un quart de tour"""
        i = len(self.els); f(); base = [(e, 0) for e in self.els[i:]]
        S = {"north": "east", "east": "south", "south": "west", "west": "north"}
        def q(p): return [cx - (p[2] - cz), p[1], cz + (p[0] - cx)]
        for t in tours:
            for e, _ in base:
                n = dict(e, faces=dict(e["faces"]))
                for _k in range(t):
                    A, B = q(n["from"]), q(n["to"]); n = dict(n, **{"from": [min(v) for v in zip(A, B)], "to": [max(v) for v in zip(A, B)]})
                    n["faces"] = {S.get(k, k): dict(v, r=(v["r"] + (90 if k == "up" else 270 if k == "down" else 0)) % 360) for k, v in n["faces"].items()}
                    if "rotation" in n:
                        r = n["rotation"]; ax, an = {"x": ("z", r["angle"]), "z": ("x", -r["angle"]), "y": ("y", r["angle"])}[r["axis"]]
                        n["rotation"] = {"axis": ax, "angle": an, "origin": [round(v, 4) for v in q(r["origin"])]}
                self.els.append(n)
        return self

    # --- formes
    def tour(self, x, z, profil, n=8, haut=True, bas=True, glow=0, d=None):
        """pièce tournée : profil = [(y0, y1, rayon, matière[, matière du dessus])] ; n côtés"""
        for y0, y1, r, mat, *dessus in profil:
            if r < .75:
                self.box(x - r * .9, y0, z - r * .9, x + r * .9, y1, z + r * .9, mat, glow=glow, d=d); continue
            c = r * math.tan(math.pi / n)
            for i in range(n // 2):
                k = i * .011
                self.box(x - c, y0 + k, z - r, x + c, y1 - k, z + r, mat, ("y", 360 / n * i, (x, y0, z)) if i else None, glow=glow, d=d, east=None, west=None,
                         up=(dessus[0] if dessus else mat) if haut else None, down=mat if bas else None)
        return self

    def boule(self, x, y, z, r, mat, n=5, glow=0, ky=1., cotes=8):
        """sphère en tranches ; mat(tranche 0..n-1, n) -> matière, ou une matière"""
        P = []
        for i in range(n):
            a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; m = (a + b) / 2
            P.append((y + a * r * ky, y + b * r * ky, r * math.sqrt(max(.12, 1 - abs(m) ** 2.3)), mat(i, n) if callable(mat) and mat.__name__ == "tranche" else mat))
        return self.tour(x, z, P, cotes, glow=glow)

    def ballon(self, x, y, z, r, rampe, fil=None, cotes=8):
        """ballon de baudruche : plus large en haut, reflet peint, nœud et ficelle"""
        prof = [(-1.12, -.8, .42), (-.8, -.45, .74), (-.45, .0, .95), (.0, .5, 1.), (.5, .8, .78), (.8, 1., .46)]
        def mat(k):
            def f(face, u, v, w, h):
                l = {0: .7, 1: 1.2, 2: 2, 3: 2.4, 4: 3, 5: 3.3}[k] + (.5 if v == 0 else 0)
                if face == "north" and k in (3, 4) and w >= 3 and u == 1 + (k == 4) * 0: l = 4
                return ton(rampe, l)
            return f
        self.tour(x, z, [(y + a * r, y + b * r, r * q, mat(i)) for i, (a, b, q) in enumerate(prof)], cotes)
        self.box(x - r * .2, y - r * 1.32, z - r * .2, x + r * .2, y - r * 1.1, z + r * .2, M(rampe, d=-.5))
        self.box(x - r * .34, y - r * 1.46, z - r * .34, x + r * .34, y - r * 1.3, z + r * .34, M(rampe, d=-.2))
        if fil: self.fil(fil, (x, y - r * 1.4, z))
        return self

    def fil(self, a, b, n=8, e=.14, mat="ivoire", mou=.6):
        """ficelle : petits bâtons penchés (un seul axe à la fois), légère courbe"""
        def q(t): s = math.sin(math.pi * t) * mou; return [a[i] + (b[i] - a[i]) * (t if i == 1 else t ** 1.7) + (s * .4 if i == 0 else 0) for i in range(3)]
        for k in range(n):
            p, r = q(k / n), q((k + 1) / n); self.baton(p, r, e, mat)
        return self

    def baton(self, p, r, e, mat, e2=None):
        """bâton de p à r : penché autour de z (ou de x si l'écart est surtout en profondeur), l'autre écart en décalage"""
        dx, dy, dz = (r[i] - p[i] for i in range(3)); e2 = e2 or e
        if abs(dx) >= abs(dz):
            L = math.hypot(dx, dy); z = (p[2] + r[2]) / 2; h = max(e2, abs(dz) / 2 + .04)
            return self.box(p[0] - e, p[1] - e * .5, z - h, p[0] + e, p[1] + L + e * .5, z + h, mat, ("z", -math.degrees(math.atan2(dx, dy)), (p[0], p[1], z)))
        L = math.hypot(dz, dy); x = (p[0] + r[0]) / 2; h = max(e, abs(dx) / 2 + .04)
        return self.box(x - h, p[1] - e2 * .5, p[2] - e2, x + h, p[1] + L + e2 * .5, p[2] + e2, mat, ("x", math.degrees(math.atan2(dz, dy)), (x, p[1], p[2])))

    def sprite(self, rangs, cx, cy, z, u, ep, pal, rot=None, glow=0, cote=-1.1, fond=None, axe="z"):
        """dessin au pixel mis en relief : rangs vus de face, centré ; pal : lettre -> (rampe, niveau). cote : ombre des tranches"""
        W, H = max(map(len, rangs)), len(rangs); r = rot and (axe, rot, (cx, cy, z))
        for j, l in enumerate(rangs):
            i = 0
            while i < len(l):
                if l[i] not in pal: i += 1; continue
                n = i
                while n < len(l) and l[n] in pal: n += 1
                seg = [pal[c] for c in l[i:n]]; y = cy + (H / 2 - j - 1) * u
                def f(face, x, yy, w, h, seg=seg):
                    k = len(seg) - 1 - min(len(seg) - 1, x * len(seg) // w) if face in ("north", "west") else min(len(seg) - 1, x * len(seg) // w)
                    k = {"east": len(seg) - 1, "west": 0}.get(face, k) if axe == "z" else {"north": 0, "south": len(seg) - 1}.get(face, k)
                    if axe == "x" and face == "east": k = len(seg) - 1 - k
                    q, v = seg[k]; return ton(q, v + (cote + (.6 if face == "up" else 0) if face not in (("north", "south") if axe == "z" else ("east", "west")) else 0))
                g, d_ = (i - W / 2) * u, (n - W / 2) * u
                # vu du nord, la gauche du dessin est à l'est (x grand)
                if axe == "z": self.box(cx - d_, y, z - ep / 2, cx - g, y + u, z + ep / 2, f, r, glow=glow, d=1 / u)
                else: self.box(cx - ep / 2, y, z + g, cx + ep / 2, y + u, z + d_, f, r and ("x", rot, (cx, cy, z)), glow=glow, d=1 / u)
                i = n
        return self

    GRANDE = ("....h....", "...hoo...", "...hoo...", "hhhoooooo", ".hhooooo.", "..hoooo..", "..hoooob.", ".hoo.oob.", ".ob...bb.")
    PETITE = ("...h...", "..hoo..", "hhhoooo", ".hoooo.", ".hooob.", ".ob.bb.")

    def etoile(self, x, y, z, r, ep=1., mat="or", tourne=0, glow=0, axe="z"):
        """étoile à cinq branches au pixel, en relief ; r = rayon"""
        R = self.GRANDE if r >= 2.2 else self.PETITE
        return self.sprite(R, x, y, z, 2 * r / len(R[0]), ep, {"h": (mat, 4), "o": (mat, 3), "b": (mat, 2)}, tourne, glow, axe=axe)

    def anneau(self, x, y, z, r, e, p, mat, n=12, axe="z", glow=0, d=None, debut=0, fin=None):
        """anneau à n côtés dans le plan vertical (axe z ou x) ou couché (axe y) ; e = épaisseur, p = demi-profondeur"""
        w = (r + e / 2) * math.tan(math.pi / n) + .02
        for i in range(debut, fin or n):
            k = (i % 2) * .012; o = (x, y, z)
            if axe == "z": self.box(x - w, y + r - e / 2, z - p - k, x + w, y + r + e / 2, z + p + k, mat, ("z", 360 / n * i, o), glow=glow, d=d)
            elif axe == "x": self.box(x - p - k, y + r - e / 2, z - w, x + p + k, y + r + e / 2, z + w, mat, ("x", 360 / n * i, o), glow=glow, d=d)
            else: self.box(x - w, y - p - k, z - r - e / 2, x + w, y + p + k, z - r + e / 2, mat, ("y", 360 / n * i, o), glow=glow, d=d)
        return self

    def horloge(self, x, y, z, r, d=2, ep=1., fond="ivoire", bord="or"):
        """cadran en relief vu du nord"""
        N = max(7, round(2 * r * d)) | 1; self.anneau(x, y, z, r, r * .22, ep * .6, M(bord, taches=False), 12)
        self.box(x - r, y - r, z - ep * .28, x + r, y + r, z - ep * .2, cadran_peint(N, fond), d=N / (2 * r), faces="north")
        return self

    def noeud(self, x, y, z, s, r="cerise", pans=True, ep=1., coeur="or"):
        """nœud de ruban vu du nord : deux boucles ouvertes, cœur, pans qui tombent"""
        def droite():
            o = (x, y, z)
            self.box(x + s * .1, y + s * .02, z - ep * .5, x + s * 1.15, y + s * .3, z + ep * .5, M(r, d=.4), ("z", 24, o))
            self.box(x + s * .1, y - s * .3, z - ep * .5, x + s * 1.15, y - s * .02, z + ep * .5, M(r, d=-.4), ("z", -24, o))
            self.box(x + s * 1.0, y - s * .52, z - ep * .56, x + s * 1.28, y + s * .52, z + ep * .56, r)
            self.box(x + s * .2, y - s * .24, z - ep * .32, x + s * 1.05, y + s * .24, z + ep * .32, M(r, d=-1.2, taches=False)).box(x + s * .55, y - s * .4, z - ep * .3, x + s * 1.05, y + s * .4, z + ep * .3, M(r, d=-1.2, taches=False))
            if pans:
                self.box(x - s * .02, y - s * 1.35, z - ep * .34, x + s * .42, y, z + ep * .22, M(r, d=-.2), ("z", 28, o))
                self.box(x + s * .0, y - s * 1.6, z - ep * .3, x + s * .2, y - s * 1.3, z + ep * .18, M(r, d=-.5), ("z", 28, o))
        self.miroir(droite, x)
        return self.box(x - s * .28, y - s * .34, z - ep * .75, x + s * .28, y + s * .34, z + ep * .75, M(coeur, taches=False))

    def confettis(self, n, x0, x1, z0, z1, y=0, s=0, coul=("or", "cerise", "ivoire", "ciel", "rose")):
        """confettis par terre, jamais deux de la même couleur côte à côte"""
        for i in range(n):
            x, z = x0 + (x1 - x0) * bruit(i, 1, s), z0 + (z1 - z0) * bruit(i, 2, s); k = .35 + .25 * bruit(i, 3, s)
            self.box(x - k, y, z - k * .6, x + k, y + .1 + .004 * (i % 9), z + k * .6, M(coul[i % len(coul)], d=.5), ("y", 90 * bruit(i, 4, s) - 45, (x, y, z)), down=None)
        return self

    # --- sortie
    def atlas(self):
        """range les tuiles dans une planche carrée ; le vide prend la couleur voisine (pas de trous quand on est loin)"""
        if self._at: return self._at
        T = sorted(self.tuiles, key=lambda t: (-t[1], -t[0])); S = 32
        while True:
            x = y = h = 0; pos = {}
            for t in T:
                if x + t[0] > S: x, y, h = 0, y + h, 0
                if t[0] > S or y + t[1] > S: pos = None; break
                pos[t] = (x, y); x += t[0]; h = max(h, t[1])
            if pos is not None: break
            S *= 2
        a = np.zeros((S, S, 4), np.uint8); libre = np.ones((S, S), bool)
        for (w, h, px), (x, y) in pos.items():
            a[y:y + h, x:x + w] = np.array([(*c[:3], c[3] if len(c) > 3 else 255) if c else (0, 0, 0, 0) for c in px], np.uint8).reshape(h, w, 4); libre[y:y + h, x:x + w] = False
        for _ in range(6):
            for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                b = np.roll(a, (dy, dx), (0, 1)); m = libre & (a[..., 3] == 0) & (b[..., 3] > 0); a[m] = b[m]
        self._at = Image.fromarray(a, "RGBA"), pos, S
        return self._at

    def elements(self, bornes=(-16, 32)):
        """éléments Java : uv sur 16"""
        _, pos, S = self.atlas(); k = 16 / S; out = []
        for e in self.els:
            n = {"from": [round(v, 4) for v in e["from"]], "to": [round(v, 4) for v in e["to"]]}
            assert all(bornes[0] <= v <= bornes[1] for v in n["from"] + n["to"]), ("hors limites", n)
            for q in ("rotation", "light_emission", "shade"):
                if q in e: n[q] = e[q]
            n["faces"] = {}
            for f, v in e["faces"].items():
                w, h, _p = v["t"]; x, y = pos[v["t"]]; i = .02     # un poil à l'intérieur : pas de bavure de la tuile voisine
                u = [x + i, y + i, x + w - i, y + h - i]
                if v["fx"]: u[0], u[2] = u[2], u[0]
                n["faces"][f] = {"uv": [round(q * k, 5) for q in u], "texture": "#0"}
                if v["r"]: n["faces"][f]["rotation"] = v["r"]
            out.append(n)
        return out


# ------------------------------------------------------------------ rendu (z-buffer)

COINS = {
    "north": ((1, 1, 0), (0, 1, 0), (0, 0, 0), (1, 0, 0)), "south": ((0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)), "east": ((1, 1, 1), (1, 1, 0), (1, 0, 0), (1, 0, 1)),
    "west": ((0, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)), "up": ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)), "down": ((0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0))}


def Rm(ax, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])


def quads(els, tex, uv=16.):
    """éléments Java -> [(4 points, 4 uv 0..1, image, lueur)] ; rotation axis/angle ou x/y/z"""
    out = []
    for e in els:
        a, b = np.array(e["from"], float), np.array(e["to"], float); r = e.get("rotation"); R = None
        if r:
            o = np.array(r["origin"], float); R = Rm(r["axis"], r["angle"]) if "axis" in r else Rm("z", r["z"]) @ Rm("y", r["y"]) @ Rm("x", r["x"])
        for f, v in e["faces"].items():
            P = np.array([[(a, b)[c[i]][i] for i in range(3)] for c in COINS[f]])
            if R is not None: P = (R @ (P - o).T).T + o
            u0, v0, u1, v1 = (q / uv for q in v["uv"]); U = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; k = v.get("rotation", 0) // 90
            out.append((P, U[-k:] + U[:-k] if k else U, tex[v["texture"][1:]] if isinstance(tex, dict) else tex, e.get("light_emission", 0)))
    return out


def rendu(Q, yaw=30, pitch=22, taille=400, marge=10, ss=2, cadre=None, gui=None):
    """yaw 0 = vu du nord ; >0 : on voit aussi le côté ouest du modèle ; pitch : d'au-dessus. Image RGBA."""
    C = Rm("x", gui[0]) @ Rm("y", gui[1]) @ Rm("z", gui[2]) if gui else Rm("x", pitch) @ Rm("y", 180 + yaw); P = [(C @ q[0].T).T for q in Q]; A = np.concatenate(P)
    lo, hi = (A.min(0), A.max(0)) if cadre is None else (np.array(cadre[0], float), np.array(cadre[1], float)); N = taille * ss; k = (N - 2 * marge * ss) / max(hi[0] - lo[0], hi[1] - lo[1]); m = (lo + hi) / 2
    Z = np.full((N, N), -1e9); I = np.zeros((N, N, 4), np.float32); arrs = {}
    L1, L2 = np.array([-.45, .8, .6]), np.array([.7, .35, .5]); L1 /= np.linalg.norm(L1); L2 /= np.linalg.norm(L2)
    for p, (_, U, im, gl) in zip(P, Q):
        s = np.stack([(p[:, 0] - m[0]) * k + N / 2, N / 2 - (p[:, 1] - m[1]) * k], 1); n = np.cross(p[3] - p[0], p[1] - p[0]); ln = np.linalg.norm(n)
        if ln < 1e-9 or n[2] <= 1e-6 * ln: continue
        n = n / ln; lum = 1 if gl >= 12 else min(1.05, .6 + .42 * max(0, n @ L1) + .22 * max(0, n @ L2) + gl / 40)
        e1, e2 = s[1] - s[0], s[3] - s[0]; D = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(D) < 1e-6: continue
        x0, y0 = np.maximum(0, np.floor(s.min(0))).astype(int); x1, y1 = np.minimum(N, np.ceil(s.max(0)) + 1).astype(int)
        if x0 >= x1 or y0 >= y1: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5 - s[0][0], np.arange(y0, y1) + .5 - s[0][1]); a = (X * e2[1] - Y * e2[0]) / D; b = (Y * e1[0] - X * e1[1]) / D
        z = p[0][2] + a * (p[1][2] - p[0][2]) + b * (p[3][2] - p[0][2]); ok = (a >= 0) & (a <= 1) & (b >= 0) & (b <= 1) & (z > Z[y0:y1, x0:x1])
        if not ok.any(): continue
        t = arrs.setdefault(id(im), np.asarray(im.convert("RGBA"))); H, W = t.shape[:2]
        u = U[0][0] + a * (U[1][0] - U[0][0]) + b * (U[3][0] - U[0][0]); v = U[0][1] + a * (U[1][1] - U[0][1]) + b * (U[3][1] - U[0][1])
        c = t[np.clip((v * H).astype(int), 0, H - 1), np.clip((u * W).astype(int), 0, W - 1)]; ok &= c[..., 3] > 25
        S_, J = Z[y0:y1, x0:x1], I[y0:y1, x0:x1]; S_[ok] = z[ok]; J[ok] = np.concatenate([np.minimum(255, c[ok][:, :3] * lum), np.full((ok.sum(), 1), 255.)], 1)
    return Image.fromarray(I.astype(np.uint8), "RGBA").resize((taille, taille), Image.BOX)


def voir(m, **k): return rendu(quads(m.elements(k.pop("bornes", (-99, 99))), m.atlas()[0]), **k)


def planche(vues, chemin, W=4, C=360, fond="#2a3145"):
    """vues : [(image, titre)]"""
    from PIL import ImageDraw, ImageFont
    ft = ImageFont.truetype("/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf", 20); im = Image.new("RGB", (W * C, -(-len(vues) // W) * (C + 30)), fond); D = ImageDraw.Draw(im)
    for i, (r, t) in enumerate(vues):
        x, y = i % W * C, i // W * (C + 30); im.paste(r, (x + (C - r.width) // 2, y + 4), r); D.text((x + C / 2, y + C + 12), t, font=ft, fill="#f3e3b3", anchor="mm")
    im.save(chemin)
