"""Icône de la liste des serveurs (server-icon.png, 64x64) et motd : python3 server_icon.py <dossier>"""
import os
import sys

from PIL import Image

from hud import _text_w

HERE = os.path.dirname(os.path.abspath(__file__))


def icon():
    """logo choisi par le propriétaire, déjà réduit en 64x64"""
    return Image.open(f"{HERE}/src/server-icon.png").convert("RGBA")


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
