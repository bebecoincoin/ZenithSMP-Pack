"""Huit pets ZenithSMP dessinés ici de zéro : à nous, peuvent aller sur GitHub. Textures peintes avec atelier3d, animations précalculées.

    python3 pets2027.py <dossier>      écrit src/pets/<id>.bbmodel, et les planches d'aperçu dans le dossier
Repère : x est, y haut, z sud ; le pet regarde le nord (-z). 1 unité = 1 pixel. Les quatre-pattes ont le squelette du chat (magie3d).
"""
import json
import math
import os
import sys

import atelier3d as A
from atelier3d import M, bandes, bruit, cadre, dessin, etoiles, rayures, ton
from magie3d import Pet, S, au_sol, quadrupede

HERE = os.path.dirname(os.path.abspath(__file__))
R = lambda x=0, y=0, z=0: {"rotation": lambda t: tuple(v(t) if callable(v) else v for v in (x, y, z))}
P_ = lambda y=0, z=0: {"position": lambda t: (0, y(t) if callable(y) else y, z(t) if callable(z) else z)}
tic = lambda t, d, l=.03: max(0, 1 - abs(t - d) / l)
ferme = lambda *q: {"scale": lambda t: (1, 1 - .92 * min(1, sum(tic(t, d, .035) for d in q)), 1)}


class B(Pet):
    def b(self, os_, x0, y0, z0, x1, y1, z1, mat, glow=False, d=1, rot=None, o=None, faces="north east south west up down", **par):
        m = lambda q: M(q) if isinstance(q, str) else q
        mat = m(mat); par = {k: m(v) for k, v in par.items()}
        a, b = zip(*(sorted(p) for p in ((x0, x1), (y0, y1), (z0, z1))))
        self.cube(os_, a, b, lambda f, *q: par.get(f, mat)(f, *q), glow, d, rot, o, " ".join(f for f in faces.split() if f not in par or par[f]))
        return self

    def patte(self, n, x, z, parent, haut, bas, pied, l=1.25, griffes=None):
        """patte à trois os, aux mesures du chat"""
        self.bone(n, (x, 5.5, z), parent); self.b(n, x - l, 2.4, z - l, x + l, 6, z + l, haut)
        self.bone(n + "2", (x, 2.9, z), n); self.b(n + "2", x - l * .92, 1, z - l * .92, x + l * .92, 3.2, z + l * .92, bas)
        self.bone(n + "3", (x, 1.2, z), n + "2"); self.b(n + "3", x - l * 1.12, 0, z - l * 1.55, x + l * 1.12, 1.6, z + l, pied)
        if griffes:
            for k in (-1, 0, 1): self.b(n + "3", x + k * l * .72 - .3, 0, z - l * 2.05, x + k * l * .72 + .3, .7, z - l * 1.5, griffes)

    def pattes(self, av, ar, l=1.25, griffes=None):
        for n, x, z in (("avg", -2.3, -3.6), ("avd", 2.3, -3.6)): self.patte(n, x, z, "torse", *av, l, griffes)
        for n, x, z in (("arg", -2.3, 3.6), ("ard", 2.3, 3.6)): self.patte(n, x, z, "corps", *ar, l)

    def yeux(self, parent, y, z, e, iris, w=2.5, h=3., nom="yeux", noir="nuit"):
        """deux grands yeux brillants ; e : écart du centre"""
        self.bone(nom, (0, y + h / 2, z), parent)
        def f(face, u, v, W, H):
            if v < 2 and 0 < u < 3: return ton("ivoire", 4)
            if v == H - 1 and u in (0, W - 1): return ton(noir, 0)
            if v == H - 2 and u == W - 2: return ton(iris, 4)
            return ton(iris, 2 if v >= H * .5 and 0 < u < W - 1 else 1) if v >= H * .5 else ton(noir, 0)
        for s in (-1, 1): self.b(nom, s * (e - w / 2), y, z - .12, s * (e + w / 2), y + h, z + .25, f, d=2, faces="north east west up down")


TISSU = bandes("cerise", "ivoire", 3, 1)


# ------------------------------------------------------------------ 1. renard des neiges

def renard_neiges():
    p = B("renard_neiges"); N, NB, G = M("plume"), M("plume", d=-.5), M("ciel", d=.8)
    p.bone("corps", (0, 6, 0)); p.b("corps", -3.3, 4, -.5, 3.3, 10, 5.5, N).b("corps", -2.7, 4.6, 5.3, 2.7, 9.6, 6.3, NB)
    p.bone("torse", (0, 7, 0), "corps"); p.b("torse", -3.5, 4, -5, 3.5, 10.2, 1, N)
    p.b("torse", -2.8, 3.6, -6.2, 2.8, 8.6, -4.6, M("plume", d=.7)).b("torse", -1.8, 3, -6.8, 1.8, 6.6, -5.8, M("plume", d=1))         # jabot
    for x in (-2.4, 2.4): p.b("torse", x - .9, 3.2, -5.6, x + .9, 5.4, -4.2, M("plume", d=.4), rot=(0, 0, -x * 6))
    p.bone("tete", (0, 10, -5), "torse"); p.b("tete", -4.8, 8.2, -11.6, 4.8, 15.6, -4.4, N)
    for s in (-1, 1):                                                                                                                    # joues en pointes
        p.b("tete", s * 3.6, 8.2, -10.6, s * 6.4, 11.6, -6.6, M("plume", d=.5), rot=(0, 0, s * 12)); p.b("tete", s * 5.2, 8.8, -9.8, s * 7.4, 10.4, -7.4, M("plume", d=-.2), rot=(0, 0, s * 20))
        o = "oreille" + ("g" if s < 0 else "d"); x = s * 3.2; p.bone(o, (x, 15.2, -8), "tete", (0, 0, -s * 10))
        for w, y0, y1, zz in ((2, 15, 17.4, 1.1), (1.45, 17.4, 19.4, .95), (.8, 19.4, 21, .8)): p.b(o, x - w, y0, -8 - zz, x + w, y1, -8 + zz, N if y0 < 19 else G)
        p.b(o, x - 1.2, 15.4, -9.3, x + 1.2, 17.8, -9, M("rose", taches=False)).b(o, x - .6, 17.8, -9.15, x + .6, 19.2, -8.8, M("rose", d=-.5, taches=False))
        p.b("tete", s * 1.5, 14.9, -11.9, s * 3.6, 15.5, -11.4, M("ciel", taches=False))                                                # sourcils
    p.b("tete", -2.1, 8, -14, 2.1, 10.8, -11.4, M("plume", d=.8)).b("tete", -1.4, 7.5, -13.2, 1.4, 8.2, -11.4, M("plume", d=-.6)).b("tete", -.9, 10.1, -14.5, .9, 11.2, -13.6, "noir")
    p.b("tete", -1.4, 15.4, -9.6, 1.4, 16.6, -6.4, M("plume", d=.6), rot=(-14, 0, 0)).b("tete", -.6, 16.2, -9, .8, 17.6, -7.4, G, rot=(-30, 0, 12))
    p.yeux("tete", 11, -11.6, 2.75, "ciel", 2.5, 3)
    p.b("torse", -4, 8.2, -5.8, 4, 10.4, -2.6, TISSU)                                                                                    # écharpe
    p.bone("pendentif", (2.2, 8.8, -5.8), "torse"); p.b("pendentif", .9, 3.6, -6.9, 3.5, 9, -6, bandes("cerise", "ivoire", 2, 1, "Y")); [p.b("pendentif", .9 + i * 1., 2.7, -6.8, 1.5 + i * 1., 3.7, -6.1, M("ivoire")) for i in range(3)]
    p.pattes((N, NB, G), (N, NB, G), 1.2)
    FL = ("..h..", "h.o.h", ".ooo.", "h.o.h", "..h..")
    for s, f in ((-1, "west"), (1, "east")): p.b("corps", s * 3.3, 5.6, 1, s * 3.42, 8.6, 4, dessin(FL, {"h": ("turq", 4), "o": ("turq", 3)}, faces=f), True, 5 / 3, faces=f)
    for n, o, par, r in (("q1", (0, 8, 5.4), "corps", -42), ("q2", (0, 8, 10), "q1", -30), ("q3", (0, 8, 14.6), "q2", 22)): p.bone(n, o, par, (r, 0, 0))
    p.b("q1", -1.7, 6.3, 5.2, 1.7, 9.7, 10.6, N).b("q2", -2.7, 5.2, 9.4, 2.7, 10.8, 15, N).b("q2", -3.1, 6, 11, 3.1, 10, 14, M("plume", d=.5)).b("q3", -2.4, 5.6, 14.4, 2.4, 10.4, 18.6, M("plume", d=.4)).b("q3", -1.6, 6.4, 18.4, 1.6, 9.6, 21, G).b("q3", -.8, 7.2, 20.8, .8, 8.8, 22.6, M("ciel", d=1.4))
    quadrupede(p, .8); return p


# ------------------------------------------------------------------ 2. panda roux

def panda_roux():
    p = B("panda_roux"); X, XF, N, C = M("roux"), M("roux", d=-.6), M("choco", d=-.7), M("creme")
    p.bone("corps", (0, 6, 0)); p.b("corps", -3.9, 3.8, -.5, 3.9, 10.2, 5.6, X, down=N).b("corps", -3.2, 4.4, 5.4, 3.2, 9.6, 6.5, XF)
    p.bone("torse", (0, 7, 0), "corps"); p.b("torse", -3.8, 3.7, -5, 3.8, 10, 1, X, down=N).b("torse", -2.7, 3.5, -5.9, 2.7, 8.6, -4.8, N)
    p.bone("tete", (0, 10, -5), "torse")
    MASQ = ("rrrrrrrrrrr", "rrrrrrrrrrr", "rccrrrrrccr", "cccrrrrrccc", "rrrrrrrrrrr", "rrrrrrrrrrr", "ccrrcccrrcc", "cccccccccccc"[:11])
    p.b("tete", -5.5, 8, -11.6, 5.5, 15.8, -4.2, X, north=dessin(MASQ, {"c": ("creme", 3), "r": ("roux", 2)}, X)).b("tete", -4.4, 15.4, -10.6, 4.4, 16.5, -5, M("roux", d=.5))
    for s in (-1, 1):
        p.b("tete", s * 4.6, 8, -11, s * 7, 12, -7, C, rot=(0, 0, s * 10)).b("tete", s * 6.3, 8.6, -10.2, s * 7.9, 10.8, -7.8, M("creme", d=-.7), rot=(0, 0, s * 16))
        p.b("tete", s * 1.6, 8.4, -11.95, s * 3.2, 11, -11.5, M("roux", d=-1.2, taches=False), rot=(0, 0, s * 14))                           # larmes rousses
        o = "oreille" + ("g" if s < 0 else "d"); x = s * 4.3; p.bone(o, (x, 15.2, -7.6), "tete", (0, 0, -s * 16))
        p.b(o, x - 1.9, 14.8, -8.5, x + 1.9, 17.6, -6.8, C).b(o, x - 1.3, 17.6, -8.3, x + 1.3, 18.8, -7, C).b(o, x - 1.1, 15.2, -8.85, x + 1.1, 17.8, -8.4, M("roux", d=-1, taches=False))
    p.b("tete", -2.2, 8, -13.6, 2.2, 10.8, -11.4, M("creme", d=.4)).b("tete", -1.5, 7.5, -12.8, 1.5, 8.2, -11.4, M("creme", d=-1)).b("tete", -.95, 10, -14.1, .95, 11.2, -13.2, "noir")
    p.yeux("tete", 11.2, -11.6, 3, "bois_c", 2.4, 2.8)
    # brin de bambou au coin de la bouche
    p.b("tete", 1.2, 8.3, -14.6, 7.8, 9.1, -13.8, bandes("vert", "paille", 3, 1), rot=(0, 12, 10), o=(1.2, 8.6, -14)); [p.b("tete", a, 9, -14.5, a + 2.6, 10.2, -14.1, M("vert", d=1), rot=(0, 0, r), o=(a, 9, -14.3)) for a, r in ((4.8, 38), (7, 8), (6.2, 75))]
    p.pattes((N, N, M("choco", d=-.3)), (N, N, M("choco", d=-.3)), 1.4, None)
    for n, o, par, r in (("q1", (0, 7.4, 5.6), "corps", -28), ("q2", (0, 7.4, 10.4), "q1", -24), ("q3", (0, 7.4, 15.6), "q2", -8)): p.bone(n, o, par, (r, 0, 0))
    Q = lambda i: M("creme" if i % 2 else "roux", taches=False, d=-.2)
    for k, (z0, z1, r, n) in enumerate(((5.4, 7, 1.9, "q1"), (7, 8.6, 2.2, "q1"), (8.6, 10.4, 2.4, "q1"), (10.4, 12, 2.6, "q2"), (12, 13.6, 2.7, "q2"), (13.6, 15.6, 2.7, "q2"), (15.6, 17.4, 2.6, "q3"), (17.4, 19, 2.3, "q3"))): p.b(n, -r, 7.4 - r, z0, r, 7.4 + r, z1, Q(k))
    p.b("q3", -1.6, 5.8, 19, 1.6, 9, 20.6, N)
    quadrupede(p, .6); return p


# ------------------------------------------------------------------ 3. capybara

def capybara():
    p = B("capybara"); X, XC, XF = M("bois_c", d=-.2), M("bois_c", d=.5), M("bois", d=.2)
    p.bone("corps", (0, 6, 0)); p.b("corps", -4.6, 3, -.5, 4.6, 11, 6, X, down=XF).b("corps", -3.8, 3.8, 5.8, 3.8, 10.2, 7.2, X).b("corps", -.7, 7, 7, .7, 8.2, 7.9, XF)
    p.bone("torse", (0, 7, 0), "corps"); p.b("torse", -4.5, 3, -5, 4.5, 10.8, 1, X, down=XF).b("torse", -3.4, 3.6, -5.8, 3.4, 9.6, -4.8, XC)
    p.bone("tete", (0, 10, -5), "torse"); p.b("tete", -4, 8, -9.4, 4, 15.2, -3.6, X).b("tete", -3.6, 7.6, -14, 3.6, 13.6, -9, XC, up=X).b("tete", -3.1, 7, -13.4, 3.1, 7.8, -9.4, XF)
    p.b("tete", -2.6, 10.8, -14.5, 2.6, 13.2, -13.7, XF).b("tete", -1.9, 11.8, -14.65, -.9, 12.6, -14.3, "noir").b("tete", .9, 11.8, -14.65, 1.9, 12.6, -14.3, "noir").b("tete", -.3, 8.4, -14.25, .3, 10.8, -13.9, M("choco", d=-1)).b("tete", -1.7, 8, -14.2, 1.7, 8.6, -13.9, M("choco", d=-1))
    p.bone("yeux", (0, 13, -7), "tete")
    for s in (-1, 1):
        p.b("yeux", s * 3.95, 12, -8.8, s * 4.25, 13.6, -6.8, lambda f, u, v, w, h: ton("ivoire", 4) if v == 1 and u == 1 else ton("noir", 0), d=2)
        p.b("tete", s * 3.9, 13.4, -9, s * 4.5, 14.3, -6.4, M("bois", d=-.2)); p.b("tete", s * 3.7, 9, -12.4, s * 3.85, 10.6, -10.4, M("rose", d=-.2, taches=False), d=1)   # paupière lourde, joue rose
        o = "oreille" + ("g" if s < 0 else "d"); x = s * 3.1; p.bone(o, (x, 15, -4.8), "tete", (0, 0, -s * 14)); p.b(o, x - .95, 14.6, -5.4, x + .95, 16.8, -4.2, X).b(o, x - .5, 15, -5.6, x + .5, 16.2, -5.3, XF)
    # mandarine sur la tête, serviette sur le dos
    p.bone("pendentif", (0, 15.2, -6.6), "tete"); O = lambda f, x, y, w, h: ton([(150, 48, 20), (205, 82, 24), (240, 124, 32), (255, 164, 62), (255, 210, 128)], 2.2 + (.9 if y == 0 else -.9 if y == h - 1 else 0) - (.5 if (x * 3 + y * 5) % 7 == 0 else 0) + (.7 if f == "up" else 0))
    p.b("pendentif", -2, 15.2, -8.4, 2, 18, -4.4, O).b("pendentif", -1.5, 15.1, -8.9, 1.5, 17.7, -3.9, O).b("pendentif", -2.5, 15.5, -7.9, 2.5, 17.5, -4.9, O).b("pendentif", -1.4, 17.9, -7.8, 1.4, 18.5, -5, O)
    p.b("pendentif", -.3, 18.3, -6.7, .3, 19.4, -6.1, "vert").b("pendentif", .1, 18.7, -7, 2.9, 19.1, -5.6, M("vert", d=1.2), rot=(0, 20, 16), o=(0, 18.8, -6.4))
    T = bandes("ivoire", "cerise", 4, 1, "Y")
    p.b("corps", -4.9, 11, .2, 4.9, 11.6, 4.8, cadre("ivoire", M("ivoire"), faces="up")).b("corps", -5.1, 5.8, .2, -4.5, 11.6, 4.8, T).b("corps", 4.5, 5.8, .2, 5.1, 11.6, 4.8, T)
    p.pattes((X, XF, M("choco")), (X, XF, M("choco")), 1.5)
    quadrupede(p, 1, {n: {"pendentif": R(0, 0, lambda t: 3 * S(t, 2))} for n in ("walk", "run", "idle", "sit", "jump", "fall", "land", "sleep")}); return p


# ------------------------------------------------------------------ 4. bébé griffon

def griffon():
    p = B("griffon"); L, LF, E, EF, O = M("paille"), M("paille", d=-.6), M("creme", d=.3), M("creme", d=-.5), M("or", taches=False)
    def ecailles(r, dd=0): return lambda f, x, y, w, h: ton(r, 2.6 + dd - (1 if (x + 2 * (y // 2 % 2)) % 4 == 3 else 0) - (.9 if y % 2 == 1 else 0))      # plumes en tuiles
    p.bone("corps", (0, 6, 0)); p.b("corps", -3.4, 4, -.5, 3.4, 9.8, 5.5, L).b("corps", -2.8, 4.5, 5.3, 2.8, 9.4, 6.3, LF)
    p.bone("torse", (0, 7, 0), "corps"); p.b("torse", -3.7, 3.8, -5, 3.7, 10.4, 1.2, ecailles("creme")).b("torse", -3, 3.4, -6.1, 3, 9.2, -4.8, ecailles("creme", .7)).b("torse", -4, 7.6, -4.6, 4, 10.8, -.6, ecailles("creme", .4))
    p.bone("tete", (0, 10, -5), "torse"); p.b("tete", -4.6, 8.8, -11.4, 4.6, 16.2, -4.4, E).b("tete", -5, 8.4, -10.2, 5, 11.6, -5.6, ecailles("creme", .5)).b("tete", -3.6, 16, -10.4, 3.6, 17, -5.4, E)
    p.b("tete", -1.7, 10.2, -14, 1.7, 12.6, -11.2, O).b("tete", -1.2, 9.2, -14.8, 1.2, 11.6, -13.4, M("or", d=-.6, taches=False)).b("tete", -1.4, 9.2, -13, 1.4, 10.2, -11.2, M("bronze", d=-.4, taches=False)).b("tete", -1.3, 12.2, -12.2, 1.3, 13.2, -11.2, M("or", d=.6, taches=False))
    p.yeux("tete", 11.8, -11.4, 3.1, "or", 2.4, 2.9)
    for s in (-1, 1):
        p.b("tete", s * 1.8, 14.9, -12, s * 4.9, 15.8, -11, M("bronze", taches=False), rot=(0, 0, s * 14))                                    # sourcils sévères
        o = "oreille" + ("g" if s < 0 else "d"); x = s * 3.8; p.bone(o, (x, 15.8, -7), "tete", (-18, 0, -s * 22))
        for w, y0, y1, m in ((1.5, 15.4, 18, EF), (1.1, 18, 20, M("paille")), (.6, 20, 21.6, M("bois_c"))): p.b(o, x - w, y0, -7.8, x + w, y1, -6.4, m)
    for i, (y, z, r) in enumerate(((17, -9.4, -10), (17.2, -7.6, -28), (16.4, -5.8, -50))): p.b("tete", -.8, y - .6, z - .7, .8, y + 2.6, z + .7, M("paille", d=.4 - .3 * i), rot=(r, 0, 0), o=(0, y, z))
    p.bone("pendentif", (0, 8, -6.2), "torse"); p.b("torse", -3.9, 8.4, -6.3, 3.9, 9.4, -5.6, M("ciel", taches=False)).b("pendentif", -1, 6.2, -7, 1, 8.4, -6.2, cadre("or", M("turq", d=1)), d=2)
    p.pattes((ecailles("creme"), O, M("or", d=-.4, taches=False)), (L, LF, M("paille", d=.3)), 1.25, M("noir", d=.6))
    for s, c in ((-1, "g"), (1, "d")):                                                                                                        # ailes : deux os
        p.bone("aile" + c, (s * 3.2, 9.8, -1), "torse", (0, 0, 0)); p.bone("bout" + c, (s * 7.4, 10, -1), "aile" + c)
        p.b("aile" + c, s * 3, 9, -2.4, s * 7.6, 10.4, .2, E)
        for i, (z0, l) in enumerate(((0, 5.6), (0, 6.4))): a = s * (3.4 + i * 2.1); p.b("aile" + c, a, 9.3 + i * .05, 0, a + s * 2, 10, l, lambda f, x, y, w, h: ton("bois_c" if y > h - 2 else "creme", 3 - (y % 3 == 2) * .9) if f in ("up", "down") else ton("creme", 1))
        p.b("bout" + c, s * 7.2, 9.2, -2.2, s * 10.6, 10.3, 0, M("creme", d=.5))
        for i, l in enumerate((6.6, 5.8, 4.6)): a = s * (7.3 + i * 1.6); p.b("bout" + c, a, 9.4 + i * .05, -.4, a + s * 1.5, 10, l, lambda f, x, y, w, h: ton("bois_c" if y > h - 3 else "creme", 3 - (y % 3 == 2) * .9) if f in ("up", "down") else ton("creme", 1))
    for n, o, par, r in (("q1", (0, 8.4, 5.6), "corps", -46), ("q2", (0, 8.4, 10.4), "q1", -30), ("q3", (0, 8.4, 14.6), "q2", 34)): p.bone(n, o, par, (r, 0, 0))
    p.b("q1", -.9, 7.5, 5.4, .9, 9.3, 10.8, L).b("q2", -.8, 7.6, 10.2, .8, 9.2, 14.8, L).b("q3", -1.4, 7, 14.4, 1.4, 9.8, 17.4, M("bois_c", d=-.4)).b("q3", -.8, 7.6, 17.2, .8, 9.2, 19, M("bois"))
    def ail(z1, z2, bat=0, k=1, y1=0):                                                                                                     # repliées : y1 vers l'arrière
        f = lambda s: lambda t: s * (z1 + bat * S(t, k)); g = lambda s: lambda t: s * (z2 + bat * 1.2 * S(t, k, -.18))
        return {"ailed": {"rotation": lambda t: (0, -y1, f(1)(t))}, "aileg": {"rotation": lambda t: (0, y1, f(-1)(t))}, "boutd": R(0, 0, g(1)), "boutg": R(0, 0, g(-1))}
    repos = ail(62, -128, 3, 2, 10)
    quadrupede(p, 1, {"idle": repos, "walk": ail(60, -124, 5, 2, 10), "sit": repos, "sleep": ail(58, -130, 1, 1, 10), "creep": repos, "land": ail(30, -20, 40, 1), "run": ail(48, -60, 14, 2, 14), "jump": ail(10, 0, 46, 2), "fall": ail(26, 8, 34, 3), "swim": repos}); return p


# ------------------------------------------------------------------ 5. pingouin de gala

def pingouin():
    p = B("pingouin"); N, NF, B_, O = M("nuit", d=-.4), M("nuit", d=-1), M("ivoire", d=.2), M("feu", d=.2, taches=False)
    p.bone("corps", (0, 1.5, 0)); p.b("corps", -4.6, 1.4, -3.6, 4.6, 9.6, 4, N).b("corps", -4, 9.4, -3.2, 4, 11, 3.6, N).b("corps", -5, 2.4, -2.8, 5, 8, 3.2, N).b("corps", -3.7, 1.7, -4.4, 3.7, 9.4, -3.4, B_).b("corps", -3, 1, -3.8, 3, 1.8, 3.2, NF)
    p.b("corps", -1.6, 1.4, 3.8, 1.6, 3.4, 5.8, NF, rot=(18, 0, 0), o=(0, 2.4, 4))                                                       # queue
    for y in (4.2, 6.4): p.b("corps", -.5, y, -4.75, .5, y + 1, -4.3, M("or", taches=False))                                              # boutons dorés
    p.bone("tete", (0, 10.4, 0), "corps"); p.b("tete", -4.5, 10.4, -4.2, 4.5, 17.2, 3.8, N).b("tete", -3.8, 17, -3.4, 3.8, 18, 3, N)
    VIS = ("bbb.bbb", "bbbbbbb", "bbbbbbb", "bbbbbbb", "bbbbbbb", ".bbbbb.")
    p.b("tete", -3.6, 10.6, -4.7, 3.6, 16.2, -4.1, dessin(VIS, {"b": ("ivoire", 3)}, N), up=N)
    p.b("tete", -1.5, 12, -6.6, 1.5, 13.3, -4.5, O).b("tete", -1.1, 11.4, -6, 1.1, 12.1, -4.5, M("feu", d=-.6, taches=False)); p.yeux("tete", 12.8, -4.7, 2.35, "ciel", 2, 2.6)
    for s in (-1, 1): p.b("tete", s * 2.6, 11.2, -4.85, s * 3.7, 12.2, -4.5, M("rose", taches=False))
    # haut-de-forme penché
    p.bone("pendentif", (1.4, 18, -.4), "tete", (0, 0, -14)); H = M("cerise"); o = M("or", taches=False)
    p.b("pendentif", -2.4, 17.8, -4.2, 5.2, 18.5, 3.4, M("cerise", d=-.4)).b("pendentif", -.9, 18.5, -2.7, 3.7, 22.6, 1.9, H).b("pendentif", -1.1, 18.5, -2.9, 3.9, 19.7, 2.1, o).b("pendentif", -1.2, 22.2, -3, 4, 23, 2.2, M("cerise", d=.3))
    p.b("pendentif", .4, 18.6, -3.3, 2.4, 20.6, -2.8, dessin((".h.", "hoh", ".h."), {"h": ("or", 4), "o": ("ivoire", 3)}), d=1.5, faces="north")
    # nœud papillon
    for s in (-1, 1): p.b("corps", s * .4, 9.2, -5.3, s * 2.8, 11, -4.2, M("cerise"), rot=(0, 0, s * 8), o=(0, 10, -4.8)).b("corps", s * 2.2, 8.8, -5.4, s * 3.3, 11.4, -4.1, M("cerise", d=.3))
    p.b("corps", -.8, 9.4, -5.7, .8, 10.9, -4.1, o)
    for s, c in ((-1, "g"), (1, "d")):
        p.bone("aile" + c, (s * 4.9, 9, 0), "corps", (0, 0, s * 10)); p.b("aile" + c, s * 4.6, 3.4, -1.9, s * 5.9, 9.4, 2.1, N, **({"west": B_} if s > 0 else {"east": B_})).b("aile" + c, s * 4.7, 2, -1.4, s * 5.8, 3.5, 1.6, NF)
        p.bone("pied" + c, (s * 2.2, 1.2, -.6), None); p.b("pied" + c, s * .7, 0, -4.2, s * 3.9, 1.1, .8, O); [p.b("pied" + c, s * 2.3 + k * 1.1 - .5, 0, -5.1, s * 2.3 + k * 1.1 + .5, .9, -4.1, M("feu", d=-.2, taches=False)) for k in (-1, 0, 1)]
    ai = lambda a, b=0, k=1: {"ailed": R(0, 0, lambda t: a + b * S(t, k)), "aileg": R(0, 0, lambda t: -a - b * S(t, k))}
    def pas(l, h): return {"piedd": {**R(lambda t: l * .8 * S(t)), "position": lambda t: (0, h * max(0, math.cos(2 * math.pi * t)), -.07 * l * S(t))}, "piedg": {**R(lambda t: -l * .8 * S(t)), "position": lambda t: (0, h * max(0, -math.cos(2 * math.pi * t)), .07 * l * S(t))}}
    p.anim("idle", 4, {"corps": {"scale": lambda t: (1 + .012 * S(t, 2), 1 - .012 * S(t, 2), 1)}, "tete": R(lambda t: 2 * S(t, 2), lambda t: 16 * S(t), lambda t: 5 * S(t, 1, .25)), "yeux": ferme(.2, .62, .7), **ai(4, 4, 2), "pendentif": R(0, 0, lambda t: 3 * S(t, 2, .1))})
    p.anim("walk", .7, {"corps": {**P_(lambda t: .35 * abs(S(t))), **R(0, lambda t: 7 * S(t, 1, .25), lambda t: 11 * S(t))}, "tete": R(0, 0, lambda t: -7 * S(t)), **ai(22, 8, 2), **pas(26, 1.3), "pendentif": R(0, 0, lambda t: -6 * S(t, 1, -.1))})
    p.anim("run", .4, {"corps": {**P_(lambda t: .5 + .6 * abs(S(t))), **R(-16, 0, lambda t: 13 * S(t))}, "tete": R(14, 0, lambda t: -9 * S(t)), **ai(58, 16, 2), **pas(42, 2.2), "pendentif": R(6, 0, lambda t: -9 * S(t, 1, -.1))})
    p.anim("jump", .4, {"corps": R(10), "tete": R(8), **ai(88, 30, 2), "piedg": R(-34), "piedd": R(-34), "pendentif": P_(.5)})
    p.anim("fall", .4, {"corps": R(-8, 0, lambda t: 4 * S(t)), "tete": R(-12), **ai(112, 34, 2), "piedg": R(24), "piedd": R(24), "pendentif": P_(lambda t: 1.6 + .3 * S(t))})
    ec = lambda t: math.sin(math.pi * min(1, t * 1.1 + .2))
    p.anim("land", .5, {"corps": {"scale": lambda t: (1 + .12 * ec(t), 1 - .2 * ec(t), 1 + .12 * ec(t))}, "tete": R(lambda t: -12 * ec(t)), **ai(40, 20, 1), "pendentif": P_(lambda t: -.3 * ec(t))})
    p.anim("creep", .9, {"corps": {"scale": lambda t: (1.08, .84, 1.08), **R(-10, 0, lambda t: 9 * S(t))}, "tete": R(12, 0, lambda t: -6 * S(t)), **ai(8, 3, 2), **pas(20, .8)})
    p.anim("sit", 4, {"corps": {"position": lambda t: (0, -.9, 0), **R(lambda t: 4 + S(t))}, "tete": R(lambda t: 2 * S(t), lambda t: 20 * S(t), 4), "yeux": ferme(.3, .8), **ai(14, 5, 2), "piedg": R(62, 12), "piedd": R(62, -12)})
    p.anim("sleep", 4, {"corps": {"position": lambda t: (0, -.9, 0), "scale": lambda t: (1 + .025 * S(t), 1 - .02 * S(t), 1 + .02 * S(t)), **R(5)}, "tete": R(lambda t: -22 + 2 * S(t), 8, 6), "yeux": {"scale": lambda t: (1, .1, 1)}, **ai(2), "piedg": R(62, 12), "piedd": R(62, -12), "pendentif": R(-10)})
    p.anim("swim", .8, {"corps": {"position": lambda t: (0, 3 + .6 * S(t), 0), **R(-74, 0, lambda t: 6 * S(t))}, "tete": R(62), **ai(48, 40, 1), "piedg": {"position": lambda t: (0, 4.4, 5), **R(lambda t: -110 + 22 * S(t))}, "piedd": {"position": lambda t: (0, 4.4, 5), **R(lambda t: -110 - 22 * S(t))}})
    return p


# ------------------------------------------------------------------ 6. bébé phénix

def flamme(r="feu", creux=0.):
    """flamme peinte : cœur clair en bas, pointes rouges déchiquetées"""
    return lambda f, x, y, w, h: ton(r, 4.2 - 3.2 * (1 - y / max(1, h - 1)) - 1.1 * abs(x - (w - 1) / 2) / max(1, w / 2) + (.5 if (x + y) % 3 == 0 else 0))


def phenix():
    p = B("phenix"); X, XC, XF, O = M("feu", d=-.4), M("feu", d=.7), M("feu", d=-1.1), M("or", taches=False)
    def pl(dd=0): return lambda f, x, y, w, h: ton("feu", 2.3 + dd - (1 if (x + 2 * (y // 2 % 2)) % 4 == 3 else 0) - (.8 if y % 2 else 0))
    p.bone("corps", (0, 9, 0)); p.b("corps", -3.4, 5.8, -3.4, 3.4, 12, 3.6, pl()).b("corps", -2.8, 5, -2.6, 2.8, 6, 2.8, XF).b("corps", -2.7, 6, -4.4, 2.7, 11.4, -3.2, pl(1.3)).b("corps", -3, 7.4, 3.4, 3, 11.4, 5, pl(-.5))
    p.bone("tete", (0, 11.6, -1.6), "corps"); p.b("tete", -3.9, 11.4, -6.2, 3.9, 18, 1, X, north=dessin(("xxxxxxxx", "xxxxxxxx", "xccxxccx", "cccccccc", "cccccccc", "xccccccx"), {"x": ("feu", 1.6), "c": ("feu", 3)}, X)).b("tete", -3.2, 17.8, -5.4, 3.2, 18.8, .2, M("feu", d=.2))
    p.b("tete", -1.4, 13, -8.4, 1.4, 14.6, -6, O).b("tete", -1, 12.2, -8, 1, 13.1, -6, M("bronze", taches=False)); p.yeux("tete", 14, -6.2, 2.6, "or", 2.3, 2.8)
    p.bone("huppe", (0, 18.4, -2.4), "tete")                                                                                               # huppe de flammes
    for x, z, h, w, r in ((0, -3.4, 5.4, 1.2, (-8, 0, 0)), (-1.5, -2.2, 4.4, 1, (-16, 0, 22)), (1.5, -2.2, 4.4, 1, (-16, 0, -22)), (0, -.8, 4.6, 1.1, (-34, 0, 0)), (0, .4, 3.2, .9, (-58, 0, 0))): p.b("huppe", x - w, 18.2, z - .7, x + w, 18.2 + h, z + .7, flamme(), True, rot=r, o=(x, 18.4, z))
    for s, c in ((-1, "g"), (1, "d")):
        p.b("tete", s * 3.7, 12, -4.2, s * 5, 14.4, -1.4, pl(.8), rot=(0, 0, s * 14))
        p.bone("aile" + c, (s * 3.2, 11, -.6), "corps"); p.bone("bout" + c, (s * 9, 11, -.6), "aile" + c)
        p.b("aile" + c, s * 3, 10.1, -2, s * 9.2, 11.7, .4, X)
        for i in range(3): a = s * (3.4 + i * 1.95); p.b("aile" + c, a, 10.4 + i * .06, .2, a + s * 1.85, 11, 5.4 + i * .5, lambda f, x, y, w, h: ton("feu", 1.4 + 2.6 * y / max(1, h - 1)) if f in ("up", "down") else ton("feu", 1))
        p.b("bout" + c, s * 8.8, 10.2, -1.8, s * 13.4, 11.5, 0, XC)
        for i, l in enumerate((7, 6.6, 5.6, 4)): a = s * (8.9 + i * 1.5); p.b("bout" + c, a, 10.4 + i * .06, -.4, a + s * 1.4, 10.95, l, lambda f, x, y, w, h: ton("feu", 1.6 + 3 * y / max(1, h - 1)), True)
        p.bone("patte" + c, (s * 1.5, 5.4, .4), "corps"); p.b("patte" + c, s * 1.1, 3, 0, s * 1.9, 5.6, .8, O).b("patte" + c, s * .5, 2.4, -1.8, s * 2.5, 3.1, 1, M("or", d=-.5, taches=False))
    for i, (x, r) in enumerate(((0, 0), (-1.6, -14), (1.6, 14))):                                                                                # trois longues plumes
        a, b = f"q{i}a", f"q{i}b"; L = 1 if i == 0 else .82; p.bone(a, (x, 8.6, 4.4), "corps", (-24, r, 0)); p.b(a, x - .9, 8.2, 4.2, x + .9, 9.1, 4.4 + 6.6 * L, X)
        z = 4.4 + 6.6 * L; p.bone(b, (x, 8.6, z), a, (14, 0, 0)); p.b(b, x - .8, 8.25, z - .2, x + .8, 9, z + 5 * L, M("feu", d=.4)).b(b, x - 1.7, 8, z + 4.6 * L, x + 1.7, 9.2, z + 8.4 * L, dessin(("fffff", "foooof"[:5], "fotof", "fooof", "fffff"), {"f": ("feu", 3.4), "o": ("or", 4), "t": ("turq", 3)}, flamme(), "up down"), True, d=1.4).b(b, x - .8, 8.3, z + 8.2 * L, x + .8, 8.9, z + 10 * L, flamme(), True)
    p.bone("ronde", (0, 10, 0))
    for i in range(5): a = i * 1.257; x, z, y = 11 * math.cos(a), 11 * math.sin(a), 10 + 4 * math.sin(i * 2.4); k = .5 + .25 * (i % 3); p.b("ronde", x - k, y - k, z - k, x + k, y + k, z + k, M("feu", d=1.2, taches=False), True, rot=(45, 0, 45))
    def vol(n, d, v, A0, amp, pen=0):
        w = lambda s: lambda t: s * (A0 + amp * S(t, v)); g = lambda s: lambda t: s * (6 + amp * 1.1 * S(t, v, -.16))
        o = {"corps": {"position": lambda t: (0, -.9 * S(t, v, -.05), 0), **R(lambda t: pen + 2 * S(t, v))}, "tete": R(lambda t: -pen * .8 - 3 * S(t, v, .1), lambda t: (10 if n == "idle" else 3) * S(t, 1)), "ailed": R(0, 0, w(1)), "aileg": R(0, 0, w(-1)), "boutd": R(0, 0, g(1)), "boutg": R(0, 0, g(-1)), "yeux": ferme(.3, .78),
             "huppe": {**R(lambda t: 5 * S(t, v, .2)), "scale": lambda t: (1, 1 + .12 * S(t, v * 2), 1)}, "ronde": R(0, lambda t: 360 * t), "patteg": R(lambda t: -20 + 6 * S(t, v)), "patted": R(lambda t: -20 - 6 * S(t, v))}
        for i in range(3): o[f"q{i}a"] = R(lambda t, i=i: pen * .5 + 9 * S(t, v, -.1 * i), lambda t, i=i: 7 * S(t, 1, .2 * i)); o[f"q{i}b"] = R(lambda t, i=i: 14 * S(t, v, -.2 - .1 * i))
        p.anim(n, d, o)
    vol("idle", 3.2, 4, 8, 30); vol("fly", 2, 4, 10, 42, -16)
    return p


# ------------------------------------------------------------------ 7. petite faucheuse

def faucheuse():
    p = B("faucheuse"); D, DF, DC, O = M("noir", d=.3), M("noir", d=-.5), M("violet", d=-.4), M("or", taches=False)
    def bord(f, x, y, w, h): return ton("violet", 2 + (x % 3 == 0)) if y == 0 else ton("noir", 2.4 - (x % 4 == 3) * .9 - y / h)
    p.bone("corps", (0, 9, 0)); p.b("corps", -3.2, 5, -2.6, 3.2, 10.4, 2.8, lambda f, x, y, w, h: ton("noir", 2.5 - (x % 3 == 2) * 1. - (y > h * .7) * .6)).b("corps", -4, 8.8, -3.2, 4, 11, 3.4, DC)
    p.b("corps", -.9, 8.6, -3.9, .9, 10.4, -3, cadre("or", M("turq", d=1)), d=2)                                                                  # broche
    for i in range(8):                                                                                                                              # pans déchirés
        a = 45 * i; x, z = 2.6 * math.sin(math.radians(a)), -2.5 * math.cos(math.radians(a)); n = f"pan{i}"; l = 5.4 if i % 2 else 4
        p.bone(n, (x, 5.6, z), "corps", (0, -a, 0))
        p.b(n, x - 1.55, 5.8 - l, z - .35, x + 1.55, 6, z + .35, lambda f, u, v, w, h: None if f in ("north", "south") and ((v == h - 1 and u % 2 == 0) or (v == h - 2 and u == 0)) else ton("noir", 2.4 - (u % 3 == 2) * .9 - 1.3 * v / h) if v < h - 2 else ton("violet", 1.4), faces="north south east west")
    p.bone("tete", (0, 11, 0), "corps"); p.b("tete", -4.2, 10.8, -3.2, 4.2, 18.2, 4, D).b("tete", -3.4, 18, -2.2, 3.4, 19.2, 3.6, D).b("tete", -2, 17.4, 2.4, 2, 19.8, 5.8, D, rot=(-18, 0, 0)).b("tete", -1, 17.6, 5, 1, 19.2, 8, DF, rot=(-34, 0, 0), o=(0, 18, 5))     # capuche et sa pointe
    for s in (-1, 1): p.b("tete", s * 3.1, 11, -4.6, s * 4.5, 18.4, -2.8, DC)
    p.b("tete", -4.5, 17, -4.8, 4.5, 18.7, -2.8, DC).b("tete", -3.6, 10.6, -4.4, 3.6, 11.8, -2.8, DC).b("tete", -3.1, 11.6, -3.4, 3.1, 17.2, -3.1, lambda f, x, y, w, h: ton("noir", 0), faces="north")
    p.bone("yeux", (0, 14.4, -3.6), "tete")
    for s in (-1, 1): p.b("yeux", s * .7, 13.2, -3.8, s * 2.5, 15.6, -3.4, lambda f, x, y, w, h: ton("turq", 4 if y < 2 and x in (1, 2) else 3 if 0 < x < w - 1 and 0 < y < h - 1 else 2), True, 2)
    for s in (-1, 1): p.b("tete", s * 2, 12.1, -3.55, s * 2.9, 12.8, -3.3, M("violet", d=1, taches=False))                                          # joues
    for s, c in ((-1, "g"), (1, "d")): p.bone("bras" + c, (s * 3.8, 9.8, -.4), "corps", (52 if s > 0 else 30, 0, s * 12)); p.b("bras" + c, s * 2.8, 5.8, -1.8, s * 5.6, 10.4, 1, bord).b("bras" + c, s * 2.5, 5, -2.1, s * 5.9, 6.2, 1.3, DC).b("bras" + c, s * 3.4, 4, -1.2, s * 5, 5.2, .4, M("ivoire"))
    p.bone("faux", (4.2, 4.6, -.4), "brasd", (-52, 0, -12))                                                                                          # faux
    p.b("faux", 3.7, -2.4, -.9, 4.7, 17.4, .1, bandes("bois_c", "bois", 5, 1, "Y")); [p.b("faux", 3.5, y, -1.1, 4.9, y + .9, .3, O) for y in (-2.6, 8.4, 15.6)]
    LAME = ((4.4, 15.4, 3.6, 2.8, 0), (1.4, 15.9, 3.4, 2.6, 10), (-1.6, 15.9, 3.4, 2.2, 22), (-4.4, 15, 3.2, 1.7, 36), (-6.6, 13.3, 2.6, 1.1, 52))
    for x, y, l, h, r in LAME: p.b("faux", 8.4 - x - .4, y, -.75, 8.4 - x + l, y + h, -.05, lambda f, u, v, w, hh: ton("turq", 3.4) if v >= hh - 1 else ton("fer", 3.4 - 1.2 * v / hh), rot=(0, 0, -r), o=(8.4 - x, y + h / 2, -.4), d=1)
    p.b("faux", 3.3, 15, -1.3, 5.3, 18.4, .5, M("fer", d=-.8, taches=False)).b("faux", 3.7, 18.2, -.9, 4.7, 19.8, .1, O)
    p.bone("ronde", (0, 8, 0))                                                                                                                        # feux follets
    for i in range(3):
        a = i * 2.094 + .4; x, z, y = 9 * math.cos(a), 9 * math.sin(a), 6 + 3 * i; n = f"ame{i}"; p.bone(n, (x, y, z), "ronde")
        p.b(n, x - .9, y - .9, z - .9, x + .9, y + .9, z + .9, M("turq", d=1.4, taches=False), True).b(n, x - .55, y + .8, z - .55, x + .55, y + 2, z + .55, M("turq", d=.6, taches=False), True).b(n, x - .25, y + 1.9, z - .25, x + .25, y + 3, z + .25, M("turq", taches=False), True)
    def vie(n, d, v, pen):
        o = {"corps": {"position": lambda t: (0, 1.1 * S(t, v), 0), **R(lambda t: pen + 2 * S(t, v, .2), 0, lambda t: 2 * S(t, 1))}, "tete": R(lambda t: -pen * .6 + 2 * S(t, v, .3), lambda t: (12 if n == "idle" else 4) * S(t), lambda t: 4 * S(t, 1, .2)), "yeux": ferme(.25, .7), "brasd": R(lambda t: 5 * S(t, v, .1)), "brasg": R(lambda t: 9 * S(t, v, .3)), "faux": R(0, 0, lambda t: 3 * S(t, v, .15)), "ronde": R(0, lambda t: -360 * t)}
        for i in range(8): o[f"pan{i}"] = R(lambda t, i=i: -10 + pen * .5 * math.cos(math.radians(45 * i)) + 9 * S(t, v, i * .125))
        for i in range(3): o[f"ame{i}"] = {"position": lambda t, i=i: (0, 1.2 * S(t, 2, i / 3), 0)}
        p.anim(n, d, o)
    vie("idle", 4, 2, 0); vie("fly", 2.4, 2, -18)
    return p


# ------------------------------------------------------------------ 8. chauve-souris

def chauve_souris():
    p = B("chauve_souris"); V, VF, VC, RO = M("violet"), M("violet", d=-.8), M("violet", d=1), M("rose", taches=False)
    p.bone("corps", (0, 9, 0)); p.b("corps", -3.6, 5.2, -3, 3.6, 10.6, 3.2, V).b("corps", -3, 4.4, -2.4, 3, 5.4, 2.6, VF).b("corps", -2.6, 5.2, -3.7, 2.6, 9.8, -2.8, lambda f, x, y, w, h: ton("rose", 3.2 - (y % 2) * .7 - .4 * y / h))
    p.bone("tete", (0, 10, -.4), "corps"); p.b("tete", -4.8, 9.8, -4.6, 4.8, 17, 3, V).b("tete", -5.3, 10.4, -3.6, 5.3, 14, 1.6, M("violet", d=.4)).b("tete", -3.8, 16.8, -3.6, 3.8, 17.9, 2, VC)
    p.b("tete", -1.3, 12, -5.4, 1.3, 13.6, -4.4, RO).b("tete", -.8, 12.4, -5.65, -.2, 13, -5.3, M("rose", d=-1.5, taches=False)).b("tete", .2, 12.4, -5.65, .8, 13, -5.3, M("rose", d=-1.5, taches=False)).b("tete", -1.8, 11, -4.85, 1.8, 11.5, -4.5, M("noir", d=-1, taches=False))
    for s in (-1, 1): p.b("tete", s * .9, 10, -5, s * 1.6, 11.2, -4.5, M("ivoire", d=1, taches=False)); p.b("tete", s * 3.2, 11.2, -4.85, s * 4.5, 12.1, -4.5, RO)
    p.yeux("tete", 12.6, -4.6, 2.95, "or", 2.6, 3.2)
    p.b("tete", -1.2, 17.4, -3.6, 1.2, 19.4, -1.8, VC, rot=(-16, 0, 14)).b("tete", -.6, 17.6, -2, .8, 19, -.6, V, rot=(-30, 0, -12))                        # mèche
    def mem(x0, x1, pts):
        """membrane : bord arrière en festons"""
        def f(face, x, y, w, h):
            if face not in ("up", "down"): return None
            u = x / max(1, w - 1); q = math.sin(math.pi * ((u * pts) % 1)); lim = h - 1 - q * h * .34
            if y > lim: return None
            return ton("rose" if 0 < u < 1 else "violet", (2.2 - 1.5 * y / h - (.8 if y > lim - 1.2 else 0)) - (.6 if abs((u * pts) % 1) < .12 else 0))
        return f
    for s, c in ((-1, "g"), (1, "d")):
        o = "oreille" + c; x = s * 3.9; p.bone(o, (x, 16.4, -.6), "tete", (0, 0, -s * 20))
        for w, y0, y1 in ((2.5, 16, 18.6), (2.1, 18.6, 21), (1.4, 21, 23), (.7, 23, 24.4)): p.b(o, x - w, y0, -1.5, x + w, y1, .3, V)
        for w, y0, y1 in ((1.7, 16.6, 19), (1.2, 19, 21.4), (.6, 21.4, 22.8)): p.b(o, x - w, y0, -1.75, x + w, y1, -1.4, M("rose", d=-.3 + (y0 - 16) * .1, taches=False))
        a, b = "aile" + c, "bout" + c; p.bone(a, (s * 3.4, 9.4, .4), "corps", (0, 0, 0)); p.bone(b, (s * 10.2, 9.6, .4), a)
        p.b(a, s * 3.2, 9.2, -.4, s * 10.4, 10.4, .8, V).b(a, s * 3.4, 9.7, .6, s * 10.2, 9.72, 8, mem(0, 1, 2), d=2, faces="up down").b(a, s * 9.6, 9.3, -1.6, s * 10.8, 10.3, -.2, M("ivoire", taches=False))
        p.b(b, s * 10, 9.3, -.3, s * 16.6, 10.2, .6, VC).b(b, s * 10.2, 9.7, .5, s * 17.4, 9.72, 8, mem(0, 1, 2), d=2, faces="up down").b(b, s * 16.2, 9.3, -.2, s * 18, 10, .6, M("ivoire", taches=False))
        p.b(b, s * 10, 9.35, .4, s * 10.6, 10.05, 7.6, VF).b(b, s * 13.4, 9.35, .4, s * 13.9, 10, 7.2, VF)
        p.bone("patte" + c, (s * 1.6, 4.8, 0), "corps"); p.b("patte" + c, s * .8, 3.2, -.9, s * 2.4, 4.8, .7, VF); [p.b("patte" + c, s * 1.6 + k * .6 - .22, 2.7, -1.1, s * 1.6 + k * .6 + .22, 3.5, -.3, M("ivoire", taches=False)) for k in (-1, 0, 1)]
    p.bone("pendentif", (0, 10, -3.6), "corps"); p.b("corps", -3.9, 9.4, -3.5, 3.9, 10.6, 3.5, M("noir", d=.6, taches=False)).b("pendentif", -1.4, 6.8, -4.5, 1.4, 9.6, -3.9, dessin((".hhh..", "hoo...", "ho....", "ho...h", "hoo.oh", ".hhhh."), {"h": ("or", 4), "o": ("or", 3)}), True, 6 / 2.8, faces="north south")
    def vol(n, d, v, amp, pen):
        w = lambda s: lambda t: s * (8 + amp * S(t, v)); g = lambda s: lambda t: s * (4 + amp * 1.15 * S(t, v, -.17))
        p.anim(n, d, {"corps": {"position": lambda t: (0, -1.2 * S(t, v, -.04), 0), **R(lambda t: pen + 3 * S(t, v, .1))}, "tete": R(lambda t: -pen * .9 - 3 * S(t, v, .2), lambda t: (13 if n == "idle" else 3) * S(t), lambda t: 6 * S(t, 1, .25)), "ailed": R(0, 0, w(1)), "aileg": R(0, 0, w(-1)), "boutd": R(0, 0, g(1)), "boutg": R(0, 0, g(-1)), "yeux": ferme(.22, .3, .8),
                            "oreilleg": R(lambda t: 5 * S(t, v, .2), 0, lambda t: 12 * tic(t, .5, .05)), "oreilled": R(lambda t: 5 * S(t, v, .2), 0, lambda t: -12 * tic(t, .56, .05)), "patteg": R(lambda t: 14 * S(t, v, .1)), "patted": R(lambda t: 14 * S(t, v, .3)), "pendentif": R(lambda t: -pen + 9 * S(t, v, .3))})
    vol("idle", 2.8, 6, 34, 0); vol("fly", 2, 6, 44, -20)
    return p


PETS = {"renard_neiges": renard_neiges, "pingouin": pingouin, "panda_roux": panda_roux, "capybara": capybara, "griffon": griffon, "phenix": phenix, "faucheuse": faucheuse, "chauve_souris": chauve_souris}


def photo(p, anim, t, **k):
    """rendu d'une image d'animation, avec les vraies matrices du plugin"""
    import numpy as np, pets3d
    j = p.json(); Bo = pets3d._bones(j); E = {e["uuid"]: e for e in j["elements"]}; W = pets3d._pose(Bo, pets3d._channels(p.an[anim][0], Bo), t * p.an[anim][0]["length"]) if anim else pets3d._pose(Bo, {}, 0); Q = []
    for i, b in enumerate(Bo):
        for u in b["cubes"]:
            e = E[u]; r = e["rotation"]
            for P, U, im, g in A.quads([{"from": e["from"], "to": e["to"], "faces": {f: dict(v, texture=f"#{v['texture']}") for f, v in e["faces"].items()}, "rotation": {"origin": e["origin"], "x": r[0], "y": r[1], "z": r[2]}}], {"0": p.tex[0], "1": p.tex[1]}, 128.):
                Q.append(((W[i] @ np.c_[P, np.ones(4)].T).T[:, :3], U, im, 15 if im is p.tex[1] else 0))
    return A.rendu(Q, **k)


if __name__ == "__main__":
    d = sys.argv[1]; os.makedirs(d, exist_ok=True); V = []; seuls = sys.argv[2:] or list(PETS)
    for n in seuls:
        p = PETS[n](); json.dump(p.json(), open(f"{HERE}/src/pets/{n}.bbmodel", "w"))
        an = "walk" if "walk" in p.an else "fly"
        V += [(photo(p, "idle", .04, yaw=32, pitch=14, taille=400), f"{n} ({len(p.els)}, {len(p.os)} os)"), (photo(p, "idle", .5, yaw=-145, pitch=18, taille=400), "dos"), (photo(p, an, .2, yaw=62, pitch=8, taille=400), an), (photo(p, "run" if "run" in p.an else an, .7, yaw=-24, pitch=8, taille=400), "course" if "run" in p.an else an)]
    for i in range(0, len(V), 16): A.planche(V[i:i + 16], f"{d}/pets{i // 16}.png", 4, 410)
