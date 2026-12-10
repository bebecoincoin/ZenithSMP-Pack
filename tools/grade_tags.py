"""Images des grades avec une étiquette de nom au-dessus, comme celle au-dessus des pseudos en jeu.
Sortie : src/shop/tag/grade_<nom>.png (128x128 = image 64x64 en pixels x2), utilisées pour les grandes images.
usage : python3 tools/grade_tags.py
"""
import os
import zipfile
from io import BytesIO

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JAR = os.path.expanduser("~/.minecraft/versions/26.3/26.3.jar")

GRADES = {
    "chevalier": ("Chevalier", [(0xD8, 0xDE, 0xE9)]),
    "noble": ("Noble", [(0x7C, 0xFC, 0x9A)]),
    "roi": ("Roi", [(0x4F, 0xA8, 0xFF)]),
    "empereur": ("Empereur", [(0xFF, 0xD7, 0x00), (0xA0, 0x20, 0xF0)]),   # dégradé or -> violet
}


def font():
    z = zipfile.ZipFile(JAR)
    sheet = Image.open(BytesIO(z.read("assets/minecraft/textures/font/ascii.png"))).convert("RGBA")
    glyphs = {}
    for code in range(32, 127):
        cell = sheet.crop(((code % 16) * 8, (code // 16) * 8, (code % 16) * 8 + 8, (code // 16) * 8 + 8))
        cols = [x for x in range(8) if any(cell.getpixel((x, y))[3] for y in range(8))]
        glyphs[chr(code)] = (cell, (max(cols) + 1) if cols else 3)
    return glyphs


def color_at(stops, t):
    if len(stops) == 1:
        return stops[0]
    a, b = stops
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def tag(text, stops, g):
    """étiquette en pixels du jeu (x1) : fond noir transparent, texte en couleur"""
    w = sum(g[c][1] + 1 for c in text) - 1
    img = Image.new("RGBA", (w + 2, 10), (0, 0, 0, 0))
    ImageDraw.Draw(img).rectangle([0, 0, w + 1, 9], fill=(0, 0, 0, 105))
    x = 1
    for i, c in enumerate(text):
        cell, cw = g[c]
        col = color_at(stops, i / max(1, len(text) - 1))
        mask = cell.split()[3]
        layer = Image.new("RGBA", cell.size, col + (255,))
        img.paste(layer, (x, 1), mask)
        x += cw + 1
    return img


def main():
    g = font()
    out = f"{HERE}/src/shop/tag"
    os.makedirs(out, exist_ok=True)
    for n, (name, stops) in GRADES.items():
        crown = Image.open(f"{HERE}/src/shop/grade_{n}.png").convert("RGBA")
        crown = crown.crop(crown.getbbox())
        title = f"{HERE}/src/shop/titles/{n}.png"
        if os.path.exists(title):
            # mot en 3D (rendu Blender d'un titre Blockbench) en travers du bas de la couronne
            word = Image.open(title).convert("RGBA")
            word = word.crop(word.getbbox())
            img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
            big = crown.resize((crown.width * 4, crown.height * 4), Image.NEAREST)
            img.alpha_composite(big, ((256 - big.width) // 2, 18))
            k = min(250 / word.width, 64 / word.height)       # mot court (ROI) : limité en hauteur
            word = word.resize((round(word.width * k), round(word.height * k)), Image.LANCZOS)
            img.alpha_composite(word, ((256 - word.width) // 2, 256 - word.height - 6))
            img.save(f"{out}/grade_{n}.png")
            print("écrit", f"{out}/grade_{n}.png (titre 3D)")
            continue
        t = tag(name, stops, g)
        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        img.alpha_composite(t, ((64 - t.width) // 2, 13))   # sous les badges des cartes
        # couronne sous l'étiquette, réduite si besoin pour tenir sous elle
        room = 64 - 26
        if crown.height > room:
            s = room / crown.height
            crown = crown.resize((round(crown.width * s), room), Image.NEAREST)
        img.alpha_composite(crown, ((64 - crown.width) // 2, 25 + (39 - crown.height) // 2))
        img.resize((128, 128), Image.NEAREST).save(f"{out}/grade_{n}.png")
        print("écrit", f"{out}/grade_{n}.png")


if __name__ == "__main__":
    main()
