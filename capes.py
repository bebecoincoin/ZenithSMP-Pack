"""Capes de ZenithCapes, dessinées ici : src/capes/<id>.png (512 x 256, découpage de cape Minecraft x 8).

    python3 capes.py <planche.png>    refait les capes (sauf zenith et saison1, faites à part) et une planche
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
K, W, H = 4, 80, 128                 # dessin en 4 fois plus grand, puis réduit
GOLD, GOLDL, GOLDD = (240, 184, 52), (255, 232, 140), (150, 94, 14)


def grad(*c):
    """dégradé vertical entre plusieurs couleurs"""
    t = np.linspace(0, len(c) - 1, H * K)
    a = np.stack([np.interp(t, range(len(c)), [x[i] for x in c]) for i in range(3)], 1)
    return Image.fromarray(np.repeat(a[:, None], W * K, 1).astype("uint8")).convert("RGBA")


def noise(seed, n=5, o=4):
    r = np.random.RandomState(seed)
    out = np.zeros((H * K, W * K))
    for i in range(o):
        s = (n * 2 ** i, max(2, int(n * .63 * 2 ** i)))
        im = Image.fromarray((r.rand(*s) * 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC)
        out += np.array(im) / 255 / 2 ** i
    return (out - out.min()) / (out.max() - out.min())


class Lay:
    """calque ; flou facultatif, avec ou sans éclat"""
    def __init__(self, im, blur=0, glow=0):
        self.im, self.blur, self.glow = im, blur, glow

    def __enter__(self):
        self.l = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.l)
        return self

    def __exit__(self, *a):
        if self.glow:
            g = self.l.filter(ImageFilter.GaussianBlur(self.glow * K))
            self.im.alpha_composite(g)
            self.im.alpha_composite(g)
        self.im.alpha_composite(self.l.filter(ImageFilter.GaussianBlur(self.blur * K)) if self.blur else self.l)

    def poly(self, p, c):
        self.d.polygon([(x * K, y * K) for x, y in p], fill=c)

    def dot(self, x, y, r, c, ry=None):
        ry = ry or r
        self.d.ellipse([(x - r) * K, (y - ry) * K, (x + r) * K, (y + ry) * K], fill=c)

    def line(self, p, c, w):
        self.d.line([(x * K, y * K) for x, y in p], fill=c, width=max(1, int(w * K)), joint="curve")

    def star(self, x, y, r, c, n=4, q=.22, rot=0):
        self.poly([(x + math.sin(rot + math.pi / n * i) * (r if i % 2 == 0 else r * q), y - math.cos(rot + math.pi / n * i) * (r if i % 2 == 0 else r * q)) for i in range(2 * n)], c)


def border(im, c, d, w=2.2, stud=None):
    with Lay(im) as l:
        for k, col in ((0, d), (.7, c), (w, d)):
            l.d.rectangle([k * K, k * K, (W - k) * K - 1, (H - k) * K - 1], outline=col, width=int((w if k else .8) * K) if k != w else int(.6 * K))
        if stud:
            for x, y in ((6, 6), (W - 6, 6), (6, H - 6), (W - 6, H - 6)):
                l.poly([(x, y - 3.4), (x + 3.4, y), (x, y + 3.4), (x - 3.4, y)], d)
                l.poly([(x, y - 2.3), (x + 2.3, y), (x, y + 2.3), (x - 2.3, y)], stud)


def flammes():
    im = grad((14, 6, 12), (48, 8, 12), (120, 20, 10))
    r = random.Random(3)
    for n, (c, top, w, glow) in enumerate((((150, 22, 10), 34, 15, 5), ((226, 66, 14), 54, 12, 4), ((255, 146, 28), 76, 10, 3), ((255, 222, 96), 98, 8, 2), ((255, 250, 214), 114, 7, 1))):
        with Lay(im, 0, glow) as l:
            x = -6
            while x < W + 6:
                h = top + r.uniform(-11, 13) + abs(x - 40) * .12
                q = w * r.uniform(.8, 1.3)
                b = r.uniform(-5, 5)
                L = [(x - q, H + 4)] + [(x - q * (1 - t) ** .8 + b * math.sin(t * 5), H - (H - h) * t) for t in np.linspace(0, 1, 18)]
                R = [(x + q * (1 - t) ** 1.2 + b * math.sin(t * 5), H - (H - h) * t) for t in np.linspace(1, 0, 18)]
                l.poly(L + R + [(x + q, H + 4)], c)
                x += w * .95
    with Lay(im, 0, 1.4) as l:
        for _ in range(46):
            l.dot(r.uniform(4, 76), r.uniform(8, 100), r.uniform(.35, 1.1), (255, r.randrange(120, 220), 50))
    return im


def galaxie():
    a, b = noise(5), noise(9, 4)
    base = np.zeros((H * K, W * K, 3))
    for c, m in (((10, 8, 34), 1), ((118, 40, 190), np.clip(a * 1.9 - .75, 0, 1)), ((36, 120, 230), np.clip(b * 1.8 - .8, 0, 1)), ((255, 120, 210), np.clip(a * b * 3.2 - 1.1, 0, 1))):
        m = m if np.isscalar(m) else m[..., None]
        base = base + np.array(c) * m if not np.isscalar(m) else base + np.array(c)
    im = Image.fromarray(np.clip(base, 0, 255).astype("uint8")).convert("RGBA")
    r = random.Random(8)
    with Lay(im, 0, .5) as l:
        for _ in range(150):
            l.dot(r.uniform(2, 78), r.uniform(2, 126), r.choice((.25, .3, .4, .6)), (255, 255, 255, r.randrange(120, 255)))
    with Lay(im, 0, 1.6) as l:
        for x, y, s in ((18, 20, 6), (64, 34, 4.5), (14, 92, 5), (60, 112, 6.5), (36, 50, 3)):
            l.star(x, y, s, (255, 255, 255))
    with Lay(im, 0, 3) as l:
        l.dot(44, 74, 15, (246, 160, 92))
    with Lay(im) as l:
        l.d.arc([(44 - 27) * K, (74 - 8) * K, (44 + 27) * K, (74 + 8) * K], 180, 360, fill=(150, 110, 200), width=2 * K)
        l.dot(44, 74, 15, (236, 140, 84))
        l.dot(41, 71, 11, (255, 186, 120))
        l.dot(39, 68, 6, (255, 220, 168))
        l.d.arc([(44 - 27) * K, (74 - 8) * K, (44 + 27) * K, (74 + 8) * K], 0, 180, fill=(236, 206, 255), width=int(2.6 * K))
        l.d.arc([(44 - 23) * K, (74 - 5) * K, (44 + 23) * K, (74 + 7) * K], 8, 172, fill=(180, 130, 236), width=int(1.2 * K))
    return im


def cerisier():
    im = grad((58, 30, 92), (176, 78, 150), (255, 178, 196), (255, 222, 214))
    with Lay(im, 0, 3) as l:
        l.dot(54, 30, 13, (255, 244, 226))
    with Lay(im, .8) as l:
        l.poly([(0, 128), (0, 104), (20, 88), (38, 106), (56, 92), (80, 108), (80, 128)], (150, 78, 140, 150))
        l.poly([(0, 128), (0, 116), (26, 106), (50, 118), (80, 112), (80, 128)], (110, 48, 110, 190))
    r = random.Random(12)
    br = [[(-2, 78), (14, 66), (26, 48), (44, 40), (62, 42), (74, 34)], [(26, 48), (30, 30), (24, 14)], [(14, 66), (34, 68), (48, 62)], [(44, 40), (52, 54)]]
    with Lay(im) as l:
        for p, w in zip(br, (5, 2.6, 2.4, 1.6)):
            l.line(p, (54, 26, 34), w)
            l.line([(x, y - .7) for x, y in p], (104, 58, 60), w * .35)
    pts = [(24, 14), (30, 30), (34, 22), (44, 40), (62, 42), (74, 34), (48, 62), (34, 68), (52, 54), (26, 48), (68, 30), (18, 22), (40, 60), (56, 36), (14, 62)]
    with Lay(im) as l:
        for x, y in pts:
            for _ in range(7):
                a, q = r.uniform(0, 6.3), r.uniform(0, 7)
                cx, cy, s, t = x + math.cos(a) * q, y + math.sin(a) * q * .8, r.uniform(2, 3.4), r.uniform(0, 1.2)
                c = r.choice(((255, 196, 220), (255, 166, 202), (255, 226, 238)))
                for i in range(5):
                    b = t + i * 2 * math.pi / 5
                    l.dot(cx + math.cos(b) * s * .62, cy + math.sin(b) * s * .62, s * .52, c)
                l.dot(cx, cy, s * .26, (224, 70, 120))
        for _ in range(34):
            x, y, b = r.uniform(3, 77), r.uniform(52, 124), r.uniform(0, 6)
            l.poly([(x, y), (x + math.cos(b) * 2.2, y + math.sin(b) * 2.2), (x + math.cos(b + .9) * 2, y + math.sin(b + .9) * 2)], (255, 206, 226))
    return im


def dragon():
    im = grad((4, 30, 26), (6, 64, 48), (4, 34, 32))
    r = random.Random(2)
    with Lay(im) as l:
        for j in range(20, -2, -1):
            for i in range(-1, 9):
                x, y = i * 10 + (5 if j % 2 else 0), j * 7
                t = .55 + .45 * math.sin(i * .9 + j * .35) * .6 + r.uniform(-.1, .1)
                c = tuple(int(v * t) for v in (34, 190, 124))
                d = tuple(int(v * .38) for v in c)
                for g, col in ((0, d), (.9, c)):
                    l.poly([(x - 5 + g, y - 3), (x + 5 - g, y - 3), (x + 5 - g, y + 3), (x, y + 9 - 1.6 * g), (x - 5 + g, y + 3)], col)
                l.line([(x - 3.4, y + 2.4), (x, y + 5.6)], tuple(min(255, int(v * 1.5 + 20)) for v in c), .7)
    with Lay(im, 3) as l:
        l.dot(40, 60, 30, (0, 12, 10, 235), 22)
    eye = lambda g: [(40 + 25 * math.cos(a) * g, 60 + (13 if math.sin(a) < 0 else 11) * math.sin(a) * abs(math.sin(a)) ** .35 * g) for a in np.linspace(0, 6.283, 60)]
    with Lay(im, 0, 3) as l:
        l.poly(eye(1), (255, 150, 20))
    with Lay(im) as l:
        l.poly(eye(1.13), (6, 26, 20))
        l.poly(eye(1), (222, 104, 8))
        l.poly(eye(.82), (255, 178, 36))
        l.poly(eye(.5), (255, 230, 110))
        for i in range(40):
            a = i / 40 * 6.283
            l.line([(40 + math.cos(a) * 7, 60 + math.sin(a) * 5), (40 + math.cos(a) * 17, 60 + math.sin(a) * 8)], (200, 84, 6, 120), .5)
        l.poly([(40, 47.5), (43.6, 60), (40, 71), (36.4, 60)], (12, 6, 4))
        l.dot(45, 55, 2, (255, 255, 240))
    border(im, GOLD, GOLDD, 2, GOLDL)
    return im


def givre():
    im = grad((12, 30, 84), (34, 104, 186), (150, 220, 250))
    r = random.Random(6)
    with Lay(im) as l:
        for x, h, w in ((4, 34, 9), (20, 24, 8), (34, 40, 9), (50, 28, 9), (64, 44, 10), (77, 26, 8)):
            for s, c in (((x - w, 0), (200, 240, 255)), ((x, w), (116, 190, 238))):
                l.poly([(x + s[0] if s[0] < 0 else x, H)] + [(x - (w if s[0] else -0) * (1 if s[1] == 0 else 0), H - h * .7), (x, H - h), (x + (w if s[1] else 0), H - h * .7), (x + (w if s[1] else 0), H)], c)
            l.line([(x, H - h), (x, H)], (240, 252, 255), .7)
    with Lay(im, 0, 2.4) as l:
        for i in range(6):
            a = i * math.pi / 3
            P = lambda q, b: (40 + math.sin(a) * q + math.cos(a) * b, 50 - math.cos(a) * q + math.sin(a) * b)
            l.line([P(0, 0), P(31, 0)], (236, 250, 255), 2.4)
            for q, b in ((11, 7), (18, 9), (25, 5)):
                l.line([P(q, 0), P(q + b * .75, b)], (236, 250, 255), 1.8)
                l.line([P(q, 0), P(q + b * .75, -b)], (236, 250, 255), 1.8)
            l.poly([P(31, -2), P(34.5, 0), P(31, 2), P(28, 0)], (255, 255, 255))
        l.star(40, 50, 7, (255, 255, 255), 6, .5)
    with Lay(im, 0, .6) as l:
        for _ in range(50):
            l.dot(r.uniform(2, 78), r.uniform(2, 104), r.uniform(.3, 1), (255, 255, 255, r.randrange(120, 240)))
    return im


def crown(l, cx, cy, s):
    P = lambda p: [(cx + x * s, cy + y * s) for x, y in p]
    o = [(-15, 9), (-18, -8), (-9, -1), (0, -14), (9, -1), (18, -8), (15, 9)]
    l.poly([(x * 1.0, y) for x, y in P([(-17, 11.5), (-20.4, -11), (-9, -3.6), (0, -17.6), (9, -3.6), (20.4, -11), (17, 11.5)])], (74, 36, 4))
    l.poly(P(o), GOLD)
    l.poly(P([(-15, 9), (-18, -8), (-9, -1), (0, -14), (0, 9)]), (255, 214, 92))
    l.poly(P([(-15, 4.4), (15, 4.4), (15, 9), (-15, 9)]), GOLDD)
    l.poly(P([(-15, 5), (15, 5), (15, 7.8), (-15, 7.8)]), GOLDL)
    for x, y, c in ((-18, -9, (236, 60, 80)), (0, -15, (90, 200, 255)), (18, -9, (236, 60, 80))):
        l.dot(cx + x * s, cy + y * s, 2.9 * s, (74, 36, 4))
        l.dot(cx + x * s, cy + y * s, 2.1 * s, c)
        l.dot(cx + (x - .7) * s, cy + (y - .7) * s, .7 * s, (255, 255, 255))
    for x, c in ((-9, (80, 220, 130)), (0, (236, 60, 80)), (9, (80, 220, 130))):
        l.dot(cx + x * s, cy + 6.4 * s, 1.7 * s, c)


def royale():
    im = grad((132, 12, 34), (172, 20, 44), (96, 6, 26))
    a = np.array(im).astype(float)                                # plis du velours
    a[..., :3] *= (1 + .16 * np.sin(np.linspace(0, 6.283 * 5, W * K)))[None, :, None]
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    with Lay(im) as l:
        for j in range(8):
            for i in range(5):
                x, y = 8 + i * 16 + (8 if j % 2 else 0), 34 + j * 12
                l.star(x, y, 2.6, (220, 150, 50, 130), 4, .4)
    with Lay(im, 2.4) as l:
        l.dot(40, 72, 30, (70, 0, 16, 190), 26)
    with Lay(im, 0, 2) as l:
        crown(l, 40, 74, 1.35)
    border(im, GOLD, GOLDD, 2.4)
    with Lay(im) as l:                                            # col d'hermine
        l.poly([(0, 0), (80, 0), (80, 17)] + [(80 - i * 10 - 5 + (5 if k else 0), 22 if k == 0 else 17) for i in range(8) for k in (0, 1)][:16] + [(0, 17)], (206, 200, 196))
        l.poly([(0, 0), (80, 0), (80, 15)] + [(80 - i * 10 - 5 + (-5 if k else 0), 20 if k == 0 else 15) for i in range(8) for k in (0, 1)] + [(0, 15)], (250, 248, 242))
        for j in range(2):
            for i in range(6):
                x, y = 6 + i * 14 + (7 if j else 0), 5 + j * 7
                l.poly([(x, y - 2), (x + 1.3, y + 1.4), (x, y + 3.2), (x - 1.3, y + 1.4)], (30, 26, 34))
    return im


def foudre():
    n = noise(21, 4)
    im = grad((10, 12, 30), (26, 34, 78), (12, 16, 40))
    c = np.zeros((H * K, W * K, 4), "uint8")
    c[..., :3] = (120, 136, 210)
    c[..., 3] = (np.clip(n * 1.6 - .7, 0, 1) * 150 * np.linspace(1, .25, H * K)[:, None]).astype("uint8")
    im.alpha_composite(Image.fromarray(c))
    with Lay(im, 0, 1.2) as l:
        for p in ([(22, 0), (16, 18), (24, 22), (12, 44), (18, 48), (6, 70)], [(70, 8), (64, 26), (70, 32), (62, 56)], [(60, 92), (68, 104), (62, 110), (70, 126)]):
            l.line(p, (150, 180, 255, 210), .9)
    b = [(50, 10), (20, 66), (37, 66), (27, 118), (63, 52), (44, 52), (58, 10)]
    with Lay(im, 0, 5) as l:
        l.poly(b, (255, 200, 40))
    with Lay(im) as l:
        m = [(40 + (x - 40) * 1.12 + (1 if x > 40 else -1), 62 + (y - 62) * 1.05) for x, y in b]
        l.poly(m, (70, 40, 4))
        l.poly(b, (255, 190, 30))
        l.poly([(50, 10), (20, 66), (37, 66), (30, 100), (46, 60), (31, 60), (54, 10)], (255, 240, 150))
    return im


def crane():
    n = noise(4, 8)
    a = np.array([18, 17, 22]) + (n[..., None] * np.array([26, 22, 28]))
    im = Image.fromarray(a.astype("uint8")).convert("RGBA")
    with Lay(im) as l:
        for s in (1, -1):                                         # sabres croisés
            P = lambda x, y: (40 + s * x, y)
            for w, c in ((4.6, (40, 42, 50)), (3, (196, 204, 218)), (1, (250, 252, 255))):
                l.line([P(-27, 36), P(16, 98)], c, w)
            l.line([P(8.5, 96), P(20, 88)], GOLDD, 3.6)
            l.line([P(8.5, 96), P(20, 88)], GOLD, 2)
            l.line([P(16, 98), P(23, 108)], (88, 48, 30), 3.4)
            l.dot(*P(23.6, 109), 2.4, GOLD)
    with Lay(im, 0, 1.4) as l:
        l.dot(40, 60, 20.5, (30, 28, 36), 19)
    with Lay(im) as l:
        l.dot(40, 58, 19, (238, 234, 222), 17.5)
        l.poly([(27, 66), (53, 66), (51, 84), (29, 84)], (238, 234, 222))
        l.dot(35, 52, 12, (255, 253, 246), 9)
        for s in (1, -1):
            l.dot(40 + s * 8.4, 60, 5.6, (22, 18, 26), 6)
            l.dot(40 + s * 8.4, 60.6, 2, (226, 40, 46))
            l.dot(40 + s * 8 - .6, 59.8, .7, (255, 190, 190))
        l.poly([(40, 66), (43, 73), (37, 73)], (22, 18, 26))
        for i in range(5):
            l.line([(31.2 + i * 4.4, 77), (31.2 + i * 4.4, 84.5)], (60, 54, 60), .9)
        l.line([(29, 77), (51, 77)], (60, 54, 60), .7)
        l.line([(46, 42), (43, 47), (47, 50)], (120, 112, 108), .8)
    border(im, (176, 28, 36), (64, 8, 14), 2)
    return im


def suit(l, s, x, y, r, c):
    if s == "p":
        l.poly([(x, y - r), (x + r * .95, y + r * .35), (x - r * .95, y + r * .35)], c)
        l.dot(x - r * .47, y + r * .32, r * .5, c)
        l.dot(x + r * .47, y + r * .32, r * .5, c)
        l.poly([(x, y), (x + r * .35, y + r), (x - r * .35, y + r)], c)
    elif s == "c":
        l.poly([(x, y + r), (x + r * .93, y - r * .12), (x - r * .93, y - r * .12)], c)
        l.dot(x - r * .47, y - r * .35, r * .53, c)
        l.dot(x + r * .47, y - r * .35, r * .53, c)
    elif s == "k":
        l.poly([(x, y - r), (x + r * .72, y), (x, y + r), (x - r * .72, y)], c)
    else:
        for dx, dy in ((0, -.48), (-.5, .2), (.5, .2)):
            l.dot(x + dx * r, y + dy * r, r * .46, c)
        l.poly([(x, y - r * .2), (x + r * .35, y + r), (x - r * .35, y + r)], c)


def casino():
    im = grad((8, 74, 46), (12, 104, 62), (4, 50, 34))
    with Lay(im) as l:
        for j in range(12):
            for i in range(8):
                x, y = i * 12 + (6 if j % 2 else 0), 2 + j * 11
                suit(l, "pkct"[(i + j) % 4], x, y, 2.6, (6, 60, 38, 150))
    for a, dx, s, c in ((14, -13, "p", (26, 26, 34)), (-12, 13, "c", (214, 30, 44))):
        t = Image.new("RGBA", im.size, (0, 0, 0, 0))
        with Lay(t) as l:
            l.d.rounded_rectangle([19 * K, 33 * K, 61 * K, 95 * K], 4 * K, fill=(0, 0, 0, 90))
            l.d.rounded_rectangle([20 * K, 32 * K, 60 * K, 92 * K], 4 * K, fill=(252, 250, 244), outline=(90, 84, 80), width=K)
            suit(l, s, 40, 62, 13, c)
            for y, r in ((40, 1), (84, -1)):
                suit(l, s, 26 if r > 0 else 54, y, 3.6, c)
        im.alpha_composite(t.rotate(a, Image.BICUBIC, (40 * K, 100 * K), translate=(int(dx * .55 * K), 0)))
    with Lay(im) as l:
        for x, y, c in ((20, 108, (206, 36, 50)), (60, 108, (44, 98, 214)), (40, 112, (30, 30, 40))):
            l.dot(x, y + 1.2, 9, (0, 0, 0, 130))
            l.dot(x, y, 9, c)
            for i in range(6):
                q = i * math.pi / 3
                l.poly([(x + math.cos(q + e) * g, y + math.sin(q + e) * g) for e, g in ((-.2, 9), (.2, 9), (.26, 6.4), (-.26, 6.4))], (250, 250, 250))
            l.dot(x, y, 5.6, (250, 250, 250))
            l.dot(x, y, 4.7, c)
            l.star(x, y, 3.4, GOLDL, 5, .45)
    border(im, GOLD, GOLDD, 2.4, GOLDL)
    return im


def vague():
    im = grad((250, 224, 178), (246, 196, 150), (230, 150, 120))
    with Lay(im) as l:
        l.dot(52, 34, 15, (214, 50, 44))
        for y, a, b in ((24, 4, 34), (29, 12, 46), (40, 42, 78), (45, 30, 66)):
            l.line([(a, y), (b, y)], (255, 240, 214), 1.8)
    r = random.Random(3)
    for k, (y0, amp, c, hi) in enumerate(((66, 10, (64, 132, 176), (126, 190, 214)), (82, 9, (30, 92, 148), (90, 156, 200)), (98, 8, (18, 58, 112), (60, 118, 176)), (114, 6, (10, 32, 74), (36, 80, 140)))):
        f = lambda x: y0 + amp * -abs(math.sin((x + k * 17) * math.pi / 40)) ** .7 + amp * .5
        with Lay(im) as l:
            P = [(x, f(x)) for x in np.arange(-2, 83, .5)]
            l.poly(P + [(82, H), (-2, H)], c)
            for o in (5, 10, 15):
                l.line([(x, y + o) for x, y in P], hi + (200 - o * 8,), .9)
            l.line(P, (250, 250, 246), 2.6)
            for x, y in P[::5]:
                l.dot(x + r.uniform(-1, 1), y + r.uniform(-1.5, 2), r.uniform(.9, 2.2), (252, 252, 250))
            for _ in range(14):
                x = r.uniform(0, 80)
                l.dot(x, f(x) - r.uniform(3, 8), r.uniform(.35, .9), (252, 252, 250))
    return im


def neon():
    im = grad((16, 4, 44), (70, 10, 110), (196, 30, 140), (255, 110, 110))
    r = random.Random(9)
    with Lay(im, 0, .4) as l:
        for _ in range(50):
            l.dot(r.uniform(2, 78), r.uniform(2, 50), r.uniform(.25, .7), (255, 255, 255, 220))
    sun = Image.new("RGBA", im.size, (0, 0, 0, 0))
    m = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(m)
    md.ellipse([14 * K, 26 * K, 66 * K, 78 * K], fill=255)
    for i in range(6):
        y = 52 + i * 4.4
        md.rectangle([0, y * K, W * K, (y + .5 + i * .45) * K], fill=0)
    sun.paste(grad((255, 240, 120), (255, 224, 90), (255, 70, 130), (255, 40, 160), (255, 40, 160)), (0, 0), m)
    g = sun.filter(ImageFilter.GaussianBlur(5 * K))
    im.alpha_composite(g)
    im.alpha_composite(sun)
    with Lay(im) as l:
        l.poly([(0, 80), (12, 66), (20, 73), (30, 62), (42, 80)], (36, 8, 70))
        l.poly([(40, 80), (54, 68), (62, 74), (72, 62), (80, 70), (80, 80)], (28, 6, 58))
        l.line([(0, 80), (12, 66), (20, 73), (30, 62), (42, 80)], (90, 240, 255), .7)
        l.line([(40, 80), (54, 68), (62, 74), (72, 62), (80, 70)], (90, 240, 255), .7)
        l.poly([(0, 80), (80, 80), (80, 128), (0, 128)], (18, 4, 46))
    with Lay(im, 0, 1) as l:
        for i in range(-7, 8):
            l.line([(40 + i * 5, 80), (40 + i * 24, 128)], (255, 70, 220), .8)
        for i in range(8):
            y = 80 + 48 * (i / 7) ** 2
            l.line([(0, y), (80, y)], (255, 70, 220), .8)
    return im


def prestige():
    im = grad((26, 22, 30), (12, 10, 16), (26, 20, 24))
    with Lay(im) as l:
        for i in range(28):
            a = i / 28 * 6.283
            if i % 2 == 0:
                l.poly([(40, 62), (40 + math.cos(a) * 110, 62 + math.sin(a) * 110), (40 + math.cos(a + .2244) * 110, 62 + math.sin(a + .2244) * 110)], (240, 184, 52, 26))
    z = [(22, 40), (58, 40), (58, 50), (38, 74), (58, 74), (58, 85), (22, 85), (22, 75), (42, 51), (22, 51)]
    with Lay(im, 0, 4) as l:
        l.poly(z, (255, 190, 60))
    with Lay(im) as l:
        l.poly([(40 + (x - 40) * 1.14, 62.5 + (y - 62.5) * 1.12) for x, y in z], (84, 46, 4))
        l.poly(z, GOLD)
        l.poly([(22, 40), (58, 40), (58, 44.5), (22, 44.5)], GOLDL)
        l.poly([(58, 50), (54, 50), (34, 74), (38, 74)], GOLDL)
        l.poly([(22, 81), (58, 81), (58, 85), (22, 85)], GOLDD)
        for s in (1, -1):                                          # lauriers
            for i in range(9):
                a = .35 + i * .26
                x, y = 40 + s * math.sin(a) * 31, 66 + math.cos(a) * 34
                q = -s * (a + .5)
                P = lambda u, v: (x + u * math.cos(q) - v * math.sin(q), y + u * math.sin(q) + v * math.cos(q))
                l.poly([P(0, -5), P(2, 0), P(0, 5), P(-2, 0)], GOLD if i % 2 else GOLDL)
        l.star(40, 18, 8, GOLDD, 5, .45)
        l.star(40, 18, 6.6, GOLDL, 5, .45)
    border(im, GOLD, GOLDD, 2.2, GOLDL)
    return im


ALL = {f.__name__: f for f in (flammes, galaxie, cerisier, dragon, givre, royale, foudre, crane, casino, vague, neon, prestige)}


def texture(face):
    """face de 80 x 128 -> texture de cape 512 x 256 (dos, doublure, tranches)"""
    s, t = 8, Image.new("RGBA", (512, 256), (0, 0, 0, 0))
    t.paste(face, (s, s))
    mean = np.array(face.convert("RGB")).reshape(-1, 3).mean(0)
    lin = np.tile((mean * .55)[None, None], (128, 80, 1)) * (1 + .1 * np.sin(np.linspace(0, 31, 80)))[None, :, None]
    t.paste(Image.fromarray(np.clip(lin, 0, 255).astype("uint8")).convert("RGBA"), (12 * s, s))
    t.paste(face.crop((0, 0, 2, 128)).resize((s, 128)), (0, s))
    t.paste(face.crop((78, 0, 80, 128)).resize((s, 128)), (11 * s, s))
    t.paste(face.crop((0, 0, 80, 2)).resize((80, s)), (s, 0))
    t.paste(face.crop((0, 126, 80, 128)).resize((80, s)), (11 * s, 0))
    return t


def build(pack):
    """textures portées (ZenithCapes) : vraies capes + corps transparent du mannequin"""
    import shutil
    e = f"{pack}/assets/zenith/textures/entity"
    shutil.rmtree(f"{e}/cape", ignore_errors=True)
    os.makedirs(f"{e}/cape")
    for f in sorted(os.listdir(f"{HERE}/src/capes")):
        shutil.copy(f"{HERE}/src/capes/{f}", f"{e}/cape/{f}")
    Image.new("RGBA", (64, 64), (0, 0, 0, 0)).save(f"{e}/vide.png")


if __name__ == "__main__":
    o = Image.new("RGBA", (7 * 170, 2 * 270), (90, 96, 110, 255))
    for i, n in enumerate(("zenith", "saison1", *ALL)):
        if n in ALL:
            texture(ALL[n]().resize((W, H), Image.LANCZOS)).save(f"{HERE}/src/capes/{n}.png")
        o.alpha_composite(Image.open(f"{HERE}/src/capes/{n}.png").convert("RGBA").crop((8, 8, 88, 136)).resize((160, 256), Image.LANCZOS), (i % 7 * 170 + 5, i // 7 * 270 + 5))
    o.save(sys.argv[1])
