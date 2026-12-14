"""Grandes fenêtres dessinées (passe, cadeau, primes, rangs, banque, collection, casino), 460 x 252.

Moteur Java : ZenithCommun/Ecran.java. Une image se pose n'importe où : la fenêtre est un texte de 28 lignes
de 9 px, et chaque image existe dans 9 polices (zenith:e0..e8) décalées de 0 à 8 px.
Textes : polices zenith:o0..o8 (petites lettres) et zenith:b0..b8 (grosses), déjà faites par ui_canvas.

    build(pack, wj) -> polices + ecran.json dans chaque plugin de PLUGINS
    python3 ui_ecran.py <dossier>   planche de contrôle
"""
import json
import math
import os
import random
import zipfile
from io import BytesIO

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
JAR = os.path.expanduser("~/.minecraft/versions/26.3/26.3.jar")
PLUGINS = ["ZenithSaison", "ZenithPvp", "ZenithBanque", "ZenithCasino"]
W, H = 460, 252
INK = (10, 12, 18)
TEAL, GOLD, RED = (63, 224, 208), (255, 200, 61), (232, 70, 78)


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def up(c, t=.35):
    return mix(c, (255, 255, 255), t)


def dn(c, t=.4):
    return mix(c, (0, 0, 0), t)


def rr(d, x0, y0, x1, y1, fill, r=3, outline=None):
    """rectangle aux coins arrondis en pixels"""
    if outline:
        rr(d, x0, y0, x1, y1, outline, r)
        rr(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill, max(0, r - 1))
        return
    cut = {0: [], 1: [1], 2: [2, 1], 3: [3, 1, 1], 4: [4, 2, 1, 1]}[r]
    for k, c in enumerate(cut):
        d.rectangle([x0 + c, y0 + k, x1 - c, y0 + k], fill=fill)
        d.rectangle([x0 + c, y1 - k, x1 - c, y1 - k], fill=fill)
    d.rectangle([x0, y0 + len(cut), x1, y1 - len(cut)], fill=fill)


def grad(w, h, a, b, seed=1, grain=.035):
    """dégradé vertical avec un léger grain 2x2"""
    rnd = np.random.RandomState(seed)
    t = np.linspace(0, 1, h)[:, None, None]
    c = np.array(a)[None, None] * (1 - t) + np.array(b)[None, None] * t
    c = np.repeat(c, w, 1)
    n = rnd.uniform(1 - grain, 1 + grain, (h // 2 + 1, w // 2 + 1)).repeat(2, 0).repeat(2, 1)[:h, :w, None]
    return Image.fromarray(np.clip(c * n, 0, 255).astype("uint8")).convert("RGBA")


def glow(img, cx, cy, r, c, a=.5):
    """halo rond"""
    y, x = np.mgrid[0:img.height, 0:img.width]
    v = np.clip(1 - np.hypot(x - cx, y - cy) / r, 0, 1) ** 2 * a * 255
    lay = Image.new("RGBA", img.size, tuple(c) + (0,))
    lay.putalpha(Image.fromarray(v.astype("uint8")))
    img.alpha_composite(lay)


def rays(img, cx, cy, c, n=16, a=.12, rot=0.1):
    y, x = np.mgrid[0:img.height, 0:img.width]
    ang = (np.arctan2(y - cy, x - cx) + math.pi + rot) / (2 * math.pi) * n
    v = (ang % 1 < .5) * a * 255
    lay = Image.new("RGBA", img.size, tuple(c) + (0,))
    lay.putalpha(Image.fromarray(v.astype("uint8")))
    img.alpha_composite(lay)


def window(a, b, edge, head, seed=1, deco=None):
    """fenêtre : contour épais, liseré de couleur, bandeau de titre"""
    body = grad(W, H, a, b, seed)
    if deco:
        deco(body)
    hd = grad(W, 30, up(head, .1), dn(head, .25), seed + 5)
    body.paste(hd, (0, 0))
    d = ImageDraw.Draw(body)
    d.rectangle([0, 30, W, 31], fill=dn(head, .6))
    d.line([(0, 32), (W, 32)], fill=up(a, .12))
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m = Image.new("L", (W, H), 0)
    rr(ImageDraw.Draw(m), 0, 0, W - 1, H - 1, 255, 4)
    img.paste(body, (0, 0), m)
    d = ImageDraw.Draw(img)
    for k, c in enumerate((INK, INK, edge, dn(edge, .35))):
        frame(d, k, k, W - 1 - k, H - 1 - k, c, max(0, 4 - k))
    d.line([(5, 4), (W - 6, 4)], fill=up(head, .45))
    return img


def frame(d, x0, y0, x1, y1, c, r=3):
    cut = {0: [], 1: [1], 2: [2, 1], 3: [3, 1, 1], 4: [4, 2, 1, 1]}[r]
    n = len(cut)
    if not n:
        d.rectangle([x0, y0, x1, y1], outline=c)
        return
    d.line([(x0 + cut[0], y0), (x1 - cut[0], y0)], fill=c)
    d.line([(x0 + cut[0], y1), (x1 - cut[0], y1)], fill=c)
    d.line([(x0, y0 + n), (x0, y1 - n)], fill=c)
    d.line([(x1, y0 + n), (x1, y1 - n)], fill=c)
    for k in range(1, n):
        for x, s in ((x0, 1), (x1, -1)):
            for yy in (y0 + k, y1 - k):
                d.line([(x + s * cut[k], yy), (x + s * max(cut[k], cut[k - 1] - 1), yy)], fill=c)


class over:
    """dessin transparent posé PAR-DESSUS (dessiner directement ferait des trous)"""
    def __init__(self, img):
        self.img, self.lay = img, Image.new("RGBA", img.size, (0, 0, 0, 0))

    def __enter__(self):
        return ImageDraw.Draw(self.lay)

    def __exit__(self, *a):
        self.img.alpha_composite(self.lay)


def inset(img, x, y, w, h, c=(0, 0, 0), a=110, r=2, hi=40):
    """creux sombre"""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rr(d, x, y, x + w - 1, y + h - 1, tuple(c) + (a,), r)
    img.alpha_composite(lay)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.line([(x + r, y), (x + w - 1 - r, y)], fill=(0, 0, 0, 120))
    d.line([(x + r, y + h - 1), (x + w - 1 - r, y + h - 1)], fill=(255, 255, 255, hi))
    img.alpha_composite(lay)


# ---------------------------------------------------------------- objets du jeu

def jar():
    return zipfile.ZipFile(JAR)


def tex(z, p):
    im = Image.open(BytesIO(z.read(f"assets/minecraft/textures/{p}.png"))).convert("RGBA")
    return im.crop((0, 0, im.width, im.width)) if im.height > im.width else im


def iso(top, left, right, s=64):
    """bloc en 3D isométrique"""
    k = 4
    S = s * k
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = np.zeros((S, S, 4), "uint8")
    t, l, r = (np.array(i.convert("RGBA")) for i in (top, left, right))
    n = t.shape[0]
    yy, xx = np.mgrid[0:S, 0:S]
    x, y = (xx + .5) / S - .5, (yy + .5) / S - .5
    hw, hh, he = .46, .23, .50
    u, v = (x / hw + (y + he / 2) / hh + 0) / 2, ((y + he / 2) / hh - x / hw) / 2      # dessus, centre en -he/2
    u, v = u + .5, v + .5
    for face, sh in ((t, 1.0),):
        ok = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
        px[ok] = face[(v[ok] * n).astype(int), (u[ok] * n).astype(int)]
    for face, sh, sg in ((l, .78, -1), (r, .58, 1)):
        a = (x * sg) / hw
        a = 1 - a if sg < 0 else a                      # 0 au bord gauche de la face
        b = (y + he / 2 - hh * (1 - np.abs(x) / hw)) / he
        ok = (x * sg >= 0) & (np.abs(x) < hw) & (b >= 0) & (b < 1) & (a >= 0) & (a < 1)
        c = face[(b[ok] * n).astype(int), (a[ok] * n).astype(int)].astype(float)
        c[:, :3] *= sh
        px[ok] = c.astype("uint8")
    out = Image.fromarray(px)
    return out.resize((s, s), Image.LANCZOS)


ITEMS = """diamond emerald gold_ingot iron_ingot copper_ingot coal redstone lapis_lazuli quartz amethyst_shard netherite_ingot
netherite_scrap raw_iron raw_gold golden_apple enchanted_golden_apple experience_bottle ender_pearl wheat carrot potato beetroot
melon_slice sweet_berries apple cocoa_beans sugar_cane nether_wart honeycomb egg leather feather rotten_flesh bone string
spider_eye gunpowder slime_ball phantom_membrane blaze_rod ghast_tear magma_cream wither_skeleton_skull shulker_shell ender_eye
dragon_breath chorus_fruit echo_shard prismarine_shard prismarine_crystals nautilus_shell heart_of_the_sea cod salmon pufferfish
tropical_fish ink_sac name_tag bread iron_pickaxe diamond_pickaxe iron_axe iron_sword diamond_sword netherite_sword bow
fishing_rod iron_boots diamond_boots enchanted_book book clock_00 compass_00 nether_star totem_of_undying elytra trident
iron_shovel iron_hoe shears saddle golden_carrot cooked_beef glowstone_dust flint clay_ball kelp bamboo rabbit_foot
goat_horn disc_fragment_5 wind_charge breeze_rod map paper writable_book bell torchflower_seeds
firework_rocket crossbow_standby arrow experience_bottle bucket milk_bucket cherry_sapling oak_sapling spruce_sapling
birch_sapling jungle_sapling acacia_sapling sunflower_front""".split()
BLOCKS = {                                              # dessus, côté
    "obsidian": ("obsidian",) * 2, "ancient_debris": ("ancient_debris_top", "ancient_debris_side"),
    "diamond_block": ("diamond_block",) * 2, "emerald_block": ("emerald_block",) * 2, "gold_block": ("gold_block",) * 2,
    "iron_block": ("iron_block",) * 2, "oak_log": ("oak_log_top", "oak_log"), "spruce_log": ("spruce_log_top", "spruce_log"),
    "birch_log": ("birch_log_top", "birch_log"), "cherry_log": ("cherry_log_top", "cherry_log"),
    "jungle_log": ("jungle_log_top", "jungle_log"), "acacia_log": ("acacia_log_top", "acacia_log"),
    "dark_oak_log": ("dark_oak_log_top", "dark_oak_log"), "mangrove_log": ("mangrove_log_top", "mangrove_log"),
    "pumpkin": ("pumpkin_top", "pumpkin_side"), "melon": ("melon_top", "melon_side"), "cactus": ("cactus_top", "cactus_side"),
    "netherrack": ("netherrack",) * 2, "soul_sand": ("soul_sand",) * 2, "glowstone": ("glowstone",) * 2,
    "magma_block": ("magma",) * 2, "crying_obsidian": ("crying_obsidian",) * 2, "end_stone": ("end_stone",) * 2,
    "purpur_block": ("purpur_block",) * 2, "sponge": ("sponge",) * 2, "sea_lantern": ("sea_lantern",) * 2,
    "tnt": ("tnt_top", "tnt_side"), "stone": ("stone",) * 2, "deepslate": ("deepslate_top", "deepslate"),
    "crafting_table": ("crafting_table_top", "crafting_table_front"), "hay_block": ("hay_block_top", "hay_block_side"),
    "honey_block": ("honey_block_top", "honey_block_side"), "sculk": ("sculk",) * 2, "barrel": ("barrel_top", "barrel_side"),
    "chest": ("barrel_top", "barrel_side"), "diamond_ore": ("diamond_ore",) * 2, "iron_ore": ("iron_ore",) * 2,
    "gold_ore": ("gold_ore",) * 2, "shroomlight": ("shroomlight",) * 2, "bookshelf": ("oak_planks", "bookshelf"),
    "enchanting_table": ("enchanting_table_top", "enchanting_table_side"), "dragon_egg": ("dragon_egg",) * 2,
}


def square(im, s, pad=0):
    im = im.crop(im.getbbox())
    k = (s - 2 * pad) / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    o = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    o.alpha_composite(im, ((s - im.width) // 2, (s - im.height) // 2))
    return o


def hi(im, s=64):
    return im.resize((s, s), Image.NEAREST)


def icons(pack):
    """nom -> image 64 x 64 (affichée en 32 ou en 16)"""
    z = jar()
    o = {}
    for n in dict.fromkeys(ITEMS):
        try:
            o[n.replace("_00", "").replace("_standby", "").replace("_front", "")] = hi(tex(z, f"item/{n}"))
        except KeyError:
            try:
                o[n.replace("_front", "")] = hi(tex(z, f"block/{n}"))
            except KeyError:
                print("  icône absente du jeu :", n)
    for n, (t, s) in BLOCKS.items():
        o[n] = iso(tex(z, f"block/{t}"), tex(z, f"block/{s}"), tex(z, f"block/{s}"))
    for fn in os.listdir(f"{HERE}/src/shop/3d"):
        if fn.endswith(".png") and "nouvelan" not in fn:     # pas dans les écrans : leurs caractères ne bougent pas
            o[fn[:-4]] = square(Image.open(f"{HERE}/src/shop/3d/{fn}").convert("RGBA"), 64)
    for k in ("vote", "quete", "rare", "epic", "spawner", "zenith"):
        o["cle_" + k] = square(Image.open(f"{HERE}/src/icons/key_{k}.png").convert("RGBA"), 64, 2)
    for fn in os.listdir(f"{HERE}/src/icons"):
        if fn.startswith("poisson_"):
            o[fn[:-4]] = square(Image.open(f"{HERE}/src/icons/{fn}").convert("RGBA"), 64, 2)
    for c in ("zenith", "saison1"):
        p = f"{HERE}/src/capes/{c}.png"
        if os.path.exists(p):
            t = Image.open(p).convert("RGBA")
            k = t.width // 64
            o["cape_" + c] = square(t.crop((k, k, 11 * k, 17 * k)).resize((40, 64), Image.NEAREST), 64, 2)
    o["pb"] = square(Image.open(f"{pack}/assets/zenith/textures/item/shop/ui_pb.png").convert("RGBA"), 64, 2)
    o["coin"] = square(Image.open(f"{pack}/assets/zenith/textures/item/shop/ui_coin.png").convert("RGBA"), 64, 2)
    # dessinés ici : titre, effet du passe, crâne, pile/face
    t = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    rr(d, 2, 9, 29, 22, (120, 60, 200), 2, INK)
    rr(d, 4, 11, 27, 20, (190, 130, 255), 1)
    for x in (8, 13, 18, 23):
        d.rectangle([x, 14, x + 2, 17], fill=(255, 255, 255))
    o["titre"] = hi(t)
    t = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    for i in range(10):
        a = i / 10 * 2 * math.pi
        x, y = 16 + math.cos(a) * 11, 16 + math.sin(a) * 11
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(20, 110, 120))
        d.rectangle([x - 1, y - 1, x + 1, y], fill=(90, 250, 235))
    d.ellipse([11, 11, 21, 21], fill=(8, 50, 62), outline=(63, 224, 208))
    o["effet_abysse"] = hi(t)
    for n, c, g in (("pile", (255, 196, 40), "P"), ("face", (214, 222, 232), "F")):
        t = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(t)
        d.ellipse([3, 3, 60, 60], fill=dn(c, .45), outline=INK, width=2)
        d.ellipse([7, 6, 56, 55], fill=c)
        d.ellipse([12, 11, 51, 50], outline=dn(c, .3), width=3)
        L = {"P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."], "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."]}[g]
        for yy, row in enumerate(L):
            for xx, ch in enumerate(row):
                if ch == "#":
                    d.rectangle([22 + xx * 4, 17 + yy * 4, 25 + xx * 4, 20 + yy * 4], fill=dn(c, .55))
        o[n] = t
    return o


# ---------------------------------------------------------------- petites pièces

def button(w, h=20):
    """bouton blanc, teinté par le jeu"""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rr(d, 0, 0, w - 1, h - 1, (28, 28, 28), 3)
    rr(d, 1, 1, w - 2, h - 2, (130, 130, 130), 2)
    rr(d, 1, 1, w - 2, h - 5, (222, 222, 222), 2)
    d.rectangle([2, h - 6, w - 3, h - 5], fill=(196, 196, 196))
    d.line([(3, 1), (w - 4, 1)], fill=(255, 255, 255))
    d.line([(3, 2), (w - 4, 2)], fill=(246, 246, 246))
    return img


def tile(w, h, r=3, deep=.5):
    """case teintée : bord clair, cœur sombre (blanc, teinté par le jeu)"""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rr(d, 0, 0, w - 1, h - 1, (24, 24, 24, 255), r)
    rr(d, 1, 1, w - 2, h - 2, (235, 235, 235, 255), max(0, r - 1))
    g = np.array(grad(w - 6, h - 6, (150,) * 3, (int(150 * deep),) * 3, 3, .02))
    m = Image.new("L", (w - 6, h - 6), 0)
    rr(ImageDraw.Draw(m), 0, 0, w - 7, h - 7, 255, max(0, r - 2))
    img.paste(Image.fromarray(g), (3, 3), m)
    return img


def outline(w, h, r=3, n=2):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for k in range(n):
        frame(d, k, k, w - 1 - k, h - 1 - k, (255, 255, 255, 255 if k < n - 1 else 150), max(0, r - k))
    return img


def dark(w, h, a=150, r=2):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rr(ImageDraw.Draw(img), 0, 0, w - 1, h - 1, (8, 10, 16, a), r)
    return img


def pad8(img):
    """une police refuse une image plus basse que 7 px : complément vide en dessous"""
    if img.height >= 8:
        return img
    o = Image.new("RGBA", (img.width, 8), (0, 0, 0, 0))
    o.paste(img, (0, 0))
    return o


def rows_img(rows, cols, k=1):
    img = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in cols:
                img.putpixel((x, y), tuple(cols[c]) + (255,))
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


CHECK = ["............##", "...........##o", "..........##o.", "##.......##o..", "o##.....##o...", ".o##...##o....", "..o##.##o.....",
         "...o###o......", "....o#o.......", ".....o........"]
LOCK = ["...####...", "..#oooo#..", ".#o#..#o#.", ".#o#..#o#.", "##########", "#gggggggg#", "#ggg##ggg#", "#ggg##ggg#", "#gggg#ggg#", "#dddddddd#", ".########."]
SUITS = {
    "p": ["...#...", "..###..", ".#####.", "#######", "#######", ".#.#.#.", "..###.."],
    "c": [".##.##.", "#######", "#######", "#######", ".#####.", "..###..", "...#..."],
    "k": ["...#...", "..###..", ".#####.", "#######", ".#####.", "..###..", "...#..."],
    "t": ["..###..", "..###..", "##.#.##", "#######", "##.#.##", "...#...", "..###.."],
}
RANKS = "23456789TJQKA"
CARD_W, CARD_H = 28, 40


def letters():
    """lettres 5x7 de la police du jeu, agrandies"""
    im = tex(jar(), "font/ascii")
    k = im.width // 128

    def get(ch, s=1):
        o = ord(ch)
        c = im.crop((o % 16 * 8 * k, o // 16 * 8 * k, o % 16 * 8 * k + 8 * k, o // 16 * 8 * k + 8 * k)).resize((8, 8), Image.NEAREST)
        c = c.crop((0, 0, (c.getbbox() or (0, 0, 4, 8))[2], 8))
        return c.resize((c.width * s, c.height * s), Image.NEAREST)
    return get


def colored(mask, c):
    o = Image.new("RGBA", mask.size, tuple(c) + (0,))
    o.putalpha(mask.getchannel("A"))
    return o


def card(rank, suit, L):
    img = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rr(d, 0, 0, CARD_W - 1, CARD_H - 1, (30, 30, 36), 3)
    rr(d, 1, 1, CARD_W - 2, CARD_H - 2, (250, 249, 244), 2)
    d.line([(3, CARD_H - 2), (CARD_W - 4, CARD_H - 2)], fill=(200, 198, 190))
    c = (214, 38, 48) if suit in "ck" else (28, 30, 40)
    t = "10" if rank == "T" else rank
    x = 3
    for ch in t:
        g = L(ch)
        img.alpha_composite(colored(g, c), (x, 3))
        x += g.width + 1
    s1, s2 = rows_img(SUITS[suit], {"#": c}), rows_img(SUITS[suit], {"#": c}, 2)
    img.alpha_composite(s1, (3, 12))
    if rank in "JQK":
        cc = {"J": (60, 120, 210), "Q": (190, 60, 150), "K": (220, 160, 30)}[rank]
        rr(d, 11, 10, 24, 35, mix(cc, (255, 255, 255), .72), 2, cc)
        crown = ["#..#..#", "##.#.##", "#######", "#######"]
        img.alpha_composite(rows_img(crown, {"#": (230, 170, 30)}), (14, 13))
        d.rectangle([15, 17, 19, 22], fill=(242, 200, 160))
        d.point([(16, 19), (18, 19)], fill=(40, 30, 30))
        d.rectangle([13, 23, 21, 33], fill=cc)
        d.rectangle([16, 23, 18, 33], fill=up(cc, .5))
        img.alpha_composite(s1, (14, 25))
    else:
        img.alpha_composite(s2, (10, 20))
    return img


def card_back():
    img = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rr(d, 0, 0, CARD_W - 1, CARD_H - 1, (30, 30, 36), 3)
    rr(d, 1, 1, CARD_W - 2, CARD_H - 2, (240, 240, 240), 2)
    rr(d, 3, 3, CARD_W - 4, CARD_H - 4, (12, 74, 86), 1)
    for y in range(4, CARD_H - 4):
        for x in range(4, CARD_W - 4):
            if (x + y) % 6 == 0 or (x - y) % 6 == 0:
                d.point((x, y), fill=(38, 160, 160))
    z = ["######", "....#.", "...#..", "..#...", ".#....", "######"]
    rr(d, 9, 14, 18, 25, (12, 60, 70), 2, (90, 240, 225))
    img.alpha_composite(rows_img(z, {"#": (140, 250, 238)}), (11, 17))
    return img


def chip(c, s=16):
    k = 4
    img = Image.new("RGBA", (s * k, s * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    n = s * k - 1
    d.ellipse([0, 0, n, n], fill=INK)
    d.ellipse([k, k, n - k, n - k], fill=c)
    for i in range(6):
        d.pieslice([k, k, n - k, n - k], i * 60 - 11, i * 60 + 11, fill=(250, 250, 250))
    d.ellipse([3.4 * k, 3.4 * k, n - 3.4 * k, n - 3.4 * k], fill=dn(c, .2), outline=up(c, .4), width=2)
    return img.resize((s, s), Image.LANCZOS)


RANG = [("bronze", (205, 127, 62)), ("argent", (196, 208, 222)), ("or", (255, 200, 61)), ("emeraude", (64, 220, 120)),
        ("diamant", (90, 220, 255)), ("netherite", (150, 110, 140)), ("zenith", (63, 224, 208))]


def rank_badge(i, c, s=48):
    """écusson du rang, de plus en plus riche"""
    k = 4
    S = s * k
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def poly(p, f):
        d.polygon([(x * S / 48, y * S / 48) for x, y in p], fill=f)
    if i >= 2:                                           # ailes
        for m in (1, -1):
            for j in range(min(4, i)):
                q = [(24 + m * 10, 16 + j * 4), (24 + m * (23 - j * 2), 9 + j * 5), (24 + m * (21 - j * 2), 14 + j * 5), (24 + m * 10, 24 + j * 4)]
                poly(q, INK)
                poly([(x - m * 1, y + .8) for x, y in q[:3]] + [(24 + m * 10, 22 + j * 4)], up(c, .25 - j * .08) if j < 3 else dn(c, .1))
    sh = [(24, 3), (38, 8), (37, 27), (24, 45), (11, 27), (10, 8)]
    poly(sh, INK)
    inn = lambda t: [(24 + (x - 24) * t, 23 + (y - 23) * t) for x, y in sh]
    poly(inn(.9), up(c, .45))
    poly(inn(.8), dn(c, .45))
    L = inn(.8)
    poly([L[0], L[1], L[2], L[3]], dn(c, .6))
    # cœur : nombre d'épées / gemme / étoile
    if i < 2:
        poly([(24, 10), (27, 14), (26, 30), (22, 30), (21, 14)], up(c, .5))
        poly([(17, 29), (31, 29), (31, 32), (17, 32)], up(c, .2))
        poly([(22.5, 32), (25.5, 32), (25.5, 37), (22.5, 37)], c)
    elif i < 5:
        poly([(24, 11), (33, 18), (24, 35), (15, 18)], up(c, .2))
        poly([(24, 11), (29, 18), (24, 35), (19, 18)], up(c, .55))
        poly([(15, 18), (33, 18), (29, 14), (19, 14)], up(c, .75))
    else:
        pts = []
        for j in range(16):
            r = 13.5 if j % 2 == 0 else 5.5
            if j % 4 == 2:
                r = 9
            a = -math.pi / 2 + j * math.pi / 8
            pts.append((24 + math.cos(a) * r, 22 + math.sin(a) * r))
        poly(pts, up(c, .35))
        d.ellipse([S * 20 / 48, S * 18 / 48, S * 28 / 48, S * 26 / 48], fill=(255, 255, 255))
    if i == 6:                                           # couronne
        poly([(13, 8), (14, 0), (19, 4), (24, -1), (29, 4), (34, 0), (35, 8)], INK)
        poly([(14.5, 7), (15, 2.4), (19, 5.6), (24, 1.2), (29, 5.6), (33, 2.4), (33.5, 7)], GOLD)
    return img.resize((s, s), Image.LANCZOS)


# ---------------------------------------------------------------- fonds

def bg_passe():
    def deco(im):
        glow(im, 60, 40, 220, (120, 70, 220), .45)
        glow(im, 420, 220, 240, (20, 160, 160), .5)
        r = random.Random(4)
        with over(im) as d:
            for _ in range(70):
                x, y, s = r.randrange(W), r.randrange(34, H), r.choice((1, 1, 2))
                d.rectangle([x, y, x + s - 1, y + s - 1], fill=(120, 250, 235, r.randrange(60, 170)))
    img = window((34, 24, 66), (12, 34, 50), TEAL, (84, 48, 160), 2, deco)
    return img


def bg_passe_piste():
    """bande des paliers : étiquettes à gauche, rail au milieu"""
    img = Image.new("RGBA", (W - 12, 134), (0, 0, 0, 0))
    inset(img, 0, 0, W - 12, 56, (90, 110, 160), 70)
    inset(img, 0, 78, W - 12, 56, (200, 140, 30), 80)
    d = ImageDraw.Draw(img)
    rr(d, 34, 63, W - 16, 70, (16, 18, 34), 2)
    d.line([(36, 70), (W - 18, 70)], fill=(70, 74, 110))
    return img


def bg_quetes():
    img = Image.new("RGBA", (W - 12, 176), (0, 0, 0, 0))
    inset(img, 0, 0, 220, 176, (40, 60, 120), 90)
    inset(img, 228, 0, 220, 176, (90, 50, 140), 90)
    return img


def bg_cadeau():
    def deco(im):
        rays(im, W / 2, 150, (255, 255, 255), 22, .10)
        glow(im, W / 2, 140, 200, (255, 255, 255), .35)
        r = random.Random(9)
        d = ImageDraw.Draw(im)
        for _ in range(60):                               # confettis
            x, y = r.randrange(W), r.randrange(34, H)
            c = r.choice(((255, 90, 120), (255, 214, 60), (90, 235, 130), (255, 255, 255), (190, 120, 255)))
            d.rectangle([x, y, x + r.choice((1, 2)), y + r.choice((1, 2, 3))], fill=c)
    return window((56, 170, 255), (24, 84, 210), (255, 255, 255), (255, 92, 132), 3, deco)


def bg_prime():
    z = jar()
    wood = tex(z, "block/dark_oak_planks")
    def deco(im):
        for y in range(0, H, 64):
            for x in range(0, W, 64):
                im.paste(wood.resize((64, 64), Image.NEAREST), (x, y))
        im.alpha_composite(Image.new("RGBA", im.size, (24, 10, 4, 90)))
        glow(im, W / 2, 130, 260, (255, 180, 90), .28)
    return window((70, 44, 26), (40, 24, 14), (196, 136, 70), (112, 40, 26), 4, deco)


def poster(w=82, h=146, pin=True):
    """avis de recherche en papier"""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    g = grad(w, h, (238, 212, 160), (206, 168, 108), 11, .05)
    m = Image.new("L", (w, h), 255)
    r = random.Random(w)
    dm = ImageDraw.Draw(m)
    for y in range(h):                                    # bords déchirés
        dm.line([(0, y), (r.choice((0, 0, 1)), y)], fill=0)
        dm.line([(w - 1 - r.choice((0, 0, 1)), y), (w, y)], fill=0)
    for x in range(w):
        dm.line([(x, 0), (x, r.choice((0, 0, 1)))], fill=0)
        dm.line([(x, h - 1 - r.choice((0, 1, 2))), (x, h)], fill=0)
    img.paste(g, (0, 0), m)
    d = ImageDraw.Draw(img)
    frame(d, 4, 4, w - 5, h - 6, (140, 96, 50), 0)
    d.rectangle([w // 2 - 23, 27, w // 2 + 22, 72], fill=(90, 58, 30))
    d.rectangle([w // 2 - 21, 29, w // 2 + 20, 70], fill=(176, 138, 88))
    d.line([(9, 88), (w - 10, 88)], fill=(160, 116, 66))
    if pin:
        d.ellipse([w // 2 - 4, 0, w // 2 + 3, 7], fill=(60, 10, 10))
        d.ellipse([w // 2 - 3, 0, w // 2 + 2, 5], fill=(226, 50, 50))
        d.point((w // 2 - 1, 2), fill=(255, 190, 190))
    return img


def bg_rang():
    def deco(im):
        glow(im, 130, 60, 200, (255, 70, 60), .5)
        rays(im, 130, 250, (255, 120, 90), 26, .08)
        r = random.Random(6)
        with over(im) as d:
            for _ in range(60):
                d.point((r.randrange(W), r.randrange(34, H)), fill=(255, 170, 90, r.randrange(80, 220)))
    img = window((58, 18, 28), (18, 12, 22), (232, 80, 70), (150, 26, 36), 5, deco)
    # podium : 2e, 1er, 3e
    d = ImageDraw.Draw(img)
    for x, y, c in ((14, 150, (196, 208, 222)), (92, 132, GOLD), (170, 162, (205, 127, 62))):
        g = grad(74, 206 - y, dn(c, .1), dn(c, .55), x, .03)
        img.paste(g, (x, y))
        d.rectangle([x, y, x + 73, 205], outline=INK)
        d.rectangle([x + 1, y + 1, x + 72, y + 4], fill=up(c, .4))
    inset(img, 254, 40, 198, 166, (0, 0, 0), 120)
    inset(img, 8, 210, 444, 34, (255, 120, 90), 40)
    return img


def bg_banque():
    def deco(im):
        with over(im) as r:
            for j, y in enumerate(range(34, H, 22)):
                for x in range(-22 if j % 2 else 0, W, 44):
                    r.rectangle([x, y, x + 42, y + 20], fill=(255, 255, 255, 7), outline=(0, 0, 0, 50))
        glow(im, 100, 130, 170, (255, 206, 80), .35)
    img = window((40, 58, 66), (20, 30, 38), GOLD, (30, 96, 78), 6, deco)
    inset(img, 10, 40, 190, 150, (0, 0, 0), 110)
    inset(img, 208, 40, 242, 150, (0, 0, 0), 110)
    inset(img, 10, 196, 440, 46, (0, 0, 0), 110)
    return img


def vault(s=72):
    k = 4
    S = s * k
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    e = lambda r, f, o=None, w=1: d.ellipse([S / 2 - r * k, S / 2 - r * k, S / 2 + r * k, S / 2 + r * k], fill=f, outline=o, width=w * k)
    e(35, INK)
    e(34, (120, 132, 146))
    e(30, (70, 80, 92), (40, 46, 56), 1)
    e(26, (150, 162, 176))
    for i in range(12):
        a = i * math.pi / 6
        x, y = S / 2 + math.cos(a) * 32 * k, S / 2 + math.sin(a) * 32 * k
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(210, 220, 230), outline=INK)
    for i in range(6):
        a = i * math.pi / 3 + .3
        x, y = S / 2 + math.cos(a) * 19 * k, S / 2 + math.sin(a) * 19 * k
        d.line([(S / 2, S / 2), (x, y)], fill=INK, width=5 * k)
        d.line([(S / 2, S / 2), (x, y)], fill=GOLD, width=3 * k)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=GOLD, outline=INK, width=3)
    e(8, dn(GOLD, .3), INK, 1)
    e(5, up(GOLD, .3))
    return img.resize((s, s), Image.LANCZOS)


def bg_collection():
    def deco(im):
        pass
    img = window((86, 54, 34), (58, 34, 22), (214, 160, 80), (58, 92, 60), 7, deco)
    # livre ouvert
    d = ImageDraw.Draw(img)
    rr(d, 112, 38, 451, 244, (40, 22, 14), 3)
    for x0, x1 in ((115, 448),):
        img.paste(grad(x1 - x0, 200, (246, 230, 196), (226, 200, 154), 12, .03), (x0, 41))
    with over(img) as d:
        d.rectangle([115, 238, 447, 240], fill=(150, 112, 70))
        d.rectangle([112, 41, 118, 240], fill=(120, 80, 40, 90))
    inset(img, 8, 38, 98, 206, (0, 0, 0), 90)
    return img


def bg_casino(felt=False):
    def deco(im):
        with over(im) as d:
            for j, y in enumerate(range(34, H + 24, 24)):
                for x in range(0, W + 24, 24):
                    o = 12 if j % 2 else 0
                    d.polygon([(x + o, y - 8), (x + o + 8, y), (x + o, y + 8), (x + o - 8, y)], fill=(255, 190, 70, 16))
        glow(im, W / 2, 120, 260, (255, 60, 60), .25)
    img = window((86, 14, 30), (40, 8, 20), GOLD, (30, 12, 20), 8, deco)
    # ampoules du bandeau
    d = ImageDraw.Draw(img)
    for i, x in enumerate(range(10, W - 8, 12)):
        c = (255, 236, 150) if i % 2 else (255, 150, 40)
        d.rectangle([x, 27, x + 2, 29], fill=c)
        d.point((x + 1, 28), fill=(255, 255, 240))
    return img


def table_bj():
    """tapis vert du blackjack"""
    w, h = 444, 154
    k = 2
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    big = Image.new("L", (w * k, h * k), 0)
    ImageDraw.Draw(big).rounded_rectangle([0, 0, w * k - 1, h * k - 1], 40, fill=255)
    m = big.resize((w, h), Image.LANCZOS)
    wood = grad(w, h, (134, 78, 40), (84, 44, 22), 21, .06)
    img.paste(wood, (0, 0), m)
    inn = Image.new("L", (w, h), 0)
    ImageDraw.Draw(inn).rounded_rectangle([6, 6, w - 7, h - 7], 15, fill=255)
    felt = grad(w, h, (20, 128, 78), (10, 84, 54), 22, .05)
    glow(felt, w / 2, h / 2, 230, (90, 230, 140), .25)
    img.paste(felt, (0, 0), inn)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([6, 6, w - 7, h - 7], 15, outline=(50, 24, 12))
    d.rounded_rectangle([12, 12, w - 13, h - 13], 11, outline=(120, 210, 150))
    return img


def table_poker():
    """table ovale"""
    w, h = 404, 150
    k = 3
    o = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    R = h * k // 2 - 4
    d.rounded_rectangle([0, 0, w * k - 1, h * k - 1], R, fill=INK)
    d.rounded_rectangle([4, 4, w * k - 5, h * k - 8], R, fill=(120, 64, 34))
    d.rounded_rectangle([10, 10, w * k - 11, h * k - 22], R, fill=(160, 92, 50))
    d.rounded_rectangle([34, 34, w * k - 35, h * k - 38], R - 24, fill=(50, 24, 14))
    d.rounded_rectangle([38, 38, w * k - 39, h * k - 42], R - 28, fill=(14, 98, 92))
    o = o.resize((w, h), Image.LANCZOS)
    felt = grad(w, h, (22, 128, 120), (8, 78, 82), 23, .05)
    glow(felt, w / 2, h / 2, 190, (110, 250, 230), .22)
    m = Image.new("L", (w * k, h * k), 0)
    ImageDraw.Draw(m).rounded_rectangle([38, 38, w * k - 39, h * k - 42], R - 28, fill=255)
    o.paste(felt, (0, 0), m.resize((w, h), Image.LANCZOS))
    l = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    ImageDraw.Draw(l).rounded_rectangle([66, 66, w * k - 67, h * k - 70], R - 50, outline=(130, 240, 225, 130), width=3)
    o.alpha_composite(l.resize((w, h), Image.LANCZOS))
    r = Image.new("RGBA", (w, h + 12), (0, 0, 0, 0))      # vide au-dessus : posée plus haut, la table reste sous la place du fond
    r.paste(o, (0, 12))
    return r


def machine():
    """machine à sous : 3 fenêtres de 52 px"""
    img = Image.new("RGBA", (220, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rr(d, 0, 10, 205, 129, INK, 4)
    img.paste(grad(202, 116, (226, 44, 58), (136, 14, 34), 31, .03), (2, 12))
    d = ImageDraw.Draw(img)
    rr(d, 20, 0, 185, 24, INK, 4)
    rr(d, 22, 2, 183, 22, GOLD, 3)
    rr(d, 25, 5, 180, 19, (120, 20, 30), 2)
    rr(d, 12, 32, 193, 100, INK, 3)
    rr(d, 13, 33, 192, 99, up(GOLD, .1), 2)
    for i in range(3):
        x = 17 + i * 58
        g = np.array(grad(56, 60, (255, 255, 250), (222, 220, 230), 40 + i, .01)).astype(float)
        yy = np.abs(np.linspace(-1, 1, 60))[:, None, None]
        g[..., :3] *= 1 - .35 * yy ** 3
        img.paste(Image.fromarray(g.astype("uint8")), (x, 36))
        d.rectangle([x, 36, x + 55, 95], outline=(60, 40, 10))
    for x in range(10, 198, 10):
        d.rectangle([x, 106, x + 3, 109], fill=GOLD if x // 10 % 2 else (255, 244, 190))
    d.polygon([(8, 65), (14, 60), (14, 70)], fill=(255, 255, 255))
    d.polygon([(197, 65), (191, 60), (191, 70)], fill=(255, 255, 255))
    d.rectangle([206, 60, 211, 90], fill=(120, 130, 142), outline=INK)      # levier
    d.rectangle([208, 34, 211, 70], fill=(190, 200, 212), outline=INK)
    d.ellipse([203, 24, 216, 37], fill=(226, 40, 50), outline=INK)
    d.ellipse([206, 27, 209, 30], fill=(255, 190, 190))
    return img


def piece(side):
    """grosse pièce de 96 px ; side 2 = vue de côté"""
    k = 3
    if side == 2:
        o = Image.new("RGBA", (16 * k, 96 * k), (0, 0, 0, 0))
        d = ImageDraw.Draw(o)
        d.rounded_rectangle([0, 0, 16 * k - 1, 96 * k - 1], 18, fill=INK)
        d.rounded_rectangle([k, k, 15 * k - 1, 95 * k - 1], 16, fill=(214, 150, 30))
        for y in range(4, 92, 4):
            d.line([(2 * k, y * k), (14 * k, y * k)], fill=(150, 96, 16), width=k)
        return o.resize((16, 96), Image.LANCZOS)
    c = (255, 196, 40) if side == 0 else (206, 216, 228)
    o = Image.new("RGBA", (96 * k, 96 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    E = lambda r, f, dy=0: d.ellipse([(48 - r) * k, (48 - r + dy) * k, (48 + r) * k - 1, (48 + r + dy) * k - 1], fill=f)
    E(48, INK); E(46, dn(c, .5)); E(45, c, -1); E(39, dn(c, .35), -1); E(37, up(c, .15), -1)
    for i in range(36):
        a = i * math.pi / 18
        d.line([(48 * k + math.cos(a) * 40 * k, 47 * k + math.sin(a) * 40 * k), (48 * k + math.cos(a) * 44 * k, 47 * k + math.sin(a) * 44 * k)], fill=dn(c, .25), width=k)
    o = o.resize((96, 96), Image.LANCZOS)
    if side == 0:                                         # pile : un Z
        g = ["########", "########", ".....###", "....###.", "...###..", "..###...", ".###....", "########", "########"]
    else:                                                 # face : une couronne
        g = ["#...##...#", "#...##...#", "##.####.##", "##########", "##########", "##########", ".########.", "..........", ".########."]
    m = rows_img(g, {"#": dn(c, .55)}, 4)
    h = rows_img(g, {"#": up(c, .6)}, 4)
    x, y = (96 - m.width) // 2, (94 - m.height) // 2
    o.alpha_composite(h, (x + 1, y + 2))
    o.alpha_composite(m, (x, y))
    d = ImageDraw.Draw(o)
    d.arc([14, 13, 81, 80], 200, 250, fill=(255, 255, 255, 200), width=2)
    return o


RED_NUMS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
WHEEL = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26]


def wheel_cell(n, L, s=34):
    c = (24, 150, 84) if n == 0 else (206, 36, 50) if n in RED_NUMS else (34, 34, 42)
    img = grad(s, 44, up(c, .12), dn(c, .3), n + 1, .03)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, s - 1, 43], outline=(214, 170, 80))
    g = [L(ch, 2) for ch in str(n)]
    x = (s - sum(i.width + 2 for i in g) + 2) // 2
    for i in g:
        img.alpha_composite(colored(i, (0, 0, 0)), (x + 1, 15))
        img.alpha_composite(colored(i, (255, 255, 255)), (x, 14))
        x += i.width + 2
    return img


def sprites(pack):
    """(nom, image, partout ?) : False = toujours posée en haut d'une ligne (y multiple de 9)"""
    L = letters()
    out = []
    add = lambda n, i, free=True: out.append((n, i, free))
    for n, f in (("passe", bg_passe), ("cadeau", bg_cadeau), ("prime", bg_prime), ("rang", bg_rang), ("banque", bg_banque),
                 ("collection", bg_collection), ("casino", bg_casino)):
        add("fond_" + n, f(), False)
    add("piste", bg_passe_piste())
    add("quetes", bg_quetes())
    add("avis", poster())
    add("coffre_fort", vault())
    add("tapis", table_bj())
    add("table", table_poker())
    add("machine", machine())
    for i, n in enumerate(("pile", "face", "bord")):
        add("piece_" + n, piece(i))
    for w in (16, 20, 28, 36, 44, 52, 60, 70, 80, 92, 104, 120, 140, 160, 190, 214):
        add(f"btn_{w}", button(w))
    for w in (80, 120, 160):
        add(f"gros_{w}", button(w, 28))
    add("btnp_22", button(22, 16))
    add("btnp_40", button(40, 16))
    # cases : passe 40x50, cadeau 92x92 et 128x192, quête 208x46, casino 84x150, collection 34x40, visage 146x26
    for n, w, h in (("c40", 40, 48), ("jour", 92, 94), ("jour7", 130, 196), ("quete", 208, 40), ("jeu", 84, 132), ("obj", 46, 40), ("nom", 146, 28), ("onglet", 90, 24), ("siege", 84, 34), ("case", 24, 24), ("ligne", 190, 20), ("bloc", 112, 26), ("puce", 22, 12)):
        add(n, tile(w, h))
        add(n + "_bord", outline(w, h))
        add(n + "_noir", dark(w, h, 140, 3))
    for w in (60, 90, 120, 200, 300):
        add(f"noir_{w}", dark(w, 14, 150))
    add("coche", rows_img(CHECK, {"#": (90, 255, 130), "o": (14, 90, 40)}))
    add("cadenas", rows_img(LOCK, {"#": INK, "o": (220, 226, 236), "g": GOLD, "d": dn(GOLD)}))
    add("bulle", rows_img(["..######..", ".#rrrrrr#.", "#rrrwwrrr#", "#rrrwwrrr#", "#rrrwwrrr#", "#rrrrrrrr#", "#rrrwwrrr#", ".#rrrrrr#.", "..######.."], {"#": INK, "r": (240, 50, 60), "w": (255, 255, 255)}))
    for n, l in (("gauche", True), ("droite", False)):
        a = rows_img([".....##", "...###.", ".####..", "#####..", ".####..", "...###.", ".....##"], {"#": (255, 255, 255)})
        add("fl_" + n, a if l else a.transpose(Image.FLIP_LEFT_RIGHT))
    # barres : morceaux blancs mis bout à bout (1, 2, 4 .. 128 px)
    for h in (4, 8):
        for b in range(8):
            add(f"barre{h}_{1 << b}", pad8(Image.new("RGBA", (1 << b, h), (255, 255, 255, 255))))
    for s in (3, 5):                                      # pixels des visages, 1 à 8 de large
        for n in range(1, 9):
            add(f"px{s}_{n}", pad8(Image.new("RGBA", (s * n, s), (255, 255, 255, 255))))
    for r in RANKS:
        for s in "pckt":
            add(f"carte_{r}{s}", card(r, s, L))
    add("dos", card_back())
    add("carte_ombre", dark(CARD_W, CARD_H, 60, 3))
    for n, c in (("rouge", (206, 36, 50)), ("bleu", (44, 98, 214)), ("vert", (30, 150, 84)), ("noir", (46, 46, 56)), ("violet", (150, 70, 220)), ("or", (226, 160, 30))):
        add("jeton_" + n, chip(c))
        add("grosjeton_" + n, chip(c, 28))
    add("donneur", rows_img(["..####..", ".#wwww#.", "#wwkkww#", "#wwkwkw#", "#wwkwkw#", "#wwkkww#", ".#wwww#.", "..####.."], {"#": INK, "w": (255, 255, 255), "k": INK}))
    for i, (n, c) in enumerate(RANG):
        add("rang_" + n, rank_badge(i, c))
        add("prang_" + n, rank_badge(i, c, 20))
    for n in range(37):
        add(f"roue_{n}", wheel_cell(n, L))
    cr = rows_img(["#....#....#", "##..###..##", "#.##.#.##.#", "#..#.#.#..#", "###########", "#oooooooooo", "###########"][:5], {"#": GOLD, "o": dn(GOLD)})
    add("couronne", cr.resize((22, 10), Image.NEAREST))
    s = Image.new("RGBA", (W, 34), (0, 0, 0, 0))          # fondu sur les côtés de la roue
    return out


def die(n, s=40):
    """face de dé"""
    k = 4
    img = Image.new("RGBA", (s * k, s * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    S, R = s * k, s * k // 6
    d.rounded_rectangle([0, 0, S - 1, S - 1], R, fill=INK)
    d.rounded_rectangle([k, k, S - 1 - k, S - 1 - k], R, fill=(176, 24, 38))
    d.rounded_rectangle([k, k, S - 1 - k, S - 1 - 3 * k], R, fill=(226, 44, 58))
    d.rounded_rectangle([2 * k, 2 * k, S - 1 - 2 * k, S // 2], R - k, fill=(236, 72, 84))
    d.rounded_rectangle([3 * k, 4 * k, S - 1 - 3 * k, S - 1 - 5 * k], R, fill=(222, 40, 54))
    a, b, c = .26, .5, .74
    r = S * .085
    for x, y in {1: [(b, b)], 2: [(a, a), (c, c)], 3: [(a, a), (b, b), (c, c)], 4: [(a, a), (c, a), (a, c), (c, c)],
                 5: [(a, a), (c, a), (b, b), (a, c), (c, c)], 6: [(a, a), (c, a), (a, b), (c, b), (a, c), (c, c)]}[n]:
        x, y = x * S, y * S - k / 2
        d.ellipse([x - r, y - r + k * .8, x + r, y + r + k * .8], fill=(130, 10, 24))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 252, 244))
    return img.resize((s, s), Image.LANCZOS)


def sprites_fin():
    """dessins ajoutés après coup : mis APRÈS les icônes, pour que les anciens caractères ne bougent jamais"""
    out = []
    for n in range(1, 7):
        out.append((f"de_{n}", die(n), True))
    for n in range(1, 7):
        out.append((f"pde_{n}", die(n, 18), True))
    out.append(("jeu6", tile(70, 132), True))
    out.append(("gros_120_bord", outline(120, 28), True))
    out.append(("fond_capes", bg_capes(), False))
    for c in CAPES:
        t = Image.open(f"{HERE}/src/capes/{c}.png").convert("RGBA").crop((8, 8, 88, 136))
        out.append(("cv_" + c, porteur(t), True))
        m = Image.new("RGBA", (36, 56), (0, 0, 0, 0))
        m.alpha_composite(t.resize((35, 56), Image.LANCZOS), (0, 0))
        out.append(("cm_" + c, m, True))
    out.append(("cape_case", tile(40, 80), True))
    out.append(("cape_bord", outline(40, 80), True))
    out.append(("cape_voile", dark(36, 56, 150, 1), True))
    out.append(("btn_130", button(130), True))
    out.append(("rien", Image.new("RGBA", (9, 9), (255, 255, 255, 1)), False))     # invisible, mais la souris la voit (Ecran.lines)
    return out


# ordre figé : une nouvelle cape se met à la fin
CAPES = ["zenith", "saison1", "flammes", "galaxie", "cerisier", "dragon", "givre", "royale", "foudre", "crane", "casino", "vague", "neon", "prestige"]


def bg_capes():
    """vitrine de velours : le porteur à gauche, les capes à droite"""
    def deco(im):
        glow(im, 76, 120, 130, (190, 120, 255), .5)
        glow(im, 330, 250, 260, (60, 40, 150), .5)
    img = window((46, 26, 78), (20, 14, 44), (190, 130, 255), (72, 34, 120), 4, deco)
    inset(img, 10, 40, 134, 168, (10, 4, 24), 90, 3)
    inset(img, 150, 40, 300, 182, (10, 4, 24), 90, 3)
    with over(img) as d:                                  # projecteur et socle
        d.polygon([(62, 41), (92, 41), (132, 194), (22, 194)], fill=(255, 236, 255, 16))
        d.polygon([(68, 41), (86, 41), (114, 194), (40, 194)], fill=(255, 236, 255, 18))
        d.ellipse([26, 184, 128, 206], fill=(0, 0, 0, 120))
        d.ellipse([30, 180, 124, 200], fill=(96, 62, 150, 255))
        d.ellipse([34, 181, 120, 197], fill=(136, 92, 204, 255))
    return img


def porteur(cape):
    """joueur vu de dos, avec la cape : 80 x 152"""
    z = jar()
    sk = tex(z, "entity/player/wide/steve")
    k = 9
    o = Image.new("RGBA", (16 * k, 32 * k), (0, 0, 0, 0))

    def part(x, y, w, h, px, py, f=1.0):
        p = sk.crop((x, y, x + w, y + h)).resize((w * k, h * k), Image.NEAREST)
        a = np.array(p).astype(float)
        a[..., :3] *= f * np.linspace(1.04, .86, h * k)[:, None, None]
        o.alpha_composite(Image.fromarray(np.clip(a, 0, 255).astype("uint8")), (px * k, py * k))
    part(12, 20, 4, 12, 8, 20, .92)
    part(28, 52, 4, 12, 4, 20, .96)
    part(32, 20, 8, 12, 4, 8)
    part(52, 20, 4, 12, 12, 8, .9)
    part(44, 52, 4, 12, 0, 8, .96)
    part(24, 8, 8, 8, 4, 0)
    part(56, 8, 8, 8, 4, 0)
    w, h = 10 * k, 16 * k
    c = cape.resize((w, h), Image.LANCZOS)
    a = np.array(c).astype(float)                         # plis légers
    a[..., :3] *= (1 + .07 * np.sin(np.linspace(0, 12.5, w)))[None, :, None] * np.linspace(1, 1.08, h)[:, None, None]
    c = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    sh = Image.new("RGBA", o.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 130), (3 * k - 3, 8 * k + 3, 13 * k + 5, 24 * k + 8))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    sh.putalpha(Image.fromarray(np.minimum(np.array(sh.getchannel("A")), np.array(o.getchannel("A")))))
    o.alpha_composite(sh)
    o.alpha_composite(c, (3 * k, 8 * k + 2))
    return o.resize((76, 152), Image.LANCZOS)


# ---------------------------------------------------------------- polices

TILE = 250


def adv(img, k=1.0):
    bb = img.getbbox()
    return int(.5 + (bb[2] if bb else 0) * k) + 1


def build(pack, wj):
    a = f"{pack}/assets/zenith"
    tdir = f"{a}/textures/ecran"
    os.makedirs(tdir, exist_ok=True)
    for f in os.listdir(tdir):
        os.remove(f"{tdir}/{f}")
    code = [0xE000]
    provs = [[] for _ in range(9)]
    table = {}

    def provider(file, height, rows, dy=0, fonts=range(9)):
        for off in fonts:
            provs[off].append({"type": "bitmap", "file": f"zenith:ecran/{file}.png", "height": height, "ascent": 7 - off - dy, "chars": rows})

    def put(name, img, free):
        pieces = []
        for y in range(0, img.height, TILE):
            for x in range(0, img.width, TILE):
                p = img.crop((x, y, min(img.width, x + TILE), min(img.height, y + TILE)))
                if not p.getbbox():
                    continue
                p = pad8(p)
                # minuscules : une seule majuscule dans un nom de fichier et le jeu refuse TOUTE la police
                f = (name if x == y == 0 else f"{name}_{x}_{y}").lower()
                p.save(f"{tdir}/{f}.png")
                ch = chr(code[0])
                code[0] += 1
                provider(f, p.height, [ch], y, range(9) if free else range(1))
                pieces.append([ch, x, adv(p)])
        table[name] = {"w": img.width, "h": img.height, "p": pieces}

    for x in sprites(pack):
        put(*x)
    # icônes : une planche, affichée en 32 px (i_<nom>) et en 16 px (j_<nom>)
    ic = icons(pack)
    names = list(ic)
    cols = 16
    rows = -(-len(names) // cols)
    sheet = Image.new("RGBA", (cols * 64, rows * 64), (0, 0, 0, 0))
    small = Image.new("RGBA", (cols * 32, rows * 32), (0, 0, 0, 0))
    for i, n in enumerate(names):
        sheet.paste(ic[n], (i % cols * 64, i // cols * 64))
        small.paste(ic[n].resize((32, 32), Image.BOX), (i % cols * 32, i // cols * 32))
    for pre, sh, size, cell in (("i_", sheet, 32, 64), ("j_", small, 16, 32)):
        sh.save(f"{tdir}/icones{size}.png")
        first = code[0]
        code[0] += cols * rows
        chars = ["".join(chr(first + r * cols + c) if r * cols + c < len(names) else "\0" for c in range(cols)) for r in range(rows)]
        provider(f"icones{size}", size, chars)
        for i, n in enumerate(names):
            c = sh.crop((i % cols * cell, i // cols * cell, (i % cols + 1) * cell, (i // cols + 1) * cell))
            table[pre + n] = {"w": size, "h": size, "p": [[chr(first + i), 0, adv(c, size / cell)]]}
    for x in sprites_fin():
        put(*x)
    assert code[0] < 0xF8FF, hex(code[0])
    for off in range(9):
        wj(f"{a}/font/e{off}.json", {"providers": provs[off]})
    widths = json.load(open(os.path.join(PROJ, "ZenithBoutique/src/main/resources/glyphs.json"), encoding="utf-8"))["chars"]
    for p in PLUGINS:
        r = f"{PROJ}/{p}/src/main/resources"
        os.makedirs(r, exist_ok=True)
        with open(f"{r}/ecran.json", "w", encoding="utf-8") as f:
            json.dump({"lettres": widths, "images": table}, f, ensure_ascii=False)
    print("grandes fenêtres :", len(table), "images")
    return ic


if __name__ == "__main__":
    import sys
    d = sys.argv[1]
    os.makedirs(d, exist_ok=True)
    pk = f"{HERE}/out/ZenithPack"
    sp = sprites(pk)
    x = y = rowh = 0
    sheet = Image.new("RGBA", (1400, 2600), (70, 76, 90, 255))
    for n, im, _ in sp:
        if x + im.width > 1400:
            x, y, rowh = 0, y + rowh + 4, 0
        sheet.alpha_composite(im, (x, y))
        x += im.width + 4
        rowh = max(rowh, im.height)
    sheet.crop((0, 0, 1400, y + rowh)).save(f"{d}/planche.png")
    ic = icons(pk)
    s2 = Image.new("RGBA", (20 * 66, (len(ic) // 20 + 1) * 66), (70, 76, 90, 255))
    for i, im in enumerate(ic.values()):
        s2.alpha_composite(im, (i % 20 * 66, i // 20 * 66))
    s2.save(f"{d}/icones.png")
    print(len(sp), len(ic))
