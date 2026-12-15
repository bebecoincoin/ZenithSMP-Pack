"""Logos dessinés : gemme PB (Points Boutique), packs de PB, pièce. Utilisé par ui_shop, ui_canvas et ui_ecran.

    python3 logos.py            refait src/shop/pb_1..6.png
    python3 logos.py <png>      planche de contrôle
"""
import colorsys
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
INK = (38, 10, 74)
# facettes de la gemme : points dans un carré de 100, couleur
F = [
    ([(27, 14), (50, 14), (36, 36)], (226, 178, 255)), ([(50, 14), (73, 14), (64, 36)], (196, 128, 255)), ([(50, 14), (64, 36), (36, 36)], (247, 228, 255)),
    ([(27, 14), (36, 36), (6, 36)], (189, 112, 255)), ([(73, 14), (94, 36), (64, 36)], (140, 62, 236)),
    ([(6, 36), (36, 36), (50, 92)], (158, 76, 248)), ([(36, 36), (64, 36), (50, 92)], (205, 140, 255)), ([(64, 36), (94, 36), (50, 92)], (104, 34, 198)),
]
EDGE = [(27, 14), (73, 14), (94, 36), (50, 92), (6, 36)]


def gem_hd(s=64, tilt=0, star=None):
    """gemme violette taillée, contour sombre, éclat"""
    star = s >= 48 if star is None else star
    k = 8
    S = s * k
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    P = lambda pts, g=1.0: [((50 + (x - 50) * g) * S / 100, (50 + (y - 50) * g) * S / 100) for x, y in pts]
    w = int(S * .075)
    e = P(EDGE, .88)
    d.polygon(e, fill=INK)
    d.line(e + e[:2], fill=INK, width=w, joint="curve")
    for x, y in e:
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=INK)
    for pts, c in F:
        d.polygon(P(pts, .88), fill=c)
    for a, b in (((36, 36), (50, 92)), ((64, 36), (50, 92)), ((6, 36), (94, 36)), ((27, 14), (36, 36)), ((36, 36), (50, 14)), ((50, 14), (64, 36)), ((64, 36), (73, 14))):
        d.line(P([a, b], .88), fill=(252, 240, 255), width=max(1, S // 90))
    g = Image.new("RGBA", (S, S), (0, 0, 0, 0))                         # reflet rose en bas à gauche, bleu à droite
    gd = ImageDraw.Draw(g)
    gd.polygon(P([(14, 40), (26, 40), (44, 76)], .88), fill=(255, 190, 250, 150))
    gd.polygon(P([(84, 40), (90, 38), (58, 78)], .88), fill=(120, 150, 255, 130))
    img.alpha_composite(g)
    if star:
        for cx, cy, r in ((30, 24, 13), (80, 60, 7)):
            p = []
            for i in range(8):
                a, q = math.pi / 4 * i, r if i % 2 == 0 else r * .2
                p.append((cx + math.sin(a) * q, cy - math.cos(a) * q))
            d.polygon(P(p), fill=(255, 255, 255, 255))
    if tilt:
        img = img.rotate(tilt, Image.BICUBIC)
    return img.resize((s, s), Image.LANCZOS)


def coin_hd(s=64):
    """pièce d'or épaisse, Z en relief"""
    k = 8
    S = s * k
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    e = lambda a, b, c, dd, f: d.ellipse([a * S / 100, b * S / 100, c * S / 100, dd * S / 100], fill=f)
    e(5, 5, 95, 97, (92, 48, 4))
    e(9, 12, 91, 93, (198, 118, 14))
    e(9, 8, 91, 88, (255, 206, 58))
    e(17, 16, 83, 80, (222, 146, 22))
    e(19, 19, 83, 81, (255, 190, 40))
    z = [(33, 31), (68, 31), (68, 40), (47, 59), (68, 59), (68, 68), (32, 68), (32, 59), (53, 40), (33, 40)]
    P = lambda dx, dy: [((x + dx) * S / 100, (y + dy) * S / 100) for x, y in z]
    d.polygon(P(1, 3), fill=(160, 88, 6))
    d.polygon(P(0, 0), fill=(255, 242, 170))
    d.arc([12 * S / 100, 11 * S / 100, 88 * S / 100, 85 * S / 100], 190, 285, fill=(255, 250, 214), width=int(S * .035))
    return img.resize((s, s), Image.LANCZOS)


def violet(im):
    """l'or d'un rendu 3D devient violet (le bois et le métal ne changent pas)"""
    im = im.copy()
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if .07 < h < .19 and s > .6 and v > .3:
                q = colorsys.hsv_to_rgb(.755, s * .68, min(1, v * 1.02))
                px[x, y] = tuple(int(c * 255) for c in q) + (a,)
    return im


def pack(n, s=256):
    """lot de PB : de 2 gemmes au coffre plein"""
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))

    def put(size, cx, cy, tilt=0, star=True):
        g = gem_hd(int(size * s / 100), tilt, star)
        sh = Image.new("RGBA", g.size, (20, 4, 40, 0))
        sh.putalpha(g.getchannel("A").point(lambda v: v * 90 // 255))
        x, y = int(cx * s / 100 - g.width / 2), int(cy * s / 100 - g.height / 2)
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s / 90)), (max(0, x), max(0, min(s - g.height, y + s // 60))))
        img.alpha_composite(g, (max(0, min(s - g.width, x)), max(0, min(s - g.height, y))))
    if n == 1:
        put(46, 66, 42, -14, False)
        put(62, 38, 60, 10)
    elif n == 2:
        put(44, 50, 28, 0)
        put(48, 26, 64, 14, False)
        put(50, 72, 66, -12)
    elif n == 3:
        for x, y, t in ((32, 32, 12), (68, 32, -12), (18, 68, 18), (82, 68, -18)):
            put(42, x, y, t, False)
        put(62, 50, 60, 0)
    else:
        b = violet(Image.open(f"{HERE}/src/shop/3d/coins_{n}.png").convert("RGBA")).resize((s, s), Image.LANCZOS)
        img.alpha_composite(b)
        L = {4: ((34, 22, 16, 30), (62, 20, -14, 32), (48, 30, 0, 38), (22, 84, 20, 24), (80, 84, -20, 26)),
             5: ((36, 14, 16, 30), (64, 14, -14, 32), (50, 24, 0, 40), (20, 86, 20, 26), (80, 86, -16, 30)),
             6: ((30, 44, 18, 30), (72, 46, -16, 30), (44, 34, 8, 30), (60, 36, -8, 32), (52, 52, 0, 42), (16, 84, 20, 28), (84, 84, -18, 28), (50, 88, 4, 26))}[n]
        for x, y, t, z in L:
            put(z, x, y, t, z > 37)
    return img



# ---------------------------------------------------------------- logos pixel (style Minecraft)
# 16 x 16, agrandis sans lissage : icônes de la boutique, du /trade et des écrans.
PX_GEM = [
    "..............w.",
    ".............www",
    "..............w.",
    "...oooooooooo...",
    "..obbaabbcccdo..",
    ".obaabbbbcccddo.",
    "obbbbbbccccddddo",
    "occccbbbbdddeeeo",
    ".occcbbbddddeeo.",
    "..occbbbdddeeo..",
    "...ocbbddddeo...",
    "....ocbbddeo....",
    ".....obbdeo.....",
    "......obdo......",
    ".......oo.......",
    "................",
]
GEM_COL = {"o": (46, 12, 86), "a": (250, 236, 255), "b": (222, 170, 255), "c": (186, 112, 252),
           "d": (150, 70, 240), "e": (104, 34, 198), "w": (255, 255, 255)}


def _px(rows, col):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in col:
                im.putpixel((x, y), col[ch] + (255,))
    return im


def _up(im, s):
    """agrandit sans lissage ; taille non multiple de 16 : on passe par le multiple au-dessus"""
    k = max(1, -(-s // 16))
    big = im.resize((16 * k, 16 * k), Image.NEAREST)
    return big if big.width == s else big.resize((s, s), Image.NEAREST)


def gem16():
    return _px(PX_GEM, GEM_COL)


COIN_COL = {"o": (74, 36, 4), "r": (168, 88, 8), "m": (222, 140, 20), "g": (255, 190, 40),
            "l": (255, 222, 104), "w": (255, 247, 196), "z": (255, 249, 214), "s": (176, 96, 8)}
PX_COIN = [
    "....oooooooo....",
    "..oowwllllggoo..",
    ".owllggggggggmo.",
    ".olgzzzzzzzggmo.",
    "olggzzzzzzzsggmo",
    "olgggggggzzsggmo",
    "olggggggzzsgggmo",
    "omgggggzzsggggmo",
    "omggggzzsgggggmo",
    "omgggzzsgggggmmo",
    "omggzzzzzzzggmmo",
    ".omggsssssssmmo.",
    ".ormmmmmmmmmmro.",
    "..orrmmmmmmrro..",
    "...oorrrrrroo...",
    ".....oooooo.....",
]


def coin16():
    return _px(PX_COIN, COIN_COL)


def gem(s=64, tilt=0, star=None):
    """gemme PB en pixel art (tilt/star gardés pour la compatibilité, sans effet)"""
    return _up(gem16(), s)


def coin(s=64):
    """pièce Z en pixel art"""
    return _up(coin16(), s)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        for n in range(1, 7):
            pack(n).save(f"{HERE}/src/shop/pb_{n}.png")
    else:
        o = Image.new("RGBA", (1240, 430), (46, 42, 58, 255))
        for i in range(6):
            o.alpha_composite(pack(i + 1, 200), (i * 206 + 4, 4))
        x = 4
        for z in (128, 64, 32, 16):
            for f in (gem, coin):
                o.alpha_composite(f(z), (x, 220))
                o.alpha_composite(f(z).resize((96, 96), 0) if z < 64 else f(z).resize((1, 1)), (x, 320) if z >= 64 else (700 + (f is coin) * 110 + (z == 16) * 230, 220))
                x += z + 8
        o.save(sys.argv[1])
