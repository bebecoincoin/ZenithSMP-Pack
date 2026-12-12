"""Icône de la liste des serveurs (server-icon.png, 64x64) et motd : python3 server_icon.py <dossier>"""
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance

import holo
from hud import _text_w

HERE = os.path.dirname(os.path.abspath(__file__))
holo.BIG.update({
    "N": ["##..##", "###.##", "######", "##.###", "##..##", "##..##", "##..##"],
    "I": ["####", ".##.", ".##.", ".##.", ".##.", ".##.", "####"],
    "H": ["##..##", "##..##", "##..##", "######", "##..##", "##..##", "##..##"],
    "P": ["#####.", "##..##", "##..##", "#####.", "##....", "##....", "##...."],
})


def icon():
    img = Image.new("RGBA", (64, 64))
    for y in range(64):                                 # fond : nuit turquoise, plus clair au centre
        for x in range(64):
            d = min(1, ((x - 31.5) ** 2 + (y - 24) ** 2) ** .5 / 44)
            img.putpixel((x, y), tuple(round(a + (b - a) * d) for a, b in zip((44, 128, 134), (8, 22, 34))) + (255,))
    logo = Image.open(f"{HERE}/src/logo.png").convert("RGBA")
    w = logo.crop((280, 172, 800, 464))                 # le Warden, au-dessus du texte
    w = w.resize((62, round(62 * w.height / w.width)), Image.LANCZOS)
    a = w.getchannel("A")
    w = ImageEnhance.Contrast(ImageEnhance.Brightness(w.convert("RGB")).enhance(1.7)).enhance(1.1).convert("RGBA")
    w.putalpha(a)
    img.alpha_composite(w, (1, 3))
    zen = holo.word("ZENITH", (120, 250, 236), (28, 176, 176), (4, 40, 50), (2, 18, 26))
    zen = zen.crop(zen.getbbox())
    smp = holo.word("SMP", (255, 138, 130), (222, 62, 66), (74, 10, 18), (34, 4, 10))
    smp = smp.crop(smp.getbbox())
    img.alpha_composite(zen, ((64 - zen.width) // 2, 39))
    img.alpha_composite(smp, ((64 - smp.width) // 2, 51))
    ImageDraw.Draw(img).rectangle((0, 0, 63, 63), outline=(90, 226, 214, 255))
    for p in ((0, 0), (63, 0), (0, 63), (63, 63)):
        img.putpixel(p, (0, 0, 0, 0))
    return img


def hexa(c):
    return "§x" + "".join("§" + h for h in "%02x%02x%02x" % tuple(round(v) for v in c))


def fade(text, stops, fmt=""):
    """dégradé, une couleur par lettre"""
    out, n = "", max(1, len(text) - 1)
    for i, ch in enumerate(text):
        t = i / n * (len(stops) - 1)
        k = min(int(t), len(stops) - 2)
        out += hexa([a + (b - a) * (t - k) for a, b in zip(stops[k], stops[k + 1])]) + fmt + ch
    return out


WIDTH = 264                                             # largeur utile d'une ligne dans la liste


def center(text, width):
    return " " * max(0, round((WIDTH - width) / 2 / 4)) + text


def motd():
    teal, light, red, night = (28, 176, 176), (140, 250, 238), (240, 90, 90), (30, 60, 70)
    name = "ZENITH"
    w = sum(_text_w(c) + 1 for c in name + " SMP") + 2 * 8 + 2 * 14 * 5
    l1 = fade(" " * 14, [night, light], "§l§m") + "§r  " + fade(name, [light, teal], "§l") + " " + fade("SMP", [(255, 150, 140), red], "§l") + "§r  " + fade(" " * 14, [red, (70, 24, 34)], "§l§m")
    parts = [((154, 240, 230), "Survie"), ((255, 206, 90), "Boss samedi 17h"), ((240, 140, 250), "Box"), ((130, 230, 130), "Java + Bedrock")]
    l2 = " §8| ".join(hexa(c) + t for c, t in parts)
    return "§r" + center(l1, w) + "§r\n" + center(l2, _text_w(" | ".join(t for _, t in parts)))


def escaped():
    """pour server.properties (espace du début et accents protégés)"""
    s = "".join(c if 32 <= ord(c) < 127 and c != "\\" else "\\n" if c == "\n" else "\\u%04x" % ord(c) for c in motd())
    return "\\" + s if s[0] == " " else s


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    icon().save(f"{out}/server-icon.png")
    icon().resize((512, 512), Image.NEAREST).save(f"{out}/apercu-icone.png")
    open(f"{out}/motd.txt", "w").write("motd=" + escaped() + "\n")
