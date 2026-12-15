"""Tags de grade dans le style du « Custom Ranks Pack » (acheté, src/achats/ : pas sur GitHub).

Un tag = 12 px de haut, 4 couleurs (haut : fond a / clair b ; bas : fond c / clair d), crochet décoratif
à chaque bout (7 colonnes reprises d'un tag du pack), texte en police 6 px tirée des tags du pack.
Lettres absentes du pack (C N R J s f) : dessinées ici dans le même style.

    rank_image(rank_id) -> Image ou None si les fichiers achetés manquent
"""
import json
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ACHATS = os.path.join(HERE, "src", "achats")
TAGS = os.path.join(ACHATS, "ranks")          # <nom>_text.png du pack
FONT = os.path.join(ACHATS, "rank_font.json")

EXTRA = {
    "C": [".####", "#....", "#....", "#....", "#....", ".####"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"],
    "R": ["####.", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "s": [".....", ".####", "#....", ".###.", "....#", "####."],
    "f": ["..##", ".#..", "####", ".#..", ".#..", ".#.."],
    "B": ["####.", "#...#", "####.", "#...#", "#...#", "####."],
    " ": ["..", "..", "..", "..", "..", ".."],
}

# grade LuckPerms -> (texte, tag du pack qui donne les couleurs et les crochets, image du pack telle quelle ?)
RANKS = {
    "owner": ("Owner", "owner", True),
    "superstaff": ("SuperStaff", "elite", False),
    "admin": ("Admin", "admin", True),
    "staff": ("Staff", "team", False),
    "modo": ("Modo", "mod", False),
    "helper": ("Helper", "helper", True),
    "empereur": ("Empereur", "vip_plus", False),
    "roi": ("Roi", "god", False),
    "noble": ("Noble", "titan", False),
    "chevalier": ("Chevalier", "aquatic", False),
    "paysan": ("Paysan", "vip", False),
    "default": ("Joueur", "player", False),
    "partenaire": ("Partenaire", "omega", False),
    "videaste": ("Videaste", "youtube", False),
    # deux tags : dégradé de gauche (support, cyan) à droite (twitch, violet)
    "betatesteur": ("Beta Testeur", ("support", "twitch"), False),
}


def available():
    return os.path.isdir(TAGS) and os.path.exists(FONT)


def _font():
    f = json.load(open(FONT, encoding="utf-8"))
    f.update(EXTRA)
    return f


def rank_image(rid):
    if not available() or rid not in RANKS:
        return None
    text, tpl, as_is = RANKS[rid]
    left_tpl, right_tpl = tpl if isinstance(tpl, tuple) else (tpl, tpl)
    t = Image.open(os.path.join(TAGS, f"{left_tpl}_text.png")).convert("RGBA")
    t2 = Image.open(os.path.join(TAGS, f"{right_tpl}_text.png")).convert("RGBA")
    if as_is:
        return t
    font = _font()

    def couleurs(im):
        return im.getpixel((0, 0)), im.getpixel((1, 1)), im.getpixel((0, 11)), im.getpixel((1, 10))

    gauche, droite = couleurs(t), couleurs(t2)
    glyphs = [font.get(ch) or font.get(ch.lower()) or font.get(ch.upper()) for ch in text]
    glyphs = [g for g in glyphs if g]
    tw = sum(len(g[0]) for g in glyphs) + max(0, len(glyphs) - 1)
    w = 7 + tw + 7
    img = Image.new("RGBA", (w, 12), (0, 0, 0, 0))
    img.paste(t.crop((0, 0, 7, 12)), (0, 0))
    img.paste(t2.crop((t2.width - 7, 0, t2.width, 12)), (w - 7, 0))

    def melange(x):
        k = 0 if w <= 15 else (x - 7) / (w - 15)
        return tuple(tuple(round(u + (v - u) * k) for u, v in zip(cg, cd)) for cg, cd in zip(gauche, droite))

    for x in range(7, w - 7):
        a, b, c, d = melange(x)
        column = [a, b, a, a, a, a, c, c, c, c, d, c]
        for y in range(12):
            img.putpixel((x, y), column[y])
    x = 7
    for g in glyphs:
        for gx in range(len(g[0])):
            a, b, c, d = melange(x + gx)
            for gy in range(6):
                if g[gy][gx] == "#":
                    img.putpixel((x + gx, 3 + gy), b if gy < 3 else d)
        x += len(g[0]) + 1
    return img


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/rank_tags.png"
    ims = [rank_image(r) for r in RANKS]
    W = max(i.width for i in ims)
    sheet = Image.new("RGBA", (W + 8, len(ims) * 16 + 4), (40, 42, 48, 255))
    for k, im in enumerate(ims):
        sheet.alpha_composite(im, (4, 4 + k * 16))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(out)
