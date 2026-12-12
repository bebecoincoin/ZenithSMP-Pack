"""Dessine les fenêtres écrites par Ecran.java (-Dzenith.dump=<dossier>) comme le jeu, pour les regarder.

    python3 tools/render_ecran.py <dossier des .json> <dossier des .png> [échelle]
"""
import glob
import json
import os
import sys
import zipfile
from io import BytesIO

from PIL import Image

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f"{H}/out/ZenithPack/assets"
J = zipfile.ZipFile(os.path.expanduser("~/.minecraft/versions/26.3/26.3.jar"))
K = int(sys.argv[3]) if len(sys.argv) > 3 else 2
FONTS, IMGS, MISS = {}, {}, set()
NAMES = {"gray": "#AAAAAA", "dark_gray": "#555555", "white": "#FFFFFF"}


def img(f):
    if f not in IMGS:
        n, p = f.split(":")
        path = f"{A}/{n}/textures/{p}"
        IMGS[f] = Image.open(path if os.path.exists(path) else BytesIO(J.read(f"assets/{n}/textures/{p}"))).convert("RGBA")
    return IMGS[f]


def font(fid):
    if fid in FONTS:
        return FONTS[fid]
    n, p = fid.split(":")
    path = f"{A}/{n}/font/{p}.json"
    d = json.load(open(path)) if os.path.exists(path) else json.loads(J.read(f"assets/{n}/font/{p}.json"))
    g = {}
    for q in d["providers"]:
        if q["type"] == "space":
            for c, a in q["advances"].items():
                g.setdefault(c, (None, a, 0))
        elif q["type"] == "reference":
            for c, v in font(q["id"]).items():
                g.setdefault(c, v)
        elif q["type"] == "bitmap":
            im, R = img(q["file"]), q["chars"]
            cw, ch = im.width // len(R[0]), im.height // len(R)
            s = q.get("height", 8) / ch
            for y, r in enumerate(R):
                for x, c in enumerate(r):
                    if c in "\0 ":
                        continue
                    t = im.crop((x * cw, y * ch, x * cw + cw, y * ch + ch))
                    bb = t.getbbox()
                    if bb:
                        g.setdefault(c, (t.resize((round(cw * s * K), round(ch * s * K)), Image.NEAREST), int(.5 + bb[2] * s) + 1, q["ascent"]))
    FONTS[fid] = g
    return g


def walk(c, st, out):
    if isinstance(c, str):
        c = {"text": c}
    if isinstance(c, list):
        c = {"text": "", "extra": c}
    st = {**st, **{k: c[k] for k in ("color", "font", "shadow_color", "bold") if k in c}}
    out += [(ch, st) for ch in c.get("text", "")]
    for e in c.get("extra", []):
        walk(e, st, out)


def tint(g, c):
    b = g.split()
    return Image.merge("RGBA", [x.point(lambda v, m=m: v * m // 255) for x, m in zip(b[:3], c)] + [b[3]])


def render(rows):
    out = Image.new("RGBA", (500 * K, (len(rows) * 9 + 20) * K), (96, 120, 86, 255))
    for i, r in enumerate(rows):
        l = []
        walk(r, {"color": "#FFFFFF", "font": "minecraft:default"}, l)
        x = 20
        for ch, s in l:
            g = font(s["font"]).get(ch)
            if g is None:
                MISS.add((ch, s["font"]))
                continue
            h = NAMES.get(s["color"], s["color"])
            c = [int(h[k:k + 2], 16) for k in (1, 3, 5)]
            b = s.get("bold")
            if g[0]:
                for sh in ((1, 0) if "shadow_color" not in s else (0,)):
                    t = tint(g[0], [v // 4 for v in c] if sh else c)
                    for k in (0, 1) if b else (0,):
                        out.alpha_composite(t, ((x + sh + k) * K, (10 + i * 9 + 7 - g[2] + sh) * K))
            x += g[1] + (1 if b else 0)
        if abs(x - 480) > .01:
            print("ligne", i, "largeur", x - 20)
    return out


os.makedirs(sys.argv[2], exist_ok=True)
for f in sorted(glob.glob(f"{sys.argv[1]}/*.json")):
    render(json.load(open(f))).convert("RGB").save(f"{sys.argv[2]}/{os.path.basename(f)[:-5]}.png")
for c, f in sorted(MISS):
    print("ABSENT", repr(c), hex(ord(c)), f)
