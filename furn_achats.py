"""Meubles achetés (Workshop Six : Crates & Barrels, Benches ; Lanshan : Autumn Field) -> pack ZenithSMP.

Les fichiers d'origine sont dans src/achats/furniture (pas sur GitHub). Chaque meuble devient un modèle avec
UNE seule texture (les modèles à plusieurs textures sont assemblés), car Geyser et les blocs n'en lisent qu'une.

Infos lues par ZenithItems en plus des champs habituels (unités : 16 = un bloc, avant du modèle = nord) :
  scale   agrandissement du modèle autour du centre du bloc
  offset  décalage [x, y, z] du modèle
  cells   blocs occupés en plus de la base [[x, y, z]...]
  seats   places assises [[x, y, z]...]
  mount   floor | wall | ceiling
  light_at  bloc éclairé [x, y, z]
"""
import glob
import json
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src", "achats", "furniture")
ROW3 = [[-1, 0, 0], [1, 0, 0]]
UP = [[0, 1, 0]]

# id : (modèle, nom, catégorie, infos)
TABLE = {
    "moulin_automne": ("field_windmill", "Moulin d'automne", "automne", dict(scale=2, offset=[0, 32, 0], cells=[[0, 1, 0], [0, 2, 0]])),
    "moulin_arrete": ("field_windmill_still", "Moulin à l'arrêt", "automne", dict(scale=2, offset=[0, 32, 0], cells=[[0, 1, 0], [0, 2, 0]])),
    "epouvantail_automne": ("field_scarecrow", "Épouvantail", "automne", dict(offset=[0, 16, 0], cells=[[0, 1, 0], [0, 2, 0]])),
    "chaise_automne": ("field_chair", "Chaise fleurie", "automne", dict(seats=[[0, 9, 0]])),
    "table_automne": ("field_table", "Table de ferme", "automne", dict(scale=2, offset=[0, 8, 0], cells=ROW3)),
    "lanterne_automne": ("field_lantern_floor", "Lanterne des champs", "automne", dict(light=14, light_at=[0, 1, 0])),
    "lanterne_plafond": ("field_lantern_ceiling", "Lanterne suspendue", "automne", dict(offset=[0, -6, 0], mount="ceiling", light=14, light_at=[0, -1, 0])),
    "panier_automne": ("field_basket", "Panier de récolte", "automne", {}),
    "nichoir_automne": ("field_birdhouse", "Nichoir d'automne", "automne", dict(offset=[0, -7, 0], mount="wall")),
    "panneau_fleche": ("field_signpost", "Panneau fléché", "automne", {}),
    "foin_automne": ("field_haystack", "Botte de foin", "automne", dict(seats=[[0, 16, 0]])),
    "grande_guirlande": ("large_crop_streamer", "Grande guirlande", "automne", dict(offset=[0, -1, 6], mount="wall")),
    "petite_guirlande": ("small_crop_streamer", "Petite guirlande", "automne", dict(offset=[0, 0, 6], mount="wall")),
    "banc_bois": ("wooden_bench", "Banc en bois", "bancs", dict(cells=ROW3, seats=[[-10, 6, 0], [0, 6, 0], [10, 6, 0]])),
    "banc_fer": ("iron_bench", "Banc en fer", "bancs", dict(cells=ROW3, seats=[[-10, 6, 0], [0, 6, 0], [10, 6, 0]])),
    "banc_fer_bois": ("ironwood_bench", "Banc en fer et bois", "bancs", dict(cells=ROW3, seats=[[-10, 6, 0], [0, 6, 0], [10, 6, 0]])),
    "tonneau": ("barrel", "Tonneau", "caisses", {}),
    "pile_tonneaux": ("barrel_stack", "Pile de tonneaux", "caisses", dict(offset=[0, 4, 0], cells=ROW3 + UP)),
    "caisse": ("crate", "Caisse", "caisses", {}),
    "pile_caisses": ("crate_stack", "Pile de caisses", "caisses", dict(cells=UP)),
    "grande_caisse": ("large_crate", "Grande caisse", "caisses", {}),
    "pile_grandes_caisses": ("large_crate_stack", "Pile de grandes caisses", "caisses", dict(offset=[0, 4, 0], cells=ROW3 + UP)),
    "pile_melangee_1": ("mixed_stack_1", "Réserve de caisses", "caisses", dict(offset=[0, 4, 0], cells=ROW3 + UP)),
    "pile_melangee_2": ("mixed_stack_2", "Réserve caisses et tonneaux", "caisses", dict(offset=[0, 4, 0], cells=ROW3 + UP)),
    "pile_melangee_3": ("mixed_stack_3", "Caisse sur grande caisse", "caisses", dict(cells=UP)),
}


def available():
    return os.path.isdir(os.path.join(SRC, "models"))


def _tex(m, key):
    """texture d'un modèle, en liste d'images (une par étape d'animation)"""
    while m["textures"][key].startswith("#"):
        key = m["textures"][key][1:]
    p = os.path.join(SRC, "textures", m["textures"][key].split("/")[-1] + ".png")
    im = Image.open(p).convert("RGBA")
    if not os.path.exists(p + ".mcmeta"):
        return [im], None
    anim = json.load(open(p + ".mcmeta"))["animation"]
    w = im.width
    return [im.crop((0, y, w, y + w)) for y in range(0, im.height, w)], anim.get("frametime", 1)


def load(src, tex_id):
    """-> (texture, mcmeta ou None, modèle Java à une seule texture)"""
    m = json.load(open(os.path.join(SRC, "models", src + ".json")))
    used = sorted({f["texture"][1:] for e in m["elements"] for f in e["faces"].values()})
    sheets = {k: _tex(m, k) for k in used}
    steps = max(len(s[0]) for s in sheets.values())
    W, H = sum(s[0][0].width for s in sheets.values()), max(s[0][0].height for s in sheets.values())
    atlas = Image.new("RGBA", (W, H * steps), (0, 0, 0, 0))
    pos, x = {}, 0
    for k in used:
        fr = sheets[k][0]
        for i in range(steps):
            atlas.paste(fr[i % len(fr)], (x, i * H))
        pos[k] = (x / W, fr[0].width / W, fr[0].height / H)
        x += fr[0].width
    meta = None
    if steps > 1:
        meta = {"animation": {"frametime": max(s[1] or 1 for s in sheets.values()), "width": W, "height": H}}
    els = []
    for e in m["elements"]:
        ne = {"from": e["from"], "to": e["to"], "faces": {}}
        r = e.get("rotation")
        if r and r.get("angle"):
            ne["rotation"] = {k: r[k] for k in ("angle", "axis", "origin", "rescale") if k in r}
        for side, f in e["faces"].items():
            ox, sw, sh = pos[f["texture"][1:]]
            u0, v0, u1, v1 = f["uv"]
            nf = {"uv": [round(ox * 16 + u0 * sw, 5), round(v0 * sh, 5), round(ox * 16 + u1 * sw, 5), round(v1 * sh, 5)], "texture": "#0"}
            if f.get("rotation"):
                nf["rotation"] = f["rotation"]
            ne["faces"][side] = nf
        els.append(ne)
    credit = "Lanshan (achete)" if src.startswith("field_") or "streamer" in src else "Workshop Six (achete)"
    return atlas, meta, {"credit": credit, "textures": {"0": tex_id, "particle": tex_id}, "elements": els}


def furniture():
    """id -> (texture, mcmeta, modèle, infos)"""
    import models3d as M
    out = {}
    for fid, (src, name, cat, x) in TABLE.items():
        tex, meta, j = load(src, f"zenith:item/furniture/{fid}")
        j["display"] = M.block_display(j)
        info = {"name": name, "category": cat, "solid": True, "light": x.get("light", 0), "seat": 0,
                "scale": x.get("scale", 1), "offset": x.get("offset", [0, 0, 0]), "cells": x.get("cells", []),
                "seats": x.get("seats", []), "mount": x.get("mount", "floor")}
        if "light_at" in x:
            info["light_at"] = x["light_at"]
        out[fid] = (tex, meta, j, info)
    return out


def corners(e):
    """8 coins d'un pavé, rotation comprise"""
    import math
    r = e.get("rotation")
    for i in range(8):
        p = [(e["to"] if i >> k & 1 else e["from"])[k] for k in range(3)]
        if r:
            a, b = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[r["axis"]]
            o, t = r["origin"], math.radians(r["angle"])
            u, v = p[a] - o[a], p[b] - o[b]
            p[a], p[b] = o[a] + u * math.cos(t) - v * math.sin(t), o[b] + u * math.sin(t) + v * math.cos(t)
        yield p


if __name__ == "__main__":   # contrôle : place prise par chaque meuble une fois posé
    for fid, (tex, meta, j, info) in furniture().items():
        s, o = info["scale"], info["offset"]
        pts = [[(p[k] - 8) * s + 8 + o[k] for k in range(3)] for e in j["elements"] for p in corners(e)]
        lo = [round(min(p[k] for p in pts), 1) for k in range(3)]
        hi = [round(max(p[k] for p in pts), 1) for k in range(3)]
        big = [e for e in j["elements"] if all(abs(e["to"][k] - e["from"][k]) > 5 for k in (0, 2)) and not e.get("rotation")]
        tops = sorted({round((max(e["to"][1], e["from"][1]) - 8) * s + 8 + o[1], 1) for e in big})
        rot = sum("rotation" in f for e in j["elements"] for f in e["faces"].values())
        print(f"{fid:22} {str(lo):24} {str(hi):24} dessus {tops} faces tournées {rot} tex {tex.size}")
