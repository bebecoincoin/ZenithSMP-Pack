"""Pistolet du ban ZenithSMP, dessiné ici de zéro (formes et texture) : à nous, peut aller sur GitHub.
Canon vers le nord, poignée vers le centre (8, 8, 8 = la main).
    python3 pistolet3d.py sortie.png     image de présentation
"""
import os
import random
import sys

from PIL import Image

import bar3d
from bar3d import lum, rgb

HERE = os.path.dirname(os.path.abspath(__file__))
ID = "pistolet_ban"


def planche():
    R = random.Random(14)
    def acier(x, y): return lum([rgb("C9D2DC"), rgb("B4BECB"), rgb("A3AEBC"), rgb("919DAD")][y // 2 % 4], R.uniform(.97, 1.03))
    def noir(x, y): return lum(rgb("2B2F3A"), R.uniform(.92, 1.08))
    def croco(x, y): return lum(rgb("1C1F27"), 1.45 if (x + y) % 3 == 0 else 1.15 if (x - y) % 3 == 0 else .85)
    t = {"acier": acier, "noir": noir, "croco": croco,
         "stries": lambda x, y: rgb("5C6675") if x % 2 else rgb("C3CCD7"),
         "lueur": lambda x, y: lum(rgb("3FE0D0"), R.uniform(.95, 1.15)),
         "or": lambda x, y: [rgb("FFE08A"), rgb("F2B84B"), rgb("D6942F")][(x + y) % 3],
         "trou": lambda x, y: rgb("07080B")}
    n = 4
    im = Image.new("RGBA", (n * 16, n * 16), (0, 0, 0, 0))
    bar3d.T.clear(); bar3d.N = n; bar3d.ATLAS = im
    for k, (nom, f) in enumerate(t.items()):
        bar3d.T[nom] = (k % n, k // n)
        for y in range(16):
            for x in range(16): im.putpixel((k % n * 16 + x, k // n * 16 + y), tuple(f(x, y)) + (255,))
    return im


def modele():
    garde = dict(bar3d.T), bar3d.N, bar3d.ATLAS
    im = planche()
    m = bar3d.Meuble()
    m.box(6.8, 9.2, 1, 9.2, 11.4, 10.4, "acier")                                    # culasse
    m.box(6.8, 9.2, 10.4, 9.2, 11.4, 14, "acier", east="stries", west="stries")
    m.box(7.1, 11.4, 1.4, 8.9, 11.8, 13.4, "noir", down=None)                       # rail
    m.box(7.3, 9.6, .5, 8.7, 11, 1, "noir", south=None).box(7.65, 9.95, .42, 8.35, 10.65, .5, "trou", south=None)      # bouche
    m.box(7.75, 11.8, 1.8, 8.25, 12.5, 2.6, "lueur", down=None)                     # guidon
    for x in (7.1, 8.4): m.box(x, 11.8, 12.4, x + .5, 12.5, 13.2, "noir", down=None)      # hausse
    m.box(6.7, 10.1, 3, 9.3, 10.5, 9, "lueur", north=None, south=None, up="lueur", down=None)      # filet turquoise
    m.box(7, 7.8, 1.8, 9, 9.2, 13.4, "noir")                                        # carcasse
    m.box(6.9, 8.3, 8.6, 9.1, 8.8, 9.6, "or")                                       # goupille
    m.box(7.5, 5.4, 5.4, 8.5, 7.8, 6, "noir").box(7.5, 5.2, 5.4, 8.5, 5.8, 9.6, "noir")      # pontet
    m.box(7.7, 6, 7.6, 8.3, 7.8, 8.1, "or", rot=("x", -22.5, (8, 7.8, 7.8)))        # détente
    g = ("x", -22.5, (8, 8, 11))
    m.box(7, 1.6, 9.4, 9, 8.6, 12.8, "noir", rot=g)                                 # poignée
    m.box(6.75, 2.3, 9.8, 9.25, 7.4, 12.4, "croco", rot=g, north=None, south=None)
    m.box(6.7, 4.4, 10.7, 9.3, 5.2, 11.5, "or", rot=g, north=None, south=None)      # médaillon
    m.box(6.9, 1, 9.3, 9.1, 1.6, 13, "or", rot=g)                                   # chargeur
    m.box(7.6, 10, 14, 8.4, 11.9, 14.6, "noir", rot=("x", 22.5, (8, 10, 14)))       # chien
    bar3d.T.clear(); bar3d.T.update(garde[0]); bar3d.N, bar3d.ATLAS = garde[1:]
    main = {"rotation": [74, 0, 0], "translation": [0, 1.5, 1.5], "scale": [.75, .75, .75]}
    oeil = {"rotation": [0, 0, 0], "translation": [1.2, 3.2, -1.5], "scale": [.6, .6, .6]}
    return im, {"texture_size": [64, 64], "textures": {"0": f"zenith:item/{ID}", "particle": f"zenith:item/{ID}"}, "elements": m.els,
                "display": {"thirdperson_righthand": main, "thirdperson_lefthand": main, "firstperson_righthand": oeil, "firstperson_lefthand": oeil,
                            "ground": {"translation": [0, 3, 0], "scale": [.6, .6, .6]}, "gui": {"rotation": [20, -120, 0], "translation": [0, .8, 0], "scale": [1.05, 1.05, 1.05]},
                            "fixed": {"rotation": [0, 90, 0], "scale": [1, 1, 1]}, "head": {"translation": [0, 12, 0]}}}


def build(pack, wj):
    im, m = modele()
    a = f"{pack}/assets/zenith"
    os.makedirs(f"{a}/textures/item", exist_ok=True)
    im.save(f"{a}/textures/item/{ID}.png")
    wj(f"{a}/models/item/{ID}.json", m)
    wj(f"{a}/items/{ID}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/{ID}"}})


if __name__ == "__main__":
    import base64, io, json
    import soft3d
    im, m = modele(); b = io.BytesIO(); im.save(b, "PNG"); els = []
    for k, e in enumerate(m["elements"]):
        r, rot = e.get("rotation"), [0, 0, 0]
        if r: rot["xyz".index(r["axis"])] = r["angle"]
        els.append({"uuid": str(k), "from": e["from"], "to": e["to"], "origin": r["origin"] if r else [8, 8, 8], "rotation": rot,
                    "faces": {f: {"uv": [c * 4 for c in v["uv"]], "texture": 0} for f, v in e["faces"].items()}})
    t = sys.argv[1] + ".bbmodel"
    json.dump({"resolution": {"width": 64, "height": 64}, "elements": els, "outliner": [x["uuid"] for x in els],
               "textures": [{"uv_width": 64, "uv_height": 64, "source": "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()}]}, open(t, "w"))
    for k, g in enumerate(([20, -120, 0], [12, 60, 0])): soft3d.render(t, sys.argv[1].replace(".png", f"{k}.png"), size=700, gui=g)
    os.remove(t)
