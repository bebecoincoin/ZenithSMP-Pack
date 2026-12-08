"""Dessine un menu écrit par « /pb rendu » (titre + objets) avec les textures du pack, comme le jeu.
usage : python3 tools/render_menu.py rendu.json sortie.png
"""
import json
import os
import sys
import zipfile
from functools import lru_cache
from io import BytesIO

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "out", "ZenithPack", "assets")
ICONS = os.path.join(ROOT, "src", "icons")
JAR = zipfile.ZipFile(os.path.expanduser("~/.minecraft/versions/26.3/26.3.jar"))


def res(ns_path, kind):
    ns, path = ns_path.split(":") if ":" in ns_path else ("minecraft", ns_path)
    return os.path.join(PACK, ns, kind, path)


@lru_cache(None)
def font(name):
    ns, path = name.split(":")
    data = json.load(open(os.path.join(PACK, ns, "font", path + ".json")))
    chars = {}
    for p in data["providers"]:
        if p["type"] == "space":
            for c, a in p["advances"].items():
                chars.setdefault(c, ("space", a))
        elif p["type"] == "bitmap":
            img = Image.open(res(p["file"], "textures")).convert("RGBA")
            rows = p["chars"]
            cw, ch = img.width // len(rows[0]), img.height // len(rows)
            h = p.get("height", 8)
            for r, row in enumerate(rows):
                for c, char in enumerate(row):
                    if char in ("\u0000",) or char in chars:
                        continue
                    cell = img.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
                    if h != ch:
                        cell = cell.resize((max(1, round(cw * h / ch)), h), Image.NEAREST)
                    bbox = cell.getbbox()
                    w = bbox[2] if bbox else 0
                    chars[char] = ("bitmap", cell, p["ascent"], w + 1)
    return chars


def tint(img, rgb):
    r, g, b = rgb
    px = img.copy()
    data = [(int(a * r / 255), int(bb * g / 255), int(c * b / 255), al) for a, bb, c, al in px.getdata()]
    px.putdata(data)
    return px


def color_of(c):
    if c is None:
        return (64, 64, 64)
    if c.startswith("#"):
        return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    named = {"white": (255, 255, 255), "gray": (170, 170, 170), "dark_gray": (85, 85, 85), "green": (85, 255, 85),
             "red": (255, 85, 85), "gold": (255, 170, 0), "yellow": (255, 255, 85), "aqua": (85, 255, 255),
             "light_purple": (255, 85, 255), "black": (0, 0, 0)}
    return named.get(c, (255, 255, 255))


def draw_title(canvas, comp):
    x = [8]

    def walk(c, style):
        if isinstance(c, str):
            c = {"text": c}
        st = dict(style)
        for k in ("font", "color", "bold"):
            if k in c:
                st[k] = c[k]
        text = c.get("text", "")
        f = font(st.get("font", "minecraft:default")) if st.get("font", "").startswith("zenith:") else None
        for ch in text:
            if f is None or ch not in f:
                x[0] += 6
                continue
            g = f[ch]
            if g[0] == "space":
                x[0] += g[1]
                continue
            _, cell, ascent, adv = g
            img = tint(cell, color_of(st.get("color")))
            top = 13 - ascent
            canvas.alpha_composite(img, (x[0], top)) if x[0] >= 0 and top >= 0 else canvas.paste(img, (x[0], top), img)
            if st.get("bold"):
                canvas.paste(img, (x[0] + 1, top), img)
            x[0] += adv + (1 if st.get("bold") else 0)
        for e in c.get("extra", []):
            walk(e, st)

    walk(comp, {})


@lru_cache(None)
def item_image(model, material):
    if model:
        ns, name = model.split(":")
        if name == "blank":
            return None, 1, 0
        scale, dx = 1, 0
        for pre, s, d in (("bigr_", 2, 9), ("big_", 2, 0), ("huge_", 3, 0), ("shop_", 1, 0), ("ui_", 1, 0)):
            if name.startswith(pre):
                scale, dx, base = s, d, name[len(pre):]
                break
        else:
            base = name
        if name.startswith("ui_"):
            return Image.open(os.path.join(PACK, "zenith/textures/item/shop", name + ".png")).convert("RGBA"), 1, 0
        p = os.path.join(PACK, "zenith/textures/item/shop", base + ".png")
        if os.path.exists(p):
            return Image.open(p).convert("RGBA"), scale, dx
        p = os.path.join(ICONS, base + ".png")
        if os.path.exists(p):
            return Image.open(p).convert("RGBA"), scale, dx
        if base == "spawner":
            return Image.open(BytesIO(JAR.read("assets/minecraft/textures/block/spawner.png"))).convert("RGBA"), scale, dx
    name = (material or "barrier").lower()
    for path in (f"assets/minecraft/textures/item/{name}.png", f"assets/minecraft/textures/block/{name}.png"):
        try:
            return Image.open(BytesIO(JAR.read(path))).convert("RGBA"), 1, 0
        except KeyError:
            pass
    im = Image.new("RGBA", (16, 16), (150, 150, 150, 255))
    return im, 1, 0


def draw_item(canvas, it, x, y):
    if "material" not in it:
        return
    img, scale, dx = item_image(it.get("model"), it.get("material"))
    if img is None:
        return
    size = 16 * scale
    im = img.resize((size, size), Image.NEAREST if img.width <= 64 else Image.LANCZOS)
    cx, cy = x + 8 + dx, y + 8
    canvas.alpha_composite(im, (cx - size // 2, cy - size // 2)) if cx - size // 2 >= 0 else None
    if it.get("amount", 1) > 1:
        f = font("zenith:t5")
        s = str(it["amount"])
        tx = x + 17 - sum(f[c][3] for c in s)
        for c in s:
            cell = f[c][1]
            canvas.paste(tint(cell, (63, 63, 63)), (tx + 1, y + 10), cell)
            canvas.paste(tint(cell, (255, 255, 255)), (tx, y + 9), cell)
            tx += f[c][3]


def main(src, dst):
    j = json.load(open(src))
    canvas = Image.new("RGBA", (260, 240), (60, 60, 60, 255))
    menu = Image.new("RGBA", (176, 222), (0, 0, 0, 0))
    vanilla = Image.open(BytesIO(JAR.read("assets/minecraft/textures/gui/container/generic_54.png"))).convert("RGBA")
    menu.paste(vanilla.crop((0, 0, 176, 222)), (0, 0))
    layer = Image.new("RGBA", (176, 222), (0, 0, 0, 0))
    draw_title(layer, j["title"])
    menu.alpha_composite(layer)
    # le jeu écrit « Inventaire » en gris 404040 par-dessus le titre
    draw_title(layer2 := Image.new("RGBA", (176, 222), (0, 0, 0, 0)),
               {"text": "", "extra": [{"text": "\uE4F1" * 0 + "Inventaire", "font": "zenith:t129", "color": "#404040"}]})
    menu.alpha_composite(layer2)
    over = Image.new("RGBA", (260, 240), (0, 0, 0, 0))
    ox, oy = 40, 9
    for it in j["top"]:
        s = it["slot"]
        draw_item(over, it, ox + 8 + 18 * (s % 9), oy + 18 + 18 * (s // 9))
    for it in j["bottom"]:
        i = it["slot"]
        if i >= 9:
            r, c = (i - 9) // 9, (i - 9) % 9
            draw_item(over, it, ox + 8 + 18 * c, oy + 140 + 18 * r)
        else:
            draw_item(over, it, ox + 8 + 18 * i, oy + 198)
    canvas.alpha_composite(menu, (ox, oy))
    canvas.alpha_composite(over)
    canvas.resize((canvas.width * 3, canvas.height * 3), Image.NEAREST).save(dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
