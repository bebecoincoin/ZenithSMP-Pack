"""Ajoute les meubles achetés (furn_achats.py) dans les packs déjà construits : Java, Bedrock, objets Geyser.

    python3 furn_update.py      puis  python3 bedrock_update.py
"""
import base64
import io
import json
import os

import crates_update  # noqa: F401  (modèles, blocs, zip, registres)
import build
import furn_achats as FA
import soft3d
from PIL import Image

B = os.path.join(build.OUT, "ZenithPack-bedrock")
TMP = os.path.join(build.OUT, "_icone")


def icon(fid, tex, meta, j):
    """rendu 3D du meuble, vu de devant (icône Bedrock)"""
    if meta:
        tex = tex.crop((0, 0, meta["animation"]["width"], meta["animation"]["height"]))
    if fid.startswith("an_"):              # meubles faits avec atelier3d : son rendu (z-buffer) est plus juste
        import atelier3d
        return atelier3d.rendu(atelier3d.quads(j["elements"], tex), yaw=28, pitch=20, taille=128, marge=3, ss=4)
    buf = io.BytesIO()
    tex.save(buf, "PNG")
    els = []
    for i, e in enumerate(j["elements"]):
        rot, r = [0, 0, 0], e.get("rotation")
        if r:
            rot["xyz".index(r["axis"])] = r["angle"]
        els.append({"uuid": str(i), "from": e["from"], "to": e["to"], "origin": r["origin"] if r else [8, 8, 8], "rotation": rot,
                    "faces": {k: {"uv": f["uv"], "rotation": f.get("rotation", 0), "texture": 0} for k, f in e["faces"].items()}})
    json.dump({"resolution": {"width": 16, "height": 16}, "elements": els, "outliner": [e["uuid"] for e in els],
               "textures": [{"uv_width": 16, "uv_height": 16, "source": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()}]},
              open(TMP + ".bbmodel", "w"))
    soft3d.render(TMP + ".bbmodel", TMP + ".png", yaw=205, pitch=20, size=128)
    im = Image.open(TMP + ".png").convert("RGBA")
    os.remove(TMP + ".bbmodel")
    os.remove(TMP + ".png")
    return im


mp = os.path.join(build.OUT, "geyser_mappings_zenith.json")
maps = json.load(open(mp))
tp = f"{B}/textures/item_texture.json"
atlas = json.load(open(tp))
paper = maps["items"].setdefault("minecraft:paper", [])
for fid, (tex, meta, j, info) in FA.furniture().items():
    iid = f"f_{fid}"
    im = icon(fid, tex, meta, j)
    im.save(os.path.join(build.SRC, "icons", iid + ".png"))
    im.resize((64, 64), Image.LANCZOS).save(f"{B}/textures/zenith/{iid}.png")
    atlas["texture_data"]["zenith_" + iid] = {"textures": f"textures/zenith/{iid}"}
    paper[:] = [m for m in paper if m["model"] != "zenith:" + iid]
    paper.append({"type": "definition", "model": "zenith:" + iid, "bedrock_identifier": "zenith:" + iid, "display_name": info["name"],
                  "bedrock_options": {"icon": "zenith_" + iid, "allow_offhand": True, "display_handheld": False, "creative_category": "equipment"}})
build.wj(tp, atlas)
build.wj(mp, maps)
print("objets Bedrock :", len(FA.furniture()), "ajoutés,", sum(len(v) for v in maps["items"].values()), "en tout")
