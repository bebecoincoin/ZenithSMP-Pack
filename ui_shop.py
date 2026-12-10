"""Boutique / trade façon « site web » dans un menu coffre (Java).

- polices zenith:t<Y> : le texte normal du jeu, mais posé à la hauteur Y du menu
  (sert à écrire des textes qui changent : prix, panier, noms…)
- fonds et calques (police zenith:gui) : page boutique, cartes, badges, barre, détail, trade
- images des produits (zenith:shop_<nom>) et leurs versions grandes (big_, bigr_, huge_)
- largeurs des caractères -> ZenithBoutique/src/main/resources/glyphs.json

Appelé par build.py.
"""
import json
import os
import zipfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
JAR = os.path.expanduser("~/.minecraft/versions/26.3/26.3.jar")
WIDTHS_OUT = os.path.expanduser("~/projects/ZenithBoutique/src/main/resources/glyphs.json")

W, H = 176, 222
# pierre sombre, comme ui_canvas / ui_extras
BG = (36, 38, 43)
PANEL = (44, 46, 52)
PANEL_HI = (62, 65, 72)
EDGE = (8, 9, 10)
SLOT = (22, 23, 26)
SLOT_HI = (54, 57, 63)
LABEL = (64, 64, 64)          # couleur du mot « Inventaire » : la bande le rend invisible
BUY = (34, 184, 184)          # turquoise Zenith (seul accent d'action)
GREEN = (46, 170, 92)
RED = (196, 58, 64)
GOLD = (245, 181, 58)

TAB_COLORS = ["#9B5CFF", "#F5B53A", "#FFD23A", "#55FF88", "#55C8FF", "#FF8800", "#C77DFF"]

Y_MIN, Y_MAX = 5, 216

GLYPHS = {
    "shop_bg": "", "tab_sel": "",
    "card3": "", "card3_tint": "", "card4": "", "card4_tint": "",
    "badge3": "", "badge4": "",
    "detail_bg": "", "trade_bg": "", "pay_off": "", "detail_tint": "",
}
BAR_W = 46
BAR_STEPS = 12   # bar_0 .. bar_12 :  ..


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def lighter(c, t=0.35):
    return mix(c, (255, 255, 255), t)


def darker(c, t=0.4):
    return mix(c, (0, 0, 0), t)


# ---------------------------------------------------------------- dessin

def frame(d, x, y, color=None, w=18, h=18):
    """case : creux sombre ; avec couleur : liseré coloré"""
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=SLOT)
    if color is None:
        d.line([(x, y), (x + w - 1, y)], fill=EDGE)
        d.line([(x, y), (x, y + h - 1)], fill=EDGE)
        d.line([(x + 1, y + h - 1), (x + w - 1, y + h - 1)], fill=SLOT_HI)
        d.line([(x + w - 1, y + 1), (x + w - 1, y + h - 1)], fill=SLOT_HI)
    else:
        # case spéciale : creux normal, trait de couleur en bas seulement
        c = hexc(color) if isinstance(color, str) else color
        frame(d, x, y, None, w, h)
        d.line([(x + 1, y + h - 2), (x + w - 2, y + h - 2)], fill=mix(c, SLOT, 0.25))


def button(d, x0, y0, x1, y1, c):
    d.rounded_rectangle([x0, y0, x1, y1], radius=2, fill=c, outline=darker(c, 0.55))
    d.line([(x0 + 2, y0 + 1), (x1 - 2, y0 + 1)], fill=lighter(c, 0.35))
    d.line([(x0 + 2, y1 - 1), (x1 - 2, y1 - 1)], fill=darker(c, 0.25))


def inset(d, x0, y0, x1, y1, fill=SLOT):
    d.rectangle([x0, y0, x1, y1], fill=fill)
    d.line([(x0, y0), (x1, y0)], fill=EDGE)
    d.line([(x0, y0), (x0, y1)], fill=EDGE)
    d.line([(x0 + 1, y1), (x1, y1)], fill=SLOT_HI)
    d.line([(x1, y0 + 1), (x1, y1)], fill=SLOT_HI)


def base(a1, a2):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=4, fill=BG, outline=EDGE)
    import random
    rnd = random.Random(7)
    for gy in range(3, H - 3, 2):
        for gx in range(3, W - 3, 2):
            r = rnd.random()
            if r < 0.2:
                d.rectangle([gx, gy, gx + 1, gy + 1], fill=mix(BG, EDGE, 0.18))
            elif r > 0.92:
                d.rectangle([gx, gy, gx + 1, gy + 1], fill=mix(BG, PANEL_HI, 0.25))
    d.line([(3, 1), (W - 4, 1)], fill=PANEL_HI)
    d.line([(1, 3), (1, H - 4)], fill=PANEL_HI)
    # bande du titre : pierre plus sombre + court liseré turquoise
    d.rectangle([3, 2, W - 4, 15], fill=mix(BG, EDGE, 0.3))
    d.rectangle([3, 15, 39, 16], fill=BUY)
    d.line([(40, 16), (W - 4, 16)], fill=EDGE)
    return img, d


def slot_tl(col, row):
    return 7 + 18 * col, 17 + 18 * row


def inv_tl(col, row):
    """case de l'inventaire du joueur : row 0..2 = sac, 3 = barre"""
    return 7 + 18 * col, (139 + 18 * row) if row < 3 else 197


def label_band(d):
    """bande où le jeu écrit « Inventaire » en gris 404040 : même couleur = invisible"""
    d.rectangle([3, 127, W - 4, 137], fill=LABEL)
    d.line([(3, 126), (W - 4, 126)], fill=EDGE)
    d.line([(3, 138), (W - 4, 138)], fill=EDGE)


def arrow(d, cx, cy, left, c):
    s = -1 if left else 1
    pts = [(cx - 3 * s, cy - 5), (cx + 3 * s, cy), (cx - 3 * s, cy + 5)]
    d.polygon(pts, fill=c)


def screen_shop():
    img, d = base("#7AF0FF", "#C77DFF")
    for i, col in enumerate(TAB_COLORS):
        frame(d, *slot_tl(i, 0), col)
    for i, left in ((7, True), (8, False)):
        x, y = slot_tl(i, 0)
        button(d, x + 1, y + 1, x + 16, y + 16, PANEL_HI)
        arrow(d, x + 8 + (0 if left else 1), y + 9, left, (220, 222, 235))
    d.rectangle([3, 35, W - 4, 125], fill=(20, 21, 29))
    label_band(d)
    # panier : 12 cases
    for r in range(2):
        for c in range(6):
            frame(d, *inv_tl(c, r))
    # bonus du panier
    x0, y0 = inv_tl(6, 0)
    d.rectangle([x0, y0, x0 + 53, y0 + 35], fill=PANEL, outline=EDGE)
    inset(d, x0 + 3, y0 + 12, x0 + 3 + BAR_W + 1, y0 + 16)
    for c in (6, 8):
        frame(d, *inv_tl(c, 1), GOLD)
    # vider / livré à / payer
    x, y = inv_tl(0, 2)
    button(d, x + 1, y + 1, x + 34, y + 16, RED)
    x, y = inv_tl(2, 2)
    d.rectangle([x, y + 1, x + 71, y + 16], fill=PANEL)
    x, y = inv_tl(6, 2)
    button(d, x + 1, y + 1, x + 52, y + 16, BUY)
    # barre du bas : PB, coins, fermer
    for c0, n, col in ((0, 3, "#C77DFF"), (4, 2, "#F5B53A")):
        x, y = inv_tl(c0, 3)
        frame(d, x, y, col)
        d.rectangle([x + 18, y + 1, x + 18 * (n + 1) - 1, y + 16], fill=PANEL)
    x, y = inv_tl(8, 3)
    button(d, x + 1, y + 1, x + 16, y + 16, RED)
    d.line([(x + 5, y + 5), (x + 12, y + 12)], fill=(255, 235, 235), width=2)
    d.line([(x + 12, y + 5), (x + 5, y + 12)], fill=(255, 235, 235), width=2)
    return img


def card(width):
    """carte (sans couleur) : fond, creux de l'image, bouton violet"""
    img = Image.new("RGBA", (width, 125), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([1, 35, width - 2, 124], fill=PANEL, outline=EDGE)
    d.rectangle([3, 47, width - 4, 78], fill=(26, 27, 37))
    d.line([(3, 106), (width - 4, 106)], fill=(26, 27, 37))
    button(d, 3, 108, width - 4, 122, BUY)
    return img


def card_tint(width):
    """calque blanc teinté par le jeu à la couleur de l'offre : bord, liseré, halo"""
    img = Image.new("RGBA", (width, 125), (0, 0, 0, 0))
    px = img.load()
    cx, cy = width / 2 - 0.5, 62
    for y in range(47, 79):
        for x in range(3, width - 3):
            dist = ((x - cx) ** 2 + ((y - cy) * 1.15) ** 2) ** 0.5
            a = max(0.0, 1 - dist / 24) ** 1.6
            if a > 0:
                px[x, y] = (255, 255, 255, int(110 * a))
    d = ImageDraw.Draw(img)
    d.rectangle([1, 35, width - 2, 124], outline=(255, 255, 255, 150))
    d.rectangle([2, 36, width - 3, 37], fill=(255, 255, 255, 255))
    return img


def badge(width):
    img = Image.new("RGBA", (width, 47), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([2, 36, width - 3, 46], fill=(255, 255, 255, 255))
    d.line([(2, 46), (width - 3, 46)], fill=(170, 170, 170, 255))
    return img


def bar(n):
    img = Image.new("RGBA", (W, 157), (0, 0, 0, 0))
    if n:
        d = ImageDraw.Draw(img)
        x0 = 7 + 18 * 6 + 4
        d.rectangle([x0, 152, x0 + n - 1, 155], fill=(255, 255, 255, 255))
        d.line([(x0, 152), (x0 + n - 1, 152)], fill=(255, 255, 255, 255))
    return img


def tab_sel():
    img = Image.new("RGBA", (18, 35), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 17, 17, 34], outline=(255, 255, 255, 255))
    d.rectangle([1, 18, 16, 33], outline=(255, 255, 255, 120))
    d.line([(6, 34), (11, 34)], fill=(255, 255, 255, 255))
    return img


def pay_off():
    """bouton Payer grisé (panier vide)"""
    img = Image.new("RGBA", (W, 193), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x, y = inv_tl(6, 2)
    button(d, x + 1, y + 1, x + 52, y + 16, (58, 60, 76))
    return img


def screen_detail():
    img, d = base("#7AF0FF", "#C77DFF")
    d.rectangle([7, 17, 60, 88], fill=PANEL, outline=EDGE)
    d.rectangle([9, 19, 58, 70], fill=(26, 27, 37))
    d.rectangle([63, 17, 168, 88], fill=PANEL, outline=EDGE)
    button(d, 7, 91, 114, 122, GREEN)
    button(d, 117, 91, 168, 122, RED)
    label_band(d)
    d.rectangle([7, 141, 168, 212], fill=PANEL, outline=EDGE)
    return img


def detail_tint():
    img = Image.new("RGBA", (W, 89), (0, 0, 0, 0))
    px = img.load()
    cx, cy = 33.5, 44
    for y in range(19, 71):
        for x in range(9, 59):
            dist = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            a = max(0.0, 1 - dist / 28) ** 1.5
            if a > 0:
                px[x, y] = (255, 255, 255, int(120 * a))
    d = ImageDraw.Draw(img)
    d.rectangle([7, 17, 60, 88], outline=(255, 255, 255, 160))
    d.rectangle([8, 18, 59, 19], fill=(255, 255, 255, 255))
    return img


def screen_trade():
    img, d = base("#55C8FF", "#FFB347")
    blue, orange = hexc("#55C8FF"), hexc("#FFB347")
    d.rectangle([5, 16, 78, 89], fill=mix(BG, blue, 0.10), outline=mix(BG, blue, 0.45))
    d.rectangle([97, 16, 170, 89], fill=mix(BG, orange, 0.10), outline=mix(BG, orange, 0.45))
    for r in range(4):
        for c in range(4):
            frame(d, *slot_tl(c, r))
            frame(d, *slot_tl(5 + c, r))
    # milieu : état de l'autre joueur + flèches
    frame(d, *slot_tl(4, 0), "#FFFFFF")
    x, y = slot_tl(4, 1)
    for k, (left, c) in enumerate(((False, blue), (True, orange))):
        arrow(d, x + 9, y + 10 + 14 * k, left, c)
        d.line([(x + 3, y + 10 + 14 * k), (x + 14, y + 10 + 14 * k)], fill=c)
    # bas : pièces / PB de chaque côté, prêt, annuler
    for row, col in ((4, "#FFD23A"), (5, "#C77DFF")):
        frame(d, *slot_tl(0, row), col)
        frame(d, *slot_tl(8, row), col)
        x, y = slot_tl(1, row)
        inset(d, x + 1, y + 2, x + 53, y + 15, (20, 21, 29))
        x, y = slot_tl(5, row)
        inset(d, x, y + 2, x + 52, y + 15, (20, 21, 29))
    x, y = slot_tl(4, 4)
    button(d, x, y, x + 17, y + 17, GREEN)
    x, y = slot_tl(4, 5)
    button(d, x, y, x + 17, y + 17, RED)
    d.line([(x + 5, y + 5), (x + 12, y + 12)], fill=(255, 235, 235), width=2)
    d.line([(x + 12, y + 5), (x + 5, y + 12)], fill=(255, 235, 235), width=2)
    # inventaire du joueur (visible)
    d.line([(4, 126), (W - 5, 126)], fill=PANEL_HI)
    for r in range(4):
        for c in range(9):
            frame(d, *inv_tl(c, r))
    return img


# ---------------------------------------------------------------- polices de texte

def _cells(img, cw, ch, chars_rows):
    out = {}
    for r, row in enumerate(chars_rows):
        for c, chname in enumerate(row):
            if chname in ("\u0000", " "):
                continue
            out[chname] = img.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
    return out


def _adv(cell, scale=1.0):
    a = cell.split()[-1].load()
    w = 0
    for x in range(cell.width - 1, -1, -1):
        if any(a[x, y] for y in range(cell.height)):
            w = x + 1
            break
    return int(0.5 + w * scale) + 1


ACCENTS = "àâäçéèêëîïôöùûüÿœæÀÂÄÇÉÈÊËÎÏÔÖÙÛÜŸŒÆ"
SYMBOLS = "€·•▶◀✔❌…⇄◆★●■»←→"


def build_text_fonts(pack, wj):
    z = zipfile.ZipFile(JAR)
    default = json.loads(z.read("assets/minecraft/font/include/default.json"))
    prov = {p["file"].split("/")[-1]: p for p in default["providers"] if p["type"] == "bitmap"}

    def load(name):
        from io import BytesIO
        return Image.open(BytesIO(z.read(f"assets/minecraft/textures/font/{name}"))).convert("RGBA")

    ascii_img = load("ascii.png")
    acc_img, nl_img = load("accented.png"), load("nonlatin_european.png")
    acc = _cells(acc_img, acc_img.width // 16, acc_img.height // len(prov["accented.png"]["chars"]),
                 prov["accented.png"]["chars"])
    nl = _cells(nl_img, 8, 8, prov["nonlatin_european.png"]["chars"])
    asc = _cells(ascii_img, 8, 8, prov["ascii.png"]["chars"])

    tdir = f"{pack}/assets/zenith/textures/font_txt"
    os.makedirs(tdir, exist_ok=True)
    ascii_img.save(f"{tdir}/ascii.png")

    def strip(cells, wanted, cw, ch, name):
        chars = [c for c in wanted if c in cells]
        img = Image.new("RGBA", (cw * 16, ch * ((len(chars) + 15) // 16)), (0, 0, 0, 0))
        rows = []
        for i, c in enumerate(chars):
            img.paste(cells[c], ((i % 16) * cw, (i // 16) * ch))
        for r in range((len(chars) + 15) // 16):
            row = chars[r * 16:(r + 1) * 16]
            rows.append("".join(row) + "\u0000" * (16 - len(row)))
        img.save(f"{tdir}/{name}.png")
        return rows, chars

    acc_rows, acc_chars = strip(acc, ACCENTS, acc_img.width // 16, acc_img.height // len(prov["accented.png"]["chars"]), "accents")
    sym_rows, sym_chars = strip(nl, SYMBOLS, 8, 8, "symbols")
    acc_h = prov["accented.png"].get("height", 8)
    acc_scale = acc_h / (acc_img.height // len(prov["accented.png"]["chars"]))

    widths = {" ": 4}
    for c, cell in asc.items():
        if c not in widths:
            widths[c] = _adv(cell)
    for c in acc_chars:
        widths[c] = _adv(acc[c], acc_scale)
    for c in sym_chars:
        widths[c] = _adv(nl[c])

    for y in range(Y_MIN, Y_MAX + 1):
        sh = 6 - y
        wj(f"{pack}/assets/zenith/font/t{y}.json", {"providers": [
            {"type": "space", "advances": {" ": 4}},
            {"type": "bitmap", "file": "zenith:font_txt/ascii.png", "ascent": 7 + sh, "chars": prov["ascii.png"]["chars"]},
            {"type": "bitmap", "file": "zenith:font_txt/accents.png", "height": acc_h,
             "ascent": prov["accented.png"]["ascent"] + sh, "chars": acc_rows},
            {"type": "bitmap", "file": "zenith:font_txt/symbols.png", "ascent": 7 + sh, "chars": sym_rows},
        ]})
    print("polices de texte :", Y_MAX - Y_MIN + 1, "hauteurs,", len(widths), "caractères")
    return widths


# ---------------------------------------------------------------- calques et fonds

def build_layers(pack, wj):
    tdir = f"{pack}/assets/zenith/textures/gui_font"
    os.makedirs(tdir, exist_ok=True)
    fp = f"{pack}/assets/zenith/font/gui.json"
    font = json.load(open(fp))
    imgs = {
        "shop_bg": screen_shop(), "tab_sel": tab_sel(),
        "card3": card(54), "card3_tint": card_tint(54), "card4": card(72), "card4_tint": card_tint(72),
        "badge3": badge(54), "badge4": badge(72),
        "detail_bg": screen_detail(), "trade_bg": screen_trade(), "pay_off": pay_off(), "detail_tint": detail_tint(),
    }
    names = dict(GLYPHS)
    for n in range(BAR_STEPS + 1):
        names[f"bar_{n}"] = chr(0xE420 + n)
        imgs[f"bar_{n}"] = bar(round(BAR_W * n / BAR_STEPS))
    adv = {}
    for name, ch in names.items():
        img = imgs[name]
        img.save(f"{tdir}/z_{name}.png")
        font["providers"].append({"type": "bitmap", "file": f"zenith:gui_font/z_{name}.png", "height": img.height,
                                  "ascent": 13, "chars": [ch]})
        adv[name] = _adv(img)
    wj(fp, font)
    print("calques boutique :", len(names))
    return names, adv


# ---------------------------------------------------------------- images des produits

SPRITES = ["pb_1", "pb_2", "pb_3", "pb_4", "pb_5", "pb_6",
           "grade_chevalier", "grade_noble", "grade_roi", "grade_empereur"]
MODELS3D = {
    "key_rare": "zenith:item/key/rare", "key_epic": "zenith:item/key/epic", "key_zenith": "zenith:item/key/zenith",
    "cape_zenith": "zenith:item/cape/zenith", "spawner": "minecraft:block/spawner",
}
SPAWNER_GUI = {"rotation": [30, 225, 0], "translation": [0, 0, 0], "scale": [0.625] * 3}


def _ui_sprites():
    """petites icônes 16x16 du trade"""
    out = {}

    def new():
        img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        return img, ImageDraw.Draw(img)

    img, d = new()
    d.rounded_rectangle([1, 1, 14, 14], radius=3, fill=(46, 170, 92), outline=(18, 80, 40))
    d.line([(4, 8), (7, 11), (12, 4)], fill=(255, 255, 255), width=2)
    out["ready_on"] = img
    img, d = new()
    d.rounded_rectangle([1, 1, 14, 14], radius=3, fill=(70, 72, 90), outline=(30, 31, 40))
    d.line([(5, 4), (10, 4)], fill=(230, 230, 240))
    d.line([(5, 11), (10, 11)], fill=(230, 230, 240))
    d.polygon([(5, 5), (10, 5), (8, 8), (7, 8)], fill=(245, 181, 58))
    d.polygon([(7, 8), (8, 8), (10, 10), (5, 10)], fill=(245, 181, 58))
    out["ready_off"] = img
    img, d = new()
    d.ellipse([2, 2, 13, 13], fill=(245, 196, 58), outline=(150, 100, 20))
    d.ellipse([4, 4, 11, 11], outline=(255, 230, 140))
    d.line([(7, 5), (7, 10)], fill=(150, 100, 20))
    out["coin"] = img
    img, d = new()
    d.polygon([(8, 1), (13, 5), (8, 15), (3, 5)], fill=(155, 92, 255), outline=(70, 30, 140))
    d.polygon([(8, 1), (10, 5), (8, 15)], fill=(200, 160, 255))
    out["pb"] = img
    return out


def build_images(pack, wj):
    a = f"{pack}/assets/zenith"
    os.makedirs(f"{a}/textures/item/shop", exist_ok=True)
    os.makedirs(f"{a}/models/item/shop", exist_ok=True)
    parents = {}
    for n in SPRITES:
        Image.open(f"{HERE}/src/shop/{n}.png").convert("RGBA").save(f"{a}/textures/item/shop/{n}.png")
        wj(f"{a}/models/item/shop/{n}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"zenith:item/shop/{n}"}})
        parents[n] = (f"zenith:item/shop/{n}", {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]})
    for n, img in _ui_sprites().items():
        img.save(f"{a}/textures/item/shop/ui_{n}.png")
        wj(f"{a}/models/item/shop/ui_{n}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"zenith:item/shop/ui_{n}"}})
        wj(f"{a}/items/ui_{n}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/shop/ui_{n}"}})
    for n, parent in MODELS3D.items():
        if n == "spawner":
            gui = SPAWNER_GUI
        else:
            ns, path = parent.split(":")
            gui = json.load(open(f"{pack}/assets/{ns}/models/{path}.json")).get("display", {}).get("gui", {})
        parents[n] = (parent, gui)

    count = 0
    for n, (parent, gui) in parents.items():
        wj(f"{a}/items/shop_{n}.json", {"model": {"type": "minecraft:model", "model": parent}})
        for prefix, k, dx in (("big", 2.0, 0), ("bigr", 2.0, 9), ("huge", 3.0, 0)):
            g = {"rotation": list(gui.get("rotation", [0, 0, 0])),
                 "translation": [v * k for v in gui.get("translation", [0, 0, 0])],
                 "scale": [v * k for v in gui.get("scale", [1, 1, 1])]}
            g["translation"][0] += dx
            wj(f"{a}/models/item/shop/{prefix}_{n}.json", {"parent": parent, "display": {"gui": g}})
            wj(f"{a}/items/{prefix}_{n}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/shop/{prefix}_{n}"}})
            count += 1
    print("images boutique :", len(parents), "+", count, "grandes")


def build(pack, wj):
    widths = build_text_fonts(pack, wj)
    names, adv = build_layers(pack, wj)
    build_images(pack, wj)
    os.makedirs(os.path.dirname(WIDTHS_OUT), exist_ok=True)
    with open(WIDTHS_OUT, "w", encoding="utf-8") as f:
        json.dump({"y_min": Y_MIN, "y_max": Y_MAX, "chars": widths,
                   "glyphs": {n: {"char": names[n], "advance": adv[n]} for n in names}}, f, ensure_ascii=False, indent=0)
    print("largeurs ->", WIDTHS_OUT)
