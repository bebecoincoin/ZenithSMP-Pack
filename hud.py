"""HUD : boîte de dialogue (ZenithDialogues), logos (LogoGeneral / ZenithF5) et sons.

Tout est dessiné ici (style ZenithSMP : pierre sombre + accent turquoise), rien n'est repris d'un autre pack.

Boîte de dialogue = la barre d'action (centrée, ligne du haut à Y = hauteur - 72).
On place tout par rapport à cette ligne (lineY) avec des polices décalées :
  - au-dessus : le panneau de choix (glyphes rembourrés en bas, car ascent <= height)
  - sur la ligne : portrait (tête du joueur/PNJ, composant objet) + plaque du nom
  - en dessous : la boîte et 3 lignes de texte (ascent négatif)

    python3 hud.py        (ou appelé par ui_update.py)
"""
import json
import os
import subprocess
import zipfile
from io import BytesIO

from PIL import Image, ImageDraw

import ui_shop

HERE = os.path.dirname(os.path.abspath(__file__))

# --------------------------------------------------------------- couleurs
BG = (34, 36, 41, 236)
BG2 = (44, 47, 53, 236)
EDGE = (8, 9, 10, 255)
LIGHT = (70, 74, 82, 255)
TEAL = (38, 196, 188, 255)
TEAL_D = (20, 120, 116, 255)
TEAL_L = (140, 240, 230, 255)

# --------------------------------------------------------------- géométrie (px GUI, relatif à lineY)
BOX_W = 232
BOX_TOP = 6          # haut de la boîte = lineY + 6
BOX_H = 44
TEXT_TOPS = [12, 22, 32]
TEXT_X = 8           # marge gauche du texte dans la boîte
TEXT_W = BOX_W - 16  # largeur utile d'une ligne
PORTRAIT_X = 2       # cadre du portrait (la tête fait 8 px, sur la ligne)
NAME_X = 18          # début de la plaque du nom
PANEL_W = 150
MAX_CHOICES = 4
NAME_WIDTHS = list(range(24, 161, 8))


def sh_name(sh):
    return f"zenith:hd{'m' if sh < 0 else 'p'}{abs(sh)}"


def choice_tops(n):
    """haut de chaque ligne de choix (relatif à lineY) pour n choix"""
    top = -11 - 10 * n
    return [top + 4 + 10 * k for k in range(n)]


# --------------------------------------------------------------- dessin
def bevel_box(w, h, fill=BG, inner=BG2):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([1, 0, w - 2, h - 1], fill=EDGE)
    d.rectangle([0, 1, w - 1, h - 2], fill=EDGE)
    d.rectangle([1, 1, w - 2, h - 2], fill=fill)
    d.line([(2, 1), (w - 3, 1)], fill=LIGHT)
    d.line([(1, 2), (1, h - 3)], fill=LIGHT)
    d.rectangle([3, 3, w - 4, h - 4], fill=inner)
    d.line([(3, h - 4), (w - 4, h - 4)], fill=fill)
    return img


def corner_studs(img):
    d = ImageDraw.Draw(img)
    w, h = img.size
    for x, y in ((2, 2), (w - 5, 2), (2, h - 5), (w - 5, h - 5)):
        d.rectangle([x, y, x + 2, y + 2], fill=TEAL_D)
        d.point((x + 1, y + 1), fill=TEAL_L)
    return img


def dialog_box():
    img = corner_studs(bevel_box(BOX_W, BOX_H))
    d = ImageDraw.Draw(img)
    # liseré turquoise sous le bord haut, coupé au milieu par la gemme
    d.line([(6, 3), (BOX_W - 7, 3)], fill=TEAL_D)
    return img


def gem():
    """petite gemme turquoise au milieu du bord haut (7x7)"""
    img = Image.new("RGBA", (9, 7), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(4, 0), (8, 3), (4, 6), (0, 3)], fill=EDGE)
    d.polygon([(4, 1), (7, 3), (4, 5), (1, 3)], fill=TEAL)
    d.point((3, 2), fill=TEAL_L)
    d.point((4, 2), fill=TEAL_L)
    return img


def portrait_frame():
    img = bevel_box(14, 14, fill=BG, inner=(20, 22, 25, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 13, 13], outline=TEAL_D)
    d.rectangle([1, 1, 12, 12], outline=EDGE)
    for x, y in ((0, 0), (13, 0), (0, 13), (13, 13)):
        d.point((x, y), fill=TEAL_L)
    return img


def name_plate(w):
    img = Image.new("RGBA", (w, 13), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([1, 0, w - 2, 12], fill=EDGE)
    d.rectangle([0, 1, w - 1, 11], fill=EDGE)
    d.rectangle([1, 1, w - 2, 11], fill=TEAL_D)
    d.rectangle([2, 2, w - 3, 10], fill=(24, 60, 60, 255))
    d.line([(2, 2), (w - 3, 2)], fill=TEAL)
    return img


def panel(n):
    h = 8 + 10 * n
    img = corner_studs(bevel_box(PANEL_W, h))
    d = ImageDraw.Draw(img)
    d.line([(6, 3), (PANEL_W - 7, 3)], fill=TEAL_D)
    return img


def pointer():
    img = Image.new("RGBA", (7, 7), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(0, 0), (5, 3), (0, 6)], fill=EDGE)
    d.polygon([(1, 1), (4, 3), (1, 5)], fill=TEAL_L)
    return img


def next_arrow():
    img = Image.new("RGBA", (7, 5), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(0, 0), (6, 0), (3, 4)], fill=EDGE)
    d.polygon([(1, 1), (5, 1), (3, 3)], fill=TEAL_L)
    return img


def pad_bottom(img, height):
    out = Image.new("RGBA", (img.width, max(height, img.height)), (0, 0, 0, 0))
    out.paste(img, (0, 0))
    return out


# --------------------------------------------------------------- logos 9x9 (dessin à la main)
PAL = {
    "k": (14, 15, 18, 255), "w": (240, 240, 240, 255), "g": (60, 190, 80, 255), "G": (30, 120, 50, 255),
    "y": (255, 210, 60, 255), "Y": (200, 140, 20, 255), "r": (230, 60, 60, 255), "R": (150, 30, 30, 255),
    "t": TEAL, "T": TEAL_D, "l": TEAL_L, "s": (180, 186, 196, 255), "S": (110, 116, 126, 255),
    "b": (120, 80, 50, 255), "p": (214, 140, 255, 255), "q": (158, 74, 246, 255), "P": (110, 50, 160, 255), "o": (255, 150, 40, 255),
    "c": (90, 170, 250, 255), "C": (40, 100, 200, 255),
}
LOGOS = {
    "cash": [
        ".........",
        "kkkkkkkkk",
        "kgGgggGgk",
        "kGgkwkgGk",
        "kggwgwggk",
        "kGgkwkgGk",
        "kgGgggGgk",
        "kkkkkkkkk",
        ".........",
    ],
    "coin": [
        "..kkkkk..",
        ".kyyyyyk.",
        "kyyYYYyyk",
        "kyYyyyYyk",
        "kyYyyyYyk",
        "kyYyyyYyk",
        "kyyYYYyyk",
        ".kyyyyyk.",
        "..kkkkk..",
    ],
    "kills": [
        "......kkk",
        ".....kssk",
        "....kssk.",
        "k..kssk..",
        "kkkssk...",
        ".kbSk....",
        ".kbbk....",
        "kbkkbk...",
        "kk..kk...",
    ],
    "deaths": [
        ".kkkkkkk.",
        "kwwwwwwwk",
        "kwkkwkkwk",
        "kwkkwkkwk",
        "kwwwkwwwk",
        ".kwwwwwk.",
        ".kwkwkwk.",
        "..kkkkk..",
        ".........",
    ],
    "time": [
        "..kkkkk..",
        ".kwwwwwk.",
        "kwwwkwwwk",
        "kwwwkwwwk",
        "kwwwkkkwk",
        "kwwwwwwwk",
        "kwwwwwwwk",
        ".kwwwwwk.",
        "..kkkkk..",
    ],
    "pb": [
        ".kkkkkkk.",
        "kwwppqqqk",
        "kwwpppqqk",
        "kppwpqqPk",
        ".kppwqPk.",
        "..kpwqk..",
        "...kpk...",
        "....k....",
        ".........",
    ],
    "heart": [
        ".........",
        ".kk...kk.",
        "krrk.krrk",
        "krwrkrrRk",
        "krrrrrrRk",
        ".krrrrRk.",
        "..krrRk..",
        "...kRk...",
        "....k....",
    ],
    "star": [
        "....k....",
        "...kyk...",
        "kkkkykkkk",
        "kyyyyyyYk",
        ".kyyyyYk.",
        "..kyyYk..",
        ".kyYkYYk.",
        ".kYk.kYk.",
        ".kk...kk.",
    ],
    "team": [
        "kkkkkkkkk",
        "kttttTTTk",
        "kttttTTTk",
        "kttttTTTk",
        "kTTTTtttk",
        ".kTTTttk.",
        ".kTTTttk.",
        "..kTTtk..",
        "...kkk...",
    ],
    "vote": [
        ".........",
        ".......kk",
        "......kgk",
        "k....kgk.",
        "kgk.kgk..",
        ".kgkgk...",
        "..kgk....",
        "...k.....",
        ".........",
    ],
    "key": [
        ".kkk.....",
        "kyYyk....",
        "kY.Yk....",
        "kyYykkkkk",
        ".kkkyyyyk",
        "....kkyky",
        ".....kkkk",
        ".........",
        ".........",
    ],
    "players": [
        "...kkk...",
        "..kwwwk..",
        "..kwwwk..",
        "..kwwwk..",
        "...kkk...",
        ".kkwwwkk.",
        "kwwwwwwwk",
        "kwwwwwwwk",
        "kkkkkkkkk",
    ],
    "ping": [
        ".......kk",
        ".......kg",
        ".....kkkg",
        ".....kgkg",
        "...kkkgkg",
        "...kgkgkg",
        ".kkkgkgkg",
        ".kgkgkgkg",
        ".kkkkkkkk",
    ],
    "tps": [
        ".....kkk.",
        "....kyyk.",
        "...kyyk..",
        "..kyyykk.",
        ".kkkyyyk.",
        "...kyyk..",
        "..kyyk...",
        ".kyk.....",
        ".kk......",
    ],
    "level": [
        "..kkkkk..",
        ".kggggGk.",
        "kgglgggGk",
        "kglgggGGk",
        "kggggGGGk",
        "kgggGGGGk",
        "kGgGGGGGk",
        ".kGGGGGk.",
        "..kkkkk..",
    ],
    "crown": [
        ".........",
        "k...k...k",
        "kyk.kyk.k",
        "kyykyyyky",
        "kyyyyyyyk",
        "kyyYyYyyk",
        "kYYYYYYYk",
        "kkkkkkkkk",
        ".........",
    ],
    "gem": [
        ".........",
        "..kkkkk..",
        ".kpPpPpk.",
        "kpppppPPk",
        "kPkkkkkPk",
        ".kpppPk..",
        "..kpPk...",
        "...kk....",
        ".........",
    ],
    "fire": [
        "....k....",
        "...kok...",
        "..kook.k.",
        ".kooykkok",
        ".koyyyook",
        "koyyyyyok",
        "koyywyyok",
        ".koyyyok.",
        "..kkkkk..",
    ],
    "site": [
        "..kkkkk..",
        ".kctgcck.",
        "kctggtcCk",
        "kcgggcccC".replace("C", "k"),
        "kccgcctgk",
        "kcccctggk",
        "kccgctgCk",
        ".kcgccCk.",
        "..kkkkk..",
    ],
    # ajoutés à la fin : les anciens caractères ne bougent pas
    "casino": [
        "..rwwwr..",
        ".rrwwwrr.",
        "rrrrrrrrr",
        "wwrwyyrww",
        "wwryywrww",
        "rrrrrrrrr",
        ".rrwwwrr.",
        "..rwwwr..",
        ".........",
    ],
    "dice": [
        ".kkkkkkk.",
        "krrrrrrrk",
        "krwrrrwrk",
        "krrrrrrrk",
        "krrrwrrrk",
        "krrrrrrrk",
        "krwrrrwrk",
        "kRRRRRRRk",
        ".kkkkkkk.",
    ],
    "cards": [
        ".kkkkkk..",
        ".kwwwwkkk",
        ".kwrwrkwk",
        ".kwrrrkwk",
        ".kwrrrkwk",
        ".kwwrwkwk",
        ".kwwwwkwk",
        ".kkkkkkkk",
        ".........",
    ],
    "cape": [
        "..y...y..",
        ".kppppqk.",
        ".kppppqk.",
        ".kpwppqk.",
        "kppwwpqqk",
        "kpppwpqqk",
        "kppppqqPk",
        "kqqqqqPPk",
        ".kkkkkkk.",
    ],
    "bank": [
        "....k....",
        "..kkykk..",
        "kkyyyyykk",
        "kyyyyyyyk",
        "kkwkwkwkk",
        ".kwkwkwk.",
        ".kwkwkwk.",
        "kyyyyyyyk",
        "kkkkkkkkk",
    ],
    "chest": [
        ".kkkkkkk.",
        "kbbbbbbbk",
        "kbbbbbbbk",
        "kYYYyYYYk",
        "kbbbybbbk",
        "kbbbbbbbk",
        "kbbbbbbbk",
        "kkkkkkkkk",
        ".........",
    ],
    "shop": [
        "...kkk...",
        "..k...k..",
        ".kkkkkkk.",
        "kooooooYk",
        "koooyooYk",
        "kooyyyoYk",
        "koooyooYk",
        "kYYYYYYYk",
        ".kkkkkkk.",
    ],
    "trophy": [
        ".kkkkkkk.",
        "kkyyyyYkk",
        "k.kyyYk.k",
        "kkkyyYkkk",
        "..kyyYk..",
        "...kYk...",
        "...kyk...",
        "..kyyYk..",
        "..kkkkk..",
    ],
}
LOGO_FIRST = 0xE600


def logo_img(rows):
    img = Image.new("RGBA", (9, 9), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in PAL:
                px[x, y] = PAL[c]
    return img


def bedrock_sheet(B):
    """Bedrock : mêmes logos, mêmes caractères (U+E6xx = planche glyph_E6.png, cases de 32 px)"""
    sheet = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    for i, rows in enumerate(LOGOS.values()):
        img = logo_img(rows).resize((27, 27), Image.NEAREST)
        sheet.paste(img, (i % 16 * 32, i // 16 * 32 + 3))
    os.makedirs(f"{B}/font", exist_ok=True)
    sheet.save(f"{B}/font/glyph_E6.png")


# --------------------------------------------------------------- polices de texte décalées
def build_text_fonts(pack, wj, shifts):
    z = zipfile.ZipFile(ui_shop.JAR)
    default = json.loads(z.read("assets/minecraft/font/include/default.json"))
    prov = {p["file"].split("/")[-1]: p for p in default["providers"] if p["type"] == "bitmap"}

    def load(name):
        return Image.open(BytesIO(z.read(f"assets/minecraft/textures/font/{name}"))).convert("RGBA")

    ascii_img = load("ascii.png")
    acc_img, nl_img = load("accented.png"), load("nonlatin_european.png")
    acc_ch = acc_img.height // len(prov["accented.png"]["chars"])
    acc_cw = acc_img.width // 16
    acc = ui_shop._cells(acc_img, acc_cw, acc_ch, prov["accented.png"]["chars"])
    nl = ui_shop._cells(nl_img, 8, 8, prov["nonlatin_european.png"]["chars"])
    asc = ui_shop._cells(ascii_img, 8, 8, prov["ascii.png"]["chars"])
    acc_chars = [c for c in ui_shop.ACCENTS if c in acc]
    sym_chars = [c for c in ui_shop.SYMBOLS if c in nl]
    acc_h = prov["accented.png"].get("height", 8)
    acc_scale = acc_h / acc_ch
    acc_asc = prov["accented.png"]["ascent"]

    tdir = f"{pack}/assets/zenith/textures/font_hud"
    os.makedirs(tdir, exist_ok=True)

    def atlas(cells, chars, cw, ch, pad, name):
        cols = 16
        rows_n = (len(chars) + cols - 1) // cols
        img = Image.new("RGBA", (cw * cols, (ch + pad) * rows_n), (0, 0, 0, 0))
        rows = []
        for i, c in enumerate(chars):
            img.paste(cells[c], ((i % cols) * cw, (i // cols) * (ch + pad)))
        for r in range(rows_n):
            row = chars[r * cols:(r + 1) * cols]
            rows.append("".join(row) + "\u0000" * (cols - len(row)))
        img.save(f"{tdir}/{name}.png")
        return rows

    asc_chars = [c for row in prov["ascii.png"]["chars"] for c in row if c in asc]
    for sh in shifts:
        # vers le haut : ascent = 7 + sh doit rester <= height, on rembourre chaque case en bas
        pad = max(0, sh)
        tag = f"{'m' if sh < 0 else 'p'}{abs(sh)}"
        a_rows = atlas(asc, asc_chars, 8, 8, pad, f"ascii_{tag}")
        ac_pad = max(0, round((acc_asc + sh) / acc_scale) - acc_ch + 1) if sh > 0 else 0
        ac_rows = atlas(acc, acc_chars, acc_cw, acc_ch, ac_pad, f"acc_{tag}")
        s_rows = atlas(nl, sym_chars, 8, 8, pad, f"sym_{tag}")
        wj(f"{pack}/assets/zenith/font/hd{tag}.json", {"providers": [
            {"type": "space", "advances": {" ": 4}},
            {"type": "bitmap", "file": f"zenith:font_hud/ascii_{tag}.png", "height": 8 + pad, "ascent": 7 + sh, "chars": a_rows},
            {"type": "bitmap", "file": f"zenith:font_hud/acc_{tag}.png", "height": round((acc_ch + ac_pad) * acc_scale),
             "ascent": acc_asc + sh, "chars": ac_rows},
            {"type": "bitmap", "file": f"zenith:font_hud/sym_{tag}.png", "height": 8 + pad, "ascent": 7 + sh, "chars": s_rows},
        ]})

    widths = {" ": 4}
    for c, cell in asc.items():
        widths.setdefault(c, ui_shop._adv(cell))
    for c in acc_chars:
        widths[c] = ui_shop._adv(acc[c], acc_scale)
    for c in sym_chars:
        widths[c] = ui_shop._adv(nl[c])
    return widths


# --------------------------------------------------------------- sons
SOUNDS = {
    # nom : filtre ffmpeg (synthèse, pas d'échantillon externe)
    "blip": "sine=f=740:d=0.045,volume=0.55,afade=t=out:st=0.01:d=0.035",
    "blip_low": "sine=f=420:d=0.05,volume=0.6,afade=t=out:st=0.01:d=0.04",
    "open": "aevalsrc='0.35*sin(2*PI*(520+900*t)*t)*exp(-6*t)':d=0.22",
    "select": "aevalsrc='0.4*sin(2*PI*1180*t)*exp(-40*t)+0.2*sin(2*PI*2360*t)*exp(-60*t)':d=0.08",
    "next": "aevalsrc='0.35*sin(2*PI*660*t)*exp(-18*t)+0.25*sin(2*PI*990*t)*exp(-22*t)':d=0.16",
    "close": "aevalsrc='0.35*sin(2*PI*(900-700*t)*t)*exp(-7*t)':d=0.2",
}


def build_sounds(pack, wj):
    sdir = f"{pack}/assets/zenith/sounds/dialog"
    os.makedirs(sdir, exist_ok=True)
    defs = {}
    for name, f in SOUNDS.items():
        out = f"{sdir}/{name}.ogg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f,
                        "-ac", "1", "-ar", "44100", "-c:a", "libvorbis", "-q:a", "4", out], check=True)
        defs[f"dialog.{name}"] = {"sounds": [f"zenith:dialog/{name}"], "subtitle": "Dialogue"}
    sj = f"{pack}/assets/zenith/sounds.json"
    cur = json.load(open(sj)) if os.path.isfile(sj) else {}
    cur.update(defs)
    wj(sj, cur)


# --------------------------------------------------------------- assemblage
def build(pack, wj):
    tdir = f"{pack}/assets/zenith/textures/hud"
    os.makedirs(tdir, exist_ok=True)
    providers = []
    glyphs = {}
    nxt = [0xE000]

    def add(name, img, ascent, height=None):
        img.save(f"{tdir}/{name}.png")
        ch = chr(nxt[0])
        nxt[0] += 1
        glyphs[name] = ch
        providers.append({"type": "bitmap", "file": f"zenith:hud/{name}.png",
                          "height": height or img.height, "ascent": ascent, "chars": [ch]})

    # sur/sous la ligne : top = lineY + 7 - ascent
    add("box", dialog_box(), 7 - BOX_TOP)
    add("gem", gem(), 7 - (BOX_TOP - 3))
    add("portrait", portrait_frame(), 7 - (-3))
    for w in NAME_WIDTHS:
        add(f"name_{w}", name_plate(w), 7 - (-2))
    add("next", next_arrow(), 7 - (BOX_TOP + BOX_H - 9))
    for n in range(1, MAX_CHOICES + 1):
        top = -11 - 10 * n
        img = panel(n)
        asc = 7 - top
        add(f"panel_{n}", pad_bottom(img, asc), asc)
    ptr = pointer()
    shifts = set(-t for t in TEXT_TOPS)
    for n in range(1, MAX_CHOICES + 1):
        for t in choice_tops(n):
            shifts.add(-t)
            name = f"ptr_{-t}"
            if name not in glyphs:
                asc = 7 + (-t)
                add(name, pad_bottom(ptr, asc), asc)
    # espaces (avances positives et négatives, puissances de 2)
    spaces = {}
    for b in range(9):
        cp, cn = chr(0xE0E0 + b), chr(0xE0F0 + b)
        spaces[cp], spaces[cn] = 1 << b, -(1 << b)
    providers.insert(0, {"type": "space", "advances": spaces})
    wj(f"{pack}/assets/zenith/font/hud.json", {"providers": providers})

    widths = build_text_fonts(pack, wj, sorted(shifts))
    build_sounds(pack, wj)

    # logos dans la police par défaut (utilisables partout : tab, scoreboard, chat, pseudo)
    ldir = f"{pack}/assets/zenith/textures/font"
    os.makedirs(ldir, exist_ok=True)
    logos, lprov = {}, []
    for i, (name, rows) in enumerate(LOGOS.items()):
        ch = chr(LOGO_FIRST + i)
        logos[name] = ch
        logo_img(rows).save(f"{ldir}/logo_{name}.png")
        lprov.append({"type": "bitmap", "file": f"zenith:font/logo_{name}.png", "height": 9, "ascent": 8, "chars": [ch]})
    dp = f"{pack}/assets/minecraft/font/default.json"
    dj = json.load(open(dp))
    dj["providers"] = [p for p in dj["providers"]
                       if not (p.get("type") == "bitmap" and str(p.get("file", "")).startswith("zenith:font/logo_")
                               and p["file"].split("logo_")[1][:-4] in LOGOS)]
    dj["providers"] = lprov + dj["providers"]
    wj(dp, dj)

    build_esc(pack, wj)

    meta = {
        "glyphs": glyphs, "spaces": {"pos": 0xE0E0, "neg": 0xE0F0},
        "widths": widths, "logos": logos,
        "layout": {"box_w": BOX_W, "text_tops": TEXT_TOPS, "text_x": TEXT_X, "text_w": TEXT_W,
                   "portrait_x": PORTRAIT_X, "name_x": NAME_X, "name_widths": NAME_WIDTHS,
                   "panel_w": PANEL_W, "max_choices": MAX_CHOICES,
                   "choice_tops": {str(n): choice_tops(n) for n in range(1, MAX_CHOICES + 1)}},
    }
    out = os.path.join(HERE, "out", "hud.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    for dst in ("ZenithDialogues", "ZenithLogos"):
        d = os.path.join(HERE, "..", dst, "src", "main", "resources")
        if os.path.isdir(d):
            with open(os.path.join(d, "hud.json"), "w", encoding="utf-8") as f:
                json.dump(meta, f, ensure_ascii=False)
    print("hud :", len(glyphs), "glyphes,", len(logos), "logos,", len(SOUNDS), "sons, décalages", sorted(shifts))
    return meta


def preview(path):
    """aperçu x3 de la boîte sur un fond de jeu, pour vérifier sans client"""
    S = 3
    W, H = 427, 240
    lineY = H - 72
    img = Image.new("RGBA", (W, H), (90, 120, 160, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, H * 0.55, W, H], fill=(70, 110, 60, 255))
    hot = Image.new("RGBA", (182, 22), (40, 40, 40, 200))
    img.alpha_composite(hot, ((W - 182) // 2, H - 22))
    x0 = (W - BOX_W) // 2
    img.alpha_composite(dialog_box(), (x0, lineY + BOX_TOP))
    img.alpha_composite(gem(), (x0 + BOX_W // 2 - 4, lineY + BOX_TOP - 3))
    img.alpha_composite(portrait_frame(), (x0 + PORTRAIT_X, lineY - 3))
    face = Image.new("RGBA", (8, 8), (200, 150, 110, 255))
    img.alpha_composite(face, (x0 + PORTRAIT_X + 3, lineY))
    img.alpha_composite(name_plate(64), (x0 + NAME_X, lineY - 2))
    n = 3
    px0 = x0 + BOX_W - PANEL_W
    img.alpha_composite(panel(n), (px0, lineY - 11 - 10 * n))
    tops = choice_tops(n)
    img.alpha_composite(pointer(), (px0 + 5, lineY + tops[1]))
    img.alpha_composite(next_arrow(), (x0 + BOX_W - 12, lineY + BOX_TOP + BOX_H - 9))
    d = ImageDraw.Draw(img)
    d.text((x0 + NAME_X + 5, lineY - 1), "Garde", fill=(140, 240, 230))
    for i, t in enumerate(TEXT_TOPS):
        d.text((x0 + TEXT_X, lineY + t - 1), ["Bienvenue sur ZenithSMP, voyageur.", "Tape /tuto pour tout savoir.", ""][i], fill=(235, 235, 235))
    for k, t in enumerate(tops):
        d.text((px0 + 14, lineY + t - 1), ["1. Montre-moi", "2. Plus tard", "3. Qui es-tu ?"][k], fill=(235, 235, 235))
    img = img.resize((W * S, H * S), Image.NEAREST)
    logos = Image.new("RGBA", (len(LOGOS) * 12 + 4, 14), (40, 40, 40, 255))
    for i, rows in enumerate(LOGOS.values()):
        logos.alpha_composite(logo_img(rows), (4 + i * 12, 2))
    logos = logos.resize((logos.width * 6, logos.height * 6), Image.NEAREST)
    full = Image.new("RGBA", (max(img.width, logos.width), img.height + logos.height + 10), (20, 20, 20, 255))
    full.alpha_composite(img, (0, 0))
    full.alpha_composite(logos, (0, img.height + 10))
    full.save(path)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        preview(sys.argv[2])
    else:
        sys.argv[1:] = ["-", "-"]
        import build as B
        B.build_fonts()
        globals()["build"](B.PACK, B.wj)


# --------------------------------------------------------------- menu Echap (boutons + panneau d'infos)
ESC_INFO = ["ZenithSMP", "zenithsmp.mcserveur.fr", "discord.gg/zenithsmp", "zenithsmp.space"]
ESC_PANEL_CHAR = ""
ESC_LOGO_CHAR = chr(0xE621)
ESC_LOGO_H, ESC_LOGO_GAP, ESC_PANEL_GAP = 86, 3, 3     # px GUI : hauteur du logo, écarts avec les boutons
ESC_SPACE_POS = {chr(0xE630 + b): 1 << b for b in range(9)}
ESC_SPACE_NEG = {chr(0xE640 + b): -(1 << b) for b in range(9)}


def _mc_text(img, x, y, text, color):
    """écrit du texte avec la police bitmap du jeu (ascii + accents), sans ombre lissée"""
    z = zipfile.ZipFile(ui_shop.JAR)
    default = json.loads(z.read("assets/minecraft/font/include/default.json"))
    prov = {p["file"].split("/")[-1]: p for p in default["providers"] if p["type"] == "bitmap"}
    atlas = Image.open(BytesIO(z.read("assets/minecraft/textures/font/ascii.png"))).convert("RGBA")
    cells = ui_shop._cells(atlas, 8, 8, prov["ascii.png"]["chars"])
    for shadow, col in (((1, 1), tuple(int(c * 0.25) for c in color[:3]) + (255,)), ((0, 0), color)):
        cx = x
        for ch in text:
            if ch == " ":
                cx += 4
                continue
            cell = cells.get(ch)
            if cell is None:
                cx += 6
                continue
            mask = cell.split()[-1]
            solid = Image.new("RGBA", cell.size, col)
            img.paste(solid, (cx + shadow[0], y + shadow[1]), mask)
            cx += ui_shop._adv(cell)
    return img


def _text_w(text):
    z = zipfile.ZipFile(ui_shop.JAR)
    default = json.loads(z.read("assets/minecraft/font/include/default.json"))
    prov = {p["file"].split("/")[-1]: p for p in default["providers"] if p["type"] == "bitmap"}
    atlas = Image.open(BytesIO(z.read("assets/minecraft/textures/font/ascii.png"))).convert("RGBA")
    cells = ui_shop._cells(atlas, 8, 8, prov["ascii.png"]["chars"])
    return sum(4 if c == " " else ui_shop._adv(cells[c]) if c in cells else 6 for c in text)


def esc_button(kind):
    w, h = 200, 20
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fill = {"normal": (44, 47, 53, 255), "hover": (30, 74, 72, 255), "off": (30, 31, 34, 255)}[kind]
    top = {"normal": (70, 74, 82, 255), "hover": TEAL, "off": (44, 46, 50, 255)}[kind]
    d.rectangle([0, 0, w - 1, h - 1], fill=EDGE)
    d.rectangle([1, 1, w - 2, h - 2], fill=fill)
    d.line([(1, 1), (w - 2, 1)], fill=top)
    d.line([(1, 1), (1, h - 3)], fill=top)
    d.line([(1, h - 2), (w - 2, h - 2)], fill=tuple(int(c * 0.6) for c in fill[:3]) + (255,))
    if kind != "off":
        # coins turquoise
        for x in (2, w - 3):
            d.point((x, 2), fill=TEAL_D if kind == "normal" else TEAL_L)
            d.point((x, h - 3), fill=TEAL_D if kind == "normal" else TEAL_L)
    return img


def esc_panel():
    pad = 6
    widths = [_text_w(t) for t in ESC_INFO]
    w = max(widths) + 2 * pad + 4
    h = 14 + 11 * (len(ESC_INFO) - 1) + 10
    img = corner_studs(bevel_box(w, h))
    d = ImageDraw.Draw(img)
    d.line([(6, 3), (w - 7, 3)], fill=TEAL_D)
    y = 6
    for i, t in enumerate(ESC_INFO):
        col = TEAL_L if i == 0 else (232, 236, 239, 255)
        _mc_text(img, (w - widths[i]) // 2, y, t, col)
        if i == 0:
            d.line([(8, y + 11), (w - 9, y + 11)], fill=(70, 74, 82, 255))
            y += 14
        else:
            y += 11
    return img


def build_esc(pack, wj):
    sdir = f"{pack}/assets/minecraft/textures/gui/sprites/widget"
    os.makedirs(sdir, exist_ok=True)
    meta = {"gui": {"scaling": {"type": "nine_slice", "width": 200, "height": 20, "border": 3}}}
    for name, kind in (("button", "normal"), ("button_highlighted", "hover"), ("button_disabled", "off")):
        esc_button(kind).save(f"{sdir}/{name}.png")
        wj(f"{sdir}/{name}.png.mcmeta", meta)
    # logo et panneau sont accrochés au texte des boutons : ils les suivent à toutes les tailles de GUI.
    # Un texte de bouton est à 6 px du haut du bouton ; une image de police commence à (haut du texte + 7 - ascent).
    panel = esc_panel()
    ldir = f"{pack}/assets/zenith/textures/font"
    panel.save(f"{ldir}/esc_panel.png")
    import build as B
    vide = 6 + 7 + ESC_LOGO_GAP             # bas transparent : l'ascent ne peut pas dépasser la hauteur
    total = ESC_LOGO_H + vide
    k = 256 // total                        # une image de police fait 256 px au plus
    li = B.fit_h(B.logo_cropped(), ESC_LOGO_H * k)
    logo = Image.new("RGBA", (li.width, total * k), (0, 0, 0, 0))
    logo.paste(li, (0, 0))
    logo.save(f"{ldir}/esc_logo.png")
    adv = round(logo.getbbox()[2] / k) + 1
    dp = f"{pack}/assets/minecraft/font/default.json"
    dj = json.load(open(dp))
    dj["providers"] = [p for p in dj["providers"] if p.get("file") not in ("zenith:font/esc_panel.png", "zenith:font/esc_logo.png")
                       and not (p.get("type") == "space" and chr(0xE630) in p.get("advances", {}))]
    dj["providers"][:0] = [
        {"type": "space", "advances": {**ESC_SPACE_POS, **ESC_SPACE_NEG}},
        {"type": "bitmap", "file": "zenith:font/esc_logo.png", "height": total, "ascent": total, "chars": [ESC_LOGO_CHAR]},
        {"type": "bitmap", "file": "zenith:font/esc_panel.png", "height": panel.height,
         "ascent": 7 - (14 + ESC_PANEL_GAP), "chars": [ESC_PANEL_CHAR]}]
    wj(dp, dj)

    def sp(n):
        s, neg, n = "", n < 0, abs(n)
        for b in range(8, -1, -1):
            while n >= (1 << b):
                s += chr((0xE640 if neg else 0xE630) + b)
                n -= 1 << b
        return s

    def centre(text, char, adv):
        """image centrée sur le texte, sans changer la largeur du texte"""
        w = _text_w(text)
        x = round((w - adv) / 2)
        return text + sp(x - w) + char + sp(w - x - adv)
    for lang, (back, quit_) in {"fr_fr": ("Reprendre la partie", "Déconnexion"), "fr_ca": ("Reprendre la partie", "Déconnexion"),
                                "en_us": ("Back to Game", "Disconnect")}.items():
        lp = f"{pack}/assets/minecraft/lang/{lang}.json"
        t = json.load(open(lp)) if os.path.isfile(lp) else {}
        t["menu.game"] = t["menu.paused"] = " "
        t["menu.returnToGame"] = centre(back, ESC_LOGO_CHAR, adv)
        t["menu.disconnect"] = centre(quit_, ESC_PANEL_CHAR, panel.width + 1)
        wj(lp, t)
    return panel
