"""Collection du Nouvel An ZenithSMP, dessinée ici de zéro (formes et textures peintes, voir atelier3d.py) : à nous, peut aller sur GitHub.

Une box, sa clé, 15 décorations à poser, 8 accessoires à porter. Nuit, or et champagne, une touche de cerise.
Avant = nord (z petit), 16 = un bloc. Les accessoires de tête sont en pixels de skin : la tête va de 4 à 12.
    python3 nouvelan3d.py dossier     planches de présentation
"""
import math
import os

import atelier3d as A
from atelier3d import M, bandes, bruit, cadre, dessin, etoiles, par_face, planches, pois, rayures, ton, verre

UP = [[0, 1, 0]]
TEINTE = (254, 253, 252)                  # voir shaders.py : cache ce qui touche la caméra

GALON = bandes("or", "bronze", 4, 2)
GALON_F = bandes("or", "bronze", 2, 1)
NUIT = etoiles("nuit")
VIN = lambda f, x, y, w, h: ton("champ", 4 if y == 0 or bruit(x, y, 5) > .82 else 3 - (y > h * .6))


# ------------------------------------------------------------------ petites pièces

def fusee(m, x, y, z, r, h, corps, nez="cerise", baton=0, rot=None):
    """fusée de feu d'artifice : tube peint, deux cerclages, nez en trois étages, mèche"""
    b = lambda *a, **k: m.box(*a, rot=rot, **k)
    if baton: b(x - .3, y - baton, z + r * .6, x + .3, y + h * .5, z + r * .6 + .6, M("bois_c"))
    b(x - r, y, z - r, x + r, y + h * .62, z + r, corps)
    for t in (.06, .5): b(x - r - .22, y + h * t, z - r - .22, x + r + .22, y + h * (t + .09), z + r + .22, M("or", taches=False))
    for k, (q, u, v) in enumerate(((1.28, .62, .7), (.95, .7, .8), (.58, .8, .9), (.26, .9, 1.))): b(x - r * q, y + h * u, z - r * q, x + r * q, y + h * v, z + r * q, M(nez if k < 3 else "or", d=.2 * k))


def flute(m, x, y, z, k=1.):
    m.box(x - 1 * k, y, z - 1 * k, x + 1 * k, y + .3, z + 1 * k, M("verre", taches=False)).box(x - .22, y + .3, z - .22, x + .22, y + 1.9 * k, z + .22, M("verre", d=-.6), up=None, down=None)
    m.box(x - .62 * k, y + 1.7 * k, z - .62 * k, x + .62 * k, y + 2.2 * k, z + .62 * k, M("verre", d=-.4, taches=False)).box(x - .9 * k, y + 2.2 * k, z - .9 * k, x + .9 * k, y + 4.6 * k, z + .9 * k, VIN)
    for a, b, c, d_ in ((-1, -1, 1, -.8), (-1, .8, 1, 1), (-1, -.8, -.8, .8), (.8, -.8, 1, .8)): m.box(x + a * k, y + 4.5 * k, z + b * k, x + c * k, y + 5.4 * k, z + d_ * k, M("verre", taches=False, d=.6))
    return m


def bouteille(m, x, y, z, r, h, eti=None, rot=None):
    """bouteille de champagne pavée (petite) : corps, épaule, col doré, bouchon"""
    b = lambda *a, **k: m.box(*a, rot=rot, **k)
    b(x - r, y, z - r, x + r, y + h * .52, z + r, M("vert")); b(x - r * .74, y + h * .52, z - r * .74, x + r * .74, y + h * .62, z + r * .74, M("vert")); b(x - r * .42, y + h * .62, z - r * .42, x + r * .42, y + h * .72, z + r * .42, M("vert"))
    b(x - r * .46, y + h * .7, z - r * .46, x + r * .46, y + h * .92, z + r * .46, M("or", taches=False)); b(x - r * .56, y + h * .9, z - r * .56, x + r * .56, y + h, z + r * .56, M("champ", taches=False))
    b(x - r - .08, y + h * .12, z - r - .08, x + r + .08, y + h * .4, z + r + .08, eti or cadre("or", M("ivoire", taches=False)), up=None, down=None)


def paquet(m, x, y, z, w, h, p, papier, rub="or", a=0, s=None):
    """cadeau : boîte, couvercle qui déborde, ruban en croix, vrai nœud. x, z = centre"""
    o = (x, y, z); rot = ("y", a, o) if a else None; b = lambda *q, **k: m.box(*q, rot=rot, **k); X, Z, t = w / 2, p / 2, max(.9, w * .13)
    b(x - X, y, z - Z, x + X, y + h * .72, z + Z, papier); b(x - X - .5, y + h * .72, z - Z - .5, x + X + .5, y + h, z + Z + .5, papier)
    R = M(rub, taches=False)
    b(x - t, y, z - Z - .2, x + t, y + h * .72, z + Z + .2, R, up=None); b(x - X - .2, y, z - t, x + X + .2, y + h * .72, z + t, R, up=None)
    b(x - t, y + h * .72, z - Z - .7, x + t, y + h + .2, z + Z + .7, R); b(x - X - .7, y + h * .72, z - t, x + X + .7, y + h + .22, z + t, R)
    s = s or w * .3                                        # nœud : quatre boucles couchées, cœur
    for i in range(4):
        c = a + 45 + 90 * i
        b2 = lambda *q, **k: m.box(*q, rot=("y", c, o), **k)
        b2(x - s * .34, y + h + .2, z - s * 1.15, x + s * .34, y + h + .2 + s * .22, z - s * .1, M(rub, d=-.6)); b2(x - s * .34, y + h + .2 + s * .5, z - s * 1.05, x + s * .34, y + h + .2 + s * .74, z - s * .1, M(rub, d=.5))
        b2(x - s * .36, y + h + .2, z - s * 1.25, x + s * .36, y + h + .2 + s * .72, z - s * 1.0, M(rub))
    m.box(x - s * .34, y + h + .2, z - s * .34, x + s * .34, y + h + .2 + s * .86, z + s * .34, M("cerise" if rub == "or" else "or", taches=False), ("y", a + 45, o))


# ------------------------------------------------------------------ box et clé

HB, ZH = 13., 8.5                          # charnière du couvercle : hauteur, arrière

PANNEAU = cadre("laiton", cadre("or", etoiles("nuit", n=11, s=3)))


def box_socle(m):
    # soubassement : plinthe, galon doré
    m.box(-2.6, 0, -.6, 18.6, 1.2, 16.6, M("laiton", taches=False)).box(-3, 1.2, -1, 19, 3.2, 17, M("or", taches=False)).box(-2.2, 3.2, -.2, 18.2, 4, 16.2, M("or", taches=False))
    # caisse : panneaux de nuit étoilée encadrés
    m.box(-1.6, 4, .4, 17.6, 11.2, 15.6, M("nuit"), up=None, down=None, north=etoiles("nuit", n=15), south=cadre("or", etoiles("nuit", n=15)))
    for x in (-1.2, 12.6): m.box(x, 4.4, -.1, x + 4.6, 10.8, .5, cadre("or", M("nuit", d=.4)), south=None)
    for x in (1.1, 14.9): m.etoile(x, 7.6, -.2, 1.75, .6)
    m.box(-2.1, 4.4, 2.6, -1.5, 10.8, 13.4, cadre("or", NUIT), east=None).box(17.5, 4.4, 2.6, 18.1, 10.8, 13.4, cadre("or", NUIT), west=None)
    # rebord du haut
    m.box(-2.3, 11.2, -.3, 18.3, 12, 16.3, M("laiton", taches=False)).box(-2.7, 12, -.7, 18.7, HB, 16.7, GALON, up=M("laiton"))
    # poteaux d'angle : pied évasé, fût, chapiteau à griffes
    def coin():
        x, z = 18.4, -.4; o = (x, 0, z); r = ("y", 45, o)
        m.box(x - 2.5, 0, z - 2.5, x + 2.5, 1.6, z + 2.5, M("or", taches=False), r).box(x - 2.1, 1.6, z - 2.1, x + 2.1, 4.4, z + 2.1, bandes("or", "laiton", 1, 1, "X"), r).box(x - 1.6, 4.4, z - 1.6, x + 1.6, 5.4, z + 1.6, M("or", taches=False), r)
        m.box(x - 1.1, 5.4, z - 1.1, x + 1.1, 9.4, z + 1.1, M("bronze", taches=False), r)
        m.box(x - 1.7, 9.4, z - 1.7, x + 1.7, 10.4, z + 1.7, M("or", taches=False), r).box(x - 2.2, 10.4, z - 2.2, x + 2.2, 12.2, z + 2.2, bandes("or", "laiton", 1, 1, "X"), r)
        for a, b, h in ((-2.4, -2.4, 15.6), (1.2, -2.4, 14.4), (-2.4, 1.2, 14.4)): m.box(x + a, 11.4, z + b, x + a + 1.2, h, z + b + 1.2, M("or", taches=False), ("y", -45 + 90, o))
    def coins():
        m.miroir(coin)
    n = len(m.els); coins(); avant = m.els[n:]
    for e in avant:                                        # les mêmes à l'arrière
        k = dict(e, **{"from": [e["from"][0], e["from"][1], 16 - e["to"][2]], "to": [e["to"][0], e["to"][1], 16 - e["from"][2]]})
        k["faces"] = {{"north": "south", "south": "north"}.get(f, f): dict(v, fx=not v["fx"]) for f, v in e["faces"].items()}
        q = e["rotation"]; k["rotation"] = dict(q, angle=-q["angle"], origin=[q["origin"][0], q["origin"][1], 16 - q["origin"][2]]); m.els.append(k)
    # grande horloge sur la face
    m.box(4.2, 2.6, -1.4, 11.8, 11.4, .2, M("laiton", taches=False)); m.horloge(8, 7.1, -1.7, 4.5, 2, 1.5)
    m.box(7.2, 10.9, -2.6, 8.8, 12.8, -1, M("or", taches=False)).box(6.4, 1, -2.4, 9.6, 2.4, -1, GALON_F)
    # râteliers de fusées sur les côtés
    def rack():
        for z, c in ((4.4, rayures("cerise", "ivoire", 2)), (11.6, rayures("cerise", "ivoire", 2))): fusee(m, 20.4, 1.2, z, 1.35, 12.6, c, "cerise")
        m.box(18.2, 0, 2.6, 22.2, 1.2, 13.4, M("laiton", taches=False)).box(18.6, 4.8, 2.8, 22.1, 5.9, 13.2, M("or", taches=False))
        m.etoile(18.3, 7.8, 8, 1.9, .7, axe="x")
    m.miroir(rack)
    m.confettis(26, -8, 24, -7.5, -2.6, s=3)


def box_couvercle(m):
    m.box(-2.7, HB, -.7, 18.7, HB + 1.8, 16.7, GALON, down=M("laiton")).box(-1.9, HB + 1.8, .1, 17.9, HB + 2.5, 15.9, M("laiton", taches=False))
    # corps bombé : dessus plat, pans inclinés encadrés d'or
    m.box(1.4, HB + 2.5, 1, 14.6, HB + 5.6, 15, M("nuit")).box(-.4, HB + 2.5, 1, 16.4, HB + 3.8, 15, M("nuit", d=-.5))
    m.box(3, HB + 5.4, .6, 13, HB + 6.4, 15.4, cadre("or", NUIT, faces="up"))
    P = cadre("laiton", cadre("or", etoiles("nuit", n=9, s=6), faces="up"), faces="up")
    m.miroir(lambda: m.box(12.4, HB + 5.2, .3, 18.6, HB + 6.4, 15.7, P, ("z", -33, (12.8, HB + 6.2, 8)), north=GALON_F, south=GALON_F, east=GALON_F))
    # ruban cerise en croix
    R = par_face(M("cerise"), up=M("cerise", d=.2))
    m.box(6, HB + 1.8, -.2, 10, HB + 6.7, 16.2, R).box(5.6, HB + 2.4, .0, 6, HB + 6.6, 16, M("or", taches=False)).box(10, HB + 2.4, .0, 10.4, HB + 6.6, 16, M("or", taches=False))
    m.box(2.9, HB + 6, 6.4, 13.1, HB + 6.62, 9.6, R)
    m.miroir(lambda: m.box(12.3, HB + 5.5, 6.4, 18.7, HB + 6.62, 9.6, R, ("z", -33, (12.8, HB + 6.2, 8))))
    # deux anses dorées et le fermoir
    for x in (2.6, 11): m.box(x, HB + 1.9, -.8, x + 2.4, HB + 5, .9, cadre("or", M("noir", d=-1)))
    m.box(6.4, HB - 2.4, -2.2, 9.6, HB + 2.2, -.6, cadre("or", M("cerise"))).box(7.3, HB - 1, -2.7, 8.7, HB + .6, -2, M("or", taches=False), ("z", 45, (8, HB - .2, -2)))
    # gros nœud et étoile
    m.noeud(8, HB + 9.3, 6.8, 4.4, ep=2.2); m.etoile(8, HB + 9.5, 4.8, 3, 1.4)


def box_dedans(m):
    """sort de la box pendant l'ouverture"""
    m.box(-1.4, HB - .2, .6, 17.4, HB + .06, 15.4, lambda f, x, y, w, h: ton("lueur", 4 - 3.2 * max(abs(x - w / 2 + .5) / w, abs(y - h / 2 + .5) / h) * 1.4), down=None, glow=15)
    for i in range(24):
        x, z, s = 16 * bruit(i, 1), 2 + 12 * bruit(i, 2), .7 + .5 * bruit(i, 3); y = HB - .3 + bruit(i, 4) * 1.2
        m.box(x - s, y - .22, z - s, x + s, y + .22, z + s, M(("or", "cerise", "or", "ivoire", "ciel")[i % 5], d=.5), ("xz"[i % 2], (bruit(i, 5) - .5) * 80, (x, y, z)), glow=6)
    for x, y, z, r, t in ((3.4, HB + 1.6, 6, 2.2, 14), (12.4, HB + 1.9, 9.4, 2.6, -20), (8, HB + 2.4, 11.6, 2, 8)): m.etoile(x, y, z, r, 1, "lueur", t, glow=12)


def cle(m):
    """même repère que les clés du pack acheté : tige le long de z, dents devant (z = 1,4), axe y = 3,2"""
    y = 3.2; m.d = 2
    m.box(7.4, y - .6, 2, 8.6, y + .6, 9.4, bandes("or", "laiton", 4, 2)); o = M("or", taches=False)
    for z in (2.9, 8): m.box(6.95, y - 1.05, z, 9.05, y + 1.05, z + .9, o)
    m.box(7.1, y - .9, 5.2, 8.9, y + .9, 6.6, M("cerise", taches=False)).box(7.1, y - .9, 1.1, 8.9, y + .9, 2, M("cerise", taches=False), ("x", 45, (8, y, 1.6)))
    m.box(7.45, y - 3.2, 2.1, 8.55, y - .5, 3, o).box(7.45, y - 2.4, 3.8, 8.55, y - .5, 4.7, o).box(7.3, y - 3.4, 1.9, 8.7, y - 2.5, 4, M("laiton", taches=False))     # panneton
    m.anneau(8, y, 12.2, 3, .9, .75, o, 12, "x")                                                                                                # tête : horloge des deux côtés
    c = A.cadran_peint(13)
    for x, f in ((7.6, "west"), (8.4, "east")): m.box(x - .02, y - 3, 9.2, x + .02, y + 3, 15.2, c, d=13 / 6, faces=f)
    m.box(7.7, y - 2.4, 9.8, 8.3, y + 2.4, 14.6, M("laiton"))
    m.miroir(lambda: m.box(8.2, y + 2.6, 11.4, 9.4, y + 4.2, 13, M("cerise", taches=False), ("z", -24, (8.2, y + 3, 12.2))))                         # petit nœud au sommet
    m.box(7.4, y + 2.9, 11.6, 8.6, y + 4.1, 12.8, o); m.box(7.5, y - .5, 15.2, 8.5, y + .5, 16.3, o).box(7.2, y - .8, 16.1, 8.8, y + .8, 16.9, M("cerise", taches=False), ("x", 45, (8, y, 16.5)))


# ------------------------------------------------------------------ chiffres et lettres (au pixel, épais)

CH = {"2": ("hhhhh", "hhooo", "...oo", "..hoo", ".hoo.", "hoo..", "hhhhh", "obbbb"), "0": (".hhh.", "hhooo", "ho.oo", "ho.oo", "ho.oo", "ho.oo", "hhooo", ".obb."), "7": ("hhhhh", "hoooo", "...oo", "..hoo", "..ho.", ".hoo.", ".ho..", ".ob..")}
L = {"B": ("hh.", "h.o", "ho.", "h.o", "ob."), "O": ("hhh", "h.o", "h.o", "h.o", "obb"), "N": ("h...h", "hh..o", "h.o.o", "h..oo", "o...b"), "E": ("hhh", "h..", "ho.", "h..", "obb"),
     "A": ("hhh", "h.o", "hoo", "h.o", "o.b"), "2": ("hhh", "..o", "hoo", "h..", "obb"), "0": ("hhh", "h.o", "h.o", "h.o", "obb"), "7": ("hhh", "..o", ".h.", ".o.", ".b.")}
OR = {"h": ("or", 4), "o": ("or", 3), "b": ("or", 2)}


def mot(t): return [".".join(L[c][j] for c in t) for j in range(5)]


def coins(m, f):
    """f dessine le coin avant droit ; les trois autres sont ses reflets"""
    n = len(m.els); m.miroir(f)
    for e in m.els[n:]:
        k = dict(e, **{"from": [e["from"][0], e["from"][1], 16 - e["to"][2]], "to": [e["to"][0], e["to"][1], 16 - e["from"][2]]})
        k["faces"] = {{"north": "south", "south": "north"}.get(q, q): dict(v, fx=not v["fx"]) for q, v in e["faces"].items()}
        if "rotation" in e: q = e["rotation"]; k["rotation"] = dict(q, angle=q["angle"] * (1 if q["axis"] == "z" else -1), origin=[q["origin"][0], q["origin"][1], 16 - q["origin"][2]])
        m.els.append(k)


# ------------------------------------------------------------------ décorations

def d_horloge(m):
    o = M("or", taches=False)
    m.box(1, 0, 2.6, 15, 1.4, 14, M("laiton", taches=False)).box(.4, 1.4, 2, 15.6, 2.8, 14.4, o).box(2, 2.8, 3.4, 14, 4, 13.6, M("bronze"))
    def pied(): q = ("y", 45, (14.4, 0, 3)); m.box(12.7, 0, 1.3, 16.1, 2, 4.7, o, q).box(13, 2, 1.6, 15.8, 4.4, 4.4, bandes("or", "laiton", 1, 1, "X"), q)
    m.miroir(pied)
    m.box(3, 4, 4.4, 13, 17, 13, M("nuit"), up=None, down=None, south=cadre("or", NUIT), east=cadre("or", etoiles("nuit", n=9)), west=cadre("or", etoiles("nuit", n=9)))
    m.box(3.4, 4.2, 3.9, 12.6, 17, 4.5, cadre("or", M("noir")), south=None)                       # vitrine du balancier
    m.box(7.65, 8.4, 3.2, 8.35, 16.4, 3.7, M("champ", taches=False), ("z", 9, (8, 16.4, 3.4))).sprite((".hh.", "hhoo", "hoob", ".bb."), 9.1, 7.4, 3.3, .95, .9, OR)
    for x, h in ((4.9, 6.4), (11.1, 8)): m.box(x - .7, h, 3.2, x + .7, h + 3.4, 3.9, M("bronze", taches=False)).box(x - .16, h + 3.4, 3.4, x + .16, 16.8, 3.7, M("champ"))
    def colonne(): m.tour(13.3, 4.6, ((4, 5.2, 1.3, o), (5.2, 15.6, .95, rayures("or", "bronze", 1, 1)), (15.6, 17, 1.3, o)), 8)
    m.miroir(colonne)
    m.box(1.6, 17, 3, 14.4, 18, 13.8, M("laiton", taches=False)).box(1, 18, 2.4, 15, 19.2, 14.2, o)
    m.box(2.2, 19.2, 3.6, 13.8, 27.4, 13.4, M("nuit"), south=cadre("or", NUIT), east=cadre("or", etoiles("nuit", n=9, s=2)), west=cadre("or", etoiles("nuit", n=9, s=2)))
    m.horloge(8, 23.4, 3, 4.6, 2, 1.6)
    def toit():                                                                                      # fronton à deux pans
        m.box(7.4, 29.4, 2.2, 16, 30.9, 14.4, cadre("or", NUIT, faces="up"), ("z", -24, (8, 31, 8)), north=o, south=o, east=o)
        m.box(13.2, 19.2, 2.6, 15, 21, 4.4, M("cerise", taches=False), ("y", 45, (14.1, 20, 3.5)))
    m.miroir(toit)
    m.box(4.4, 27.4, 3.8, 11.6, 29.4, 13.2, M("nuit")); m.box(2.2, 26.8, 3.2, 13.8, 27.8, 13.8, M("bronze", taches=False))
    m.etoile(8, 29.4, 2.9, 2.4, 1.2)


def d_2027(m):
    m.box(-5.8, 0, 4.2, 21.8, 1.2, 12.4, M("laiton", taches=False)).box(-6.2, 1.2, 3.8, 22.2, 3.2, 12.8, etoiles("nuit", n=13), up=M("nuit", d=-.4)).box(-6.5, 3.2, 3.5, 22.5, 4, 13.1, M("or", taches=False), up=cadre("or", M("nuit"), faces="up"))
    for x in (-4.6, 0, 16, 20.6): m.box(x - .6, 1.6, 3.2, x + .6, 2.8, 3.9, M("lueur", taches=False), glow=15)
    for i, (c, a, dy) in enumerate(zip("2027", (5, -4, 4, -6), (0, .5, .1, .4))):
        x = 8 + (1.5 - i) * 6.9; y = 12.6 + dy
        q = CH[c]; W, H = len(q[0]) + 2, len(q) + 2; F = [["."] * W for _ in range(H)]              # contour de nuit, plus large d'un pixel
        for j in range(len(q)):
            for k in range(len(q[0])):
                if q[j][k] != ".":
                    for u in (0, 1, 2):
                        for v in (0, 1, 2): F[j + u][k + v] = "n"
        m.sprite(["".join(l) for l in F], x, y, 8.9, 1.12 * 1.0, 2.6, {"n": ("nuit", 1.6)}, a); m.sprite(q, x, y, 7.6, 1.12 * 1.0, 3.4, OR, a)
    m.noeud(8, 3, 3.2, 1.75, ep=1.1); m.etoile(-4.2, 21.4, 7.8, 2.2, 1, tourne=14).etoile(20.4, 22, 8, 2.2, 1, tourne=-12)
    m.etoile(1.2, 24, 9, 1.3, .7, "champ", -10).etoile(14.6, 24.4, 9, 1.3, .7, "champ", 16)
    for x, z in ((-4.2, 8), (20.4, 8.2)): m.box(x - .2, 4, z - .2, x + .2, 19.6, z + .2, M("champ", d=-1))
    for x, z in ((1.2, 9.2), (14.6, 9.2)): m.box(x - .16, 4, z + 1.6, x + .16, 23.2, z + 2, M("champ", d=-1)); m.box(x - .16, 22.8, z - .2, x + .16, 23.2, z + 2, M("champ", d=-1))


def d_enseigne(m):
    o = M("or", taches=False)
    m.box(-5.6, 2, 14.2, 21.6, 17, 15.6, M("nuit"), north=M("nuit", d=-.6))
    m.box(-6.4, 1.2, 13.8, 22.4, 2.6, 16, GALON_F).box(-6.4, 16.4, 13.8, 22.4, 17.8, 16, GALON_F)
    m.miroir(lambda: m.box(21.2, 2.6, 13.8, 22.6, 16.4, 16, o).box(20.4, .4, 13.2, 22.9, 2.9, 16, M("cerise", taches=False), north=cadre("or", M("cerise"))).box(20.4, 16.1, 13.2, 22.9, 18.6, 16, M("cerise"), north=cadre("or", M("cerise"))))
    m.sprite(mot("BONNE"), 8, 12.6, 14, 1.15, 1, OR, cote=-2.2).sprite(mot("ANNEE"), 8, 5.9, 14, 1.15, 1, OR, cote=-2.2)
    w = len(mot("ANNEE")[0]); m.box(8 + (w / 2 - 17.9) * 1.15, 9, 13.2, 8 + (w / 2 - 16.5) * 1.15, 9.75, 14.2, M("cerise", taches=False))
    for i, x in enumerate((-3.6, .2, 4, 12, 15.8, 19.6)):
        for y in (1.2, 16.4): m.box(x - .6, y + .1, 13, x + .6, y + 1.3, 13.8, M("lueur", taches=False), glow=15)
    m.noeud(8, 18.4, 13.4, 2.8, ep=1.5, pans=False); m.etoile(8, 18.6, 12, 2.2, 1)


def d_tour(m):
    m.tour(8, 8, ((0, .8, 7.4, M("laiton", taches=False)), (.8, 1.6, 7.8, M("or", True, taches=False), M("champ", True))), 12)
    def etage(y, r, n, k=1., dec=0):
        for i in range(n): a = 2 * math.pi * (i / n) + dec; flute(m, 8 + r * math.cos(a), y, 8 + r * math.sin(a), k)
    etage(1.6, 5.6, 9); etage(1.6, 2.4, 3, 1, .5); m.tour(8, 8, ((6.9, 7.3, 6.6, M("verre", True, taches=False)),), 12)
    etage(7.3, 3.7, 6, 1, .3); m.tour(8, 8, ((12.6, 13, 4.6, M("verre", True, taches=False)),), 12)
    etage(13, 1.75, 3, 1, 1.); m.tour(8, 8, ((18.3, 18.7, 2.5, M("verre", True, taches=False)),), 12); flute(m, 8, 18.7, 8, 1.15)
    for i in range(7): m.box(8 + 2.4 * (bruit(i, 1) - .5), 25 + 3 * bruit(i, 2), 8 + 2.4 * (bruit(i, 3) - .5), 8.6 + 2.4 * (bruit(i, 1) - .5), 25.6 + 3 * bruit(i, 2), 8.6 + 2.4 * (bruit(i, 3) - .5), M("champ", d=1))
    m.noeud(8, 2.6, -.2, 1.6, ep=.8)


def d_bouteille(m):
    v = M("vert", True); o = M("or", True, taches=False)
    def verre_v(f, x, y, w, h): return ton("vert", (4 if x == 0 and 1 < y < h - 2 else 3 if x == 1 else 1 if x == w - 1 else 2) - (.8 if y > h * .8 else 0) if f not in ("up", "down") else 2)
    m.tour(8, 8, ((0, 1, 6.6, M("laiton", True, taches=False)), (1, 2, 7, o)), 8)
    m.tour(8, 8, ((2, 14, 4.9, verre_v), (14, 15.4, 4.5, verre_v), (15.4, 16.6, 3.8, verre_v), (16.6, 17.6, 2.9, verre_v), (17.6, 19.6, 2.1, o), (19.6, 20.4, 2.3, M("cerise", True, taches=False)), (20.4, 24.2, 1.9, rayures("or", "bronze", 2, 1)), (24.2, 25.2, 2.3, o), (25.2, 26.2, 1.6, M("champ", True)), (26.2, 28, 2.2, M("champ", True))), 8)
    et = ["i" * 19, "i" + "o" * 17 + "i", "i" * 19] + ["ii" + l + "ii" for l in ("ccc.ccc.ccc.ccc", "..c.c.c...c...c", "ccc.c.c.ccc..c.", "c...c.c.c....c.", "ccc.ccc.ccc..c.")] + ["i" * 19, "i" * 9 + "s" + "i" * 9, "i" * 8 + "sos" + "i" * 8, "i" * 6 + "ooooooo" + "i" * 6, "i" * 7 + "ooooo" + "i" * 7, "i" * 7 + "oo.oo" + "i" * 7, "i" * 6 + "oo...oo" + "i" * 6, "i" * 19, "i" + "o" * 17 + "i", "i" * 19]
    m.box(4.2, 4.4, 2.5, 11.8, 12, 3.4, dessin(et, {"i": ("ivoire", 3), ".": ("ivoire", 3), "o": ("or", 2), "c": ("cerise", 2), "s": ("or", 3)}, M("ivoire", taches=False)), d=2.5, south=None)
    m.box(3.9, 3.6, 2.8, 12.1, 12.8, 3.5, M("or", taches=False), south=None)
    m.noeud(8, 18.4, 5, 3, ep=1.6)
    for i in range(6):                                                                                                                    # glaçons au pied
        a = i * 1.05 + .3; x, z = 8 + 5.7 * math.cos(a), 8 + 5.7 * math.sin(a)
        if z > 4.2: m.box(x - 1.1, 2, z - 1.1, x + 1.1, 4 + .4 * (i % 2), z + 1.1, M("verre"), ("y", 30 * i - 40, (x, 2, z)))
    m.confettis(12, 0, 16, -.5, 3, s=8)


def nappe(f, x, y, w, h):
    """nappe ivoire à plis, frise d'or en bas"""
    if f in ("up", "down"): return ton("ivoire", niveau_nappe(x, y, w, h))
    if y >= h - 2: return ton("or", 3 if y == h - 2 else 2)
    if y == h - 3: return ton("ivoire", 1)
    return ton("ivoire", {0: 3.4, 1: 3, 2: 2.3, 3: 3}[x % 4] - (.4 if y > h * .6 else 0))


def niveau_nappe(x, y, w, h): return 3 + (1 if x == 0 or y == 0 else 0) - (.8 if (x == w - 1 or y == h - 1) else 0)


def gateau(m, x, z, y):
    C = lambda r, c: lambda f, a, b, w, h: ton(c, 3 + (a % 4 == 1) * 1) if b == 0 or (b == 1 and a % 3 != 1) or (b == 2 and a % 4 == 2) else ton(r, 2 + (a == 0) * .7 - (b == h - 1) * .8)
    o = M("or", True, taches=False); cr = M("creme", True, d=.5)
    m.tour(x, z, ((y, y + .6, 4.6, o), (y + .6, y + 4.6, 3.9, C("cerise", "creme"), cr), (y + 4.6, y + 8, 2.8, C("creme", "cerise"), M("cerise", True)), (y + 8, y + 10.8, 1.8, C("cerise", "creme"), cr)), 8)
    for i in range(8): a = math.pi / 4 * i + .39; m.box(x + 3.2 * math.cos(a) - .5, y + 4.6, z + 3.2 * math.sin(a) - .5, x + 3.2 * math.cos(a) + .5, y + 5.5, z + 3.2 * math.sin(a) + .5, M("or" if i % 2 else "cerise", taches=False))
    for i in range(4): a = math.pi / 2 * i + .78; X, Z = x + 2.2 * math.cos(a), z + 2.2 * math.sin(a); m.box(X - .25, y + 8, Z - .25, X + .25, y + 9.6, Z + .25, M("ciel")).box(X - .25, y + 9.6, Z - .25, X + .25, y + 10.3, Z + .25, M("lueur"), glow=15)
    m.etoile(x, y + 12.9, z, 2.2, .9)


def d_buffet(m):
    m.box(-5.4, 0, 1.4, 21.4, 1.6, 14.6, M("bois", d=-1)).box(-5.8, 1.6, 1, 21.8, 13, 15, nappe, up=None, down=None).box(-6.4, 13, .4, 22.4, 14, 15.6, M("ivoire", taches=False))
    m.miroir(lambda: m.box(10.2, 6.6, .3, 16.6, 12.2, .9, M("cerise", d=-.2), ("z", 45, (13.4, 12.2, .6)), south=None) if False else None)
    for x in (-1.9, 8, 17.9):                                                                                                             # drapé cerise et nœuds
        for k in range(-4, 5): q = 3.4 * (1 - (k / 4.6) ** 2); m.box(x + k * 1.12 - .58, 12.9 - q, .4 - .02 * (k % 2), x + k * 1.12 + .58, 13, 1.1, M("cerise", True, d=.3 - .35 * (k % 2), taches=False), south=None)
    for x in (2.8, 13.2): m.noeud(x, 11.8, .1, 1.5, "or", ep=.9, coeur="cerise")
    gateau(m, 8, 8, 14)
    m.tour(-1.6, 7.6, ((14, 14.5, 4, M("fer", True, taches=False)), (14.5, 14.9, 4.3, M("verre", True, taches=False))), 8)
    for i in range(5): a = i * 1.256 + .4; flute(m, -1.6 + 2.7 * math.cos(a), 14.9, 7.6 + 2.7 * math.sin(a), .95)
    o = M("or", True, taches=False)
    m.tour(17.6, 7.6, ((14, 14.7, 2.6, o), (14.7, 18.4, 3.1, rayures("or", "bronze", 2, 1)), (18.4, 19.2, 3.5, o, M("verre", True, d=-1))), 8)
    bouteille(m, 17.4, 16, 8.2, 1.5, 10.5, rot=("z", -16, (17.4, 16, 8)))
    for x, z, a in ((15.7, 6.4, 20), (18.8, 6, -30), (19.6, 9, 50)): m.box(x - .9, 18.4, z - .9, x + .9, 20.1, z + .9, M("verre"), ("y", a, (x, 18, z)))
    for i, (x, z) in enumerate(((3, 2.6), (12.6, 2.8), (13.4, 12.8), (2.4, 13))): m.tour(x, z, ((14, 14.35, 1.7, M("ivoire", True, taches=False)),), 8); [m.box(x + u - .55, 14.35, z + v - .55, x + u + .55, 15.4, z + v + .55, M(("choco", "rose", "vert")[(i + j) % 3], taches=False)) for j, (u, v) in enumerate(((-.7, -.4), (.7, -.5), (0, .7)))]


def d_ballons(m):
    paquet(m, 8, 0, 8, 7, 5.4, 7, etoiles("nuit", n=9), "or", 0, 1.6)
    B = ((8, 24.6, 8, 4.2, "or"), (1.8, 20.4, 7, 3.6, "nuit"), (14.4, 20.8, 7.4, 3.7, "cerise"), (6, 15.8, 3.2, 3.1, "cerise"), (11.6, 14.6, 12.2, 3.1, "champ"), (10.6, 15.2, 3.6, 2.5, "ivoire"), (4.2, 14.8, 12, 2.7, "or"))
    for x, y, z, r, c in B: m.ballon(x, y, z, r, c, (8, 6.4, 8))


def d_cadeaux(m):
    paquet(m, 4.6, 0, 9.6, 9.6, 8.4, 9.6, etoiles("nuit", n=12, s=5), "or", 0)
    paquet(m, 12.8, 0, 4.4, 6.4, 5.4, 6.4, rayures("cerise", "ivoire", 2), "or", 24)
    paquet(m, 4.4, 8.6 + .9, 9.8, 6, 5, 6, pois("ivoire", "cerise", 3), "cerise", -20) if False else paquet(m, 13, 0, 12.2, 5.4, 10.4, 5.4, cadre("or", M("cerise")), "ivoire", -8)
    paquet(m, 4.4, 0, 2, 4.4, 3.4, 4.4, pois("ciel", "ivoire", 2), "cerise", -28)
    m.fusee = None; fusee(m, 14.6, 10.4, 12.4, .01, .01, M("or")) if False else None
    m.confettis(14, -1, 17, -2.4, 1.6, s=14)


def d_canon(m):
    o = M("or", taches=False)
    m.box(4.8, 2, 3, 11.2, 4, 14.6, planches("bois", 3)).box(4.2, 1.2, 12.6, 11.8, 3, 15.4, planches("bois", 3, 2)).box(6.2, .2, 13, 9.8, 1.4, 16.4, M("fer", taches=False))
    m.miroir(lambda: m.box(11, 2.6, 4, 12.2, 8.6, 11.4, cadre("or", M("bois", d=.4))))
    def roue():                                                                                                   # roue à rayons
        x, y, z = 13.6, 4.75, 6.6; m.anneau(x, y, z, 3.9, 1.1, .8, planches("bois_c", 3), 12, "x"); m.anneau(x, y, z, 4.55, .35, .95, o, 12, "x")
        for i in range(4): m.box(x - .45, y - 3.6, z - .45, x + .45, y + 3.6, z + .45, M("bois_c", taches=False), ("x", 45 * i, (x, y, z)))
        m.box(x - .9, y - 1.2, z - 1.2, x + 1.2, y + 1.2, z + 1.2, o).box(x + 1.1, y - .6, z - .6, x + 1.6, y + .6, z + .6, M("cerise", taches=False), ("x", 45, (x, y, z)))
    m.miroir(roue)
    r = ("x", 26, (8, 8, 8))
    def fut(a, z0, z1, mat, k=.62):                                                                                # fût : section à huit pans (trois pavés)
        for i, (w, h) in enumerate(((a, a * k * .72), (a * k * .72, a), (a * .8, a * .8))): m.box(8 - w, 8.4 - h, z0 + .03 * i, 8 + w, 8.4 + h, z1 - .03 * i, mat, r)
    fut(3.3, 3, 14, etoiles("nuit", n=10)); fut(3.7, 12.2, 14.8, o); fut(2.6, 14.8, 16, M("bronze", taches=False)); fut(1.2, 16, 17.4, o); fut(3.75, 7.6, 9, o); fut(3.5, .6, 3, M("bronze", taches=False)); fut(4.2, -1.2, .8, o)
    m.box(5.6, 6, -1.4, 10.4, 10.8, -1.15, M("noir", d=-1, taches=False), r)
    m.box(7.6, 12, 12.6, 8.4, 14, 13.4, M("ivoire"), r).box(7.5, 14, 12.5, 8.5, 15, 13.5, M("lueur"), r, glow=15)
    C = ("or", "cerise", "ivoire", "ciel", "rose", "champ")
    for i in range(30):                                                                                             # gerbe de confettis
        t = .8 + 10 * bruit(i, 1, 4) ** .8; e = .8 + t * .42; x, y, z = 8 + 2 * e * (bruit(i, 2, 4) - .5), 11.4 + t * .95 + 1.6 * e * (bruit(i, 3, 4) - .5), -1.6 - t * .38; k = .4 + .35 * bruit(i, 5, 4)
        m.box(x - k, y - k, z - .12, x + k, y + k * (.4 if i % 3 else 1), z + .12, M(C[i % 6], d=.5, taches=False), ("xyz"[i % 3], 160 * (bruit(i, 6, 4) - .5), (x, y, z)))
    for x, y, z, a in ((4.6, 18.6, -3.6, 18), (11.6, 20.6, -4.4, -14)): m.etoile(x, y, z, 1.4, .5, tourne=a)


def d_caisse(m):
    P = planches("bois_c", 3); o = M("fer", taches=False)
    m.box(.6, 0, 2.2, 15.4, 1, 13.8, planches("bois", 3)).box(1, 1, 2.6, 15, 10, 13.4, P, up=M("bois", d=-1.5, taches=False))
    for y in (1.2, 8.2): m.box(.4, y, 2, 15.6, y + 1.8, 14, planches("bois", 2), up=M("bois"), down=M("bois"))
    coins(m, lambda: m.box(13.6, 0, 1.6, 16, 10.6, 4, M("bois", taches=False)).box(13.4, 0, 1.4, 16.2, 2.2, 4.2, o).box(13.4, 8.4, 1.4, 16.2, 10.8, 4.2, o))
    m.box(4.6, 2.6, 1.5, 11.4, 8.6, 2.7, cadre("or", M("nuit")), south=None).etoile(8, 5.6, 1.4, 2.4, .6)
    m.box(2, 9.6, 3.6, 14, 10.7, 12.4, lambda f, x, y, w, h: ton("paille", 2 + (1 if (x * 2 + y) % 3 == 0 else -.8 if (x + y * 2) % 5 == 0 else 0)))
    m.miroir(lambda: m.box(15.9, 4.4, 5.6, 16.8, 5.4, 10.4, M("paille", taches=False)).box(15.4, 5.2, 5.2, 16.9, 7.4, 6.2, M("paille", taches=False)).box(15.4, 5.2, 9.8, 16.9, 7.4, 10.8, M("paille", taches=False)))
    S = ((4.4, 5.4, 17, rayures("cerise", "ivoire", 2), "cerise", 9), (8.2, 6, 20, etoiles("nuit", n=6), "or", -2), (11.8, 5.2, 16.5, rayures("or", "nuit", 2), "nuit", -10), (5.4, 10.4, 19, pois("ciel", "ivoire", 2), "cerise", 5), (10.8, 10.6, 18.5, cadre("or", M("cerise")), "or", -7))
    for x, z, h, c, n_, a in S: fusee(m, x, 8, z, 1.45, h - 4, c, n_, 0, ("z", a, (x, 8, z)))
    for x, z, a, c in ((2.4, 3.6, 24, "cerise"), (13.8, 9, -24, "ciel")): m.box(x - .2, 9, z - .2, x + .2, 17, z + .2, M("fer"), ("z", a, (x, 9, z))).box(x - .6, 15, z - .6, x + .6, 19, z + .6, M(c, taches=False), ("z", a, (x, 9, z))).box(x - .3, 19, z - .3, x + .3, 20, z + .3, M("lueur"), ("z", a, (x, 9, z)), glow=15)
    m.confettis(9, 0, 16, -.8, 1.2, s=21)


def d_fusee(m):
    o = M("or", True, taches=False)
    m.tour(8, 8, ((0, 1.2, 7, M("laiton", True, taches=False)), (1.2, 2.2, 6.4, etoiles("nuit", n=8), M("nuit", True, d=-.4)), (2.2, 2.8, 5, o)), 8)
    for i in range(8): a = math.pi / 4 * i + .2; x, z, k = 8 + 4.7 * math.cos(a), 8 + 4.7 * math.sin(a), 1.2 + .7 * bruit(i, 9); m.box(x - k, 2, z - k, x + k, 2 + 1.7 * k, z + k, M("ivoire", d=-.4), ("y", 37 * i, (x, 2, z)))      # fumée
    m.tour(8, 8, ((3, 4.4, 2, M("fer", True, taches=False)), (4.4, 5.4, 2.8, M("fer", True, taches=False)), (5.4, 6.4, 3.5, o), (6.4, 10, 3.9, M("nuit", True)), (10, 11, 4.2, o), (11, 18.4, 4, etoiles("nuit", n=6, s=2)), (18.4, 19.6, 4.2, o), (19.6, 21.4, 3.7, M("cerise", True)), (21.4, 23.2, 3.1, M("cerise", True)), (23.2, 24.8, 2.3, M("cerise", True)), (24.8, 26.2, 1.5, M("cerise", True)), (26.2, 27.2, 1, o)), 8)
    m.box(7.6, 27, 7.6, 8.4, 29.4, 8.4, M("or", taches=False)).box(7.2, 28.6, 7.2, 8.8, 29.9, 8.8, M("lueur"), glow=15)
    F = M("cerise", taches=False)
    m.quart(lambda: m.box(7.3, 5.6, .6, 8.7, 10.4, 4.6, F).box(7.3, 3.4, -.4, 8.7, 8, 2, F).box(7.25, 2.2, -.8, 8.75, 4, 1.2, M("or", taches=False)).box(7.3, 9.8, 2.2, 8.7, 13, 4.4, F))
    m.box(6, 2.3, 6, 10, 4, 10, M("lueur", taches=False), glow=15)
    m.horloge(8, 14.8, 3.5, 2.7, 2.4, 1.1)


def d_boule(m):
    o = M("or", True, taches=False)
    m.tour(8, 8, ((15, 16, 2.8, o), (14.4, 15, 1.8, M("bronze", True, taches=False)), (11.6, 12.6, 1.5, o)), 8)
    for y, a in ((13.9, 0), (13.2, 90), (12.5, 0)): m.box(7.4, y - .5, 7.75, 8.6, y + .6, 8.25, M("or", taches=False), ("y", a, (8, y, 8)) if a else None)
    n = len(m.els); m.boule(8, 6.1, 8, 5.7, A.facettes, 7, cotes=8)
    for e in m.els[n:]: e["light_emission"] = 7
    for x, y, z, r in ((12.6, 10, 3.2, 1.2), (2.8, 3.6, 3.4, 1.), (13.4, 2.8, 5, .8)): m.sprite(("..s..", "..s..", "sslss", "..s..", "..s.."), x, y, z, r * .6, .25, {"s": ("lueur", 3), "l": ("lueur", 4)}, glow=15)


def d_lanterne(m):
    o = M("or", taches=False)
    m.box(7.4, 14.8, 7.4, 8.6, 16, 8.6, o).anneau(8, 14, 8, 1, .5, .3, o, 8)
    m.tour(8, 8, ((12.2, 13.2, 1.5, M("bronze", True, taches=False)), (11.4, 12.2, 3, M("nuit", True)), (10.6, 11.4, 4.4, M("nuit", True)), (9.8, 10.6, 5.4, M("or", True, taches=False))), 8)
    m.box(4.6, 3, 4.6, 11.4, 9.8, 11.4, cadre("or", M("nuit", d=-.6))).box(5.2, 3.6, 5.2, 10.8, 9.2, 10.8, M("lueur"), glow=15)
    m.quart(lambda: m.etoile(8, 6.4, 4.4, 2.6, .5, "lueur", glow=15))
    coins(m, lambda: m.box(10.8, 2.4, 3.6, 12.4, 10, 5.2, o).box(11, 9.6, 3.4, 12.6, 11.6, 5, M("cerise", taches=False), ("y", 45, (11.6, 10, 4.4))))
    m.tour(8, 8, ((1.8, 3, 5.2, M("or", True, taches=False)), (1, 1.8, 3.6, M("nuit", True))), 8)
    m.box(7.5, .2, 7.5, 8.5, 1.2, 8.5, M("cerise", taches=False))


def d_guirlande(m):
    pt = lambda t: (-5.6 + 27.2 * t, 12.6 - 5.4 * (1 - (2 * t - 1) ** 2))
    N = 12
    for i in range(N):                                                                                               # corde torsadée
        (x, y), (X, Y) = pt(i / N), pt((i + 1) / N); l = math.hypot(X - x, Y - y); a = math.degrees(math.atan2(Y - y, X - x))
        m.box(x - .1, y - .55, 14.5 - .01 * (i % 2), x + l + .1, y + .55, 15.6, bandes("or", "bronze", 1, 1, "X"), ("z", a, (x, y, 15)))
        mx, my = (x + X) / 2, (y + Y) / 2
        for k, (dx, r_) in enumerate(((-.8, 35), (.8, -40))): m.box(mx + dx - .35, my - 2, 14.3 - .05 * k, mx + dx + .35, my - .2, 15, M("vert", taches=False), ("z", r_, (mx + dx, my, 15)))
    for k, t in enumerate((.12, .27, .42, .58, .73, .88)):
        x, y = pt(t); m.box(x - .12, y - 2, 14.7, x + .12, y, 14.95, M("champ"))
        if k % 2 == 0: m.etoile(x, y - 3.9, 14.4, 2.2, 1)
        else: m.ballon(x, y - 3.4, 13.8, 1.75, ("cerise", "nuit", "cerise")[k // 2]) if False else m.tour(x, 13.8, ((y - 5, y - 4.2, 1, M(("cerise", "ciel", "cerise")[k // 2], True, taches=False)), (y - 4.2, y - 2.6, 1.6, M(("cerise", "ciel", "cerise")[k // 2], True, taches=False)), (y - 2.6, y - 1.9, 1, M("or", True, taches=False))), 8)
    for t in (.04, .195, .345, .5, .655, .805, .96): x, y = pt(t); m.box(x - .5, y - 1.3, 13.6, x + .5, y - .2, 14.6, M("lueur", taches=False), glow=15)
    m.miroir(lambda: m.noeud(20.1, 13, 14, 2, ep=1.4))


def d_sablier(m):
    o = M("or", True, taches=False)
    for y in (0, 22): m.tour(8, 8, ((y, y + 1, 6.6, M("laiton", True, taches=False)), (y + 1, y + 2.4, 7, etoiles("nuit", n=9, s=y), M("nuit", True)), (y + 2.4, y + 3.2, 6.2, o)), 8)
    def col():
        x, z = 12.5, 3.5; m.tour(x, z, ((3.2, 4.4, 1.2, o), (4.4, 11.4, .85, rayures("or", "bronze", 1)), (11.4, 13.6, 1.3, M("cerise", True, taches=False)), (13.6, 20.8, .85, rayures("or", "bronze", 1)), (20.8, 22, 1.2, o)), 8)
    coins(m, col)
    S = M("sable", True)
    m.tour(8, 8, ((3.2, 5.4, 3.2, S), (5.4, 6.8, 2.4, S), (6.8, 8, 1.4, S), (8, 15.8, .3, M("sable", taches=False)), (14.4, 15.8, 1.4, S), (15.8, 17.6, 2.6, S), (17.6, 18.8, 3.2, S)), 8)
    V = lambda f, x, y, w, h: A.RAMPES["verre"][4] if x == 0 and y % 5 < 3 else A.RAMPES["verre"][3 if y == 0 else 1] if y in (0, h - 1) else None
    m.tour(8, 8, ((3.2, 8.6, 3.9, V), (8.6, 10.6, 2.8, V), (10.6, 11.8, 1.6, M("verre", True, taches=False)), (11.8, 13.4, 1.1, o), (13.4, 14.6, 1.6, M("verre", True, taches=False)), (14.6, 16.6, 2.8, V), (16.6, 22, 3.9, V)), 8, haut=False, bas=False)
    m.etoile(8, 27.3, 8, 2.5, 1.3); m.noeud(8, 2.9, .5, 1.7, ep=.9)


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
    o = M("or", True, taches=False); m.d = 2
    R = lambda k: lambda f, x, y, w, h: ton("cerise" if ((x - w // 2 - y - k + 60) // 4) % 2 else "ivoire", 2.7 if y < h - 1 else 1.6)
    P = [(11.7, 12.5, 4.7, o), (12.5, 13.1, 4.2, M("bronze", True, taches=False))]
    for i in range(8): P.append((13.1 + i * 1.25, 14.35 + i * 1.25, 3.95 - i * .42, R(round(i * 2.5))))
    m.tour(8, 8, P, 8)
    for i in range(12):                                                                        # collerette
        a = 30 * i; m.box(7.2, 11.5, 2.8, 8.8, 13, 3.5, M("or" if i % 2 else "champ", taches=False), ("y", a, (8, 12, 8)))
    m.boule(8, 24.2, 8, 1.9, M("or", True), 4); m.etoile(8, 16.2, 4.2, 2.3, .8)
    m.miroir(lambda: m.box(12.1, 4.2, 7.8, 12.5, 12, 8.2, M("ivoire"), d=1))
    m.box(3.6, 3.7, 7.8, 12.4, 4.1, 8.2, M("ivoire"), d=1)


def plume(m, x, y, z, h, r, a, axe="z", w=1.5):
    """plume d'autruche : hampe claire, barbes, bout arrondi"""
    def f(face, u, v, W, H):
        c = (W - 1) / 2; q = abs(u - c)
        if (v == 0 and q > c - 2) or (v == 1 and q > c - 1) or (v > H * .62 and q > c - 1) or (v > H * .82 and q > c - 2) or (q > c - 1 and v % 5 == 4): return None
        return ton(r, (3.6 if v < H * .7 else 2.6) if q < .6 else 2.5 + .8 * (v < H * .25) - ((v + int(q)) % 4 == 3) * .9 - (v > H * .7) * .8)
    o = (x, y, z); m.box(x - w, y, z - .12, x + w, y + h, z + .12, f, (axe, a, o), d=2, faces="north south") if axe == "z" else m.box(x - .12, y, z - w, x + .12, y + h, z + w, f, (axe, a, o), d=2, faces="east west")


def t_haut(m):
    o = M("or", True, taches=False); N_ = M("nuit", True); m.d = 2
    m.tour(8, 8, ((12, 12.7, 6.6, N_, M("nuit", True, d=-.3)), (12.15, 12.5, 6.85, o)), 12, d=1)
    m.tour(8, 8, ((12.7, 15.2, 4.35, M("cerise", True)), (15.2, 15.7, 4.5, o), (15.7, 18.4, 4.3, etoiles("nuit", n=13)), (18.4, 20.8, 4.5, etoiles("nuit", n=13, s=3)), (20.8, 21.4, 4.8, o, N_)), 8)
    m.miroir(lambda: m.box(13, 12.3, 4, 14.8, 13.1, 12, M("nuit"), ("z", 24, (13, 12.4, 8)), d=1))
    m.horloge(8, 15.6, 3.2, 2.5, 2.6, .9)
    for a, h, r in ((-32, 9, "cerise"), (-18, 11, "ivoire"), (-46, 7.5, "or")): plume(m, 11.6, 14, 7.4 + a * .02, h, r, a)
    m.box(11.6, 13.4, 5.6, 12.6, 15, 8.4, o)


def t_lunettes(m):
    q = [".".join(CH[c][j] for c in "2027") for j in range(8)]; q = [l for i, l in enumerate(q)]
    W, H = len(q[0]) + 2, len(q) + 2; F = [["."] * W for _ in range(H)]
    for j, l in enumerate(q):
        for k, c in enumerate(l):
            if c != ".":
                for u in (0, 1, 2):
                    for v in (0, 1, 2): F[j + u][k + v] = "n"
    for k0 in (7, 8, 9, 10, 11): pass
    m.sprite(["".join(l) for l in F], 8, 8.4, 3.2, .5, .5, {"n": ("nuit", 1.8)}).sprite(q, 8, 8.4, 2.8, .5, .7, OR)
    m.miroir(lambda: (m.box(12.2, 8, 2.9, 13.3, 9, 3.8, M("or", taches=False)), m.box(12.5, 8.1, 3.6, 12.9, 8.8, 10.2, M("or", taches=False)), m.box(12.5, 6.6, 9.6, 12.9, 8.2, 10.2, M("or", taches=False)), m.etoile(13.2, 11, 2.8, 1.5, .5, "cerise", -12)))


def t_couronne(m):
    o = M("or", True, taches=False); m.d = 2; n = 12; r = 5.15; w = r * math.tan(math.pi / n)
    for i in range(n):
        a = ("y", 30 * i, (8, 12, 8)); haut = i % 2 == 0; h = (17.6 if i == 0 else 16.6) if haut else 14.6
        b = lambda *q, **k: m.box(*q, rot=a, **k)
        b(8 - w - .05, 11.2, 8 - r - .5, 8 + w + .05, 13.6, 8 - r + .5, cadre("or", M("cerise" if haut else "nuit"), faces="north") if i else o)
        b(8 - w - .1, 11, 8 - r - .75, 8 + w + .1, 11.7, 8 - r + .6, o); b(8 - w - .1, 13.2, 8 - r - .7, 8 + w + .1, 13.9, 8 - r + .6, o)
        b(8 - w * .72, 13.9, 8 - r - .35, 8 + w * .72, h - 1.4, 8 - r + .35, o); b(8 - w * .4, h - 1.4, 8 - r - .3, 8 + w * .4, h, 8 - r + .3, o)
        if haut: b(8 - .6, h, 8 - r - .6, 8 + .6, h + 1.2, 8 - r + .6, M("cerise", taches=False, d=.4))
        else: b(8 - .4, h, 8 - r - .4, 8 + .4, h + .8, 8 - r + .4, M("ivoire", taches=False))
    m.tour(8, 8, ((12, 14.4, 4.4, M("cerise", True)), (14.4, 15.6, 3.2, M("cerise", True))), 8)
    m.horloge(8, 14.2, 1.9, 2.3, 2.6, .9); m.etoile(8, 18.3, 2.5, 1.5, .8)


def t_serre(m):
    N_ = M("nuit", taches=False); o = M("or", taches=False)
    m.box(3.5, 12, 7.1, 12.5, 12.8, 8.9, etoiles("nuit"), d=2); m.miroir(lambda: m.box(12.1, 6.4, 7.1, 12.9, 12.5, 8.9, N_, d=2).box(12, 5.8, 6.9, 13, 6.8, 9.1, o))
    def ressort():
        for i in range(6): m.box(10 + i * .32, 12.8 + i * .82, 7.4 - .25 * (i % 2), 11.4 + i * .32, 13.2 + i * .82, 8.6 + .25 * (i % 2), M("or" if i % 2 else "bronze", taches=False), ("z", -20 + 34 * (i % 2), (10.7 + i * .32, 13 + i * .82, 8)))
        m.etoile(13.6, 20.4, 8, 3.1, 1.3, tourne=-14); m.etoile(13.6, 20.3, 7.2, 1.3, .5, "cerise", -14)
    m.miroir(ressort)
    m.noeud(8, 13.4, 6.7, 2, ep=1.1)
    for x in (5.2, 10.8): m.box(x - .4, 12.7, 6.8, x + .4, 13.4, 7.6, M("lueur", taches=False), ("y", 45, (x, 13, 7.2)), glow=12)


MASQUE = ("....ooo.........ooo....", "..oonnnoo.....oonnnoo..", ".onnnnnnnoo.oonnnnnnno.", "onnhhnnnnnnonnnnnnhhnno", "onn.....nnnnnnn.....nno", "on.......nncnn.......no", "onh.....nnncnnn.....hno", ".onhnnnnnnncnnnnnnnhno.", ".oonnnnnnooooonnnnnnoo.", "...oonnoo.....oonnoo...", ".....oo.........oo.....")


def t_masque(m):
    m.sprite(MASQUE, 8, 7.8, 3.5, .42, .5, {"o": ("or", 3), "n": ("nuit", 2), "h": ("ciel", 3), "c": ("cerise", 2)})
    m.sprite(("..o..", ".ooo.", "ooooo", "..o.."), 8, 9.6, 2.9, .42, .5, {"o": ("or", 4)}); m.box(7.4, 5.9, 2.5, 8.6, 8, 3.3, M("nuit", taches=False), d=2)
    m.miroir(lambda: (m.box(12.3, 7.6, 3.2, 12.8, 8.6, 12.6, M("or", taches=False)), m.sprite((".h.", "hoh", ".h."), 11.2, 10.3, 3.1, .42, .5, {"h": ("lueur", 4), "o": ("cerise", 3)})))
    m.box(3.2, 7.6, 12.2, 12.8, 8.6, 12.7, M("or", taches=False))
    for a, h, r in ((-62, 7, "or"), (-44, 9, "cerise"), (-26, 10.5, "ivoire"), (-8, 9.4, "cerise"), (10, 7.6, "or")): plume(m, 11.6, 9.8, 3.6 + a * .004, h, r, a, w=1.25)
    m.box(10.8, 9, 2.6, 12.4, 10.6, 3.3, M("cerise", taches=False), ("z", 45, (11.6, 9.8, 3)))


def c_noeud(m):
    """devant = nord, centre 8 8 8"""
    m.d = 2; m.noeud(8, 8, 8, 4.2, pans=False, ep=1.7)
    m.miroir(lambda: m.box(12.3, 5.7, 6.95, 13.6, 10.3, 9.05, cadre("or", M("cerise"))))
    m.sprite((".h.", "hoh", ".h."), 8, 8, 6.6, .55, .4, {"h": ("or", 4), "o": ("cerise", 3)})


def c_ballons(m):
    """tenus dans le dos : les ficelles partent de 8 -8 8"""
    for x, y, z, r, c in ((8, 25, 8, 4.8, "or"), (1.2, 18, 9.4, 4, "nuit"), (15, 18.6, 9, 4.1, "cerise"), (8.8, 14, 13, 3.5, "champ")): m.ballon(x, y, z, r, c, (8, -8, 8))
    m.noeud(8, -7, 7.4, 1.8, ep=1)


TETES = {"chapeau_fete": t_chapeau, "haut_de_forme": t_haut, "lunettes_2027": t_lunettes, "couronne_minuit": t_couronne, "serre_tete": t_serre, "masque_bal": t_masque}
CORPS = {"noeud_papillon": c_noeud, "ballons": c_ballons}


def _m(f, *a):
    m = A.Modele(); f(m, *a); return m


def _java(m, tid, els=None):
    return {"credit": "ZenithSMP", "textures": {"0": tid, "particle": tid}, "elements": els or m.elements()}


def decorations():
    """même format que furn_achats.furniture()"""
    import models3d
    out = {}
    for fid, (f, nom, x) in DECOS.items():
        m = _m(f); j = _java(m, f"zenith:item/furniture/{fid}"); j["display"] = models3d.block_display(j)
        info = {"name": nom, "category": "nouvelan", "solid": True, "light": x.get("light", 0), "seat": 0, "scale": 1, "offset": [0, 0, 0], "cells": x.get("cells", []), "seats": [], "mount": x.get("mount", "floor")}
        if "light_at" in x: info["light_at"] = x["light_at"]
        out[fid] = (m.atlas()[0], None, j, info)
    return out


def crate():
    """-> (texture, {"": plein, "_base", "_lid", "_inner"}, charnière) comme crates_mcmobs.crate ; une seule planche pour les trois pièces"""
    m = A.Modele(); c = [0]
    for f in (box_socle, box_couvercle, box_dedans): f(m); c.append(len(m.els))
    E = m.elements(); s, l, i = (E[c[k]:c[k + 1]] for k in range(3)); J = lambda els: _java(m, "zenith:item/crate/nouvelan", els)
    return m.atlas()[0], {"": J(s + l), "_base": J(s), "_lid": J(l), "_inner": J(i)}, (0., HB, ZH)


def key():
    m = _m(cle); j = _java(m, "zenith:item/key/nouvelan")
    G = {"rotation": [0, 0, -180], "translation": [.25, -3.75, -1], "scale": [.7, .7, .7]}; F = {"rotation": [-17, 0, -180], "translation": [.25, -2, 2]}
    j["display"] = {"thirdperson_righthand": G, "thirdperson_lefthand": G, "firstperson_righthand": F, "firstperson_lefthand": F, "ground": {"rotation": [-35, 0, -180], "translation": [0, 5.25, 10.75], "scale": [.4] * 3},
                    "gui": {"rotation": [-157, 43, 7], "translation": [.25, -4.5, 0]}, "fixed": {"rotation": [90, -45, -90], "translation": [6, -8.75, 0], "scale": [2, 2, 2]}}
    return m.atlas()[0], j


def accessoires(pack, wj):
    """modèles portés : zenith:an_<id>"""
    a = f"{pack}/assets/zenith"; os.makedirs(f"{a}/textures/item", exist_ok=True)
    if os.path.exists(f"{a}/textures/item/nouvelan.png"): os.remove(f"{a}/textures/item/nouvelan.png")       # ancienne planche commune
    for nom, f in {**TETES, **CORPS}.items():
        m = _m(f); m.atlas()[0].save(f"{a}/textures/item/an_{nom}.png"); j = _java(m, f"zenith:item/an_{nom}"); els = j["elements"]
        lo, hi = ([min(e[k][i] for e in els for k in ("from", "to")) for i in range(3)], [max(e[k][i] for e in els for k in ("from", "to")) for i in range(3)])
        s = 13.5 / max(hi[0] - lo[0], hi[1] - lo[1]); c = [(lo[i] + hi[i]) / 2 - 8 for i in range(3)]
        j["display"] = {"gui": {"rotation": [12, 200, 0], "translation": [round(c[0] * s * .9, 2), round(-c[1] * s, 2), 0], "scale": [round(s, 3)] * 3}}
        g = .5 * min(1, 15 / max(hi[i] - lo[i] for i in range(3)))         # tirage de la box et objet au sol
        j["display"]["fixed"] = {"translation": [round(-v * g, 2) for v in c], "scale": [round(g, 3)] * 3}
        j["display"]["ground"] = {"translation": [0, 3, 0], "scale": [.3] * 3}
        d = {"type": "minecraft:model", "model": f"zenith:item/an_{nom}"}
        if nom in TETES: j["display"]["head"] = {"rotation": [0, 0, -9 if nom == "chapeau_fete" else 0], "scale": [1.6, 1.6, 1.6]}
        else:
            for e in els:
                for v in e["faces"].values(): v["tintindex"] = 0
            d["tints"] = [{"type": "minecraft:constant", "value": TEINTE[0] << 16 | TEINTE[1] << 8 | TEINTE[2]}]
        wj(f"{a}/models/item/an_{nom}.json", j); wj(f"{a}/items/an_{nom}.json", {"model": d})


def icone_cle():
    t, j = key(); return A.rendu(A.quads(j["elements"], t), taille=512, marge=16, gui=j["display"]["gui"]["rotation"])


def icones():
    """images de la box (menus, Bedrock, boutique)"""
    t, p, _ = crate(); Q = A.quads(p[""]["elements"], t)
    A.rendu(Q, yaw=32, pitch=24, taille=504, marge=8).save(f"{os.path.dirname(os.path.abspath(__file__))}/src/icons/crate_nouvelan.png")
    A.rendu(Q, yaw=32, pitch=24, taille=256, marge=4).save(f"{os.path.dirname(os.path.abspath(__file__))}/src/shop/3d/coffre_nouvelan.png")


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "icones": icones(); sys.exit()
    d = sys.argv[1]
    def v(f, *a, **k): return A.voir(_m(f), yaw=28, pitch=20, taille=640, **k)
    A.planche([(v(lambda m: (box_socle(m), box_couvercle(m))), "Box"), (A.voir(_m(lambda m: (box_socle(m), box_couvercle(m))), yaw=-150, pitch=35, taille=640), "dos"), (v(lambda m: (box_socle(m), box_dedans(m))), "ouverte"), (A.voir(_m(cle), yaw=68, pitch=14, taille=640), "clé")], d + "/box.png", 2, 680)
    def tete(m): m.box(4, 4, 4, 12, 12, 12, M("peau", taches=False), north=dessin(("bbbbbbbb", "bbbbbbbb", "bpppppbb", "pppppppp", "pwnppnwp", "pppppppp", "pppmmppp", "pppppppp"), {"b": ("choco", 1), "p": ("peau", 3), "w": ("ivoire", 4), "n": ("nuit", 1), "m": ("peau", 1)}), up=M("choco"), south=M("choco"))
    A.planche([(A.voir(_m(lambda m: (tete(m), f(m)) if n in TETES else f(m)), yaw=28, pitch=14, taille=440), n) for n, f in {**TETES, **CORPS}.items()], d + "/porter.png", 4, 450)
    L_ = []
    for k, (f, n, x) in DECOS.items():
        m = _m(f); L_.append((A.voir(m, yaw=28, pitch=-8 if x.get("mount") == "ceiling" else 8 if x.get("mount") == "wall" else 20, taille=440), f"{n} ({len(m.els)})"))
    for i in range(0, 15, 6): A.planche(L_[i:i + 6], f"{d}/deco{i // 6}.png", 3, 450)
