"""Parures portées (ailes d'ange, ailes de démon, auréole), dessinées ici de zéro : à nous.

ZenithCosmetics les affiche en ItemDisplay accrochés au joueur. Une aile = un modèle, charnière en (8, 8, 8), qui part vers +x.
Toutes les faces ont la teinte TEINTE : le shader (shaders.py) la reconnaît et n'affiche pas la parure collée à la caméra.
    python3 parures3d.py sortie.png     planche de présentation
"""
import math
import os
import sys

from PIL import Image, ImageDraw

import atelier3d as A
from atelier3d import M, bandes, cadre, ton

TEINTE = (254, 253, 252)
IDS = ("aile_ange", "aile_demon", "aureole")


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def aile_ange():
    """aile d'archange : trois rangées de plumes peintes (hampe claire, bout doré), bras de nacre, pièces d'or et gemme"""
    m = A.Modele()
    def peint(r, bout):
        def f(face, x, y, w, h):
            if face not in ("north", "south"): return ton(r, 2.4 if face == "up" else 1.2)
            if face == "north": x = w - 1 - x                                   # racine à gauche des deux côtés
            t = x / max(1, w - 1); l = 3.3 - 1.5 * t + (.9 if y == 0 else -.9 if y == h - 1 else .25 if y == h // 2 else 0)
            if bout and x >= w - 2 - (y == h // 2): return ton(bout, 3 + (y == 0) - (y == h - 1))
            return ton(r, l)
        return f
    def penne(x, y, z, l, w, an, r, bout, ep):
        o = (x, y, z)
        m.box(x, y - w * .36, z - ep * .4, x + l * .3, y + w * .36, z + ep * .4, peint(r, None), ("z", an, o))
        m.box(x + l * .25, y - w / 2, z - ep / 2, x + l * .86, y + w / 2, z + ep / 2, peint(r, None), ("z", an, o))
        m.box(x + l * .84, y - w * .34, z - ep * .4, x + l, y + w * .34, z + ep * .4, peint(r, bout), ("z", an, o))
    S_, C, W = (8, 8), (12.2, 16.8), (18.6, 20.2)        # épaule, coude, poignet
    def bras(t):                                         # 0 épaule, 1 coude, 2 poignet
        a, b, t = (S_, C, t) if t < 1 else (C, W, t - 1)
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
    n = 14
    for i in range(n):                                   # rémiges
        t = i / (n - 1); x, y = bras(2 - 1.75 * t); pli = min(1, t * 1.9)
        penne(x, y - .5, 9.4 + (i % 2) * .46 + i * .012, 13.2 - 1.2 * pli - 4.8 * max(0, t - .35), 3.3, 6 - 94 * pli ** .8 - 6 * t, "plume", "or" if i < 9 else None, .7)
    for i in range(10):                                  # couvertures
        t = i / 9; x, y = bras(1.96 - 1.62 * t)
        penne(x, y - .2, 8.4 + (i % 2) * .32 + i * .012, 8.4 - 2.4 * t, 3.1, -8 - 84 * min(1, t * 1.7) ** .8, "plume", None, .6)
    for i in range(7):                                   # petites plumes de champagne
        t = i / 6; x, y = bras(1.9 - 1.5 * t)
        penne(x, y, 7.6 + (i % 2) * .26 + i * .012, 4.8 - 1.2 * t, 2.6, -22 - 72 * min(1, t * 1.6) ** .8, "creme", "champ", .55)
    N, o = M("plume", d=1, taches=False), M("or", taches=False)
    for a, b, e in ((S_, C, 2.4), (C, W, 2.1)):          # bras
        l = math.hypot(b[0] - a[0], b[1] - a[1]); an = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        m.box(a[0] - .5, a[1] - e / 2, 6.9, a[0] + l + .5, a[1] + e / 2, 9.2, N, ("z", an, (*a, 8)))
        for t in (.3, .62): q = a[0] + l * t; m.box(q, a[1] - e / 2 - .22, 6.7, q + 1.3, a[1] + e / 2 + .22, 9.4, o, ("z", an, (*a, 8)))
    m.box(C[0] - 1.7, C[1] - 1.7, 6.5, C[0] + 1.7, C[1] + 1.7, 9.6, cadre("or", M("cerise", d=.6)), ("z", 45, (*C, 8)))
    m.box(W[0] - 1, W[1] - 1.4, 6.7, W[0] + 1.6, W[1] + 1.4, 9.4, o, ("z", 14, (*W, 8))).box(W[0] + .6, W[1] + .6, 7.2, W[0] + 3.2, W[1] + 1.9, 8.9, o, ("z", 40, (*W, 8))).box(W[0] + 2.8, W[1] + .8, 7.5, W[0] + 4.8, W[1] + 1.6, 8.6, M("champ", taches=False), ("z", 40, (*W, 8)))
    return m


def aile_demon():
    """aile de démon : membrane peinte (veines de braise, bord brûlé et déchiré), os noueux, griffes"""
    m = A.Modele()
    racine, coude, poignet = (8, 8), (13, 15.5), (18.5, 17.5)
    doigts = [(30, 12), (27, 3.5), (20.5, -1), (13, .5)]
    X0, Y1, K, N_ = 7.5, 19, 2, 46
    q = lambda p: ((p[0] - X0) * K, (Y1 - p[1]) * K)
    g = Image.new("L", (N_ * 4, N_ * 4), 0)
    def creux(a, b, c, f): return [tuple(((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * (((a[k] + b[k]) / 2) * (1 - f) + c[k] * f) + t * t * b[k]) for k in (0, 1)) for t in [i / 10 for i in range(11)]]
    bord = []
    for a, b in zip(doigts, doigts[1:]): bord += creux(a, b, poignet, .55)
    bord += creux(doigts[-1], (8, 5.5), coude, .4)
    ImageDraw.Draw(g).polygon([tuple(v * 4 for v in q(p)) for p in [racine, coude, poignet, *bord]], fill=255)
    g = g.resize((N_, N_), Image.BOX)
    trous = ((22.6, 4.8, .9), (16.6, 4.6, .7), (25.4, 8.4, .75))
    def dedans(x, y): return 0 <= x < N_ and 0 <= y < N_ and g.getpixel((x, y)) >= 120 and all(math.hypot(X0 + x / K - a, (Y1 - y / K - b) * .6) > r for a, b, r in trous)
    ang = sorted(math.atan2(b - poignet[1], a - poignet[0]) for a, b in doigts)
    def memb(face, x, y, w, h):
        if face == "north": x = N_ - 1 - x
        if not dedans(x, y): return None
        px, py = X0 + x / K, Y1 - y / K; d = math.hypot(px - poignet[0], py - poignet[1]); an = math.atan2(py - poignet[1], px - poignet[0])
        if not all(dedans(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): return ton("sang", 0)
        dd = min(abs(an - v) for v in ang) * d                                       # distance au doigt le plus proche
        l = 3.1 - d / 6.2 - (1 if dd < 1 else 0)
        if int(d * 1.15 + 2.2 * math.sin(an * 9)) % 5 == 0 and dd > 1.4 and d > 4: return ton("feu", 2.6 - d / 9)   # veines de braise
        return ton("sang", l + (.6 if A.bruit(x // 4, y // 3, 5) < .2 else 0))
    m.box(X0, Y1 - 23, 8, X0 + 23, Y1, 8.02, memb, d=K, faces="north south")
    cuir, os_, corne = M("sang", d=-.9, taches=False), M("sang", d=-.5, taches=False), M("ivoire", d=-.6, taches=False)
    def barre(a, b, e, mat, p=None):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); p = p or e
        m.box(a[0], a[1] - e / 2, 8 - p / 2, a[0] + l, a[1] + e / 2, 8 + p / 2, mat, ("z", math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), (*a, 8)))
    def noeud(p, r, mat=cuir): m.box(p[0] - r, p[1] - r, 8 - r, p[0] + r, p[1] + r, 8 + r, mat, ("z", 45, (*p, 8)))
    barre(racine, coude, 2.3, cuir); barre(coude, poignet, 1.9, cuir); noeud(racine, 1.5); noeud(coude, 1.45); noeud(poignet, 1.35)
    for t in (.3, .6):                                                                # plaques d'os sur le bras
        p = tuple(racine[k] + (coude[k] - racine[k]) * t for k in (0, 1)); m.box(p[0] - .5, p[1] + .6, 7.2, p[0] + .7, p[1] + 2.1, 8.8, corne, ("z", 56, (*p, 8)))
    for k, p in enumerate(doigts):
        mi = ((poignet[0] * .45 + p[0] * .55) + .4, (poignet[1] * .45 + p[1] * .55) + .4)
        barre(poignet, mi, 1.15, os_); barre(mi, p, .75, os_); noeud(mi, .62, os_)
        a = math.atan2(p[1] - mi[1], p[0] - mi[0]); z = (p[0] + 1.5 * math.cos(a), p[1] + 1.5 * math.sin(a)); barre(p, (min(31.5, z[0]), z[1]), .6, corne)
    P1, P2, P3 = (poignet[0] + .8, poignet[1] + 2.4), (poignet[0] + 2, poignet[1] + 4.4), (poignet[0] + 4, poignet[1] + 5.6)
    barre(poignet, P1, 1.4, corne); barre(P1, P2, 1.05, corne); barre(P2, P3, .65, corne)
    barre(coude, (coude[0] - 1.4, coude[1] + 2.2), 1.1, corne); barre((coude[0] - 1.4, coude[1] + 2.2), (coude[0] - 3, coude[1] + 3.2), .65, corne)
    return m


def aureole():
    """auréole : anneau d'or ciselé, filet de lumière, huit perles et une étoile devant"""
    m = A.Modele(); n = 24
    m.anneau(8, 8, 8, 5.4, .75, .42, bandes("or", "champ", 2, 1), n, "y", glow=15, d=2); m.anneau(8, 8.1, 8, 4.95, .3, .24, M("lueur", True, d=1, taches=False), n, "y", glow=15); m.anneau(8, 8.1, 8, 5.85, .3, .24, M("lueur", True, d=1, taches=False), n, "y", glow=15)
    for i in range(1, 8):
        a = 45 * i; m.box(7.45, 7.45, 2.0, 8.55, 8.55, 3.1, M("lueur", taches=False), ("y", a, (8, 8, 8)), glow=15)
    m.etoile(8, 8.3, 2.3, 1.5, .7, "or", glow=15)
    return m


def elements(m, miroir=False):
    """éléments Java teintés (voir TEINTE) ; miroir : aile gauche, sans échelle négative (le jeu cacherait les mauvaises faces)"""
    els = m.elements()
    for e in els:
        for v in e["faces"].values(): v["tintindex"] = 0
    if not miroir: return els
    out = []
    for e in els:
        a, b = e["from"], e["to"]; n = dict(e, **{"from": [round(16 - b[0], 3), *a[1:]], "to": [round(16 - a[0], 3), *b[1:]]})
        n["faces"] = {{"east": "west", "west": "east"}.get(k, k): dict(v, uv=[v["uv"][2], v["uv"][1], v["uv"][0], v["uv"][3]]) for k, v in e["faces"].items()}
        if "rotation" in e: r = e["rotation"]; n["rotation"] = dict(r, angle=r["angle"] * (1 if r["axis"] == "x" else -1), origin=[round(16 - r["origin"][0], 3), *r["origin"][1:]])
        out.append(n)
    return out


def build(pack, wj):
    a = f"{pack}/assets/zenith"
    os.makedirs(f"{a}/textures/item", exist_ok=True)
    for nom in IDS:
        m = globals()[nom]()
        m.atlas()[0].save(f"{a}/textures/item/parure_{nom}.png")
        for cle, g in ((nom, False), (nom + "_g", True)) if nom.startswith("aile") else ((nom, False),):
            j = {"textures": {"0": f"zenith:item/parure_{nom}", "particle": f"zenith:item/parure_{nom}"}, "elements": elements(m, g)}
            if nom == "aureole": j["display"] = dict(j.get("display", {}), gui={"rotation": [38, 0, 0], "scale": [1.25, 1.25, 1.25]})     # menu : vue de trois quarts
            wj(f"{a}/models/item/parure_{cle}.json", j)
            wj(f"{a}/items/parure_{cle}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/parure_{cle}",
                                                           "tints": [{"type": "minecraft:constant", "value": TEINTE[0] << 16 | TEINTE[1] << 8 | TEINTE[2]}]}})


if __name__ == "__main__":
    V = []
    for nom in IDS:
        m = globals()[nom]()
        if nom == "aureole": V += [(A.voir(m, yaw=20, pitch=24, taille=640), nom)]; continue
        def deux(d, y):
            els = [dict(e) for e in elements(m)]; g = elements(m, True)
            for e, s in [(e, 1) for e in els] + [(e, -1) for e in g]:                 # l'écart des deux charnières
                for k in ("from", "to"): e[k] = [e[k][0] + 1.6 * s, *e[k][1:]]
                if "rotation" in e: e["rotation"] = dict(e["rotation"], origin=[e["rotation"]["origin"][0] + 1.6 * s, *e["rotation"]["origin"][1:]])
            return A.rendu(A.quads(els + g, m.atlas()[0]), yaw=y, pitch=8, taille=640)
        V += [(deux(0, 0), nom + " devant"), (deux(0, 160), f"{nom} derrière ({len(m.els)})")]
    A.planche(V, sys.argv[1], 2, 660)
