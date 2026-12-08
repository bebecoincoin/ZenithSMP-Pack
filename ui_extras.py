"""Fonds des menus (police zenith:gui) et capes cosmétiques. Appelé par build.py."""
import json
import math
import os
import random

from PIL import Image, ImageDraw

W = 176
SPACE_POS = {chr(0xE4E1 + b): 1 << b for b in range(9)}
SPACE_NEG = {chr(0xE4F1 + b): -(1 << b) for b in range(9)}

# nom -> (caractère, rangées du coffre)
SCREENS = {
    "shop": ("", 6),
    "confirm": ("", 3),
    "trade": ("", 6),
    "spawner": ("", 6),
    "storage": ("", 6),
    "cosmetics": ("", 6),
}

BG = (30, 32, 43)
EDGE = (12, 13, 18)
LIGHT = (58, 62, 82)
SLOT = (20, 21, 29)
SLOT_HI = (46, 49, 66)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def slot_xy(i, rows):
    """coin haut-gauche du cadre 18x18 de la case i du coffre (rows rangées)"""
    return 7 + 18 * (i % 9), 17 + 18 * (i // 9)


def frame(d, x, y, color=None, fill=None):
    if color is None:
        d.rectangle([x, y, x + 17, y + 17], fill=SLOT)
        d.line([(x, y), (x + 17, y)], fill=EDGE)
        d.line([(x, y), (x, y + 17)], fill=EDGE)
        d.line([(x + 1, y + 17), (x + 17, y + 17)], fill=SLOT_HI)
        d.line([(x + 17, y + 1), (x + 17, y + 17)], fill=SLOT_HI)
        return
    c = hexc(color) if isinstance(color, str) else color
    d.rectangle([x, y, x + 17, y + 17], fill=fill or mix(SLOT, c, 0.22))
    d.rectangle([x, y, x + 17, y + 17], outline=c)
    d.line([(x + 1, y + 1), (x + 16, y + 1)], fill=mix(c, (255, 255, 255), 0.35))


def panel(d, x0, y0, x1, y1, color, alpha_t=0.12):
    c = hexc(color)
    d.rectangle([x0, y0, x1, y1], fill=mix(BG, c, alpha_t))
    d.rectangle([x0, y0, x1, y1], outline=mix(BG, c, 0.55))


def base(rows, accent1, accent2):
    h = 17 + 18 * rows + 14 + 76 + 7 if rows else 0
    h = {3: 166, 6: 222}[rows]
    img = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, W - 1, h - 1], radius=4, fill=BG, outline=EDGE)
    d.line([(2, 1), (W - 3, 1)], fill=LIGHT)
    d.line([(1, 2), (1, h - 3)], fill=LIGHT)
    # bandeau du titre en dégradé
    a, b = hexc(accent1), hexc(accent2)
    for x in range(4, W - 4):
        t = (x - 4) / (W - 9)
        col = mix(mix(a, b, t), BG, 0.35)
        d.line([(x, 3), (x, 15)], fill=col)
    d.line([(4, 16), (W - 5, 16)], fill=EDGE)
    # inventaire du joueur
    inv_y = h - 83
    d.line([(4, inv_y - 13), (W - 5, inv_y - 13)], fill=mix(BG, a, 0.35))
    for r in range(3):
        for c in range(9):
            frame(d, 7 + 18 * c, inv_y + 18 * r)
    for c in range(9):
        frame(d, 7 + 18 * c, h - 25)
    return img, d


def screen_shop():
    img, d = base(6, "#7AF0FF", "#C77DFF")
    for i, col in ((1, "#FFB347"), (3, "#55C8FF"), (5, "#FF6B6B"), (7, "#C77DFF")):
        x, y = slot_xy(i, 6)
        frame(d, x, y, col)
    panel(d, 5, 35, 170, 124, "#7AF0FF", 0.06)
    for i in range(9, 45):
        x, y = slot_xy(i, 6)
        if i in (19, 20, 21, 22, 23, 24, 25, 39, 41):
            frame(d, x, y, "#E8D7FF" if i < 30 else "#7CFC9A")
    for i, col in ((48, "#C77DFF"), (50, "#55FF88")):
        x, y = slot_xy(i, 6)
        frame(d, x, y, col)
    return img


def screen_confirm():
    img, d = base(3, "#55FF88", "#FF6B6B")
    panel(d, 6, 34, 61, 53, "#55FF88", 0.25)
    panel(d, 114, 34, 169, 53, "#FF6B6B", 0.25)
    for i in (9, 10, 11):
        frame(d, *slot_xy(i, 3), "#55FF88")
    for i in (15, 16, 17):
        frame(d, *slot_xy(i, 3), "#FF6B6B")
    frame(d, *slot_xy(13, 3), "#FFD700")
    return img


def screen_trade():
    img, d = base(6, "#55C8FF", "#FFB347")
    panel(d, 5, 16, 80, 89, "#55C8FF", 0.10)
    panel(d, 95, 16, 170, 89, "#FFB347", 0.10)
    d.line([(87, 19), (87, 122)], fill=LIGHT)
    for r in range(4):
        for c in range(4):
            frame(d, *slot_xy(r * 9 + c, 6), "#55C8FF", fill=SLOT)
            frame(d, *slot_xy(r * 9 + 5 + c, 6), "#FFB347", fill=SLOT)
    for i, col in ((36, "#FFD700"), (37, "#C77DFF"), (38, "#55FF88"), (40, "#FFFFFF"),
                   (42, "#55FF88"), (43, "#FFD700"), (44, "#C77DFF"), (49, "#FF5555")):
        frame(d, *slot_xy(i, 6), col)
    return img


def screen_spawner():
    img, d = base(6, "#FFAA00", "#FF5500")
    panel(d, 59, 16, 116, 54, "#FFAA00", 0.18)
    frame(d, *slot_xy(13, 6), "#FFD700")
    for i, col in ((20, "#FFD27A"), (22, "#7CFC9A"), (24, "#FFD700")):
        frame(d, *slot_xy(i, 6), col)
    panel(d, 23, 70, 152, 106, "#C77DFF", 0.07)
    for i, col in ((37, "#7AF0FF"), (39, "#FFD27A"), (41, "#55FF55"), (43, "#FF7AD9")):
        frame(d, *slot_xy(i, 6), col)
    frame(d, *slot_xy(49, 6), "#FFFFFF")
    return img


def screen_storage():
    img, d = base(6, "#FFD27A", "#FFAA00")
    for i in range(45):
        frame(d, *slot_xy(i, 6))
    for i, col in ((45, "#AAAAAA"), (49, "#FFD700"), (53, "#FFFFFF")):
        frame(d, *slot_xy(i, 6), col)
    return img


def screen_cosmetics():
    img, d = base(6, "#C77DFF", "#7AF0FF")
    for i, col in ((2, "#FF7AD9"), (4, "#7AF0FF"), (6, "#FFD27A")):
        frame(d, *slot_xy(i, 6), col)
    panel(d, 23, 34, 152, 106, "#C77DFF", 0.07)
    for r in range(1, 5):
        for c in range(1, 8):
            frame(d, *slot_xy(r * 9 + c, 6))
    for i, col in ((48, "#FF5555"), (49, "#FFFFFF"), (50, "#C77DFF")):
        frame(d, *slot_xy(i, 6), col)
    return img


def build_gui(pack, wj):
    tdir = f"{pack}/assets/zenith/textures/gui_font"
    os.makedirs(tdir, exist_ok=True)
    providers = [{"type": "space", "advances": {**SPACE_POS, **SPACE_NEG}}]
    makers = {"shop": screen_shop, "confirm": screen_confirm, "trade": screen_trade, "spawner": screen_spawner,
              "storage": screen_storage, "cosmetics": screen_cosmetics}
    for name, (ch, rows) in SCREENS.items():
        img = makers[name]()
        img.save(f"{tdir}/{name}.png")
        providers.append({"type": "bitmap", "file": f"zenith:gui_font/{name}.png", "height": img.height,
                          "ascent": 13, "chars": [ch]})
    wj(f"{pack}/assets/zenith/font/gui.json", {"providers": providers})
    print("fonds de menus :", len(SCREENS))


# ---------------------------------------------------------------- capes

def _cape_tex(kind, rnd):
    """32x32 ; la face extérieure occupe 20x32 (UV 0..10 x 0..16 en coordonnées 16)."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 255))
    px = img.load()
    for y in range(32):
        for x in range(32):
            t = y / 31
            if kind == "zenith":
                c = mix(hexc("#2A0E4A"), hexc("#A020F0"), t)
                if (x + y) % 7 == 0:
                    c = mix(c, hexc("#FFD700"), 0.25)
            elif kind == "flammes":
                n = math.sin(x * 0.9 + rnd.random()) * 3 + rnd.random() * 4
                c = mix(hexc("#3A0A00"), hexc("#FF5A00"), min(1, (31 - y + n) / 26))
                if y > 22 - n:
                    c = mix(c, hexc("#FFD23A"), 0.5)
                c = mix(hexc("#1A0500"), c, min(1, (y + 4) / 12)) if y < 6 else c
            elif kind == "glace":
                c = mix(hexc("#E6FBFF"), hexc("#2E8BD8"), t)
                if rnd.random() < 0.08:
                    c = (255, 255, 255)
            elif kind == "nature":
                c = mix(hexc("#5DBB46"), hexc("#1E5A1A"), t)
                if rnd.random() < 0.18:
                    c = mix(c, hexc("#A6E35A"), 0.5)
            elif kind == "nuit":
                c = mix(hexc("#0A0F2C"), hexc("#26144F"), t)
                if rnd.random() < 0.035:
                    c = (255, 255, 230)
            elif kind == "royale":
                c = mix(hexc("#9C1020"), hexc("#4A0510"), t)
            else:   # arc_en_ciel
                hue = y / 32
                i = int(hue * 6)
                f = hue * 6 - i
                q, tt = int(255 * (1 - f)), int(255 * f)
                c = [(255, tt, 0), (q, 255, 0), (0, 255, tt), (0, q, 255), (tt, 0, 255), (255, 0, q)][i % 6]
                c = mix(c, (40, 40, 40), 0.15)
            px[x, y] = c + (255,)
    d = ImageDraw.Draw(img)
    gold = hexc("#FFD23A")
    if kind == "royale":
        d.rectangle([0, 0, 19, 31], outline=gold)
        d.rectangle([1, 1, 18, 30], outline=mix(gold, (0, 0, 0), 0.4))
        # couronne
        for x, y in ((7, 10), (10, 8), (13, 10)):
            d.line([(x, y), (x, 14)], fill=gold)
        d.rectangle([7, 14, 13, 16], fill=gold)
    if kind == "zenith":
        # étoile au centre
        cx, cy = 10, 13
        pts = []
        for k in range(10):
            r = 6 if k % 2 == 0 else 2.6
            a = -math.pi / 2 + k * math.pi / 5
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon(pts, fill=gold, outline=mix(gold, (0, 0, 0), 0.4))
        d.rectangle([0, 0, 19, 31], outline=mix(hexc("#FFD700"), (0, 0, 0), 0.3))
    # face intérieure (x 20..31) plus sombre, bords
    for y in range(32):
        for x in range(20, 32):
            r, g, b, _ = px[x - 20 if x < 40 else 0, y]
            px[x, y] = (int(r * 0.45), int(g * 0.45), int(b * 0.45), 255)
    return img


CAPES = ["zenith", "flammes", "glace", "nature", "nuit", "royale", "arc_en_ciel"]


def build_capes(pack, wj):
    a = f"{pack}/assets/zenith"
    os.makedirs(f"{a}/textures/item/cape", exist_ok=True)
    os.makedirs(f"{a}/models/item/cape", exist_ok=True)
    rnd = random.Random(7)
    for cid in CAPES:
        _cape_tex(cid, rnd).save(f"{a}/textures/item/cape/{cid}.png")
        t = f"zenith:item/cape/{cid}"
        # 10 x 16 x 1 px ; la face sud est l'extérieur (dos du joueur), la nord l'intérieur
        model = {
            "textures": {"0": t, "particle": t},
            "elements": [{
                "from": [3, 0, 7.5], "to": [13, 16, 8.5],
                "faces": {
                    "south": {"uv": [0, 0, 10, 16], "texture": "#0"},
                    "north": {"uv": [10, 0, 16, 16], "texture": "#0"},
                    "east": {"uv": [10, 0, 10.5, 16], "texture": "#0"},
                    "west": {"uv": [10, 0, 10.5, 16], "texture": "#0"},
                    "up": {"uv": [0, 0, 10, 0.5], "texture": "#0"},
                    "down": {"uv": [0, 15.5, 10, 16], "texture": "#0"},
                },
            }],
            "display": {"gui": {"rotation": [0, 180, 0], "scale": [0.8, 0.8, 0.8]}},
        }
        wj(f"{a}/models/item/cape/{cid}.json", model)
        wj(f"{a}/items/cape_{cid}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/cape/{cid}"}})
    print("capes :", len(CAPES))


# ---------------------------------------------------------------- boutique en cartes (comme une boutique web)

# onglets : case -> couleur ; cartes par catégorie : (colonne, couleur)
SHOP_TABS = {0: "#FFB347", 2: "#55FF88", 4: "#55C8FF", 6: "#FF6B6B", 8: "#C77DFF"}
SHOP_CARDS = {
    "grades": ("", [(1, "#D8DEE9"), (3, "#7CFC9A"), (5, "#5CC8FF"), (7, "#FFD700")]),
    "f2w": ("", [(3, "#D8DEE9"), (5, "#7CFC9A")]),
    "cles": ("", [(2, "#55FFFF"), (4, "#FF55FF"), (6, "#FFD700")]),
    "packs": ("", [(3, "#FF8800"), (5, "#C77DFF")]),
}
BUY = hexc("#7B3FE4")


def screen_shop_cards(cards, selected_tab=None):
    img, d = base(6, "#7AF0FF", "#C77DFF")
    for s, col in SHOP_TABS.items():
        frame(d, *slot_xy(s, 6), col)
    for c, color in cards:
        col = hexc(color)
        x0, x1 = 7 + 18 * c - 8, 7 + 18 * c + 18 + 7
        y0, y1 = 17 + 18, 17 + 18 * 5 - 1
        d.rounded_rectangle([x0, y0, x1, y1], radius=3, fill=mix(BG, col, 0.10), outline=mix(BG, col, 0.6))
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 3], fill=col)
        # halo derrière la grande image
        cx, cy = 7 + 18 * c + 9, 17 + 18 * 2 + 9
        for r in range(15, 0, -1):
            t = (15 - r) / 15
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=mix(mix(BG, col, 0.10), col, 0.28 * t))
        # bouton acheter
        by = 17 + 18 * 4 + 1
        d.rounded_rectangle([x0 + 2, by, x1 - 2, by + 15], radius=2, fill=BUY)
        d.line([(x0 + 4, by + 1), (x1 - 4, by + 1)], fill=mix(BUY, (255, 255, 255), 0.35))
        d.line([(x0 + 4, by + 15), (x1 - 4, by + 15)], fill=mix(BUY, (0, 0, 0), 0.4))
    for s, col in ((46, "#C77DFF"), (49, "#55FF88"), (52, "#FF5555")):
        frame(d, *slot_xy(s, 6), col)
    return img


def build_shop_cards(pack, wj):
    """fonds des pages de la boutique ; ajoutés à la police zenith:gui"""
    tdir = f"{pack}/assets/zenith/textures/gui_font"
    fp = f"{pack}/assets/zenith/font/gui.json"
    font = json.load(open(fp))
    for cat, (ch, cards) in SHOP_CARDS.items():
        img = screen_shop_cards(cards)
        img.save(f"{tdir}/shop_{cat}.png")
        font["providers"].append({"type": "bitmap", "file": f"zenith:gui_font/shop_{cat}.png", "height": img.height,
                                  "ascent": 13, "chars": [ch]})
    wj(fp, font)
    # objet invisible (le bouton dessiné dans le fond reste visible, l'infobulle marche)
    wj(f"{pack}/assets/zenith/items/blank.json", {"model": {"type": "minecraft:empty"}})
    print("pages boutique :", len(SHOP_CARDS))


# grandes images des cartes : modèle parent + affichage en menu agrandi
BIG = {
    "iron_helmet": ("minecraft:item/iron_helmet", None),
    "golden_helmet": ("minecraft:item/golden_helmet", None),
    "diamond_helmet": ("minecraft:item/diamond_helmet", None),
    "netherite_helmet": ("minecraft:item/netherite_helmet", None),
    "spawner": ("minecraft:block/spawner", {"rotation": [30, 225, 0], "translation": [0, 0, 0], "scale": [0.625] * 3}),
    "key_rare": ("zenith:item/key/rare", "copy"),
    "key_epic": ("zenith:item/key/epic", "copy"),
    "key_zenith": ("zenith:item/key/zenith", "copy"),
    "cape_zenith": ("zenith:item/cape/zenith", "copy"),
}


def build_big_icons(pack, wj, k=1.9):
    a = f"{pack}/assets/zenith"
    os.makedirs(f"{a}/models/item/big", exist_ok=True)
    for name, (parent, gui) in BIG.items():
        if gui == "copy":
            ns, path = parent.split(":")
            src = json.load(open(f"{pack}/assets/{ns}/models/{path}.json"))
            gui = src.get("display", {}).get("gui", {})
        gui = dict(gui or {})
        gui["scale"] = [v * k for v in gui.get("scale", [1, 1, 1])]
        gui["translation"] = [v * k for v in gui.get("translation", [0, 0, 0])]
        gui.setdefault("rotation", [0, 0, 0])
        wj(f"{a}/models/item/big/{name}.json", {"parent": parent, "display": {"gui": gui}})
        wj(f"{a}/items/big_{name}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/big/{name}"}})
    print("grandes images :", len(BIG))
