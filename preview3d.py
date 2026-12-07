"""Aperçus : convertit des modèles Java (rotations x/y/z) en .bbmodel pour ZenithModels/render.py."""
import base64, io, json, os, sys
sys.argv = sys.argv[:1]
import models3d as M

out = "/tmp/claude-1000/s/891654363922/scratchpad/prev3d/bb"
os.makedirs(out, exist_ok=True)
only = os.environ.get("ONLY", "")


def save(name, j, tex):
    if only and only not in name:
        return
    buf = io.BytesIO(); tex.save(buf, "PNG")
    els = []
    for e in j["elements"]:
        r = e.get("rotation")
        if r and "axis" in r:
            rot = [0, 0, 0]; rot["xyz".index(r["axis"])] = r["angle"]
        elif r:
            rot = [r.get("x", 0), r.get("y", 0), r.get("z", 0)]
        else:
            rot = [0, 0, 0]
        org = r["origin"] if r else [8, 8, 8]
        els.append({"from": e["from"], "to": e["to"], "origin": org, "rotation": rot,
                    "faces": {k: {"uv": v["uv"], "texture": 0} for k, v in e["faces"].items()}})
    json.dump({"resolution": {"width": 16, "height": 16}, "elements": els,
               "textures": [{"source": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()}]},
              open(f"{out}/{name}.bbmodel", "w"))


for name, (tex, parts, c) in M.crates().items():
    for p, j in parts.items():
        save(f"crate_{name}{p}", j, tex)
    save(f"key_{name}", M.key_model(name, c), tex)
for fid, (tex, j, info, _) in M.furniture().items():
    save(f"furni_{fid}", j, tex)
print(len(os.listdir(out)))
