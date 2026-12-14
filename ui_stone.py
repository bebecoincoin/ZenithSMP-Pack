"""Fonds de menus « GUI Stone pack » (acheté : src/achats/stone, pas sur GitHub), panneau en bois réécrit en français.

Image d'origine 192x255 : la case 0 du coffre est à (15, 50) dans l'image, soit (7, 17) dans le coffre :
l'image commence 8 px à gauche et 34 px au-dessus du coffre. Dans la police zenith:gui : ascent 13 + 34 = 47.
Le plugin pose « espace(-8) + fond + espace(-177) » : la chaîne du fond compense donc ses 8 px de gauche
et sa propre largeur (voir glyph_string).

Lettres du panneau : tirées des 14 panneaux du pack (src/achats/stone_font.json, rangées 30-40 du panneau),
Q dessiné ici à partir du O.

    build(pack, wj) -> écrit les fonds, ajoute les glyphes à zenith:gui, out/stone_glyphs.json
"""
import json
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src", "achats", "stone")
FONT = os.path.join(HERE, "src", "achats", "stone_font.json")
FIRST = 0xE4A0           # E4A0..E4DF : avant les espaces E4E1..
PLANK = (61, 130)        # bois du panneau (identique sur les 14 fonds)
BAND = (30, 40)          # rangées du texte (contour noir compris)
BLACK = (0, 0, 0)

# nom du fond -> (texte du panneau, rangées du coffre 3 / 5 / 6)
SCREENS = {
    "st_marche": ("MARCHE", 6),
    "st_marche3": ("MARCHE", 3),
    "st_quantite": ("QUANTITE", 6),
    "st_vendre": ("VENDRE", 6),
    "st_marchand": ("MARCHAND", 6),
    # une catégorie du marché = st_cat_<id de la catégorie dans config.yml de ZenithMarket>
    "st_cat_blocs": ("BLOCS", 6),
    "st_cat_minerais": ("MINERAIS", 6),
    "st_cat_farm": ("FARM", 6),
    "st_cat_mobs": ("MOBS", 6),
    "st_cat_redstone": ("REDSTONE", 6),
    "st_cat_rare": ("RARE", 6),
    # autres plugins : clé st_<nom>_<rangées> (le plugin choisit selon la taille du menu)
    "st_rtp_3": ("TELEPORT", 3),
    "st_parametres_3": ("REGLAGES", 3),
    "st_cosmetiques_6": ("COSMETIQUE", 6),
    "st_spawner_6": ("SPAWNER", 6),
    "st_stockage_6": ("STOCKAGE", 6),
    "st_metiers_5": ("METIERS", 5),
    "st_metier_6": ("METIER", 6),
    "st_confirmer_3": ("CONFIRMER", 3),
    "st_kits_3": ("KITS", 3),
    "st_kits_5": ("KITS", 5),
    "st_kits_6": ("KITS", 6),
    "st_equipe_6": ("EQUIPE", 6),
    "st_couleur_3": ("COULEUR", 3),
    "st_gerer_3": ("GERER", 3),
    "st_inviter_6": ("INVITER", 6),
    "st_ouverture_3": ("OUVERTURE", 3),
    "st_contenu_3": ("CONTENU", 3),
    "st_contenu_5": ("CONTENU", 5),
    "st_contenu_6": ("CONTENU", 6),
    "st_objets_6": ("OBJETS", 6),
    "st_outils_3": ("OUTILS", 3),
    "st_inventaire_6": ("INVENTAIRE", 6),
    "st_sanctions_3": ("SANCTIONS", 3),
    "st_joueurs_6": ("JOUEURS", 6),
    "st_joueur_3": ("JOUEUR", 3),
    "st_owner_6": ("OWNER", 6),
    "st_cles_3": ("CLES", 3),
    "st_ender_3": ("ENDER", 3),
    # toujours ajouter à la fin : les codes déjà donnés ne bougent pas
    "st_casino_3": ("CASINO", 3),
    "st_titres_6": ("TITRES", 6),
    "st_reports_6": ("REPORTS", 6),
    "st_peche_6": ("PECHE", 6),
    "st_guide_3": ("GUIDE", 3),
    "st_encheres_6": ("ENCHERES", 6),
    "st_mesventes_6": ("VENTES", 6),
}
# chaque plugin reçoit la même table (src/main/resources/stone.json)
PLUGINS = ["ZenithMarket", "ZenithCore", "ZenithCosmetics", "ZenithSpawners", "ZenithJobs", "ZenithKits",
           "ZenithTeams", "ZenithCrates", "ZenithItems", "ZenithWildTools", "ZenithStaff",
           "ZenithCasino", "ZenithTitres", "ZenithPeche", "ZenithTuto", "ZenithEncheres"]
VARIANT = {3: "shop_27", 5: "shop_45", 6: "shop"}


def available():
    return os.path.isdir(SRC) and os.path.exists(FONT)


def _letters():
    f = json.load(open(FONT))["font"]
    letters = {k: [[tuple(p) for p in col] for col in v] for k, v in f.items()}
    o = [list(col) for col in letters["O"]]
    # Q : le O avec une queue blanche en bas à droite
    o[-2][9] = (255, 255, 255)
    o[-1][9] = (255, 255, 255)
    o[-1][8] = (160, 160, 160)
    letters["Q"] = [tuple(c) for c in o]
    letters[" "] = [tuple([BLACK] * 11)] * 3
    for ch, rows in DRAWN.items():
        letters[ch] = _draw(rows)
    return letters


# lettres absentes des panneaux du pack, dessinées dans le même style (traits de 2 px, bas gris, ombre de 2 px)
DRAWN = {
    "K": ["##..##", "##.##.", "####..", "###...", "####..", "##.##.", "##..##", "##..##", "##..##"],
    "X": ["##..##", "##..##", ".####.", "..##..", ".####.", "##..##", "##..##", "##..##", "##..##"],
    "Y": ["##..##", "##..##", "##..##", ".####.", "..##..", "..##..", "..##..", "..##..", "..##.."],
    "Z": ["######", "....##", "...##.", "..##..", ".##...", "##....", "######", "######", "######"],
}


def _draw(rows):
    W_, G_ = (255, 255, 255), (160, 160, 160)
    cols = []
    for x in range(len(rows[0])):
        col = [BLACK]
        for y in range(9):
            on = rows[y][x] == "#"
            above = any(rows[y - k][x] == "#" for k in (1, 2) if y - k >= 0)
            col.append((G_ if y >= 7 else W_) if on else (G_ if above and y < 7 else BLACK))
        col.append(BLACK)
        cols.append(tuple(col))
    return cols


def screen(text, rows):
    img = Image.open(os.path.join(SRC, VARIANT[rows] + ".png")).convert("RGBA")
    L = _letters()
    cols = []
    for i, ch in enumerate(text):
        if i:
            cols.append([BLACK] * 11)
        cols.extend(L[ch])
    tw = len(cols) + 2
    if tw > PLANK[1] - PLANK[0] + 3:
        raise ValueError(f"panneau trop court pour {text!r} ({tw} px)")
    for x in range(PLANK[0] + 1, PLANK[1]):
        for y in range(BAND[0], BAND[1] + 1):
            # bois : on prend la couleur juste au-dessus ou en dessous de la bande (veines horizontales)
            src_y = BAND[0] - 1 - (y - BAND[0]) % 4 if y < 35 else BAND[1] + 1 + (y - 35) % 4
            img.putpixel((x, y), img.getpixel((x, src_y)))
    x0 = (PLANK[0] + PLANK[1] + 1) // 2 - tw // 2
    for y in range(BAND[0], BAND[1] + 1):
        img.putpixel((x0, y), BLACK + (255,))
        img.putpixel((x0 + tw - 1, y), BLACK + (255,))
    for k, col in enumerate(cols):
        for j, p in enumerate(col):
            img.putpixel((x0 + 1 + k, BAND[0] + j), tuple(p) + (255,))
    return img


def advance(img):
    """avance Minecraft d'un glyphe bitmap (hauteur = hauteur de l'image) : dernière colonne opaque + 2"""
    a = img.getchannel("A")
    last = max((x for x in range(img.width) if any(a.getpixel((x, y)) for y in range(img.height))), default=-1)
    return last + 2


def space(px):
    neg = px < 0
    v = abs(px)
    s = ""
    for bit in range(8, -1, -1):
        w = 1 << bit
        while v >= w:
            s += chr((0xE4F1 if neg else 0xE4E1) + bit)
            v -= w
    return s


def build(pack, wj):
    if not available():
        print("GUI Stone : fichiers achetés absents (src/achats/stone), fonds en pierre ignorés")
        return {}
    tdir = f"{pack}/assets/zenith/textures/gui_font"
    os.makedirs(tdir, exist_ok=True)
    fp = f"{pack}/assets/zenith/font/gui.json"
    font = json.load(open(fp))
    out = {}
    for k, (name, (text, rows)) in enumerate(SCREENS.items()):
        img = screen(text, rows)
        img.save(f"{tdir}/{name}.png")
        ch = chr(FIRST + k)
        font["providers"].append({"type": "bitmap", "file": f"zenith:gui_font/{name}.png",
                                  "height": img.height, "ascent": 47, "chars": [ch]})
        # chaîne à donner au plugin à la place d'un fond 176 px (avance totale 177)
        out[name] = space(-8) + ch + space(177 + 8 - advance(img))
    wj(fp, font)
    wj(os.path.join(HERE, "out", "stone_glyphs.json"), out)
    for name in PLUGINS:
        dst = os.path.expanduser(f"~/projects/{name}/src/main/resources/stone.json")
        if os.path.isdir(os.path.dirname(dst)):
            with open(dst, "w", encoding="utf-8") as f:
                json.dump(out, f, ensure_ascii=False, indent=0)
    print("fonds GUI Stone :", len(out))
    return out


if __name__ == "__main__":
    import sys
    d = sys.argv[1] if len(sys.argv) > 1 else "/tmp"
    for name, (text, rows) in SCREENS.items():
        im = screen(text, rows)
        bg = Image.new("RGBA", im.size, (45, 45, 52, 255))
        bg.alpha_composite(im)
        bg.resize((im.width * 2, im.height * 2), Image.NEAREST).save(f"{d}/{name}.png")
