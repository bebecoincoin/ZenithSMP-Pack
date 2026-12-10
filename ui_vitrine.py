"""Vitrine du menu /cosmetiques (Java) : fond « cosvit » + une grande image par cosmétique.

Chaque image fait 64 x 64, posée dans la zone d'aperçu (cases 5-8, rangées 1-4) par la police zenith:gui.
Deux versions par cosmétique : débloqué (couleur) et verrouillé (gris sombre).
Codes : E440.. ; la table nom -> caractère est écrite dans ZenithCosmetics (vitrine.json).

    effets : un joueur (skin Steve) de face + les particules de l'effet
    capes  : la cape vue de dos
    pets   : rendu 3D (src/shop/3d/pet_<id>.png)
"""
import json
import math
import os
import random
import zipfile
from io import BytesIO

import yaml
from PIL import Image, ImageDraw, ImageEnhance

import ui_extras as ux

HERE = os.path.dirname(os.path.abspath(__file__))
JAR = os.path.expanduser("~/.minecraft/versions/26.3/26.3.jar")
COS = os.path.join(os.path.dirname(HERE), "ZenithCosmetics", "src", "main", "resources")
S = 64
FIRST = 0xE440
BG_CHAR = ""
# zone d'aperçu dans le coffre : cases 5..8 des rangées 1..4 -> x 97..168, y 35..106 ; image 64 centrée
PREVIEW_X, PREVIEW_Y = 101, 39
TITLE_BASELINE = 13      # le fond (ascent 13) place la ligne de base du titre à y = 13


def jar_img(z, p):
    return Image.open(BytesIO(z.read(p))).convert("RGBA")


def steve(z):
    """Steve de face, 16 x 32 (tête, corps, bras, jambes)"""
    sk = jar_img(z, "assets/minecraft/textures/entity/player/wide/steve.png")
    out = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    out.paste(sk.crop((8, 8, 16, 16)), (4, 0))
    out.alpha_composite(sk.crop((40, 8, 48, 16)), (4, 0))      # chapeau
    out.paste(sk.crop((20, 20, 28, 32)), (4, 8))
    out.paste(sk.crop((44, 20, 48, 32)), (0, 8))
    out.paste(sk.crop((36, 52, 40, 64)), (12, 8))
    out.paste(sk.crop((4, 20, 8, 32)), (4, 20))
    out.paste(sk.crop((20, 52, 24, 64)), (8, 20))
    return out


def tint(img, rgb):
    r, g, b = rgb
    px = img.load()
    out = img.copy()
    po = out.load()
    for y in range(img.height):
        for x in range(img.width):
            pr, pg, pb, a = px[x, y]
            l = (pr + pg + pb) / 765
            po[x, y] = (int(r * l), int(g * l), int(b * l), a)
    return out


def sprite(z, name, size, rgb=None):
    im = jar_img(z, f"assets/minecraft/textures/particle/{name}.png")
    if rgb:
        im = tint(im, rgb)
    return im.resize((size, size), Image.NEAREST)


def scene_effect(z, eid, base):
    """joueur au centre (x1.75) + particules de l'effet ; graine fixe : même image à chaque build"""
    rnd = random.Random(eid)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    st = steve(z).resize((28, 56), Image.NEAREST)
    px, py = (S - 28) // 2, S - 56
    behind, front = [], []

    def put(lst, sp, x, y):
        lst.append((sp, int(x - sp.width / 2), int(y - sp.height / 2)))

    if eid in ("ailes_ange", "ailes_demon"):
        col = (236, 240, 245) if eid == "ailes_ange" else (150, 20, 40)
        edge = (180, 190, 200) if eid == "ailes_ange" else (60, 8, 16)
        wing = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        wd = ImageDraw.Draw(wing)
        for side in (-1, 1):
            cx = S // 2
            for i in range(5):
                x0 = cx + side * (6 + i * 5)
                pts = [(cx + side * 4, 20 + i), (x0 + side * 10, 6 + i * 5), (x0 + side * 4, 30 + i * 5)]
                wd.polygon(pts, fill=col, outline=edge)
        behind.append((wing, 0, 0))
    elif eid == "halo":
        d2 = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(d2).ellipse([px + 4, 0, px + 24, 6], outline=(255, 246, 176), width=2)
        front.append((d2, 0, 0))
        for _ in range(6):
            put(front, sprite(z, f"glitter_{rnd.randint(0, 7)}", 6, (255, 246, 176)), rnd.randint(10, 54), rnd.randint(4, 40))
    elif eid == "coeurs":
        for _ in range(6):
            put(front, sprite(z, "heart", rnd.choice((8, 10)), None), rnd.choice((rnd.randint(4, 18), rnd.randint(46, 60))), rnd.randint(6, 50))
    elif eid == "flammes":
        for i in range(12):
            a = i * 0.9
            r = 22
            sp = sprite(z, "flame", 8)
            (front if math.sin(a) > 0 else behind).append((sp, int(S / 2 + math.cos(a) * r - 4), int(56 - i * 4.4 - 4)))
    elif eid == "notes":
        cols = [(124, 252, 154), (255, 122, 217), (122, 240, 255), (255, 210, 122)]
        for i in range(6):
            put(front, sprite(z, "note", 9, cols[i % 4]), rnd.choice((rnd.randint(4, 16), rnd.randint(48, 60))), rnd.randint(6, 46))
    elif eid == "neige":
        for _ in range(26):
            k = rnd.choice((2, 2, 3))
            f = Image.new("RGBA", (k, k), (240, 250, 255, rnd.choice((200, 255))))
            (front if rnd.random() < .6 else behind).append((f, rnd.randint(2, 61), rnd.randint(2, 61)))
    elif eid == "cerisier":
        for _ in range(9):
            put(front if rnd.random() < .6 else behind, sprite(z, f"cherry_{rnd.randint(0, 11)}", 8), rnd.randint(4, 60), rnd.randint(4, 60))
    elif eid == "orbite":
        ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse([4, 24, 59, 38], outline=(199, 125, 255, 110), width=1)
        behind.append((ring, 0, 0))
        for i in range(8):
            a = i * (2 * math.pi / 8)
            sp = sprite(z, "glitter_1", 9, (214, 160, 255))
            (front if math.sin(a) > 0 else behind).append((sp, int(S / 2 + math.cos(a) * 27 - 4), int(31 + math.sin(a) * 7 - 4)))
    elif eid == "totem":
        for _ in range(14):
            c = rnd.choice(((255, 215, 0), (120, 220, 80), (255, 240, 140)))
            put(front if rnd.random() < .6 else behind, sprite(z, f"spark_{rnd.randint(0, 7)}", 7, c), rnd.randint(4, 60), rnd.randint(4, 60))
    else:
        icon = base
        if icon:
            put(front, icon.resize((20, 20), Image.NEAREST), 52, 12)

    for sp, x, y in behind:
        _paste_clip(img, sp, x, y)
    img.alpha_composite(st, (px, py))
    for sp, x, y in front:
        _paste_clip(img, sp, x, y)
    return img


def _paste_clip(img, sp, x, y):
    box = Image.new("RGBA", img.size, (0, 0, 0, 0))
    box.paste(sp, (x, y))
    img.alpha_composite(box)


def scene_cape(pack, cid):
    tex = Image.open(f"{pack}/assets/zenith/textures/item/cape/{cid}.png").convert("RGBA")
    k = tex.width // 64
    back = tex.crop((1 * k, 1 * k, 11 * k, 17 * k)).resize((30, 48), Image.NEAREST)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.alpha_composite(back, ((S - 30) // 2, (S - 48) // 2))
    return img


def scene_pet(pid):
    p = f"{HERE}/src/shop/3d/pet_{pid}.png"
    if not os.path.exists(p):
        return None
    im = Image.open(p).convert("RGBA")
    im = im.crop(im.getbbox())
    sc = (S - 2) / max(im.size)
    im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.alpha_composite(im, ((S - im.width) // 2, (S - im.height) // 2))
    return img


def locked(img):
    g = ImageEnhance.Color(img).enhance(0.0)
    g = ImageEnhance.Brightness(g).enhance(0.35)
    return g


def fix_advance(img):
    """pixel presque invisible en haut à droite : avance de la police = 65 pour toutes les images"""
    img = img.copy()
    r, g, b, a = img.getpixel((S - 1, 0))
    if a == 0:
        img.putpixel((S - 1, 0), (0, 0, 0, 1))
    return img


def screen_cosvit():
    """fond : onglets (2, 4, 6), liste 4 x 4 à gauche (cases 9-12, 18-21, 27-30, 36-39), aperçu à droite, bas : actions"""
    img, d = ux.base(6, None, None)
    for i in (2, 4, 6):
        ux.frame(d, *ux.slot_xy(i, 6))
    for r in range(1, 5):
        for c in range(0, 4):
            ux.frame(d, *ux.slot_xy(r * 9 + c, 6))
    # aperçu : renfoncement 72 x 72 + liseré turquoise sous la zone
    ux.panel(d, 96, 34, 169, 107, None)
    d.rectangle([97, 106, 168, 106], fill=ux.mix(ux.TEAL, ux.SLOT, 0.4))
    for i in (45, 47, 49, 51, 53):
        ux.frame(d, *ux.slot_xy(i, 6))
    ux.frame(d, *ux.slot_xy(49, 6), ux.TEAL)
    return img


def build(pack, wj):
    z = zipfile.ZipFile(JAR)
    cfg = yaml.safe_load(open(f"{COS}/config.yml", encoding="utf-8"))
    tdir = f"{pack}/assets/zenith/textures/gui_font/vitrine"
    os.makedirs(tdir, exist_ok=True)
    font_path = f"{pack}/assets/zenith/font/gui.json"
    font = json.load(open(font_path, encoding="utf-8"))
    font["providers"] = [p for p in font["providers"] if "gui_font/vitrine/" not in p.get("file", "") and BG_CHAR not in "".join(p.get("chars", []))]

    bg = screen_cosvit()
    bg.save(f"{pack}/assets/zenith/textures/gui_font/cosvit.png")
    font["providers"].append({"type": "bitmap", "file": "zenith:gui_font/cosvit.png", "height": bg.height, "ascent": 13, "chars": [BG_CHAR]})

    table, code = {}, FIRST
    items = []
    for eid, e in (cfg.get("effects") or {}).items():
        icon = None
        try:
            icon = jar_img(z, f"assets/minecraft/textures/item/{str(e.get('icon', 'blaze_powder')).lower()}.png")
        except KeyError:
            pass
        items.append(("effect", eid, scene_effect(z, eid, icon)))
    for cid in (cfg.get("capes") or {}):
        items.append(("cape", cid, scene_cape(pack, cid)))
    for pid in (cfg.get("pets") or {}):
        im = scene_pet(pid)
        if im is not None:
            items.append(("pet", pid, im))
    ascent = TITLE_BASELINE - PREVIEW_Y
    for ty, cid, im in items:
        for state, pic in (("on", im), ("off", locked(im))):
            name = f"{ty}_{cid}_{state}"
            fix_advance(pic).save(f"{tdir}/{name}.png")
            ch = chr(code)
            code += 1
            font["providers"].append({"type": "bitmap", "file": f"zenith:gui_font/vitrine/{name}.png", "height": S, "ascent": ascent, "chars": [ch]})
            table[f"{ty}:{cid}:{state}"] = ch
    wj(font_path, font)
    meta = {"background": BG_CHAR, "x": PREVIEW_X, "advance": S + 1, "glyphs": table}
    with open(f"{COS}/vitrine.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print("vitrine cosmétiques :", len(items), "aperçus ->", f"{COS}/vitrine.json")
    return items
