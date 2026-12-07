"""Box ZenithSMP v2 : modèles originaux, style "voxel" gros volumes + biseaux.

Thèmes (demande du joueur, modèles faits maison) :
  zenith  : démon violet/noir et or, cornes, mains griffues, crâne doré
  spawner : crâne cornu, métal gris, bois, bordeaux, pieds
  epic    : cadre or/orange, pierre grise, cornes roses, serrure gemme rose
  rare    : bois rouge, métal gris-bleu, gemme orange, ailes de flammes
  quete   : bois, métal bleu marine et blanc, pics de glace, gemme rose
  vote    : pierre gris-bleu sur pieds, couvercle bois orange, crâne blanc, cornes, haches plantées

Conventions (lues par models3d / ZenithCrates) :
  - repère centré en x/z, sol en y=0, devant = nord (-z)
  - couvercle : noms qui commencent par "couvercle", charnière (0, H, D)
  - ce qui sort à l'ouverture : noms qui commencent par "lumière", "rayon", "étincelle", "piece", "tas"
"""
import math
import random

from PIL import Image, ImageDraw

import sys, os
sys.path.insert(0, os.path.expanduser("~/projects/ZenithModels"))
import generate as g

T = g.TILE  # 32 px

# index des tuiles de l'atlas 4x4
WOOD, WOOD_D, FRAME, FRAME_D, STONE, BONE, SKULL, GEM, GLOW, HORN, ACC, DARK, GOLD, COIN, COIN_E, FIRE = range(16)

THEMES = {
    "zenith":  dict(wood="3A2550", frame="F2B53A", frame_d="9A5A12", stone="2A1D3A", bone="EDE6F2", horn="6B4E86", acc="B04CFF",
                    gem="C77DFF", glow="E6B8FF", eyes="FFD34A", fire="B04CFF"),
    "spawner": dict(wood="7A4A2A", frame="9AA0A8", frame_d="4C525A", stone="5A2230", bone="E8DCCB", horn="6A4A32", acc="8E1E32",
                    gem="D23A52", glow="FF8A8A", eyes="1A0E10", fire="FF5A2A"),
    "epic":    dict(wood="8A8480", frame="F29A2E", frame_d="A2561A", stone="9C948C", bone="F4E8D0", horn="E05AB0", acc="FF4FC0",
                    gem="FF5FCB", glow="FFC2EC", eyes="3A0A30", fire="FF9A3A"),
    "rare":    dict(wood="9A3A2A", frame="8E9CB0", frame_d="4E5A6E", stone="6A707A", bone="F0E4D2", horn="E8A24A", acc="E8452A",
                    gem="FF8A1E", glow="FFD08A", eyes="2A0A0A", fire="FF4A2A"),
    "quete":   dict(wood="8A5A34", frame="2E3E6A", frame_d="1A2442", stone="C8D6E8", bone="F4F8FF", horn="BFE6FF", acc="EAF2FF",
                    gem="FF5FA8", glow="FFD0E6", eyes="1A2442", fire="9FE0FF"),
    "vote":    dict(wood="D07A2A", frame="6E7C8E", frame_d="3E4858", stone="6C7A8C", bone="F2EEE6", horn="D8D2C8", acc="E8A23A",
                    gem="FF6A2A", glow="FFE0A0", eyes="1A1A1A", fire="FFB04A"),
}


def H(h):
    return g.hexc(h)


# ------------------------------------------------------------------ textures

def outline(img, col=(0, 0, 0, 90)):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, T - 1, T - 1], outline=col, width=1)
    return img


def flat(c, rnd, n=0.06):
    t = g.new_tile(c)
    g.noise(t, rnd, n, 0.5)
    return outline(g.bevel(t, 1.28, 0.62, 3))


def planks_tile(c, rnd):
    t = g.new_tile(c)
    d = ImageDraw.Draw(t)
    for i in range(4):
        y = i * 8
        cc = g.shade(c, 0.92 + 0.1 * rnd.random())
        d.rectangle([0, y, T - 1, y + 7], fill=cc)
        d.line([0, y + 7, T - 1, y + 7], fill=g.shade(c, 0.6))
        d.line([0, y, T - 1, y], fill=g.shade(c, 1.15))
        x = rnd.randint(4, 26)
        d.line([x, y + 1, x, y + 6], fill=g.shade(c, 0.7))
    g.noise(t, rnd, 0.05, 0.4)
    return outline(t)


def stone_tile(c, rnd):
    t = g.new_tile(g.shade(c, 0.75))
    d = ImageDraw.Draw(t)
    for row in range(4):
        off = 0 if row % 2 == 0 else 8
        for col in range(-1, 3):
            x = col * 16 + off
            cc = g.shade(c, 0.9 + 0.2 * rnd.random())
            d.rectangle([x + 1, row * 8 + 1, x + 15, row * 8 + 7], fill=cc)
            d.line([x + 1, row * 8 + 1, x + 15, row * 8 + 1], fill=g.shade(cc, 1.18))
    g.noise(t, rnd, 0.05, 0.5)
    return outline(t)


def skull_tile(bone, eyes, rnd):
    t = flat(bone, rnd, 0.03)
    d = ImageDraw.Draw(t)
    e = eyes
    d.rectangle([7, 9, 13, 16], fill=e)
    d.rectangle([18, 9, 24, 16], fill=e)
    d.rectangle([15, 17, 16, 20], fill=g.shade(bone, 0.45))
    for x in range(8, 24, 4):
        d.rectangle([x, 23, x + 2, 27], fill=g.shade(bone, 0.5))
    d.rectangle([9, 11, 10, 12], fill=g.shade(e, 1.6) if sum(e[:3]) < 200 else (255, 255, 255, 255))
    d.rectangle([20, 11, 21, 12], fill=g.shade(e, 1.6) if sum(e[:3]) < 200 else (255, 255, 255, 255))
    return t


def gem_tile(c, rnd):
    t = g.new_tile(g.shade(c, 0.55))
    d = ImageDraw.Draw(t)
    d.polygon([(16, 2), (30, 16), (16, 30), (2, 16)], fill=c)
    d.polygon([(16, 6), (25, 16), (16, 26), (7, 16)], fill=g.shade(c, 1.25))
    d.polygon([(16, 6), (20, 12), (12, 12)], fill=(255, 255, 255, 200))
    return outline(t)


def fire_tile(c, rnd):
    t = g.new_tile(c)
    d = ImageDraw.Draw(t)
    for y in range(T):
        f = y / T
        col = g.mix(g.shade(c, 1.4), g.shade(c, 0.75), f)
        d.line([0, y, T - 1, y], fill=col)
    for _ in range(8):
        x = rnd.randint(2, 29)
        d.rectangle([x, 0, x + 1, rnd.randint(4, 14)], fill=(255, 240, 200, 255))
    return outline(t)


def texture(name):
    c = THEMES[name]
    rnd = random.Random("crate2-" + name)
    tiles = [None] * 16
    tiles[WOOD] = planks_tile(H(c["wood"]), rnd)
    tiles[WOOD_D] = flat(g.shade(H(c["wood"]), 0.7), rnd)
    tiles[FRAME] = flat(H(c["frame"]), rnd)
    tiles[FRAME_D] = flat(H(c["frame_d"]), rnd)
    tiles[STONE] = stone_tile(H(c["stone"]), rnd)
    tiles[BONE] = flat(H(c["bone"]), rnd, 0.03)
    tiles[SKULL] = skull_tile(H(c["bone"]), H(c["eyes"]), rnd)
    tiles[GEM] = gem_tile(H(c["gem"]), rnd)
    tiles[GLOW] = g.glow(H(c["glow"]))
    tiles[HORN] = flat(H(c["horn"]), rnd)
    tiles[ACC] = flat(H(c["acc"]), rnd)
    tiles[DARK] = g.dark(rnd, g.shade(H(c["stone"]), 0.35))
    tiles[GOLD] = flat(g.GOLD, rnd)
    tiles[COIN] = g.coin_face(rnd)
    tiles[COIN_E] = g.coin_edge(rnd)
    tiles[FIRE] = fire_tile(H(c["fire"]), rnd)
    return g.atlas(tiles)


# ------------------------------------------------------------------ pièces de construction

def box(m, name, a, b, tiles, group="corps", origin=None, rot=(0, 0, 0)):
    lo = [min(a[i], b[i]) for i in range(3)]
    hi = [max(a[i], b[i]) for i in range(3)]
    return m.cube(name, lo, hi, tiles, group, origin=origin, rotation=rot)


def frame_box(m, prefix, x0, y0, z0, x1, y1, z1, t, w=1.0, group="corps", origin=None, rot=(0, 0, 0)):
    """Cadre : 4 montants + 4 traverses haut + 4 bas autour d'un pavé."""
    o, r = origin, rot
    for sx in (x0 - 0.3, x1 - w + 0.3):
        for sz in (z0 - 0.3, z1 - w + 0.3):
            box(m, prefix + "montant", (sx, y0, sz), (sx + w, y1, sz + w), t, group, o, r)
    for y in (y0, y1 - w):
        box(m, prefix + "traverse", (x0 - 0.3, y, z0 - 0.3), (x1 + 0.3, y + w, z0 - 0.3 + w), t, group, o, r)
        box(m, prefix + "traverse", (x0 - 0.3, y, z1 + 0.3 - w), (x1 + 0.3, y + w, z1 + 0.3), t, group, o, r)
        box(m, prefix + "traverse", (x0 - 0.3, y, z0 - 0.3), (x0 - 0.3 + w, y + w, z1 + 0.3), t, group, o, r)
        box(m, prefix + "traverse", (x1 + 0.3 - w, y, z0 - 0.3), (x1 + 0.3, y + w, z1 + 0.3), t, group, o, r)


def horn(m, prefix, x, y, z, side, t, segs=4, size=1.6, up=1.0, group="corps", origin=None, rot=None):
    """Corne courbe faite de cubes qui rétrécissent et montent en tournant vers l'extérieur."""
    px, py = x, y
    for i in range(segs):
        s = size * (1 - i * 0.18)
        px += side * s * 0.55
        py += s * 0.75 * up
        ang = [0, 22.5, 22.5, 45, 45, 45][i]
        m.center_cube(prefix + "corne", (px, py, z), (s, s, s), t, group, rotation=(0, 0, -side * ang))


def skull(m, prefix, cx, cy, z_front, s, tiles_face, tiles_bone, group="corps", horns=None, origin=None, rot=(0, 0, 0)):
    """Crâne vu de face sur la face nord, à z_front."""
    box(m, prefix + "crâne", (cx - s, cy - s * 0.6, z_front - s * 1.4), (cx + s, cy + s, z_front),
        {"north": tiles_face, "all": tiles_bone}, group, origin, rot)
    box(m, prefix + "mâchoire", (cx - s * 0.7, cy - s * 1.1, z_front - s * 1.2), (cx + s * 0.7, cy - s * 0.6, z_front - 0.1),
        tiles_bone, group, origin, rot)
    if horns is not None:
        for side in (-1, 1):
            horn(m, prefix, cx + side * s * 0.9, cy + s * 0.6, z_front - s * 0.7, side, horns, 4, s * 0.6, group=group)


def lid(m, W, D, Hb, h, tiles_top, tiles_side, frame_t, gem_t, extra=None):
    """Couvercle bombé fermé, charnière à l'arrière (z=+D) en haut du corps."""
    hinge = (0, Hb, D)
    rot = (0, 0, 0)
    box(m, "couvercle", (-W, Hb, -D), (W, Hb + h, D), {"side": tiles_side, "up": tiles_top, "down": DARK}, "couvercle", hinge, rot)
    box(m, "couvercle bombé", (-W + 1, Hb + h, -D + 1), (W - 1, Hb + h + 1.4, D - 1), {"side": tiles_side, "up": tiles_top, "down": None},
        "couvercle", hinge, rot)
    frame_box(m, "couvercle ", -W, Hb, -D, W, Hb + h, D, frame_t, 1.0, "couvercle", hinge, rot)
    box(m, "couvercle loquet", (-1.3, Hb - 1.4, -D - 1.0), (1.3, Hb + 1.6, -D), {"north": gem_t, "all": frame_t}, "couvercle", hinge, rot)
    return hinge


def inner_glow(m, W, D, Hb, rnd, extra_coins=True):
    box(m, "lumière", (-W + 0.8, Hb - 1.0, -D + 0.8), (W - 0.8, Hb - 0.4, D - 0.8), {"up": GLOW, "all": None}, "lumière")
    if extra_coins:
        g.heap(m, 0, 0, W - 1.5, 2.4, rnd, y=Hb - 1.2, layers=2, group="tas")


# ------------------------------------------------------------------ les 6 box

def build(name):
    c = THEMES[name]
    rnd = random.Random("crate2-model-" + name)
    m = g.Model("crate_" + name)
    W, D = 6.5, 5.5

    if name == "zenith":
        Hb = 8.0
        box(m, "socle", (-W - 1.6, 0, -D - 1.6), (W + 1.6, 1.2, D + 1.6), WOOD_D)
        box(m, "socle bord", (-W - 1.0, 1.2, -D - 1.0), (W + 1.0, 2.0, D + 1.0), GOLD)
        box(m, "corps", (-W, 2.0, -D), (W, Hb, D), {"side": STONE, "up": DARK, "down": DARK})
        frame_box(m, "or ", -W, 2.0, -D, W, Hb, D, GOLD, 1.2)
        box(m, "bandeau", (-W - 0.4, 4.4, -D - 0.4), (W + 0.4, 5.4, D + 0.4), ACC)
        # crâne doré aux yeux jaunes + plaque
        skull(m, "face ", 0, 5.2, -D - 0.2, 2.2, SKULL, BONE, horns=HORN)
        # mains griffues sur les côtés
        for side in (-1, 1):
            x = side * (W + 0.6)
            box(m, "main paume", (x - 0.8, 3.0, -2.2), (x + 0.8, 6.0, 2.2), HORN)
            for k, zz in enumerate((-1.8, -0.6, 0.6, 1.8)):
                box(m, "main doigt", (x - 0.5 + side * 0.6, 5.6, zz - 0.45), (x + 0.5 + side * 0.6, 8.2 + (k % 2) * 0.8, zz + 0.45), HORN)
                box(m, "main griffe", (x - 0.35 + side * 0.8, 8.2 + (k % 2) * 0.8, zz - 0.3), (x + 0.35 + side * 0.8, 9.4 + (k % 2) * 0.8, zz + 0.3), GOLD)
        lid(m, W, D, Hb, 3.4, ACC, STONE, GOLD, GEM)
        hinge = (0, Hb, D)
        for side in (-1, 1):
            horn(m, "couvercle ", side * (W - 1.8), Hb + 4.2, -1.0, side, HORN, 5, 2.4, origin=hinge, rot=(0, 0, 0), group="couvercle")
        box(m, "couvercle gemme", (-1.2, Hb + 4.8, -1.2), (1.2, Hb + 6.4, 1.2), GEM, "couvercle", hinge)
        # pièces renversées devant (au sol : restent visibles box fermée)
        n0 = len(m.elements)
        for _ in range(7):
            g.coin(m, rnd.uniform(-W, W), rnd.uniform(-D - 1.4, -D + 0.4), 0.2 + 1.0, (rnd.uniform(-25, 25), rnd.uniform(-25, 25)),
                   rnd.uniform(0, 90), group="sol")
        for e in m.elements[n0:]:
            e["name"] = "sol pièce"

    elif name == "spawner":
        Hb = 9.0
        for sx in (-1, 1):
            for sz in (-1, 1):
                box(m, "pied", (sx * (W - 0.4) - 1.2, 0, sz * (D - 0.4) - 1.2), (sx * (W - 0.4) + 1.2, 2.0, sz * (D - 0.4) + 1.2), FRAME_D)
        box(m, "base bordeaux", (-W - 0.6, 2.0, -D - 0.6), (W + 0.6, 3.6, D + 0.6), ACC)
        box(m, "corps", (-W, 3.6, -D), (W, Hb, D), {"side": WOOD, "up": DARK, "down": DARK})
        frame_box(m, "fer ", -W, 2.0, -D, W, Hb, D, FRAME, 1.3)
        skull(m, "face ", 0, 6.0, -D - 0.3, 2.6, SKULL, BONE, horns=HORN)
        lid(m, W, D, Hb, 3.0, WOOD, WOOD, FRAME, GEM)
        hinge = (0, Hb, D)
        for x in (-4.0, 0.0, 4.0):
            box(m, "couvercle plaque", (x - 1.2, Hb + 3.0, -D - 0.3), (x + 1.2, Hb + 4.6, D + 0.3), FRAME_D, "couvercle", hinge)

    elif name == "epic":
        Hb = 8.5
        box(m, "socle", (-W - 1.4, 0, -D - 1.4), (W + 1.4, 1.2, D + 1.4), FRAME_D)
        box(m, "corps", (-W, 1.2, -D), (W, Hb, D), {"side": STONE, "up": DARK, "down": DARK})
        frame_box(m, "or ", -W, 1.2, -D, W, Hb, D, FRAME, 1.4)
        # arche avant + serrure gemme rose
        box(m, "arche", (-3.2, 1.2, -D - 0.8), (3.2, 2.4, -D), FRAME)
        box(m, "plaque", (-2.0, 3.0, -D - 1.0), (2.0, 7.4, -D), {"north": GEM, "all": FRAME_D})
        box(m, "plaque contour", (-2.6, 2.6, -D - 0.7), (2.6, 7.8, -D - 0.2), FRAME)
        lid(m, W, D, Hb, 3.2, FRAME, STONE, FRAME, GEM)
        hinge = (0, Hb, D)
        for x in (-W + 1.6, W - 1.6):
            for z in (-2.0, 2.0):
                horn(m, "couvercle ", x, Hb + 4.4, z, 1 if x > 0 else -1, HORN, 3, 1.4, origin=hinge, rot=(0, 0, 0), group="couvercle")
        for x in (-2.6, 2.6):
            box(m, "couvercle sangle", (x - 0.6, Hb, -D - 0.4), (x + 0.6, Hb + 4.8, D + 0.4), FRAME_D, "couvercle", hinge)

    elif name == "rare":
        Hb = 8.5
        box(m, "socle", (-W - 1.4, 0, -D - 1.4), (W + 1.4, 1.0, D + 1.4), FRAME_D)
        box(m, "corps", (-W, 1.0, -D), (W, Hb, D), {"side": WOOD, "up": DARK, "down": DARK})
        frame_box(m, "acier ", -W, 1.0, -D, W, Hb, D, FRAME, 1.3)
        box(m, "plaque", (-1.8, 4.0, -D - 1.2), (1.8, 7.6, -D), {"north": GEM, "all": FRAME_D}, rot=(0, 0, 0))
        lid(m, W, D, Hb, 3.4, ACC, WOOD, FRAME, GEM)
        hinge = (0, Hb, D)
        # ailes de flammes : plumes inclinées qui partent du flanc vers le haut et l'arrière
        for side in (-1, 1):
            x = side * (W + 0.4)
            for k, (ln, ang, z, t) in enumerate(((7.5, 45, 2.2, FIRE), (6.5, 22.5, 0.6, ACC), (5.2, 45, -1.0, FIRE), (4.0, 22.5, -2.4, ACC))):
                cx = x + side * ln * 0.35
                m.center_cube("aile plume", (cx, 6.0 + ln * 0.35, z), (ln, 1.3, 1.2), t, "corps", rotation=(0, 0, side * ang))
                m.center_cube("aile pointe", (cx + side * ln * 0.45, 6.0 + ln * 0.75, z), (1.2, 1.2, 0.9), GLOW, "corps",
                              rotation=(0, 0, side * 45))
            m.center_cube("aile attache", (x, 6.0, 0), (1.4, 3.0, 5.0), FRAME, "corps")
        box(m, "couvercle bande", (-W - 0.3, Hb + 3.4, -1.0), (W + 0.3, Hb + 4.9, 1.0), ACC, "couvercle", hinge)

    elif name == "quete":
        Hb = 8.5
        box(m, "socle", (-W - 1.4, 0, -D - 1.4), (W + 1.4, 1.0, D + 1.4), FRAME_D)
        box(m, "corps", (-W, 1.0, -D), (W, Hb, D), {"side": WOOD, "up": DARK, "down": DARK})
        frame_box(m, "marine ", -W, 1.0, -D, W, Hb, D, FRAME, 1.3)
        frame_box(m, "blanc ", -W + 0.6, 1.6, -D + 0.6, W - 0.6, Hb - 0.6, D - 0.6, ACC, 0.6)
        box(m, "plaque", (-1.6, 3.4, -D - 1.2), (1.6, 7.6, -D), {"north": GEM, "all": FRAME})
        lid(m, W, D, Hb, 3.2, WOOD, WOOD, FRAME, GEM)
        hinge = (0, Hb, D)
        for x in (-4.5, -1.5, 1.5, 4.5):
            h = 1.6 + abs(x) * 0.25
            box(m, "couvercle pic", (x - 0.5, Hb + 4.6, -0.5), (x + 0.5, Hb + 4.6 + h, 0.5), HORN, "couvercle", hinge)
        for x in (-W, W):
            box(m, "couvercle pic angle", (x - 0.7, Hb + 3.2, -D - 0.7), (x + 0.7, Hb + 5.4, -D + 0.7), HORN, "couvercle", hinge)
        box(m, "couvercle sangle", (-W - 0.3, Hb, -0.8), (W + 0.3, Hb + 4.8, 0.8), ACC, "couvercle", hinge)

    elif name == "vote":
        Hb = 9.0
        for sx in (-1, 1):
            for sz in (-1, 1):
                box(m, "pied", (sx * (W - 0.8) - 1.4, 0, sz * (D - 0.8) - 1.4), (sx * (W - 0.8) + 1.4, 2.2, sz * (D - 0.8) + 1.4), STONE)
        box(m, "corps", (-W, 2.2, -D), (W, Hb, D), {"side": STONE, "up": DARK, "down": DARK})
        frame_box(m, "pierre ", -W, 2.2, -D, W, Hb, D, FRAME, 1.2)
        lid(m, W, D, Hb, 3.6, WOOD, WOOD, ACC, GEM)
        hinge = (0, Hb, D)
        skull(m, "couvercle ", 0, Hb + 2.4, -D - 0.4, 2.0, SKULL, BONE)
        for side in (-1, 1):
            horn(m, "couvercle ", side * (W + 0.2), Hb + 1.6, 0, side, HORN, 4, 1.5, origin=hinge, rot=(0, 0, 0), group="couvercle")
        # haches et pics plantés sur le dessus
        for i, x in enumerate((-4.0, -1.5, 1.5, 4.0)):
            box(m, "couvercle manche", (x - 0.3, Hb + 4.8, -0.3 + (i % 2)), (x + 0.3, Hb + 10.5, 0.3 + (i % 2)), WOOD_D, "couvercle", hinge)
            box(m, "couvercle lame", (x - 0.2, Hb + 8.4, -1.6 + (i % 2)), (x + 0.2, Hb + 10.6, 0.3 + (i % 2)), FRAME, "couvercle", hinge)
        # crâne de la façade
        skull(m, "face ", 0, 5.4, -D - 0.2, 1.8, SKULL, BONE)

    inner_glow(m, W, D, Hb, rnd)
    return m, Hb, D


def all_crates():
    """id -> (texture, Model, (hinge y, hinge z))."""
    out = {}
    # les aides de generate (coin, heap) lisent les cases COIN / COIN_EDGE / HEAP de l'ANCIEN atlas :
    # on les fait pointer vers les cases de cet atlas le temps de construire (sinon pièces violettes/feu)
    old = (g.COIN, g.COIN_EDGE, g.HEAP)
    g.COIN, g.COIN_EDGE, g.HEAP = COIN, COIN_E, GOLD
    try:
        built = {name: build(name) for name in THEMES}
    finally:
        g.COIN, g.COIN_EDGE, g.HEAP = old
    for name in THEMES:
        m, Hb, D = built[name]
        out[name] = (texture(name), m, (Hb, D))
    return out
