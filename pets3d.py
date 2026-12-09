"""Pets (ZenithCosmetics) : modèles Blockbench (.bbmodel, pose de repos) -> modèles d'objet Java.

Source : src/pets/<id>.bbmodel (ex. pack Cubees, fait pour ModelEngine : on n'en garde que la forme fixe).
- les éléments du groupe « emote » et les cubes cachés sont ignorés ;
- les textures animées (particules, hautes et fines) sont ignorées ;
- les textures « _e » (parties qui brillent) restent, avec light_emission sur leurs éléments.
Sortie : zenith:pet_<id> (assets/zenith/items/pet_<id>.json) et la liste des pets pour le plugin.
"""
import base64
import json
import os

import models3d

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = f"{HERE}/src/pets"
SKIP_GROUPS = ("emote",)


def _group_uuids(outliner, skip, inside=False, out=None):
    """uuids des éléments placés dans un groupe à ignorer"""
    if out is None:
        out = set()
    for x in outliner:
        if isinstance(x, dict):
            hide = inside or x.get("name", "").lower() in skip
            _group_uuids(x.get("children", []), skip, hide, out)
        elif inside:
            out.add(x)
    return out


def convert(path, pid, pack, wj):
    j = json.load(open(path))
    a = f"{pack}/assets/zenith"
    tdir = f"{a}/textures/item/pet"
    os.makedirs(tdir, exist_ok=True)
    res_w, res_h = j["resolution"]["width"], j["resolution"]["height"]
    texmap, glow_tex, uvsize = {}, set(), {}
    for i, t in enumerate(j["textures"]):
        w, h = t.get("width", res_w), t.get("height", res_h)
        name = t.get("name", "")
        if h > w * 2 or "particle" in name:      # texture animée : effets de l'emote
            continue
        key = str(len(texmap))
        png = base64.b64decode(t["source"].split(",", 1)[1])
        open(f"{tdir}/{pid}_{key}.png", "wb").write(png)
        texmap[i] = key
        uvsize[i] = (t.get("uv_width", res_w), t.get("uv_height", res_h))
        if name.replace(".png", "").endswith("_e"):
            glow_tex.add(i)
    hidden = _group_uuids(j.get("outliner", []), SKIP_GROUPS)

    els = []
    for e in j["elements"]:
        if e.get("type", "cube") != "cube" or e.get("visibility") is False or e.get("uuid") in hidden:
            continue
        inf = e.get("inflate", 0) or 0
        frm = [min(e["from"][k], e["to"][k]) - inf + (8 if k != 1 else 0) for k in range(3)]
        to = [max(e["from"][k], e["to"][k]) + inf + (8 if k != 1 else 0) for k in range(3)]
        faces, glow = {}, False
        for f, fd in e.get("faces", {}).items():
            ti = fd.get("texture")
            if ti is None or ti not in texmap:
                continue
            uw, uh = uvsize[ti]
            u0, v0, u1, v1 = fd["uv"]
            if u0 == u1 or v0 == v1:
                continue
            face = {"uv": [round(u0 * 16 / uw, 4), round(v0 * 16 / uh, 4), round(u1 * 16 / uw, 4), round(v1 * 16 / uh, 4)],
                    "texture": "#" + texmap[ti]}
            if fd.get("rotation"):
                face["rotation"] = fd["rotation"]
            faces[f] = face
            glow |= ti in glow_tex
        if not faces:
            continue
        el = {"from": [round(v, 4) for v in frm], "to": [round(v, 4) for v in to], "faces": faces}
        rx, ry, rz = e.get("rotation", [0, 0, 0])
        if rx or ry or rz:
            o = e.get("origin", [0, 0, 0])
            el["rotation"] = {"origin": [round(o[0] + 8, 4), round(o[1], 4), round(o[2] + 8, 4)], "x": rx, "y": ry, "z": rz}
        if glow:
            el["light_emission"] = 15
        els.append(el)
    models3d.fit_bounds(els)
    tex = {k: f"zenith:item/pet/{pid}_{k}" for k in texmap.values()}
    tex["particle"] = tex["0"]
    model = {"textures": tex, "elements": els}
    model["display"] = models3d.block_display(model)
    wj(f"{a}/models/item/pet/{pid}.json", model)
    wj(f"{a}/items/pet_{pid}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/pet/{pid}"}})
    return len(els)


def build(pack, wj):
    if not os.path.isdir(SRC):
        return
    done = []
    for fn in sorted(os.listdir(SRC)):
        if fn.endswith(".bbmodel"):
            pid = fn[:-8]
            n = convert(f"{SRC}/{fn}", pid, pack, wj)
            done.append(f"{pid}({n})")
    print("pets :", ", ".join(done))
