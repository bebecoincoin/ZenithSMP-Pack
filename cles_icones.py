"""Icônes des clés (menus Java, boutique, Bedrock) : rendu des vraies clés 3D, posées comme dans l'inventaire.
À refaire si les modèles des clés changent, puis ui_update.py et bedrock_update.py.

    python3 cles_icones.py
"""
import base64
import json
import os

from PIL import Image

import nouvelan3d
import soft3d

HERE = os.path.dirname(os.path.abspath(__file__))
A = f"{HERE}/out/ZenithPack/assets/zenith"
B = f"{HERE}/out/ZenithPack-bedrock/textures/zenith"
NOMS = ("vote", "quete", "rare", "epic", "spawner", "zenith", "nouvelan")


def rendu(n):
    j = json.load(open(f"{A}/models/item/key/{n}.json"))
    tex = open(f"{A}/textures/{j['textures']['0'].split(':')[1]}.png", "rb").read()
    els = []
    for k, e in enumerate(j["elements"]):
        r, rot = e.get("rotation"), [0, 0, 0]
        if r:
            rot["xyz".index(r["axis"])] = r["angle"]
        els.append({"uuid": str(k), "from": e["from"], "to": e["to"], "origin": r["origin"] if r else [8, 8, 8], "rotation": rot,
                    "faces": {f: {"uv": v["uv"], "rotation": v.get("rotation", 0), "texture": 0} for f, v in e["faces"].items()}})
    tmp = f"{HERE}/out/_cle"
    json.dump({"resolution": {"width": 16, "height": 16}, "elements": els, "outliner": [x["uuid"] for x in els],
               "textures": [{"uv_width": 16, "uv_height": 16, "source": "data:image/png;base64," + base64.b64encode(tex).decode()}]}, open(tmp + ".bbmodel", "w"))
    soft3d.render(tmp + ".bbmodel", tmp + ".png", size=480, gui=j["display"]["gui"]["rotation"])
    im = Image.open(tmp + ".png").convert("RGBA")
    im = im.crop(im.getbbox())
    os.remove(tmp + ".bbmodel")
    os.remove(tmp + ".png")
    out = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    out.alpha_composite(im, ((512 - im.width) // 2, (512 - im.height) // 2))
    return out


if __name__ == "__main__":
    for n in NOMS:
        im = rendu(n) if n != "nouvelan" else nouvelan3d.icone_cle()
        im.save(f"{HERE}/src/icons/key_{n}.png")
        im.resize((64, 64), Image.LANCZOS).save(f"{B}/key_{n}.png")
    print("icônes de clés :", len(NOMS))
