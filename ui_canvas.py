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
# haut : onglets en ligne ; centre : 3 cartes ; bas : pages ; droite : solde, bonus, panier
MAIN_X, MAIN_W = 0, 500
TAB_W, TAB_H, TAB_Y, TAB_STEP, TAB_N = 80, 38, 2, 84, 6
CARD_W, CARD_Y, CARD_STEP, CARD_H = 158, 46, 168, 304
CARD_X0 = MAIN_X + (MAIN_W - (3 * CARD_W + 2 * (CARD_STEP - CARD_W))) // 2
SIDE_X = 506
BAR_X, BAR_Y, BAR_W, BAR_STEPS = 513, 76, 140, 28
BIG, BIG_TOP = 96, CARD_Y + 8
HUGE, HUGE_TOP = 128, CARD_Y + 8
VIEW_Y, VIEW_H = 293, 22          # bouton « Voir »
BUY_Y, BUY_H = 320, 26            # bouton « Acheter » (plus gros)
NAV_Y, NAV_H = 354, 22            # pages en bas
BTN_Y, BTN_H = 348, 24            # bouton Payer (colonne de droite)
BADGE_Y = CARD_Y + 4
BADGE_WIDTHS = list(range(14, 124, 2))
TTL_W, TTL_H = 66, 28             # titre 3D dans un onglet (avant l'icône)
GTAG = 2                          # étiquette de grade : pixels x2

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
    # colonne de droite : solde, bonus, panier
    box(img, SIDE_X, 0, W - 1, 47, NAVY)
    box(img, SIDE_X, 54, W - 1, 146)
    d.rectangle([BAR_X - 1, BAR_Y - 1, BAR_X + BAR_W, BAR_Y + 4], fill=TRACK, outline=EDGE)
    for y in (88, 110):
        d.rectangle([SIDE_X + 6, y - 1, SIDE_X + 23, y + 16], fill=TRACK, outline=EDGE)
    box(img, SIDE_X, 152, W - 1, H - 1)
    d.line([(SIDE_X + 5, 170), (W - 6, 170)], fill=EDGE)
    d.line([(SIDE_X + 5, 302), (W - 6, 302)], fill=EDGE)
    button(img, SIDE_X + 4, BTN_Y, W - 5, BTN_Y + BTN_H - 1, GREEN_BTN)
    return img


def nav():
    """bas des cartes : ◀  page  ▶ (dessiné seulement s'il y a plusieurs pages)"""
    img = Image.new("RGBA", (MAIN_W, NAV_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = MAIN_W // 2
    box(img, cx - 60, 0, cx + 59, NAV_H - 1, NAVY)
    for x0, left in ((cx - 112, True), (cx + 66, False)):
        button(img, x0, 0, x0 + 45, NAV_H - 1, GRAY_BTN)
        mx, my, k = x0 + 23, NAV_H // 2 - 1, -1 if left else 1
        d.polygon([(mx - 3 * k, my - 5), (mx + 3 * k, my), (mx - 3 * k, my + 5)], fill=(235, 237, 242))
    return img


def tab():
    """onglet plein, blanc teinté à la couleur de la catégorie par le jeu"""
    img = Image.new("RGBA", (TAB_W, TAB_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, TAB_W - 1, TAB_H - 1], fill=(205, 205, 205, 255), outline=(25, 25, 25, 255))
    d.line([(1, 1), (TAB_W - 2, 1)], fill=(255, 255, 255, 255))
    d.rectangle([1, TAB_H - 4, TAB_W - 2, TAB_H - 2], fill=(140, 140, 140, 255))
    return img


def tab_sel():
    """onglet choisi : contour blanc + petite pointe vers les cartes"""
    img = Image.new("RGBA", (TAB_W, TAB_H + 5), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, TAB_W - 1, TAB_H - 1], fill=(255, 255, 255, 255))
    d.rectangle([2, 2, TAB_W - 3, TAB_H - 3], fill=(230, 230, 230, 255))
    cx = TAB_W // 2
    d.polygon([(cx - 5, TAB_H), (cx + 5, TAB_H), (cx, TAB_H + 4)], fill=(255, 255, 255, 255))
    return img


def tab_dark():
    """onglet pas choisi : un peu plus sombre"""
    img = Image.new("RGBA", (TAB_W, TAB_H), (0, 0, 0, 0))
    ImageDraw.Draw(img).rectangle([1, 2, TAB_W - 2, TAB_H - 2], fill=(0, 0, 0, 70))
    return img


def card():
    img = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    box(img, 0, 0, CARD_W - 1, CARD_H - 1)
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, CARD_W - 4, 109], fill=WELL, outline=EDGE)
    button(img, 4, VIEW_Y - CARD_Y, CARD_W - 5, VIEW_Y + VIEW_H - 1 - CARD_Y, GRAY_BTN)
    return img


def card_tint():
    """fond coloré de l'image (comme les cartes des grands serveurs) + liseré du haut"""
    img = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    px = img.load()
    cx, cy = CARD_W / 2 - 0.5, 56
    for y in range(4, 109):
        for x in range(4, CARD_W - 4):
            dist = ((x - cx) ** 2 + ((y - cy) * 1.2) ** 2) ** 0.5
            a = 0.30 + 0.30 * max(0.0, 1 - dist / 80) ** 2
            px[x, y] = (255, 255, 255, int(255 * a * 0.55))
    d = ImageDraw.Draw(img)
    d.line([(1, 0), (CARD_W - 2, 0)], fill=(255, 255, 255, 255))
    d.line([(1, 1), (CARD_W - 2, 1)], fill=(255, 255, 255, 120))
    return img


def card_glow():
    """contour lumineux pour l'offre mise en avant (badge)"""
    img = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    soft_rect(d, 0, 0, CARD_W - 1, CARD_H - 1, None, (255, 255, 255, 255))
    d.rectangle([1, 1, CARD_W - 2, CARD_H - 2], outline=(255, 255, 255, 110))
    return img


def buy_btn(w, h):
    """bouton d'achat blanc : le jeu le teinte (violet, turquoise ou gris)"""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    button(img, 4, 0, w - 5, h - 1, (200, 200, 200))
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


DETAIL_BUY_Y, DETAIL_BACK_Y = 296, 324


def detail_panel():
    img = Image.new("RGBA", (MAIN_W, CARD_H), (0, 0, 0, 0))
    box(img, 0, 0, MAIN_W - 1, CARD_H - 1)
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, 140, 140], fill=WELL, outline=EDGE)
    d.line([(9, 286 - CARD_Y), (MAIN_W - 10, 286 - CARD_Y)], fill=EDGE)
    button(img, 4, DETAIL_BACK_Y - CARD_Y, MAIN_W - 5, DETAIL_BACK_Y + BTN_H - 1 - CARD_Y, GRAY_BTN)
    return img


def detail_tint():
    img = Image.new("RGBA", (MAIN_W, CARD_H), (0, 0, 0, 0))
    px = img.load()
    c = 71.5
    for y in range(4, 140):
        for x in range(4, 140):
            dist = ((x - c) ** 2 + (y - c) ** 2) ** 0.5
            a = 0.30 + 0.30 * max(0.0, 1 - dist / 90) ** 2
            px[x, y] = (255, 255, 255, int(255 * a * 0.55))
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
    for n in ("key_rare", "key_epic", "key_zenith", "key_nouvelan", "crate_rare", "crate_epic", "crate_zenith", "crate_spawner", "crate_vote"):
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

TILE = 255   # côté max d'un caractère de police (page de 256 px du jeu, 1 px de marge)

def build(pack, wj):
    a = f"{pack}/assets/zenith"
    tdir = f"{a}/textures/canvas"
    os.makedirs(tdir, exist_ok=True)
    glyphs, adv = {}, {}
    providers = []
    code = [0xE700]

    tile_code = [0xF200]
    spaces = {}   # avance -> caractère (police cv)

    def space(n):
        if n not in spaces:
            spaces[n] = chr(0xF600 + len(spaces))
        return spaces[n]

    def add(name, img, top, font_providers=None):
        ch = chr(code[0])
        code[0] += 1
        dest = font_providers if font_providers is not None else providers
        adv[name] = ui_shop._adv(img)
        if img.width <= TILE and img.height <= TILE:
            img.save(f"{tdir}/{name}.png")
            dest.append({"type": "bitmap", "file": f"zenith:canvas/{name}.png", "height": img.height,
                         "ascent": 7 - top, "chars": [ch]})
            glyphs[name] = ch
            return
        # Trop grand pour une page de police du jeu (256x256) : le jeu afficherait un carré vide.
        # On découpe en morceaux posés côte à côte (et en lignes), reliés par des espaces exacts.
        out, cur = [], 0
        cols = -(-img.width // TILE)
        rows = -(-img.height // TILE)
        tw, th = -(-img.width // cols), -(-img.height // rows)
        for r in range(rows):
            y0, y1 = r * th, min(img.height, (r + 1) * th)
            for c in range(cols):
                x0, x1 = c * tw, min(img.width, (c + 1) * tw)
                piece = img.crop((x0, y0, x1, y1))
                if piece.getbbox() is None:
                    continue
                tc = chr(tile_code[0])
                tile_code[0] += 1
                piece.save(f"{tdir}/{name}_{r}_{c}.png")
                dest.append({"type": "bitmap", "file": f"zenith:canvas/{name}_{r}_{c}.png",
                             "height": piece.height, "ascent": 7 - top - y0, "chars": [tc]})
                if x0 != cur:
                    out.append(space(x0 - cur))
                out.append(tc)
                cur = x0 + ui_shop._adv(piece)
        if adv[name] != cur:
            out.append(space(adv[name] - cur))
        glyphs[name] = "".join(out)

    add("bg", background(), 0)
    add("nav", nav(), NAV_Y)
    add("tab", tab(), TAB_Y)
    add("tab_sel", tab_sel(), TAB_Y)
    add("tab_dark", tab_dark(), TAB_Y)
    add("card", card(), CARD_Y)
    add("card_tint", card_tint(), CARD_Y)
    add("card_glow", card_glow(), CARD_Y)
    add("buy", buy_btn(CARD_W, BUY_H), BUY_Y)
    add("detail_buy", buy_btn(MAIN_W, BTN_H), DETAIL_BUY_Y)
    add("pay_off", buy_off(W - SIDE_X), BTN_Y)
    add("detail", detail_panel(), CARD_Y)
    add("detail_tint", detail_tint(), CARD_Y)
    add("tick", tick(), BAR_Y - 2)
    for w in BADGE_WIDTHS:
        add(f"badge_{w}", badge(w), BADGE_Y)
    for n in range(BAR_STEPS + 1):
        add(f"bar_{n}", bar(round(BAR_W * n / BAR_STEPS)), BAR_Y)
    for w in range(4, 121, 2):
        add(f"strike_{w}", strike(w), 282)

    images = source_images(pack)
    for n, img in images.items():
        add(f"big_{n}", fit(img, BIG), BIG_TOP)
        add(f"huge_{n}", fit(img, HUGE), HUGE_TOP)
    # grades : une étiquette (style Custom Ranks, rank_tags.py) au lieu d'une couronne
    import rank_tags
    for rid in ("chevalier", "noble", "roi", "empereur"):
        t = rank_tags.rank_image(rid)
        if t is None:
            continue
        t = t.resize((t.width * GTAG, t.height * GTAG), Image.NEAREST)
        add(f"gtag_{rid}", t, BIG_TOP + (BIG - t.height) // 2)
        add(f"gtagd_{rid}", t, CARD_Y + 72 - t.height // 2)
    # titres 3D des onglets (rendus du modèle acheté allgrade, src/shop/titles) : ttl_<nom>
    ttl_dir = f"{HERE}/src/shop/titles"
    if os.path.isdir(ttl_dir):
        for fn in sorted(os.listdir(ttl_dir)):
            if not fn.endswith(".png"):
                continue
            im = Image.open(f"{ttl_dir}/{fn}").convert("RGBA")
            im = im.crop(im.getbbox())
            k = min(TTL_W / im.width, TTL_H / im.height)
            im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
            add(f"ttl_{fn[:-4]}", im, TAB_Y + (TAB_H - 3 - im.height) // 2)
    if spaces:
        providers.append({"type": "space", "advances": {c: n for n, c in spaces.items()}})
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
