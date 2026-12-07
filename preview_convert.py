"""Convertit les modèles Java du pack en .bbmodel minimal pour render.py (aperçu seulement)."""
import base64, json, os, sys
pack, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
for fn in os.listdir(f"{pack}/assets/zenith/models/item"):
    m = json.load(open(f"{pack}/assets/zenith/models/item/{fn}"))
    iid = fn[:-5]
    png = open(f"{pack}/assets/zenith/textures/item/{iid}.png", "rb").read()
    els = []
    for e in m["elements"]:
        r = e.get("rotation") or {"angle": 0, "axis": "y", "origin": [8, 8, 8]}
        rot = [0, 0, 0]; rot["xyz".index(r["axis"])] = r["angle"]
        faces = {k: {"uv": v["uv"], "texture": 0} for k, v in e["faces"].items()}
        els.append({"from": e["from"], "to": e["to"], "origin": r["origin"], "rotation": rot, "faces": faces})
    bb = {"resolution": {"width": 16, "height": 16}, "elements": els,
          "textures": [{"source": "data:image/png;base64," + base64.b64encode(png).decode()}]}
    json.dump(bb, open(f"{out}/{iid}.bbmodel", "w"))
