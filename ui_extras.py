"""Fonds des menus (police zenith:gui) et capes cosmétiques. Appelé par build.py."""
import json
import math
import os
import shutil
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
    "market": ("", 6),
    "noir": ("", 6),
    "mtrade": ("", 6),
}

# même pierre sombre que la boutique (ui_canvas) : un seul accent turquoise
BG = (36, 38, 43)
EDGE = (8, 9, 10)
LIGHT = (62, 65, 72)
SLOT = (22, 23, 26)
SLOT_HI = (54, 57, 63)
TEAL = (34, 184, 184)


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
    # case « spéciale » : creux normal + trait de couleur en bas (pas de cadre fluo)
    c = hexc(color) if isinstance(color, str) else color
    frame(d, x, y)
    d.line([(x + 1, y + 16), (x + 16, y + 16)], fill=mix(c, SLOT, 0.25))


def panel(d, x0, y0, x1, y1, color, alpha_t=0.12):
    # zone de contenu : simple renfoncement, sans teinte
    d.rectangle([x0, y0, x1, y1], fill=mix(BG, SLOT, 0.35))
    d.line([(x0, y0), (x1, y0)], fill=EDGE)
    d.line([(x0, y0), (x0, y1)], fill=EDGE)
    d.line([(x0 + 1, y1), (x1, y1)], fill=LIGHT)
    d.line([(x1, y0 + 1), (x1, y1)], fill=LIGHT)


def base(rows, accent1, accent2):
    h = 17 + 18 * rows + 14 + 76 + 7 if rows else 0
    h = {3: 166, 6: 222}[rows]
    img = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, W - 1, h - 1], radius=4, fill=BG, outline=EDGE)
    # grain de pierre discret
    import random
    rnd = random.Random(rows)
    for gy in range(3, h - 3, 2):
        for gx in range(3, W - 3, 2):
            r = rnd.random()
            if r < 0.2:
                d.rectangle([gx, gy, gx + 1, gy + 1], fill=mix(BG, EDGE, 0.18))
            elif r > 0.92:
                d.rectangle([gx, gy, gx + 1, gy + 1], fill=mix(BG, LIGHT, 0.25))
    d.line([(2, 1), (W - 3, 1)], fill=LIGHT)
    d.line([(1, 2), (1, h - 3)], fill=LIGHT)
    d.line([(2, h - 2), (W - 3, h - 2)], fill=EDGE)
    d.line([(W - 2, 2), (W - 2, h - 3)], fill=EDGE)
    # bande du titre : pierre plus sombre, liseré turquoise court à gauche (le seul accent)
    d.rectangle([4, 3, W - 5, 15], fill=mix(BG, EDGE, 0.3))
    d.rectangle([4, 15, 40, 16], fill=TEAL)
    d.line([(41, 16), (W - 5, 16)], fill=EDGE)
    # inventaire du joueur
    inv_y = h - 83
    d.line([(4, inv_y - 13), (W - 5, inv_y - 13)], fill=EDGE)
    d.line([(4, inv_y - 12), (W - 5, inv_y - 12)], fill=LIGHT)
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
    # objet invisible des menus (zenith:blank) : sans lui, damier violet et noir à la place
    os.makedirs(f"{pack}/assets/zenith/items", exist_ok=True)
    wj(f"{pack}/assets/zenith/items/blank.json", {"model": {"type": "minecraft:empty"}})
    providers = [{"type": "space", "advances": {**SPACE_POS, **SPACE_NEG}}]
    makers = {"shop": screen_shop, "confirm": screen_confirm, "trade": screen_trade, "spawner": screen_spawner,
              "storage": screen_storage, "cosmetics": screen_cosmetics,
              "market": screen_market, "noir": screen_noir, "mtrade": screen_mtrade}
    for name, (ch, rows) in SCREENS.items():
        img = makers[name]()
        img.save(f"{tdir}/{name}.png")
        providers.append({"type": "bitmap", "file": f"zenith:gui_font/{name}.png", "height": img.height,
                          "ascent": 13, "chars": [ch]})
    wj(f"{pack}/assets/zenith/font/gui.json", {"providers": providers})
    print("fonds de menus :", len(SCREENS))


GOLD = "#FFD23A"
SELLC = "#FFB454"


def screen_market():
    """ZenithMarket /shop : onglets 1-7, grille 4 x 7, bas : pages / vendre / solde / aide"""
    img, d = base(6, None, None)
    for i in range(1, 8):
        frame(d, *slot_xy(i, 6))
    for r in range(1, 5):
        for c in range(1, 8):
            frame(d, *slot_xy(r * 9 + c, 6))
    frame(d, *slot_xy(45, 6))
    frame(d, *slot_xy(53, 6))
    frame(d, *slot_xy(48, 6), SELLC)
    frame(d, *slot_xy(49, 6), GOLD)
    frame(d, *slot_xy(50, 6))
    return img


def screen_mtrade():
    """échange : objet (13), achats (20-24, trait turquoise), ventes (29-33, trait ambre)"""
    img, d = base(6, None, None)
    panel(d, 40, 51, 135, 90, None)
    frame(d, *slot_xy(13, 6), GOLD)
    for i in range(20, 25):
        frame(d, *slot_xy(i, 6), TEAL)
    for i in range(29, 34):
        frame(d, *slot_xy(i, 6), SELLC)
    frame(d, *slot_xy(45, 6))
    frame(d, *slot_xy(49, 6), GOLD)
    return img


def screen_noir():
    """marchand louche : même pierre, bande du titre laiton, lots au centre (19-25)"""
    img, d = base(6, None, None)
    brass = (184, 162, 122)
    d.rectangle([4, 15, 40, 16], fill=brass)
    frame(d, *slot_xy(4, 6), brass)
    panel(d, 22, 50, 153, 72, None)
    for i in range(19, 26):
        frame(d, *slot_xy(i, 6), brass)
    frame(d, *slot_xy(49, 6), GOLD)
    return img


# ---------------------------------------------------------------- capes

CAPE_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "capes")


def build_capes(pack, wj):
    """capes de src/capes/<id>.png (texture de cape Minecraft, 64x32 ou plus grande, même découpage)"""
    a = f"{pack}/assets/zenith"
    os.makedirs(f"{a}/textures/item/cape", exist_ok=True)
    os.makedirs(f"{a}/models/item/cape", exist_ok=True)
    capes = ["saison1", "zenith", "galaxie"]      # objets de menu de ZenithCosmetics ; les autres capes : capes.py
    for cid in capes:
        shutil.copy(f"{CAPE_SRC}/{cid}.png", f"{a}/textures/item/cape/{cid}.png")
        t = f"zenith:item/cape/{cid}"
        # découpage vanilla (unités 64x32 -> uv 0-16 : u/4, v/2). Boîte 10 x 16 x 1 px ;
        # l'ItemDisplay tourne de 180° : la face sud est l'extérieur (dos du joueur), la nord l'intérieur
        uv = lambda x0, y0, x1, y1: [x0 / 4, y0 / 2, x1 / 4, y1 / 2]
        model = {
            "textures": {"0": t, "particle": t},
            "elements": [{
                "from": [3, 0, 7.5], "to": [13, 16, 8.5],
                "faces": {
                    "south": {"uv": uv(1, 1, 11, 17), "texture": "#0"},
                    "north": {"uv": uv(12, 1, 22, 17), "texture": "#0"},
                    "east": {"uv": uv(0, 1, 1, 17), "texture": "#0"},
                    "west": {"uv": uv(11, 1, 12, 17), "texture": "#0"},
                    "up": {"uv": uv(1, 0, 11, 1), "texture": "#0"},
                    "down": {"uv": uv(11, 0, 21, 1), "texture": "#0"},
                },
            }],
            "display": {"gui": {"rotation": [0, 0, 0], "scale": [0.8, 0.8, 0.8]}},
        }
        wj(f"{a}/models/item/cape/{cid}.json", model)
        wj(f"{a}/items/cape_{cid}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/cape/{cid}"}})
    print("capes :", ", ".join(capes))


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
