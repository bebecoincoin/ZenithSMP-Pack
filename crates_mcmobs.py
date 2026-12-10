"""Box et clés achetées (MCMobs « Crates Pack v2 », sources dans src/achats/, jamais sur GitHub).

4 modèles pour 6 box : vote/quete/rare/epic = niveaux 1..4, zenith et spawner = recolorations.
Repère : modèles Java 0..16 (centre x/z = 8) ; origines des groupes centrées (x-8, z-8) = notre charnière.
"""
import colorsys
import copy
import json
import os

from PIL import Image

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "achats", "crates2_mcmobs")

# box -> (niveau, recoloration [(teinte min, teinte max, saturation min, teinte cible, facteur sat)])
MAP = {
    "vote": (1, None),
    "quete": (2, None),
    "rare": (3, None),
    "epic": (4, None),
    # zenith : pierre bleu-gris et gemme rouge -> violet, l'or reste
    "zenith": (4, [(180, 250, 0.05, 278, 1.9), (330, 360, 0.3, 285, 1.0), (0, 20, 0.3, 285, 1.0)]),
    # spawner : tissu vert -> bordeaux
    "spawner": (3, [(60, 170, 0.15, 352, 1.1)]),
}


def available():
    return os.path.isfile(os.path.join(SRC, "crate_lvl1.json"))


def recolor(img, rules):
    if not rules:
        return img.copy()
    img = img.convert("RGBA")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            hd = h * 360
            for lo, hi, smin, tgt, k in rules:
                if lo <= hd <= hi and s >= smin:
                    r2, g2, b2 = colorsys.hls_to_rgb(tgt / 360, l, min(1.0, s * k))
                    px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
                    break
    return img


def _load(kind, lvl):
    return json.load(open(os.path.join(SRC, f"{kind}_lvl{lvl}.json"), encoding="utf-8"))


def _group(j, name):
    """indices des éléments du groupe (et sous-groupes) appelé name ; origine du groupe"""
    def walk(gs):
        for g in gs:
            if isinstance(g, dict):
                if g["name"] == name:
                    out = []

                    def all_(c):
                        for x in c:
                            if isinstance(x, int):
                                out.append(x)
                            else:
                                all_(x["children"])
                    all_(g["children"])
                    return out, g.get("origin")
                r = walk(g["children"])
                if r:
                    return r
        return None
    return walk(j.get("groups", [])) or ([], None)


def _model(j, tex_id, keep):
    els = []
    for i, e in enumerate(j["elements"]):
        if not keep(i):
            continue
        e = copy.deepcopy(e)
        for f in e.get("faces", {}).values():
            f["texture"] = "#0"
        r = e.get("rotation")
        if r and not r.get("angle"):
            del e["rotation"]
        els.append(e)
    return {"textures": {"0": tex_id, "particle": tex_id}, "elements": els}


def crate(name):
    """-> (texture, {"": plein, "_base", "_lid", "_inner"}, charnière centrée)"""
    lvl, rules = MAP[name]
    j = _load("crate", lvl)
    tex = recolor(Image.open(os.path.join(SRC, f"crate_lvl{lvl}.png")), rules)
    lid, origin = _group(j, "lid")
    lid = set(lid)
    tid = f"zenith:item/crate/{name}"
    parts = {
        "": _model(j, tid, lambda i: True),
        "_base": _model(j, tid, lambda i: i not in lid),
        "_lid": _model(j, tid, lambda i: i in lid),
        "_inner": {"textures": {"0": tid, "particle": tid}, "elements": []},
    }
    hinge = (0.0, float(origin[1]), float(origin[2])) if origin else (0.0, 9.0, 6.0)
    return tex, parts, hinge


def key(name):
    """-> (texture, modèle Java de la clé avec son affichage d'origine)"""
    lvl, rules = MAP[name]
    j = _load("key", lvl)
    tex = recolor(Image.open(os.path.join(SRC, f"key_lvl{lvl}.png")), rules)
    tid = f"zenith:item/key/{name}"
    m = _model(j, tid, lambda i: True)
    m["display"] = j.get("display", {})
    return tex, m
