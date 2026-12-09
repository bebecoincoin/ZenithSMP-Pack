"""Boutique dans une fenêtre de dialogue (comme les grands serveurs) : tout est dessiné avec des polices du pack.

Le plugin envoie une fenêtre de dialogue dont le corps est un seul texte de 32 lignes de 9 px :
- la ligne 0 dessine le fond, les cartes, les onglets et les grandes images (police zenith:cv, hauteur fixe) ;
- les textes et les petites icônes vont sur la ligne de leur hauteur (polices zenith:o0..o8 et zenith:i0..i8,
  décalées de 0 à 8 px vers le bas) ;
- les zones cliquables sont des espaces invisibles avec une action de clic, posés ligne par ligne.

Toutes les positions ci-dessous sont reprises telles quelles par ShopDialog.java.
"""
import json
import os
import zipfile
from io import BytesIO

from PIL import Image, ImageDraw

import ui_shop

HERE = os.path.dirname(os.path.abspath(__file__))
JAR = os.path.expanduser("~/.minecraft/versions/26.3/26.3.jar")

W, H = 440, 288
TAB_W, TAB_H, TAB_GAP = 70, 26, 4
CARD_W, CARD_Y = 106, 30
SIDE_X = 332
BAR_X, BAR_Y, BAR_W, BAR_STEPS = 339, 68, 94, 20
BIG, BIG_TOP = 64, 41
HUGE, HUGE_TOP = 128, 37
BADGE_WIDTHS = list(range(14, 108, 2))

BG = (20, 21, 28)
PANEL = (33, 35, 46)
PANEL_HI = (52, 55, 72)
EDGE = (9, 10, 14)
WELL = (25, 26, 35)
GRAY_BTN = (58, 61, 77)
BUY = (139, 61, 255)
TRACK = (14, 15, 20)


def lighter(c, t):
    return tuple(int(c[i] + (255 - c[i]) * t) for i in range(3))


def darker(c, t):
    return tuple(int(c[i] * (1 - t)) for i in range(3))


def button(d, x0, y0, x1, y1, c):
    d.rectangle([x0, y0, x1, y1], fill=c, outline=darker(c, 0.55))
    d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=lighter(c, 0.25))
    d.line([(x0 + 1, y1 - 1), (x1 - 1, y1 - 1)], fill=darker(c, 0.25))


def box(d, x0, y0, x1, y1, fill=PANEL):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=EDGE)
    d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=PANEL_HI)


# ---------------------------------------------------------------- dessins

def background():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # colonne de droite : page, bonus, panier
    box(d, SIDE_X, 30, W - 1, 47)
    for x0, left in ((SIDE_X + 2, True), (W - 20, False)):
        button(d, x0, 32, x0 + 17, 45, GRAY_BTN)
        cx, cy, s = x0 + 9, 38, -1 if left else 1
        d.polygon([(cx - 2 * s, cy - 4), (cx + 2 * s, cy), (cx - 2 * s, cy + 4)], fill=(230, 232, 240))
    box(d, SIDE_X, 51, W - 1, 121)
    d.rectangle([BAR_X - 1, BAR_Y - 1, BAR_X + BAR_W, BAR_Y + 3], fill=TRACK, outline=EDGE)
    d.line([(SIDE_X + 4, 75), (W - 5, 75)], fill=EDGE)
    for y in (78, 100):
        d.rectangle([SIDE_X + 4, y - 1, SIDE_X + 21, y + 16], fill=TRACK, outline=EDGE)
    box(d, SIDE_X, 125, W - 1, H - 1)
    d.line([(SIDE_X + 4, 139), (W - 5, 139)], fill=EDGE)
    d.line([(SIDE_X + 4, 236), (W - 5, 236)], fill=EDGE)
    button(d, SIDE_X + 3, 261, W - 4, 278, BUY)
    return img


def tab():
    """onglet blanc, teinté par le jeu à la couleur de la catégorie (dégradé clair -> foncé)"""
    img = Image.new("RGBA", (TAB_W, TAB_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for y in range(TAB_H):
        v = int(255 - 70 * y / (TAB_H - 1))
        d.line([(0, y), (TAB_W - 1, y)], fill=(v, v, v, 255))
    d.rectangle([0, 0, TAB_W - 1, TAB_H - 1], outline=(110, 110, 110, 255))
    d.line([(1, 1), (TAB_W - 2, 1)], fill=(255, 255, 255, 255))
    d.line([(1, TAB_H - 2), (TAB_W - 2, TAB_H - 2)], fill=(150, 150, 150, 255))
    return img


def tab_sel():
    img = Image.new("RGBA", (TAB_W, TAB_H + 5), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, TAB_W - 1, TAB_H - 1], outline=(255, 255, 255, 255))
    d.rectangle([1, 1, TAB_W - 2, TAB_H - 2], outline=(255, 255, 255, 255))
    cx = TAB_W // 2
    d.polygon([(cx - 4, TAB_H), (cx + 4, TAB_H), (cx, TAB_H + 4)], fill=(255, 255, 255, 255))
    return img


def tab_dim():
    """voile sombre sur les onglets non choisis"""
    img = Image.new("RGBA", (TAB_W, TAB_H), (0, 0, 0, 70))
    return img


def card():
    h = H - CARD_Y
    img = Image.new("RGBA", (CARD_W, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, CARD_W - 1, h - 1], fill=PANEL, outline=EDGE)
    d.rectangle([3, 3, CARD_W - 4, 82], fill=WELL, outline=EDGE)
    d.line([(6, 190 - CARD_Y), (CARD_W - 7, 190 - CARD_Y)], fill=EDGE)
    button(d, 3, 234 - CARD_Y, CARD_W - 4, 251 - CARD_Y, GRAY_BTN)
    button(d, 3, 261 - CARD_Y, CARD_W - 4, 278 - CARD_Y, BUY)
    return img


def card_tint():
    """lueur de couleur derrière l'image + liseré du haut (blanc, teinté par le jeu)"""
    h = H - CARD_Y
    img = Image.new("RGBA", (CARD_W, h), (0, 0, 0, 0))
    px = img.load()
    cx, cy = CARD_W / 2 - 0.5, 43
    for y in range(4, 82):
        for x in range(4, CARD_W - 4):
            dist = ((x - cx) ** 2 + ((y - cy) * 1.1) ** 2) ** 0.5
            a = 0.18 + 0.55 * max(0.0, 1 - dist / 58) ** 1.4
            px[x, y] = (255, 255, 255, int(255 * a * 0.55))
    d = ImageDraw.Draw(img)
    d.line([(1, 0), (CARD_W - 2, 0)], fill=(255, 255, 255, 255))
    d.line([(1, 1), (CARD_W - 2, 1)], fill=(255, 255, 255, 140))
    return img


def buy_off():
    img = Image.new("RGBA", (CARD_W, 18), (0, 0, 0, 0))
    button(ImageDraw.Draw(img), 3, 0, CARD_W - 4, 17, (62, 64, 80))
    return img


def pay_off():
    img = Image.new("RGBA", (W - SIDE_X, 18), (0, 0, 0, 0))
    button(ImageDraw.Draw(img), 3, 0, W - SIDE_X - 4, 17, (62, 64, 80))
    return img


def badge(w):
    img = Image.new("RGBA", (w, 11), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, 10], fill=(255, 255, 255, 255), outline=(120, 120, 120, 255))
    d.line([(1, 9), (w - 2, 9)], fill=(190, 190, 190, 255))
    return img


def detail_panel():
    w, h = SIDE_X - 6, H - CARD_Y
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], fill=PANEL, outline=EDGE)
    d.rectangle([3, 3, 140, 140], fill=WELL, outline=EDGE)
    d.line([(6, 146), (w - 7, 146)], fill=EDGE)
    button(d, 3, 234 - CARD_Y, w - 4, 251 - CARD_Y, BUY)
    button(d, 3, 261 - CARD_Y, w - 4, 278 - CARD_Y, GRAY_BTN)
    return img


def detail_tint():
    w, h = SIDE_X - 6, H - CARD_Y
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    cx = cy = 71.5
    for y in range(4, 140):
        for x in range(4, 140):
            dist = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            a = 0.18 + 0.55 * max(0.0, 1 - dist / 90) ** 1.4
            px[x, y] = (255, 255, 255, int(255 * a * 0.55))
    d = ImageDraw.Draw(img)
    d.line([(1, 0), (w - 2, 0)], fill=(255, 255, 255, 255))
    d.line([(1, 1), (w - 2, 1)], fill=(255, 255, 255, 140))
    return img


def bar(n):
    img = Image.new("RGBA", (max(1, n), 3), (0, 0, 0, 0))
    if n:
        ImageDraw.Draw(img).rectangle([0, 0, n - 1, 2], fill=(255, 255, 255, 255))
    return img


# ---------------------------------------------------------------- images des offres

def _jar_img(z, path):
    return Image.open(BytesIO(z.read(path))).convert("RGBA")


def source_images(pack):
    """nom -> image carrée (grande), pour les cartes et les icônes"""
    z = zipfile.ZipFile(JAR)
    out = {}
    for n in ("pb_1", "pb_2", "pb_3", "pb_4", "pb_5", "pb_6", "grade_chevalier", "grade_noble", "grade_roi", "grade_empereur"):
        out[n] = Image.open(f"{HERE}/src/shop/{n}.png").convert("RGBA")
    for n in ("key_rare", "key_epic", "key_zenith", "crate_rare", "crate_epic", "crate_zenith", "crate_spawner", "crate_vote"):
        out[n] = Image.open(f"{HERE}/src/icons/{n}.png").convert("RGBA")
    cape = Image.open(f"{pack}/assets/zenith/textures/item/cape/zenith.png").convert("RGBA").crop((0, 0, 20, 32))
    sq = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    sq.paste(cape, (6, 0))
    out["cape_zenith"] = sq
    # cage du spawner : trop sombre en petit, on l'éclaircit et on met des flammes dedans
    sp = _jar_img(z, "assets/minecraft/textures/block/spawner.png")
    px = sp.load()
    for y in range(sp.height):
        for x in range(sp.width):
            r, g, b, al = px[x, y]
            if al:
                px[x, y] = (min(255, r * 2 + 20), min(255, g * 2 + 25), min(255, b * 2 + 40), al)
    inner = Image.new("RGBA", sp.size, (0, 0, 0, 0))
    ImageDraw.Draw(inner).rectangle([3, 4, 12, 13], fill=(255, 120, 30, 200))
    ImageDraw.Draw(inner).rectangle([5, 7, 10, 13], fill=(255, 210, 80, 230))
    inner.alpha_composite(sp)
    out["spawner"] = inner
    for n in ("blaze_powder", "bone", "name_tag", "experience_bottle", "nether_star", "diamond", "emerald",
              "totem_of_undying", "golden_apple", "feather", "iron_helmet", "golden_helmet", "diamond_helmet",
              "netherite_helmet", "amethyst_shard", "firework_rocket", "gold_ingot"):
        out[n] = _jar_img(z, f"assets/minecraft/textures/item/{n}.png")
    out["clock"] = _jar_img(z, "assets/minecraft/textures/item/clock_00.png")
    out["pb"] = Image.open(f"{pack}/assets/zenith/textures/item/shop/ui_pb.png").convert("RGBA")
    out["coin"] = Image.open(f"{pack}/assets/zenith/textures/item/shop/ui_coin.png").convert("RGBA")
    return out


def fit(img, size):
    """redimensionne en gardant le pixel art net quand c'est possible"""
    w = img.width
    if w <= size and size % w == 0:
        return img.resize((size, size), Image.NEAREST)
    if w > size and w % size == 0 and w <= 64:
        return img.resize((size, size), Image.NEAREST)
    bbox = img.getbbox()
    if bbox and w > 64:
        img = img.crop(bbox)
        s = max(img.width, img.height)
        sq = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        sq.paste(img, ((s - img.width) // 2, (s - img.height) // 2))
        img = sq
    return img.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------- polices

def build(pack, wj):
    a = f"{pack}/assets/zenith"
    tdir = f"{a}/textures/canvas"
    os.makedirs(tdir, exist_ok=True)
    glyphs, adv = {}, {}
    providers = []
    code = [0xE700]

    def add(name, img, top, font_providers=None):
        ch = chr(code[0])
        code[0] += 1
        img.save(f"{tdir}/{name}.png")
        (font_providers if font_providers is not None else providers).append(
            {"type": "bitmap", "file": f"zenith:canvas/{name}.png", "height": img.height, "ascent": 7 - top, "chars": [ch]})
        glyphs[name] = ch
        adv[name] = ui_shop._adv(img)

    add("bg", background(), 0)
    add("tab", tab(), 0)
    add("tab_sel", tab_sel(), 0)
    add("tab_dim", tab_dim(), 0)
    add("card", card(), CARD_Y)
    add("card_tint", card_tint(), CARD_Y)
    add("buy_off", buy_off(), 261)
    add("pay_off", pay_off(), 261)
    add("detail", detail_panel(), CARD_Y)
    add("detail_tint", detail_tint(), CARD_Y)
    for w in BADGE_WIDTHS:
        add(f"badge_{w}", badge(w), CARD_Y + 5)
    for n in range(BAR_STEPS + 1):
        add(f"bar_{n}", bar(round(BAR_W * n / BAR_STEPS)), BAR_Y)

    images = source_images(pack)
    for n, img in images.items():
        add(f"big_{n}", fit(img, BIG), BIG_TOP)
        add(f"huge_{n}", fit(img, HUGE), HUGE_TOP)
    wj(f"{a}/font/cv.json", {"providers": providers})

    # petites icônes, posées sur la ligne de leur hauteur (décalage 0..8)
    icon_dir = f"{tdir}/icons"
    os.makedirs(icon_dir, exist_ok=True)
    icons, icon_adv = {}, {}
    for n, img in images.items():
        small = fit(img, 16)
        small.save(f"{icon_dir}/{n}.png")
        icons[n] = chr(0xE900 + len(icons))
        icon_adv[n] = ui_shop._adv(small)
    for off in range(9):
        wj(f"{a}/font/i{off}.json", {"providers": [
            {"type": "bitmap", "file": f"zenith:canvas/icons/{n}.png", "height": 16, "ascent": 7 - off, "chars": [ch]}
            for n, ch in icons.items()]})

    # textes décalés de 0..8 px (mêmes images que les polices t<Y>)
    base = json.load(open(f"{a}/font/t10.json"))
    for off in range(9):
        provs = []
        for p in base["providers"]:
            p = dict(p)
            if p["type"] == "bitmap":
                # t10 : décalage de +4 par rapport au texte normal ; on veut +off
                p["ascent"] = p["ascent"] + 4 - off
            provs.append(p)
        wj(f"{a}/font/o{off}.json", {"providers": provs})

    path = ui_shop.WIDTHS_OUT
    data = json.load(open(path, encoding="utf-8"))
    data["canvas"] = {
        "glyphs": {n: {"char": glyphs[n], "advance": adv[n]} for n in glyphs},
        "icons": {n: {"char": icons[n], "advance": icon_adv[n]} for n in icons},
        "badges": BADGE_WIDTHS,
        "bar_steps": BAR_STEPS,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=0)
    print("boutique (dialogue) :", len(glyphs), "dessins,", len(icons), "icônes")
