"""Dessine une boutique « dialogue » écrite par /pb rendu, comme le jeu (taille d'interface 1, agrandie x2).
usage : python3 tools/render_dialog.py rendu.json sortie.png
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_menu import font, tint, color_of  # noqa: E402

SW, SH = 760, 460   # écran (unités d'interface)
CW = 660


def draw_line(canvas, comp, x0, line_y, shadow_default=True):
    x = [x0]

    def walk(c, style):
        if isinstance(c, str):
            c = {"text": c}
        st = dict(style)
        for k in ("font", "color", "bold", "shadow_color"):
            if k in c:
                st[k] = c[k]
        f = font(st["font"]) if st.get("font", "").startswith("zenith:") else None
        for ch in c.get("text", ""):
            if f is None or ch not in f:
                x[0] += 6
                continue
            g = f[ch]
            if g[0] == "space":
                x[0] += g[1]
                continue
            _, cell, ascent, adv = g
            col = color_of(st.get("color", "#FFFFFF"))
            top = line_y + 7 - ascent
            no_shadow = "shadow_color" in st
            if shadow_default and not no_shadow:
                sh = tint(cell, tuple(v // 4 for v in col))
                canvas.paste(sh, (x[0] + 1, top + 1), sh)
                if st.get("bold"):
                    canvas.paste(sh, (x[0] + 2, top + 1), sh)
            img = tint(cell, col)
            canvas.paste(img, (x[0], top), img)
            if st.get("bold"):
                canvas.paste(img, (x[0] + 1, top), img)
            x[0] += adv + (1 if st.get("bold") else 0)
        for e in c.get("extra", []):
            walk(e, st)

    walk(comp, {})
    return x[0] - x0


def main(src, dst):
    j = json.load(open(src))
    # fond : monde flou (simple dégradé), comme l'écran de dialogue
    scr = Image.new("RGBA", (SW, SH), (70, 90, 80, 255))
    d = ImageDraw.Draw(scr)
    for y in range(SH):
        d.line([(0, y), (SW, y)], fill=(60 + y // 10, 75 + y // 12, 70, 255))
    scr = scr.filter(ImageFilter.GaussianBlur(4))
    d = ImageDraw.Draw(scr)
    d.rectangle([0, 0, SW, 32], fill=(0, 0, 0, 90))
    d.rectangle([0, SH - 33, SW, SH], fill=(0, 0, 0, 90))
    # titre centré
    layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    tw = draw_line(Image.new("RGBA", (SW, SH)), {"text": "", "extra": [j["title"]], "font": "zenith:o0"}, 0, 0)
    draw_line(layer, {"text": "", "extra": [j["title"]], "font": "zenith:o0"}, (SW - tw) // 2, 12)
    # corps : 32 lignes de 9 px, centrées
    x0 = (SW - CW) // 2
    y0 = 33 + max(0, (SH - 66 - 9 * len(j["rows"])) // 2)
    for r, row in enumerate(j["rows"]):
        draw_line(layer, row, x0, y0 + 9 * r)
    # bouton Fermer
    bx = (SW - 120) // 2
    d.rectangle([bx, SH - 27, bx + 120, SH - 7], fill=(110, 110, 110, 255), outline=(0, 0, 0, 255))
    scr.alpha_composite(layer)
    draw_line(scr, {"text": "Fermer", "font": "zenith:o0", "color": "#AAAAAA"}, SW // 2 - 17, SH - 21)
    scr.resize((SW * 2, SH * 2), Image.NEAREST).save(dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
