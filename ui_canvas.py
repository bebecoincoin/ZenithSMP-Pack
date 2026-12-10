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

W, H = 660, 378
RAIL_W, TAB_W, TAB_H, TAB_Y, TAB_STEP = 110, 106, 40, 54, 44
MAIN_X, MAIN_W = 116, 384
CARD_W, CARD_Y, CARD_STEP = 124, 54, 130
SIDE_X = 506
BAR_X, BAR_Y, BAR_W, BAR_STEPS = 513, 76, 140, 28
BIG, BIG_TOP = 96, 59
HUGE, HUGE_TOP = 128, 63
MID, MID_TOP = 40, 4
BTN_Y, BTN_H = 348, 24
BADGE_Y = 61
BADGE_WIDTHS = list(range(14, 124, 2))
TTL_W, TTL_H = 72, 30          # titre 3D dans un onglet (après l'icône)

# Palette « ardoise des profondeurs » (comme le site) : pierre sombre, un seul turquoise pour agir,
# l'or seulement pour l'argent. Pas de dégradé arc-en-ciel, pas d'étoiles.
NAVY = (27, 29, 33)          # fond des colonnes (ardoise)
PANEL = (36, 38, 43)         # panneaux
PANEL_HI = (58, 61, 68)      # arête claire (haut / gauche)
PANEL_LO = (20, 21, 24)      # arête sombre (bas / droite)
EDGE = (8, 9, 10)
WELL = (22, 23, 26)          # creux des images
GRAY_BTN = (52, 55, 62)
GOLD = (240, 180, 60)
GREEN_BTN = (24, 150, 150)   # Payer : turquoise foncé
TRACK = (14, 15, 17)
TEAL = (34, 184, 184)
CYAN, VIOLET = TEAL, TEAL    # anciens noms (bouton principal uni)


def lighter(c, t):
    return tuple(int(c[i] + (255 - c[i]) * t) for i in range(3))


def darker(c, t):
    return tuple(int(c[i] * (1 - t)) for i in range(3))


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def soft_rect(d, x0, y0, x1, y1, fill, outline):
    """rectangle aux coins coupés"""
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        d.point((x, y), fill=(0, 0, 0, 0))


def button(img, x0, y0, x1, y1, c=None):
    """bouton plein façon bouton Minecraft : relief clair en haut, épaisseur sombre en bas"""
    d = ImageDraw.Draw(img)
    base = c if c else TEAL
    d.rectangle([x0, y0, x1, y1], fill=base + (255,), outline=EDGE + (255,))
    d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=lighter(base, 0.35) + (255,))
    d.line([(x0 + 1, y0 + 1), (x0 + 1, y1 - 2)], fill=lighter(base, 0.18) + (255,))
    d.rectangle([x0 + 1, y1 - 2, x1 - 1, y1 - 1], fill=darker(base, 0.45) + (255,))


def box(img, x0, y0, x1, y1, fill=PANEL, stars=0):
    """panneau de pierre : grain 2x2 discret (comme une texture de bloc), arêtes en relief"""
    import random
    d = ImageDraw.Draw(img)
    soft_rect(d, x0, y0, x1, y1, fill, EDGE)
    rnd = random.Random(x0 * 1000 + y0)
    for gy in range(y0 + 2, y1 - 1, 2):
        for gx in range(x0 + 2, x1 - 1, 2):
            r = rnd.random()
            if r < 0.22:
                c = darker(fill, 0.12)
            elif r > 0.9:
                c = lighter(fill, 0.05)
            else:
                continue
            d.rectangle([gx, gy, min(gx + 1, x1 - 2), min(gy + 1, y1 - 2)], fill=c)
    d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=PANEL_HI)
    d.line([(x0 + 1, y0 + 1), (x0 + 1, y1 - 1)], fill=mix(fill, PANEL_HI, 0.5))
    d.line([(x0 + 1, y1 - 1), (x1 - 1, y1 - 1)], fill=PANEL_LO)
    d.line([(x1 - 1, y0 + 1), (x1 - 1, y1 - 1)], fill=PANEL_LO)


def overlay(img, glyph, x, y):
    img.alpha_composite(glyph, (x, y))


# ---------------------------------------------------------------- dessins

def background():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # colonne de gauche : logo + solde
    box(img, 0, 0, RAIL_W - 1, 47, NAVY, stars=30)
    box(img, 0, 320, RAIL_W - 1, H - 1, NAVY, stars=12)
    # colonne de droite : page, bonus, panier
    box(img, SIDE_X, 0, W - 1, 47, NAVY, stars=16)
    for x0, left in ((SIDE_X + 5, True), (W - 30, False)):
        button(img, x0, 22, x0 + 24, 42, GRAY_BTN)
        cx, cy, s = x0 + 12, 32, -1 if left else 1
        d.polygon([(cx - 2 * s, cy - 4), (cx + 2 * s, cy), (cx - 2 * s, cy + 4)], fill=(230, 232, 240))
    box(img, SIDE_X, 54, W - 1, 146)
    d.rectangle([BAR_X - 1, BAR_Y - 1, BAR_X + BAR_W, BAR_Y + 4], fill=TRACK, outline=EDGE)
    for y in (88, 110):
        d.rectangle([SIDE_X + 6, y - 1, SIDE_X + 23, y + 16], fill=TRACK, outline=EDGE)
    box(img, SIDE_X, 152, W - 1, H - 1)
    d.line([(SIDE_X + 5, 170), (W - 6, 170)], fill=EDGE)
    d.line([(SIDE_X + 5, 302), (W - 6, 302)], fill=EDGE)
    button(img, SIDE_X + 4, BTN_Y, W - 5, BTN_Y + BTN_H - 1, GREEN_BTN)
    return img


def hero():
    img = Image.new("RGBA", (MAIN_W, 48), (0, 0, 0, 0))
    box(img, 0, 0, MAIN_W - 1, 47, NAVY, stars=46)
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, 45, 44], fill=WELL, outline=EDGE)
    button(img, MAIN_W - 66, 13, MAIN_W - 7, 34)
    return img


def hero_tint():
    img = Image.new("RGBA", (MAIN_W, 48), (0, 0, 0, 0))
    px = img.load()
    for y in range(2, 46):
        for x in range(2, MAIN_W - 74):
            t = max(0.0, 1 - x / (MAIN_W - 74))
            px[x, y] = (255, 255, 255, int(255 * 0.32 * t ** 1.6))
    d = ImageDraw.Draw(img)
    d.line([(1, 0), (MAIN_W - 2, 0)], fill=(255, 255, 255, 255))
    return img


def tab():
    """onglet blanc, teinté à la couleur de la catégorie : bande à gauche + dégradé"""
    img = Image.new("RGBA", (TAB_W, TAB_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, TAB_W - 1, TAB_H - 1], fill=(44, 44, 44, 240), outline=(18, 18, 18, 255))
    d.line([(1, 1), (TAB_W - 2, 1)], fill=(80, 80, 80, 255))
    d.rectangle([1, 3, 2, TAB_H - 4], fill=(255, 255, 255, 255))
    return img


def tab_sel():
    img = Image.new("RGBA", (TAB_W + 6, TAB_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, TAB_W - 1, TAB_H - 1], fill=(120, 120, 120, 255), outline=(30, 30, 30, 255))
    d.line([(1, 1), (TAB_W - 2, 1)], fill=(160, 160, 160, 255))
    d.rectangle([1, 1, 4, TAB_H - 2], fill=(255, 255, 255, 255))
    # petite pointe vers les offres (garde aussi la largeur du dessin : les positions en dépendent)
    cy = TAB_H // 2
    d.polygon([(TAB_W, cy - 4), (TAB_W + 5, cy), (TAB_W, cy + 4)], fill=(120, 120, 120, 255))
    return img


def tab_dark():
    """assombrit l'onglet choisi pour que le texte blanc reste lisible"""
    img = Image.new("RGBA", (TAB_W, TAB_H), (0, 0, 0, 0))
    ImageDraw.Draw(img).rectangle([5, 1, TAB_W - 2, TAB_H - 2], fill=(0, 0, 0, 120))
    return img


def card():
    h = H - CARD_Y
    img = Image.new("RGBA", (CARD_W, h), (0, 0, 0, 0))
    box(img, 0, 0, CARD_W - 1, h - 1)
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, CARD_W - 4, 103], fill=WELL, outline=EDGE)
    d.line([(9, 188 - CARD_Y), (CARD_W - 10, 188 - CARD_Y)], fill=EDGE)
    button(img, 4, BTN_Y - CARD_Y, CARD_W - 5, BTN_Y + BTN_H - 1 - CARD_Y)
    return img


def card_tint():
    """lueur colorée derrière l'image + liseré du haut (blanc, teinté par le jeu)"""
    h = H - CARD_Y
    img = Image.new("RGBA", (CARD_W, h), (0, 0, 0, 0))
    px = img.load()
    cx, cy = CARD_W / 2 - 0.5, 53
    for y in range(4, 103):
        for x in range(4, CARD_W - 4):
            dist = ((x - cx) ** 2 + ((y - cy) * 1.1) ** 2) ** 0.5
            a = 0.06 + 0.45 * max(0.0, 1 - dist / 60) ** 2
            px[x, y] = (255, 255, 255, int(255 * a * 0.45))
    d = ImageDraw.Draw(img)
    d.line([(1, 0), (CARD_W - 2, 0)], fill=(255, 255, 255, 255))
    d.line([(1, 1), (CARD_W - 2, 1)], fill=(255, 255, 255, 120))
    d.line([(0, 1), (0, h - 2)], fill=(255, 255, 255, 60))
    d.line([(CARD_W - 1, 1), (CARD_W - 1, h - 2)], fill=(255, 255, 255, 60))
    return img


def card_glow():
    """contour lumineux pour l'offre mise en avant (badge)"""
    h = H - CARD_Y
    img = Image.new("RGBA", (CARD_W, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    soft_rect(d, 0, 0, CARD_W - 1, h - 1, None, (255, 255, 255, 255))
    d.rectangle([1, 1, CARD_W - 2, h - 2], outline=(255, 255, 255, 110))
    return img


def buy_off(w):
    img = Image.new("RGBA", (w, BTN_H), (0, 0, 0, 0))
    button(img, 4, 0, w - 5, BTN_H - 1, GRAY_BTN)
    return img


def badge(w):
    img = Image.new("RGBA", (w, 11), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    soft_rect(d, 0, 0, w - 1, 10, (255, 255, 255, 255), (120, 120, 120, 255))
    d.line([(1, 9), (w - 2, 9)], fill=(190, 190, 190, 255))
    return img


def strike(w):
    return Image.new("RGBA", (max(1, w), 1), (255, 255, 255, 255))


def tick():
    """repère d'un palier sur la barre du bonus"""
    img = Image.new("RGBA", (3, 9), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 2, 8], fill=(255, 255, 255, 255), outline=(20, 20, 20, 255))
    return img


def detail_panel():
    h = H - CARD_Y
    img = Image.new("RGBA", (MAIN_W, h), (0, 0, 0, 0))
    box(img, 0, 0, MAIN_W - 1, h - 1)
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, 140, 140], fill=WELL, outline=EDGE)
    d.line([(9, 286 - CARD_Y), (MAIN_W - 10, 286 - CARD_Y)], fill=EDGE)
    button(img, 4, 318 - CARD_Y, MAIN_W - 5, 318 + BTN_H - 1 - CARD_Y)
    button(img, 4, BTN_Y - CARD_Y, MAIN_W - 5, BTN_Y + BTN_H - 1 - CARD_Y, GRAY_BTN)
    return img


def detail_tint():
    h = H - CARD_Y
    img = Image.new("RGBA", (MAIN_W, h), (0, 0, 0, 0))
    px = img.load()
    c = 71.5
    for y in range(4, 140):
        for x in range(4, 140):
            dist = ((x - c) ** 2 + (y - c) ** 2) ** 0.5
            a = 0.06 + 0.45 * max(0.0, 1 - dist / 84) ** 2
            px[x, y] = (255, 255, 255, int(255 * a * 0.45))
    d = ImageDraw.Draw(img)
    d.line([(1, 0), (MAIN_W - 2, 0)], fill=(255, 255, 255, 255))
    d.line([(1, 1), (MAIN_W - 2, 1)], fill=(255, 255, 255, 120))
    return img


def bar(n):
    img = Image.new("RGBA", (max(1, n), 4), (0, 0, 0, 0))
    if n:
        ImageDraw.Draw(img).rectangle([0, 0, n - 1, 3], fill=(255, 255, 255, 255))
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
    # rendus 3D (Blender, render_fast.py) des modèles fournis : pièces d'or 1..6, coffres de rareté
    for fn in sorted(os.listdir(f"{HERE}/src/shop/3d")):
        if fn.endswith(".png"):
            out[fn[:-4]] = Image.open(f"{HERE}/src/shop/3d/{fn}").convert("RGBA")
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
    if size % w == 0 or (w % size == 0 and w <= 128):
        return img.resize((size, size), Image.NEAREST)
    bbox = img.getbbox()
    if bbox and w > 64:
        img = img.crop(bbox)
        s = max(img.width, img.height)
        sq = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        sq.paste(img, ((s - img.width) // 2, (s - img.height) // 2))
        img = sq
    if img.width < size:   # pixel art : agrandi en entier d'abord, puis réduit doucement
        k = -(-size // img.width)
        img = img.resize((img.width * k, img.height * k), Image.NEAREST)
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
    add("hero", hero(), 0)
    add("hero_tint", hero_tint(), 0)
    for i in range(6):
        y = TAB_Y + TAB_STEP * i
        add(f"tab_{i}", tab(), y)
        add(f"tab_sel_{i}", tab_sel(), y)
        add(f"tab_dark_{i}", tab_dark(), y)
    add("card", card(), CARD_Y)
    add("card_tint", card_tint(), CARD_Y)
    add("card_glow", card_glow(), CARD_Y)
    add("buy_off", buy_off(CARD_W), BTN_Y)
    add("pay_off", buy_off(W - SIDE_X), BTN_Y)
    add("detail", detail_panel(), CARD_Y)
    add("detail_tint", detail_tint(), CARD_Y)
    add("tick", tick(), BAR_Y - 2)
    for w in BADGE_WIDTHS:
        add(f"badge_{w}", badge(w), BADGE_Y)
        add(f"badge_hero_{w}", badge(w), 5)
    for n in range(BAR_STEPS + 1):
        add(f"bar_{n}", bar(round(BAR_W * n / BAR_STEPS)), BAR_Y)
    for w in range(4, 121, 2):
        add(f"strike_{w}", strike(w), 330)
        add(f"strike_hero_{w}", strike(w), 40)

    images = source_images(pack)
    # grandes images des grades : avec l'étiquette du nom (tools/grade_tags.py) ; les petites icônes restent sans
    tagged = dict(images)
    tag_dir = f"{HERE}/src/shop/tag"
    if os.path.isdir(tag_dir):
        for fn in os.listdir(tag_dir):
            if fn.endswith(".png"):
                tagged[fn[:-4]] = Image.open(f"{tag_dir}/{fn}").convert("RGBA")
    for n, img in tagged.items():
        add(f"big_{n}", fit(img, BIG), BIG_TOP)
        add(f"huge_{n}", fit(img, HUGE), HUGE_TOP)
        add(f"mid_{n}", fit(img, MID), MID_TOP)
    # titres 3D des onglets (rendus du modèle acheté allgrade, src/shop/titles) : ttl_<nom>_<onglet>
    ttl_dir = f"{HERE}/src/shop/titles"
    if os.path.isdir(ttl_dir):
        for fn in sorted(os.listdir(ttl_dir)):
            if not fn.endswith(".png"):
                continue
            im = Image.open(f"{ttl_dir}/{fn}").convert("RGBA")
            im = im.crop(im.getbbox())
            k = min(TTL_W / im.width, TTL_H / im.height)
            im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
            for i in range(6):
                add(f"ttl_{fn[:-4]}_{i}", im, TAB_Y + TAB_STEP * i + (TAB_H - im.height) // 2)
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

    # grosses lettres (x2) : zenith:b0..b8, même décalage que o<off>
    for off in range(9):
        provs = []
        for p in base["providers"]:
            p = dict(p)
            if p["type"] == "space":
                p["advances"] = {k: v * 2 for k, v in p["advances"].items()}
            elif p["type"] == "bitmap":
                extra = p["ascent"] - 3          # pixels au-dessus de la ligne (accents)
                p["height"] = p.get("height", 8) * 2
                p["ascent"] = 7 - off + 2 * extra
            provs.append(p)
        wj(f"{a}/font/b{off}.json", {"providers": provs})

    path = ui_shop.WIDTHS_OUT
    data = json.load(open(path, encoding="utf-8"))
    data["canvas"] = {
        "glyphs": {n: {"char": glyphs[n], "advance": adv[n]} for n in glyphs},
        "icons": {n: {"char": icons[n], "advance": icon_adv[n]} for n in icons},
        "badges": BADGE_WIDTHS,
        "size": [W, H],
        "bar_steps": BAR_STEPS,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=0)
    print("boutique (dialogue) :", len(glyphs), "dessins,", len(icons), "icônes")
