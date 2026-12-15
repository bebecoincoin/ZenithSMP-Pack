"""Construit le resource pack Java de ZenithSMP.

python3 build.py <dossier_alternate_3d_swords> <dossier_alternate_3d_tools>

Sortie : out/ZenithPack/ (dossier) et out/ZenithPack.zip + sha1.
Modèles 3D : "Alternate 3D Swords" et "Alternate 3D Tools" par keyschain / pikachurro (CC-BY 4.0),
recolorés pour ZenithSMP. Voir CREDITS.txt.
"""
import colorsys
import hashlib
import json
import os
import re
import shutil
import sys
import zipfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
OUT = os.path.join(HERE, "out")
PACK = os.path.join(OUT, "ZenithPack")
SWORDS, TOOLS = sys.argv[1], sys.argv[2]

# ---------------------------------------------------------------- caractères
# Plage U+E300.. : libre côté Java, et côté Bedrock elle tombe dans glyph_E3.png
GLYPHS = {
    "logo_tab": "",
    "logo_sb": "",
    "logo_menu": "",
    "logo_chat": "",
}
RANKS = [  # id du groupe LuckPerms, texte, couleur haut, couleur bas
    ("owner", "OWNER", (232, 72, 64), (150, 30, 30)),
    ("superstaff", "SUPERSTAFF", (225, 70, 185), (120, 20, 100)),
    ("admin", "ADMIN", (255, 120, 40), (180, 60, 10)),
    ("staff", "STAFF", (160, 100, 240), (80, 40, 150)),
    ("modo", "MODO", (70, 140, 255), (30, 70, 180)),
    ("helper", "HELPER", (70, 215, 120), (25, 130, 60)),
    ("empereur", "EMPEREUR", (255, 205, 70), (140, 50, 170)),
    ("roi", "ROI", (255, 215, 80), (190, 125, 15)),
    ("noble", "NOBLE", (215, 120, 225), (120, 45, 135)),
    ("chevalier", "CHEVALIER", (175, 190, 210), (85, 95, 118)),
    ("paysan", "PAYSAN", (175, 125, 75), (100, 64, 34)),
    ("default", "JOUEUR", (150, 150, 160), (85, 85, 95)),
    # ajoutés après : les caractères des badges déjà posés ne bougent pas
    ("partenaire", "PARTENAIRE", (63, 224, 208), (30, 90, 200)),
    ("videaste", "VIDEASTE", (255, 90, 80), (200, 40, 40)),
    ("betatesteur", "BETA TESTEUR", (60, 220, 240), (150, 80, 220)),
]
# un badge = plusieurs caractères qui se suivent (morceaux de l'image d'au plus 11 px de large) :
# sur Bedrock chaque caractère est une case carrée, un badge entier y serait minuscule.
# Les caractères sont attribués dans build_fonts, une fois la largeur des badges connue.
PART_W = 11

# matériau Java de base et nom affiché (pour Geyser)
BASE = {
    "jackpot_sword": ("minecraft:netherite_sword", "Epee Jackpot"),
    "lifesteal_sword": ("minecraft:netherite_sword", "Epee Lifesteal"),
    "dash_sword": ("minecraft:diamond_sword", "Epee Dash"),
    "wild_pickaxe": ("minecraft:netherite_pickaxe", "Pioche du Zenith"),
    "wild_shovel": ("minecraft:netherite_shovel", "Pelle du Zenith"),
    "wild_axe": ("minecraft:netherite_axe", "Hache du Bucheron"),
    "wild_hoe": ("minecraft:netherite_hoe", "Houe du Fermier"),
}

# ---------------------------------------------------------------- objets
# id : (fichier modèle source, texture source, couleur cible ou None)
ITEMS = {
    "jackpot_sword": (f"{SWORDS}/assets/minecraft/models/item/golden_sword.json", "golden_sword", None),
    "lifesteal_sword": (f"{SWORDS}/assets/minecraft/models/item/iron_sword.json", "iron_sword", (235, 45, 50)),
    "dash_sword": (f"{SWORDS}/assets/minecraft/models/item/diamond_sword.json", "diamond_sword", (60, 150, 255)),
    "wild_pickaxe": (f"{TOOLS}/assets/minecraft/models/item/netherite_pickaxe.json", "netherite_pickaxe", (30, 200, 190)),
    "wild_shovel": (f"{TOOLS}/assets/minecraft/models/item/iron_shovel.json", "iron_shovel", (30, 200, 190)),
    "wild_axe": (f"{TOOLS}/assets/minecraft/models/item/netherite_axe.json", "netherite_axe", (30, 200, 190)),
    "wild_hoe": (f"{TOOLS}/assets/minecraft/models/item/netherite_hoe.json", "netherite_pickaxe", (30, 200, 190)),
}


def wj(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def tex_path(root, name):
    for base in (SWORDS, TOOLS):
        p = f"{base}/assets/minecraft/textures/item/{name}.png"
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)


def is_handle(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return 0.02 <= h <= 0.14 and s > 0.30 and v < 0.80


def recolor(img, target, keep_handle=True):
    th, ts, tv = colorsys.rgb_to_hsv(*(c / 255 for c in target))
    img = img.convert("RGBA")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0 or (keep_handle and is_handle(r, g, b)):
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            # garde la lumière d'origine, prend la teinte cible ; les noirs restent noirs
            nv = min(1.0, v * (0.55 + 0.6 * tv))
            ns = ts * (0.55 + 0.45 * min(1.0, v * 1.4)) if v > 0.08 else s
            nr, ng, nb = colorsys.hsv_to_rgb(th, ns, nv)
            px[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)
    return img


KEY_COLORS = {}
VANILLA_JAR = os.path.expanduser("~/.gradle/caches/fabric-loom/1.21.11/minecraft-client.jar")
# Bedrock : objets tenus en main = sprite pixel comme le vanilla (une image de rendu 3D y est floue et de travers)
SPRITES = {
    "jackpot_sword": ("golden_sword", (255, 196, 30)),
    "lifesteal_sword": ("iron_sword", (235, 45, 50)),
    "dash_sword": ("diamond_sword", (60, 150, 255)),
    "wild_pickaxe": ("diamond_pickaxe", (30, 200, 190)),
    "wild_shovel": ("diamond_shovel", (30, 200, 190)),
    "wild_axe": ("diamond_axe", (30, 200, 190)),
    "wild_hoe": ("diamond_hoe", (30, 200, 190)),
}


def vanilla_sprite(name):
    import zipfile, io
    with zipfile.ZipFile(VANILLA_JAR) as z:
        return Image.open(io.BytesIO(z.read(f"assets/minecraft/textures/item/{name}.png"))).convert("RGBA")


def outline(img, color):
    """Liseré coloré d'1 px autour du sprite : le distingue de l'objet vanilla."""
    out = img.copy()
    a = img.split()[3].load()
    px = out.load()
    for y in range(img.height):
        for x in range(img.width):
            if a[x, y]:
                continue
            if any(0 <= x + dx < img.width and 0 <= y + dy < img.height and a[x + dx, y + dy]
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = color + (110,)
    return out


def bedrock_sprite(iid):
    if iid in SPRITES:
        name, col = SPRITES[iid]
        return outline(recolor(vanilla_sprite(name), col), tuple(min(255, int(v * 1.2)) for v in col))
    if iid.startswith("key_") and iid[4:] in KEY_COLORS:
        c = KEY_COLORS[iid[4:]]
        h = c["accent"] if isinstance(c, dict) else c
        c = tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
        return outline(recolor(vanilla_sprite("trial_key"), c, keep_handle=False), c)
    return None


MIRROR_X = {"wild_hoe"}   # la lame de la houe était du mauvais côté du manche


def mirror_x(m):
    """Miroir x -> 16 - x : la tête de l'outil passe de l'autre côté du manche."""
    for e in m["elements"]:
        f, t = e["from"], e["to"]
        e["from"], e["to"] = [16 - t[0], f[1], f[2]], [16 - f[0], t[1], t[2]]
        r = e.get("rotation")
        if r:
            r["origin"][0] = 16 - r["origin"][0]
            if r.get("axis") in ("y", "z"):
                r["angle"] = -r["angle"]
        faces = {}
        for k, v in e["faces"].items():
            k2 = {"east": "west", "west": "east"}.get(k, k)
            if k2 in ("north", "south", "up", "down") and "uv" in v:
                u0, v0, u1, v1 = v["uv"]
                v["uv"] = [u1, v0, u0, v1]
            faces[k2] = v
        e["faces"] = faces


def copy_still(src, dst):
    """copie une texture ; si elle est animée, seulement la première étape (blocs et Bedrock)"""
    if not os.path.exists(src + ".mcmeta"):
        shutil.copy(src, dst)
        return
    a = json.load(open(src + ".mcmeta"))["animation"]
    Image.open(src).convert("RGBA").crop((0, 0, a["width"], a["height"])).save(dst)


def build_models3d(icons):
    """Box (socle/couvercle/décor), clés et meubles. Écrit aussi out/furniture.json pour ZenithItems."""
    import models3d as M
    A = f"{PACK}/assets/zenith"
    reg = {"crates": {}, "furniture": {}}
    for name, (tex, parts, c) in M.crates().items():
        os.makedirs(f"{A}/textures/item/crate", exist_ok=True)
        tex.save(f"{A}/textures/item/crate/{name}.png")
        for part, j in parts.items():
            mid = f"crate_{name}{part}"
            wj(f"{A}/models/item/crate/{name}{part or '_full'}.json", j)
            wj(f"{A}/items/{mid}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/crate/{name}{part or '_full'}"}})
        import crates_mcmobs as MC
        if MC.available():   # clés du pack acheté (choix du joueur)
            if name == "nouvelan":
                import nouvelan3d
                ktex, kj = nouvelan3d.key()
            else:
                ktex, kj = MC.key(name)
            os.makedirs(f"{A}/textures/item/key", exist_ok=True)
            ktex.save(f"{A}/textures/item/key/{name}.png")
            wj(f"{A}/models/item/key/{name}.json", kj)
        else:
            wj(f"{A}/models/item/key/{name}.json", M.key_model(name, c))
        wj(f"{A}/items/key_{name}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/key/{name}"}})
        BASE[f"key_{name}"] = ("minecraft:tripwire_hook", f"Cle {name}")
        KEY_COLORS[name] = c
        BASE[f"crate_{name}"] = ("minecraft:paper", f"Box {name}")
        h = c.get("hinge", M.BOX_HINGE)
        reg["crates"][name] = {"hinge": [h[0], h[1], h[2]]}
    for fid, (tex, j, info, _) in M.furniture().items():
        os.makedirs(f"{A}/textures/item/furniture", exist_ok=True)
        tex.save(f"{A}/textures/item/furniture/{fid}.png")
        wj(f"{A}/models/item/furniture/{fid}.json", j)
        wj(f"{A}/items/f_{fid}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/furniture/{fid}"}})
        lo, hi = M.bounds(j)
        info = dict(info, model=f"zenith:f_{fid}", height=round(hi[1] / 16, 3))
        reg["furniture"][fid] = info
        BASE[f"f_{fid}"] = ("minecraft:paper", info["name"])
    import furn_achats as FA
    if FA.available():   # meubles achetés : ils remplacent les anciens dans /zitems (choix du joueur, 12 déc.)
        for info in reg["furniture"].values():
            info["hidden"] = True   # plus dans le menu, mais ceux déjà posés dans le monde restent visibles et cassables
        for fid, (tex, meta, j, info) in FA.furniture().items():
            assert fid not in reg["furniture"], fid
            tp = f"{A}/textures/item/furniture/{fid}.png"
            tex.save(tp)
            if meta:
                wj(tp + ".mcmeta", meta)
            wj(f"{A}/models/item/furniture/{fid}.json", j)
            wj(f"{A}/items/f_{fid}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/furniture/{fid}"}})
            reg["furniture"][fid] = dict(info, model=f"zenith:f_{fid}", height=1.0)
            BASE[f"f_{fid}"] = ("minecraft:paper", info["name"])
    wj(os.path.join(OUT, "furniture.json"), reg)


def build_items():
    for iid, (model_src, tex, color) in ITEMS.items():
        m = json.load(open(model_src))
        img = Image.open(tex_path(None, tex))
        if color:
            img = recolor(img, color)
        os.makedirs(f"{PACK}/assets/zenith/textures/item", exist_ok=True)
        img.save(f"{PACK}/assets/zenith/textures/item/{iid}.png")
        key = next(k for k in m["textures"] if k != "particle")
        m["textures"] = {key: f"zenith:item/{iid}", "particle": f"zenith:item/{iid}"}
        m.pop("groups", None)
        if iid in MIRROR_X:
            mirror_x(m)
        m["credit"] = "Alternate 3D Swords/Tools - keyschain & pikachurro (CC-BY 4.0), recolore pour ZenithSMP"
        wj(f"{PACK}/assets/zenith/models/item/{iid}.json", m)
        wj(f"{PACK}/assets/zenith/items/{iid}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/{iid}"}})


# ---------------------------------------------------------------- polices
def logo_cropped():
    im = Image.open(os.path.join(SRC, "logo.png")).convert("RGBA")
    return im.crop(im.split()[3].getbbox())


def fit_h(im, h):
    w = round(im.width * h / im.height)
    im = im.resize((w, h), Image.LANCZOS)
    # le jeu (Java) range chaque caractère de police dans une page de 256x256 (1 px de marge) :
    # au-delà, il affiche un carré vide. On réduit l'image : la taille à l'écran vient de "height".
    if max(im.size) > MAX_GLYPH:
        k = MAX_GLYPH / max(im.size)
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    return im


MAX_GLYPH = 255


def mc_font():
    """Glyphes ASCII 8x8 de Minecraft lus dans le jeu installé (seulement pour dessiner les badges)."""
    import io
    jar = os.path.expanduser("~/.minecraft/versions/26.3/26.3.jar")
    with zipfile.ZipFile(jar) as z:
        return Image.open(io.BytesIO(z.read("assets/minecraft/textures/font/ascii.png"))).convert("RGBA")


def text_width(font, s):
    w = 0
    for ch in s:
        if ch == " ":
            w += 4
            continue
        c = ord(ch)
        cell = font.crop(((c % 16) * 8, (c // 16) * 8, (c % 16) * 8 + 8, (c // 16) * 8 + 8))
        bb = cell.split()[3].getbbox()
        w += (bb[2] if bb else 0) + 1
    return w - 1


def draw_text(img, font, s, x, y, color):
    for ch in s:
        if ch == " ":
            x += 4
            continue
        c = ord(ch)
        cell = font.crop(((c % 16) * 8, (c // 16) * 8, (c % 16) * 8 + 8, (c // 16) * 8 + 8))
        bb = cell.split()[3].getbbox()
        mask = cell.split()[3]
        solid = Image.new("RGBA", cell.size, color)
        img.paste(solid, (x, y), mask)
        x += (bb[2] if bb else 0) + 1


def rank_badge(font, text, top, bottom):
    tw = text_width(font, text)
    w, h = tw + 6, 11
    n = -(-w // PART_W)
    w = n * PART_W           # coupable en n morceaux de PART_W
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)) + (255,)
        d.line([(1, y), (w - 2, y)], fill=c)
    dark = tuple(int(c * 0.45) for c in bottom) + (255,)
    d.line([(1, 0), (w - 2, 0)], fill=dark)
    d.line([(1, h - 1), (w - 2, h - 1)], fill=dark)
    d.line([(0, 1), (0, h - 2)], fill=dark)
    d.line([(w - 1, 1), (w - 1, h - 2)], fill=dark)
    x0 = (w - tw) // 2
    draw_text(img, font, text, x0 + 1, 3, dark)      # ombre
    draw_text(img, font, text, x0, 2, (255, 255, 255, 255))
    return img


BADGES = {}


def build_fonts():
    tdir = f"{PACK}/assets/zenith/textures/font"
    os.makedirs(tdir, exist_ok=True)
    logo = logo_cropped()
    providers = []

    def add(name, img, height, ascent):
        img.save(f"{tdir}/{name}.png")
        providers.append({"type": "bitmap", "file": f"zenith:font/{name}.png",
                          "height": height, "ascent": ascent, "chars": [GLYPHS[name]]})

    add("logo_tab", fit_h(logo, 192), 48, 7)        # en haut du tab, descend sur 5 lignes
    add("logo_sb", fit_h(logo, 160), 40, 38)        # au-dessus du titre du scoreboard
    add("logo_menu", fit_h(logo, 256), 60, 46)      # titre du menu Echap (déborde vers le haut)
    add("logo_chat", fit_h(logo, 64), 9, 8)         # petit logo dans le chat

    font = mc_font()
    nxt = 0xE310
    import rank_tags
    for rid, text, top, bottom in RANKS:
        img = rank_badge(font, text, top, bottom)
        # nombre de caractères fixé par l'ancien badge : les préfixes LuckPerms déjà posés ne bougent pas
        n = img.width // PART_W
        GLYPHS["rank_" + rid] = "".join(chr(nxt + k) for k in range(n))
        nxt += n
        tag = rank_tags.rank_image(rid)
        if tag is not None:
            img = tag
        BADGES[rid] = img
        # Java : le 1er caractère porte le badge entier (sinon 1 px de vide entre les morceaux),
        # les suivants ne prennent pas de place. Bedrock utilise les morceaux (build_bedrock).
        chars = GLYPHS["rank_" + rid]
        img.save(f"{tdir}/rank_{rid}.png")
        providers.append({"type": "bitmap", "file": f"zenith:font/rank_{rid}.png",
                          "height": img.height, "ascent": img.height - 2, "chars": [chars[0]]})
        if len(chars) > 1:
            providers.append({"type": "space", "advances": {c: 0 for c in chars[1:]}})

    vanilla = {"providers": [
        {"type": "reference", "id": "minecraft:include/space"},
        {"type": "reference", "id": "minecraft:include/default", "filter": {"uniform": False}},
        {"type": "reference", "id": "minecraft:include/unifont"},
    ]}
    vanilla["providers"] = providers + vanilla["providers"]
    wj(f"{PACK}/assets/minecraft/font/default.json", vanilla)


# ---------------------------------------------------------------- textes du jeu
def build_lang():
    t = {"menu.game": GLYPHS["logo_menu"], "menu.paused": GLYPHS["logo_menu"],
         "container.inventory": " "}          # le mot « Inventaire » passait sous la barre des fonds en pierre
    for lang in ("fr_fr", "en_us", "fr_ca"):
        wj(f"{PACK}/assets/minecraft/lang/{lang}.json", t)


def build_meta():
    wj(f"{PACK}/pack.mcmeta", {"pack": {
        "description": "§3§lZenithSMP §7- pack officiel",
        "pack_format": 97, "min_format": 97, "max_format": [97, 1]}})
    fit_h(logo_cropped(), 128).save(f"{PACK}/pack.png")
    with open(f"{PACK}/CREDITS.txt", "w", encoding="utf-8") as f:
        f.write("Modeles 3D des epees et outils :\n"
                "  Alternate 3D Swords et Alternate 3D Tools, par keyschain (modeles de pikachurro)\n"
                "  https://modrinth.com/resourcepack/alternate-3d-swords\n"
                "  https://modrinth.com/resourcepack/alternate-3d-tools\n"
                "  Licence CC-BY 4.0 : https://creativecommons.org/licenses/by/4.0/\n"
                "  Modifications : textures recolorees, renommees pour ZenithSMP.\n\n"
                "Logo et badges de grade : ZenithSMP.\n")


def bedrock_pet_defs():
    """animations Bedrock de chaque pet, comme côté Java (config de ZenithCosmetics)"""
    import yaml
    p = os.path.join(HERE, "..", "ZenithCosmetics", "src", "main", "resources", "config.yml")
    out = {}
    try:
        for pid, d in (yaml.safe_load(open(p)).get("pets") or {}).items():
            out[pid] = {"idle": d.get("anim-idle", "idle"), "move": d.get("anim-move", "walk")}
    except OSError:
        pass
    return out


def bedrock_font_sheet(B):
    """Bedrock : planche font/glyph_E3.png (logo + badges de grade en morceaux)"""
    os.makedirs(f"{B}/font", exist_ok=True)
    # glyph_E3.png : 16x16 cases de 16 px, case = U+E3xy
    # cases de 64 px (4x plus net) : Bedrock affiche toujours une case à la taille du texte
    CELL, F = 16, 1
    sheet = Image.new("RGBA", (CELL * 16, CELL * 16), (0, 0, 0, 0))

    def put(ch, img, smooth=False):
        k = ord(ch) - 0xE300
        cx, cy = (k % 16) * CELL, (k // 16) * CELL
        if not smooth:
            img = img.resize((img.width * F, img.height * F), Image.NEAREST)
        if img.height > CELL - 2 * F or img.width > CELL:
            r = min((CELL - 2 * F) / img.height, CELL / img.width)
            img = img.resize((max(1, round(img.width * r)), max(1, round(img.height * r))), Image.LANCZOS)
        sheet.alpha_composite(img, (cx, cy + CELL - 2 * F - img.height))   # collé à gauche, posé en bas

    logo = logo_cropped()
    for name in ("logo_tab", "logo_sb", "logo_menu", "logo_chat"):
        put(GLYPHS[name], logo, smooth=True)
    for rid, img in BADGES.items():
        chars = GLYPHS["rank_" + rid]
        # Bedrock : autant de morceaux que de caractères (largeur ajustée si le tag a changé)
        want = len(chars) * PART_W
        if img.width > want:
            img = img.resize((want, img.height), Image.NEAREST)
        elif img.width < want:
            pad = Image.new("RGBA", (want, img.height), (0, 0, 0, 0))
            pad.paste(img, ((want - img.width) // 2, 0))
            img = pad
        for k, ch in enumerate(chars):
            put(ch, img.crop((k * PART_W, 0, (k + 1) * PART_W, img.height)))
    sheet.save(f"{B}/font/glyph_E3.png")


def build_bedrock(icons):
    """Pack Bedrock (.mcpack) pour Geyser + correspondances des objets."""
    import uuid
    B = os.path.join(OUT, "ZenithPack-bedrock")
    shutil.rmtree(B, ignore_errors=True)
    os.makedirs(f"{B}/textures/zenith")
    os.makedirs(f"{B}/font")
    bedrock_font_sheet(B)
    import hud
    hud.bedrock_sheet(B)

    tex = {}
    mappings = {}
    for iid, (java_item, display) in BASE.items():
        sprite = bedrock_sprite(iid)
        handheld = sprite is not None
        if sprite is not None:
            sprite.resize((64, 64), Image.NEAREST).save(f"{B}/textures/zenith/{iid}.png")
        else:
            ip = os.path.join(icons, iid + ".png")
            if not os.path.exists(ip):
                # sans icône, l'objet n'existe pas sur Bedrock : on arrête le build plutôt que d'oublier
                raise SystemExit(f"pas d'icône Bedrock pour {iid} : rendre src/icons/{iid}.png (render_fast.py)")
            icon = Image.open(ip).convert("RGBA")
            icon = icon.crop(icon.split()[3].getbbox())
            side = max(icon.size)
            sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
            sq.alpha_composite(icon, ((side - icon.width) // 2, (side - icon.height) // 2))
            sq.resize((64, 64), Image.LANCZOS).save(f"{B}/textures/zenith/{iid}.png")
        tex["zenith_" + iid] = {"textures": f"textures/zenith/{iid}"}
        mappings.setdefault(java_item, []).append({
            "type": "definition",
            "model": "zenith:" + iid,
            "bedrock_identifier": "zenith:" + iid,
            "display_name": display,
            "bedrock_options": {"icon": "zenith_" + iid, "allow_offhand": True, "display_handheld": handheld,
                                "creative_category": "equipment"},
        })
    wj(f"{B}/textures/item_texture.json", {"resource_pack_name": "zenith", "texture_name": "atlas.items",
                                            "texture_data": tex})
    fit_h(logo, 128).save(f"{B}/pack_icon.png")
    # la version change avec le contenu, sinon les joueurs gardent l'ancien pack en cache
    h = hashlib.sha1()
    for root, _, files in sorted(os.walk(B)):
        for fn in sorted(files):
            h.update(open(os.path.join(root, fn), "rb").read())
    # 3D en main sur Bedrock : désactivé par défaut. Retour joueurs (8 déc.) : outils invisibles et
    # objet affiché très loin du joueur. Sans attachable, Geyser montre l'icône plate (sûr).
    # Pour réessayer la 3D : ZENITH_BEDROCK_3D=1 python3 build.py ...
    if os.environ.get("ZENITH_BEDROCK_3D") == "1":
        bedrock_attachables(B)
    else:
        print("Bedrock 3D en main : désactivé (icônes plates)")
    bedrock_blocks(B)
    import bedrock_pets
    bedrock_pets.build(B, bedrock_pet_defs())
    # version qui monte toujours (Bedrock garde l'ancien pack en cache sinon)
    import time
    t = time.gmtime()
    ver = [2, t.tm_yday, t.tm_hour * 60 + t.tm_min]
    ns = uuid.UUID("6f1c8a52-3b0e-4c4e-9a57-2d7a3c1e9b11")   # nouvel identifiant : force un nouveau téléchargement
    wj(f"{B}/manifest.json", {
        "format_version": 2,
        "header": {"name": "ZenithSMP", "description": "Pack officiel ZenithSMP",
                   "uuid": str(uuid.uuid5(ns, "header")), "version": ver, "min_engine_version": [1, 21, 0]},
        "modules": [{"type": "resources", "uuid": str(uuid.uuid5(ns, "resources")), "version": ver}],
    })
    mp = os.path.join(OUT, "ZenithPack.mcpack")
    if os.path.exists(mp):
        os.remove(mp)
    with zipfile.ZipFile(mp, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(B):
            for fn in sorted(files):
                full = os.path.join(root, fn)
                z.write(full, os.path.relpath(full, B))
    wj(os.path.join(OUT, "geyser_mappings_zenith.json"), {"format_version": 2, "items": mappings})
    print("mcpack", mp, os.path.getsize(mp), "version", ver)


def zip_pack():
    zp = os.path.join(OUT, "ZenithPack.zip")
    if os.path.exists(zp):
        os.remove(zp)
    # le jeu refuse un fichier (ou toute une police) dont un nom sort de [a-z0-9/._-]
    mauvais = [os.path.relpath(os.path.join(r, f), PACK) for r, _, fs in os.walk(f"{PACK}/assets") for f in fs
               if not re.fullmatch(r"[a-z0-9/._-]+", os.path.relpath(os.path.join(r, f), PACK))]
    for r, _, fs in os.walk(f"{PACK}/assets"):
        for f in fs:
            if "/font" in r and f.endswith(".json"):
                mauvais += [p["file"] for p in json.load(open(os.path.join(r, f))).get("providers", []) if not re.fullmatch(r"[a-z0-9/._:-]+", p.get("file", "a"))]
    if mauvais:
        raise SystemExit(f"noms refusés par le jeu : {sorted(set(mauvais))[:10]}")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(PACK):
            for fn in sorted(files):
                full = os.path.join(root, fn)
                info = zipfile.ZipInfo(os.path.relpath(full, PACK), (2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, open(full, "rb").read())
    sha = hashlib.sha1(open(zp, "rb").read()).hexdigest()
    open(os.path.join(OUT, "ZenithPack.sha1"), "w").write(sha + "\n")
    wj(os.path.join(OUT, "glyphs.json"), GLYPHS)
    print("zip", zp, os.path.getsize(zp), "sha1", sha)


def bedrock_attachables(B):
    """Objets tenus en main en 3D sur Bedrock : géométrie + animations + attachable (méthode java2bedrock)."""
    A = os.path.join(PACK, "assets", "zenith")
    held = [i for i in BASE if i.endswith("_sword") or i.startswith("wild_") or i.startswith("key_")]
    for d in ("models/entity", "animations", "attachables", "textures/zenith/models"):
        os.makedirs(f"{B}/{d}", exist_ok=True)
    r4 = lambda v: round(v * 10000) / 10000

    def bed_rot(ax, ang):
        return {"x": [-ang, 0, 0], "y": [0, -ang, 0], "z": [0, 0, ang]}[ax]

    def piv(o):
        return [r4(-o[0] + 8), r4(o[1]), r4(o[2] - 8)]

    n = 0
    for iid in held:
        item = json.load(open(f"{A}/items/{iid}.json"))
        mid = item["model"]["model"].split(":", 1)[1]
        j = json.load(open(f"{A}/models/{mid}.json"))
        tex = [v for k, v in j.get("textures", {}).items() if k != "particle"][0]
        tns, tpath = tex.split(":", 1)
        shutil.copy(f"{PACK}/assets/{tns}/textures/{tpath}.png", f"{B}/textures/zenith/models/{iid}.png")
        geo = f"geometry.zenith.{iid}"
        plain, groups = [], {}
        for e in j["elements"]:
            fr, to = e["from"], e["to"]
            cube = {"origin": [r4(-to[0] + 8), r4(fr[1]), r4(fr[2] - 8)],
                    "size": [r4(to[0] - fr[0]), r4(to[1] - fr[1]), r4(to[2] - fr[2])], "uv": {}}
            for face, fd in e.get("faces", {}).items():
                u0, v0, u1, v1 = fd.get("uv", [0, 0, 16, 16])
                xs = max(-1, min(1, u1 - u0)); ys = max(-1, min(1, v1 - v0))
                if face in ("up", "down"):
                    cube["uv"][face] = {"uv": [r4(u1 - 0.016 * xs), r4(v1 - 0.016 * ys)],
                                        "uv_size": [r4(u0 - u1 + 0.016 * xs), r4(v0 - v1 + 0.016 * ys)]}
                else:
                    cube["uv"][face] = {"uv": [r4(u0 + 0.016 * xs), r4(v0 + 0.016 * ys)],
                                        "uv_size": [r4(u1 - u0 - 0.016 * xs), r4(v1 - v0 - 0.016 * ys)]}
            r = e.get("rotation")
            if r and r.get("angle"):
                key = (r["axis"], r["angle"], tuple(r.get("origin", [8, 8, 8])))
                groups.setdefault(key, []).append(cube)
            else:
                plain.append(cube)
        bones = [{"name": "geyser_custom", "binding": "c.item_slot == 'head' ? 'head' : q.item_slot_to_bone_name(c.item_slot)", "pivot": [0, 8, 0]},
                 {"name": "geyser_custom_x", "parent": "geyser_custom", "pivot": [0, 8, 0]},
                 {"name": "geyser_custom_y", "parent": "geyser_custom_x", "pivot": [0, 8, 0]},
                 {"name": "geyser_custom_z", "parent": "geyser_custom_y", "pivot": [0, 8, 0], "cubes": plain}]
        for k, ((ax, ang, org), cubes) in enumerate(groups.items()):
            bones.append({"name": f"rot_{k + 1}", "parent": "geyser_custom_z", "pivot": piv(org), "rotation": bed_rot(ax, ang), "cubes": cubes})
        wj(f"{B}/models/entity/{iid}.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [{
            "description": {"identifier": geo, "texture_width": 16, "texture_height": 16,
                            "visible_bounds_width": 4, "visible_bounds_height": 4.5, "visible_bounds_offset": [0, 0.75, 0]},
            "bones": bones}]})

        d = j.get("display", {})

        def hand(key, mirror):
            t = d.get(key, {})
            rot, tr, sc = t.get("rotation"), t.get("translation"), t.get("scale")
            x = {}
            if rot: x["rotation"] = [-rot[0], 0, 0]
            if tr: x["position"] = [tr[0] if mirror else -tr[0], tr[1], tr[2]]
            if sc: x["scale"] = sc
            b = {"geyser_custom": {"rotation": [90, 0, 0], "position": [0, 13, -3]}}
            if x: b["geyser_custom_x"] = x
            if rot:
                b["geyser_custom_y"] = {"rotation": [0, -rot[1], 0]}
                b["geyser_custom_z"] = {"rotation": [0, 0, rot[2]]}
            return {"loop": True, "bones": b}

        def first(key, mirror):
            t = d.get(key, {})
            rot, tr, sc = t.get("rotation"), t.get("translation"), t.get("scale")
            x = {"rotation": [-rot[0], 0, 0] if rot else [0.1, 0.1, 0.1]}
            if tr: x["position"] = [tr[0] if mirror else -tr[0], tr[1], -tr[2]]
            if sc: x["scale"] = sc
            b = {"geyser_custom": {"rotation": [90, 60, -40], "position": [4, 10, 4], "scale": 1.5}, "geyser_custom_x": x}
            if rot:
                b["geyser_custom_y"] = {"rotation": [0, -rot[1], 0]}
                b["geyser_custom_z"] = {"rotation": [0, 0, rot[2]]}
            return {"loop": True, "bones": b}

        pre = f"animation.zenith.{iid}"
        wj(f"{B}/animations/{iid}.animation.json", {"format_version": "1.8.0", "animations": {
            pre + ".tp_main": hand("thirdperson_righthand", False),
            pre + ".tp_off": hand("thirdperson_lefthand", True),
            pre + ".fp_main": first("firstperson_righthand", False),
            pre + ".fp_off": first("firstperson_lefthand", True),
            pre + ".hide": {"loop": True, "bones": {"geyser_custom": {"scale": 0}}},
        }})
        wj(f"{B}/attachables/{iid}.attachable.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {
            "identifier": "zenith:" + iid,
            "materials": ({"default": "entity_alphablend", "enchanted": "entity_alphablend"} if semi_alpha(f"{B}/textures/zenith/models/{iid}.png")
                          else {"default": "entity_alphatest", "enchanted": "entity_alphatest_glint"}),
            "textures": {"default": f"textures/zenith/models/{iid}", "enchanted": "textures/misc/enchanted_item_glint"},
            "geometry": {"default": geo},
            "scripts": {"pre_animation": ["v.main_hand = c.item_slot == 'main_hand';", "v.off_hand = c.item_slot == 'off_hand';", "v.head = c.item_slot == 'head';"],
                        "animate": [{"tp_main": "v.main_hand && !c.is_first_person"}, {"tp_off": "v.off_hand && !c.is_first_person"},
                                    {"fp_main": "v.main_hand && c.is_first_person"}, {"fp_off": "v.off_hand && c.is_first_person"},
                                    {"hide": "v.head"}]},
            "animations": {"tp_main": pre + ".tp_main", "tp_off": pre + ".tp_off", "fp_main": pre + ".fp_main",
                           "fp_off": pre + ".fp_off", "hide": pre + ".hide"},
            "render_controllers": ["controller.render.item_default"]}}})
        n += 1
    print("Bedrock 3D en main :", n)


INSTRUMENTS = ["basedrum", "snare", "hat", "bass", "flute", "bell", "guitar", "chime", "xylophone",
               "iron_xylophone", "cow_bell", "didgeridoo", "bit", "banjo", "pling", "trumpet", "trumpet_exposed",
               "trumpet_oxidized", "trumpet_weathered", "zombie", "skeleton", "creeper", "dragon",
               "wither_skeleton", "piglin", "custom_head"]   # "harp" (défaut) reste au vanilla
ALL_INSTRUMENTS = ["harp"] + INSTRUMENTS
BLOCKS = {}   # id -> {"model": chemin modèle item, "tex": chemin texture, "states": [4 états], "light": n}


def note_state(k):
    return f"instrument={INSTRUMENTS[k // 25]},note={k % 25},powered=true"


# Bedrock refuse un bloc dont une propriété a plus de 16 valeurs (il devient de la terre) : 16 instruments x 16 notes.
# Ces états ne servent qu'à l'affichage Bedrock (sendBlockChange) ; les états Java ci-dessus ne bougent pas.
# Les 11 premiers instruments (têtes, trompettes) n'existent pas sur la map : on peut aussi prendre powered=false.
BEDROCK_INSTRUMENTS = ["zombie", "skeleton", "creeper", "dragon", "wither_skeleton", "piglin", "custom_head",
                       "trumpet", "trumpet_exposed", "trumpet_oxidized", "trumpet_weathered",
                       "cow_bell", "didgeridoo", "bit", "banjo", "pling"]


def bedrock_state(k):
    if k < 256:
        return f"instrument={BEDROCK_INSTRUMENTS[k // 16]},note={k % 16},powered=true"
    k -= 256
    if k >= 11 * 16:
        raise SystemExit("trop de meubles pour Bedrock : 108 blocs au maximum")
    return f"instrument={BEDROCK_INSTRUMENTS[k // 16]},note={k % 16},powered=false"


def turned_corners(e):
    """les 8 coins d'un élément Java, rotation comprise"""
    import itertools
    import math
    r = e.get("rotation") or {}
    o, a = r.get("origin", [8, 8, 8]), math.radians(r.get("angle", 0))
    i, k = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[r.get("axis", "y")]
    for c in itertools.product(*zip(e["from"], e["to"])):
        q = list(c)
        u, v = c[i] - o[i], c[k] - o[k]
        q[i] = o[i] + u * math.cos(a) - v * math.sin(a)
        q[k] = o[k] + u * math.sin(a) + v * math.cos(a)
        yield q


def build_furniture_blocks():
    """Meubles et box en blocs de note (méthode Nexo) : Java via blockstate, Bedrock via Geyser (custom blocks).
    Direction d (0..3) = rotation y de 90*d ; le devant du modèle regarde le nord à d=0."""
    A = os.path.join(PACK, "assets", "zenith")
    reg = json.load(open(os.path.join(OUT, "furniture.json")))
    entries = [(f"crate_{n}", f"item/crate/{n}_full", 0) for n in reg["crates"]]
    entries += [(f"f_{fid}", f"item/furniture/{fid}", int(info.get("light", 0))) for fid, info in reg["furniture"].items()
                if info["category"] not in ("casino", "bar", "nouvelan")]     # casino, bar : barrière + modèle seulement, plus aucun bloc de note côté Java
    variants = {}
    # numéros de blocs FIGÉS (block_ids.json, versionné) : un meuble garde toujours ses 4 états,
    # même si on en ajoute ou en retire d'autres -> les meubles déjà posés ne changent jamais d'apparence
    ids_path = os.path.join(HERE, "block_ids.json")
    ids = json.load(open(ids_path)) if os.path.exists(ids_path) else {}
    if not ids:   # première fois : on reprend l'ordre de la v4 déjà en ligne
        ids = {bid: i for i, (bid, _, _) in enumerate(entries)}
    nxt = max(ids.values(), default=-1) + 1
    for bid, _, _ in entries:
        if bid not in ids:
            ids[bid] = nxt
            nxt += 1
    if nxt * 4 > len(INSTRUMENTS) * 25:
        raise SystemExit(f"trop de meubles : {nxt} blocs, max {len(INSTRUMENTS) * 25 // 4}")
    json.dump(ids, open(ids_path, "w"), indent=1)
    os.makedirs(f"{A}/models/block/meuble", exist_ok=True)
    os.makedirs(f"{A}/textures/block/meuble", exist_ok=True)
    for bid, mpath, light in entries:
        j = json.load(open(f"{A}/models/{mpath}.json"))
        tex = [v for kk, v in j["textures"].items() if kk != "particle"][0]
        tname = tex.split(":", 1)[1].replace("/", "_")
        copy_still(f"{A}/textures/{tex.split(':', 1)[1]}.png", f"{A}/textures/block/meuble/{tname}.png")
        jb = {kk: v for kk, v in j.items() if kk not in ("display", "gui_light")}
        jb["ambientocclusion"] = False
        jb["textures"] = {kk: f"zenith:block/meuble/{tname}" for kk in j["textures"]}
        wj(f"{A}/models/block/meuble/{bid}.json", jb)
        states = []
        for d in range(4):
            st = note_state(ids[bid] * 4 + d)
            states.append(st)
            v = {"model": f"zenith:block/meuble/{bid}"}
            if d:
                v["y"] = 90 * d
            variants[st] = v
        fi = reg["furniture"].get(bid[2:], {}) if bid.startswith("f_") else {}
        BLOCKS[bid] = {"model": mpath, "tex": tex, "states": states,
                       "bedrock": [bedrock_state(ids[bid] * 4 + d) for d in range(4)], "light": light, "scale": fi.get("scale", 1),
                       "offset": fi.get("offset"), "mount": fi.get("mount", "floor"), "hidden": bool(fi.get("hidden"))}
    # blockstate complet : tous les autres états restent le bloc de note vanilla
    full = {}
    for ins in ALL_INSTRUMENTS:
        for note in range(25):
            for pw in ("false", "true"):
                st = f"instrument={ins},note={note},powered={pw}"
                full[st] = variants.get(st, {"model": "minecraft:block/note_block"})
    os.makedirs(f"{PACK}/assets/minecraft/blockstates", exist_ok=True)
    wj(f"{PACK}/assets/minecraft/blockstates/note_block.json", {"variants": full})
    reg["blocks"] = {bid: b["states"] for bid, b in BLOCKS.items()}
    reg["bedrock"] = {bid: b["bedrock"] for bid, b in BLOCKS.items() if not b["hidden"]}
    reg["bedrock_parts"] = bedrock_parts(reg, ids, ids_path)
    wj(os.path.join(OUT, "furniture.json"), reg)
    print("blocs meubles :", len(BLOCKS), "états", 4 * len(BLOCKS))


PARTS = {}    # morceau -> {"meuble", "elements", "bedrock", "light"}


def bedrock_parts(reg, ids, ids_path):
    """Grands meubles du casino : un morceau par bloc, à la vraie taille. Les numéros sont ceux des anciens meubles
    retirés du monde (leur dessin Bedrock ne sert plus), figés dans block_ids_bedrock.json."""
    import furn_achats as FA
    path = ids_path.replace("block_ids", "block_ids_bedrock")
    mine = json.load(open(path)) if os.path.exists(path) else {}
    used = set(mine.values()) | {ids[b] for b, v in BLOCKS.items() if not v["hidden"]}
    free = [n for n in range(108) if n not in used]
    out = {}
    PARTS.clear()
    for fid, (_, _, j, info) in FA.furniture().items():
        if info["category"] not in ("casino", "bar", "nouvelan"):
            continue
        for cell, els in FA.bedrock_parts(j, info):
            k = f"f_{fid}_" + "_".join(str(c + 1) for c in cell)
            if k not in mine:
                if not free:
                    raise SystemExit("trop de morceaux pour Bedrock : 108 blocs au maximum")
                mine[k] = free.pop(0)
            st = [bedrock_state(mine[k] * 4 + d) for d in range(4)]
            PARTS[k] = {"meuble": fid, "elements": els, "bedrock": st, "light": int(info.get("light", 0))}
            out.setdefault("f_" + fid, []).append({"cell": cell, "states": st})
    json.dump(mine, open(path, "w"), indent=1)
    print("morceaux Bedrock :", len(PARTS), "- numéros libres :", len(free))
    return out


def semi_alpha(path):
    """vrai si l'image a des pixels semi-transparents (Bedrock alpha_test les efface sous 50 %)"""
    return any(0 < a < 255 for a in Image.open(path).convert("RGBA").getchannel("A").getdata())


def bedrock_blocks(B):
    """Côté Bedrock : géométries, textures terrain et correspondances Geyser des blocs de note."""
    A = os.path.join(PACK, "assets", "zenith")
    os.makedirs(f"{B}/models/blocks", exist_ok=True)
    os.makedirs(f"{B}/textures/zenith/blocks", exist_ok=True)
    r4 = lambda v: round(v * 10000) / 10000
    terrain = {}
    overrides = {}
    first = None
    work = [(bid, bid, b, None) for bid, b in BLOCKS.items() if not b["hidden"]]
    for k, v in PARTS.items():
        mp = f"item/furniture/{v['meuble']}"
        tx = json.load(open(f"{A}/models/{mp}.json"))["textures"]
        work.append((k, "f_" + v["meuble"], {"model": mp, "tex": [t for n, t in tx.items() if n != "particle"][0], "bedrock": v["bedrock"],
                                             "light": v["light"], "scale": 1, "offset": [0, 0, 0], "mount": "floor"}, v["elements"]))
    for d_ in ("models/blocks", "textures/zenith/blocks"):       # anciens meubles : fichiers inutiles
        for fn in os.listdir(f"{B}/{d_}"):
            os.remove(f"{B}/{d_}/{fn}")
    for bid, tid, b, part in work:
        j = {"elements": part} if part else json.load(open(f"{A}/models/{b['model']}.json"))
        copy_still(f"{A}/textures/{b['tex'].split(':', 1)[1]}.png", f"{B}/textures/zenith/blocks/{tid}.png")
        terrain[f"zenith_{tid}"] = {"textures": f"textures/zenith/blocks/{tid}"}
        # Bedrock : géométrie dans 30x30x30 px (x,z dans -15..15, y dans 0..30) -> on réduit si besoin
        xs, ys, zs = [], [], []
        for e in j["elements"]:
            for p in turned_corners(e):   # Bedrock compte la taille après rotation
                xs.append(p[0] - 8); ys.append(p[1]); zs.append(p[2] - 8)
        sc = min(1.0, 14.9 / max(1e-6, max(abs(v) for v in xs + zs)), 29.9 / max(1e-6, max(ys) - min(0.0, min(ys))))
        dy = -min(0.0, min(ys))
        dz = 0
        if b["offset"] is not None:   # meubles achetés : vraie taille, réduite seulement si Bedrock ne peut pas
            high = max(ys) - min(ys)
            sc = min(b["scale"], 14.9 / max(abs(v) for v in xs + zs), (16 if b["mount"] == "ceiling" else 29.9) / high)
            dy = -min(ys)
            dz = min(b["offset"][2], 14.9 - max(zs) * sc)   # contre le mur
        if part:
            sc, dy, dz = 1, 0, 0                                  # déjà à sa place et à sa taille
        T = lambda p: [8 + (p[0] - 8) * sc, (p[1] + dy) * sc, 8 + (p[2] - 8) * sc + dz]
        plain, groups = [], {}
        turned = False
        for e in j["elements"]:
            fr, to = T(e["from"]), T(e["to"])
            cube = {"origin": [r4(-to[0] + 8), r4(fr[1]), r4(fr[2] - 8)],
                    "size": [r4(to[0] - fr[0]), r4(to[1] - fr[1]), r4(to[2] - fr[2])], "uv": {}}
            for face, fd in e.get("faces", {}).items():
                u0, v0, u1, v1 = fd.get("uv", [0, 0, 16, 16])
                if face in ("up", "down"):
                    cube["uv"][face] = {"uv": [r4(u1), r4(v1)], "uv_size": [r4(u0 - u1), r4(v0 - v1)]}
                else:
                    cube["uv"][face] = {"uv": [r4(u0), r4(v0)], "uv_size": [r4(u1 - u0), r4(v1 - v0)]}
                if fd.get("rotation") and b["offset"] is not None:
                    cube["uv"][face]["uv_rotation"] = fd["rotation"]
                    turned = True
            r = e.get("rotation")
            if r and r.get("angle"):
                o = T(r.get("origin", [8, 8, 8]))
                groups.setdefault((r["axis"], r["angle"], tuple(round(v, 4) for v in o)), []).append(cube)
            else:
                plain.append(cube)
        bones = [{"name": "root", "pivot": [0, 0, 0], "cubes": plain}]
        for i, ((ax, ang, o), cubes) in enumerate(groups.items()):
            rot = {"x": [-ang, 0, 0], "y": [0, -ang, 0], "z": [0, 0, ang]}[ax]
            bones.append({"name": f"r{i}", "parent": "root", "pivot": [r4(-o[0] + 8), r4(o[1]), r4(o[2] - 8)],
                          "rotation": rot, "cubes": cubes})
        geo = f"geometry.zenith.{bid}"
        wj(f"{B}/models/blocks/{bid}.geo.json", {"format_version": "1.21.0" if turned else "1.16.0", "minecraft:geometry": [{
            "description": {"identifier": geo, "texture_width": 16, "texture_height": 16,
                            "visible_bounds_width": 3, "visible_bounds_height": 3, "visible_bounds_offset": [0, 1, 0]},
            "bones": bones}]})
        # Bedrock : "alpha_test" efface tout pixel à moins de 50 % (vitres, verres, lueurs invisibles).
        # Java, lui, met automatiquement ces faces en translucide. On fait pareil : "blend" si la texture
        # a de la semi-transparence, sinon "alpha_test" (plus rapide, pas de souci d'ordre d'affichage).
        rm = "blend" if semi_alpha(f"{B}/textures/zenith/blocks/{tid}.png") else "alpha_test"
        mat = {"*": {"texture": f"zenith_{tid}", "render_method": rm, "face_dimming": True, "ambient_occlusion": False}}
        for d, st in enumerate(b["bedrock"]):
            ov = {"geometry": geo, "material_instances": mat,
                  "transformation": {"rotation": [0, (360 - 90 * d) % 360, 0]}}
            if b["light"]:
                ov["light_emission"] = b["light"]
            overrides[st] = ov
        first = first or (geo, mat)
    wj(f"{B}/textures/terrain_texture.json", {"resource_pack_name": "zenith", "texture_name": "atlas.terrain",
                                             "padding": 8, "num_mip_levels": 4, "texture_data": terrain})
    wj(os.path.join(OUT, "geyser_blocks_zenith.json"), {"format_version": 1, "blocks": {"minecraft:note_block": {
        "name": "zenith_meuble", "display_name": "Meuble ZenithSMP", "geometry": first[0], "material_instances": first[1],
        "included_in_creative_inventory": False, "only_override_states": True, "state_overrides": overrides}}})
    print("Bedrock blocs :", len(overrides), "états")


def legacy_rotations():
    """Rotations au format classique (un seul axe, -45/-22.5/0/22.5/45).
    Le format x/y/z de 26.x n'est pas lu par tous les clients (ex. clients modifiés) : modèle rose/noir."""
    STEPS = (-45.0, -22.5, 0.0, 22.5, 45.0)
    root = os.path.join(PACK, "assets", "zenith", "models")
    n = 0
    for dp, _, files in os.walk(root):
        if "/item/boss" in dp:            # boss3d.py garde ses rotations exactes (format x/y/z)
            continue
        for fn in files:
            if not fn.endswith(".json"):
                continue
            fp = os.path.join(dp, fn)
            m = json.load(open(fp))
            changed = False
            for e in m.get("elements", []):
                r = e.get("rotation")
                if not r or "axis" in r:
                    continue
                # axe principal = le plus grand angle (après retrait des quarts de tour)
                best, full = None, 0.0
                for ax in "xyz":
                    a = float(r.get(ax, 0))
                    red = (a + 45) % 90 - 45
                    if best is None or abs(red) > abs((full + 45) % 90 - 45) or (abs(red) < 1e-6 and abs(a) > abs(full) and abs((full + 45) % 90 - 45) < 1e-6):
                        best, full = ax, a
                k = round(full / 90.0)
                ang = full - 90 * k
                if k % 4:
                    # quart(s) de tour exacts : on tourne le pavé lui-même autour de l'origine
                    o = r.get("origin", [8, 8, 8])
                    i1, i2 = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[best]
                    fr, to = list(e["from"]), list(e["to"])
                    c = [(fr[i] + to[i]) / 2 for i in range(3)]
                    h = [(to[i] - fr[i]) / 2 for i in range(3)]
                    for _ in range(k % 4):
                        u, v = c[i1] - o[i1], c[i2] - o[i2]
                        c[i1], c[i2] = o[i1] - v, o[i2] + u
                        h[i1], h[i2] = h[i2], h[i1]
                    e["from"] = [round(c[i] - h[i], 4) for i in range(3)]
                    e["to"] = [round(c[i] + h[i], 4) for i in range(3)]
                ang = min(STEPS, key=lambda v: abs(v - ang))
                if ang == 0:
                    del e["rotation"]
                else:
                    e["rotation"] = {"origin": r.get("origin", [8, 8, 8]), "axis": best, "angle": ang}
                changed = True
                n += 1
            if changed:
                json.dump(m, open(fp, "w"), separators=(",", ":"))
    print("rotations converties :", n)


if __name__ == "__main__":
    shutil.rmtree(PACK, ignore_errors=True)
    build_items()
    build_models3d(os.path.join(SRC, "icons"))
    build_fonts()
    build_lang()
    build_meta()
    legacy_rotations()
    build_furniture_blocks()
    import ui_extras
    import ui_shop
    ui_extras.build_gui(PACK, wj)
    ui_extras.build_capes(PACK, wj)
    import croupiers
    croupiers.build(PACK)
    ui_shop.build(PACK, wj)
    import ui_vitrine
    ui_vitrine.build(PACK, wj)
    import ui_stone
    ui_stone.build(PACK, wj)
    import pets3d
    pets3d.build(PACK, wj)
    import ui_canvas
    ui_canvas.build(PACK, wj)
    import ui_ecran
    ui_ecran.build(PACK, wj)
    import hud
    hud.build(PACK, wj)
    zip_pack()
    build_bedrock(os.path.join(SRC, "icons"))
    # les plugins embarquent le registre des meubles/box : on le recopie à chaque build
    reg = os.path.join(OUT, "furniture.json")
    for dst in ("~/projects/ZenithItems/src/main/resources/furniture.json",
                "~/projects/ZenithCrates/src/main/resources/bedrock_blocks.json"):
        dst = os.path.expanduser(dst)
        if os.path.isdir(os.path.dirname(dst)):
            shutil.copyfile(reg, dst)
            print("registre copié ->", dst)
