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
    # casino (Elite Creatures, Casino Decoration v1). Les joueurs sont devant (nord), le croupier derrière.
    "casino_machine": ("casino_game_slot", "Machine à sous", "casino", dict(scale=.875, offset=[0, 13, 0], cells=UP)),
    "casino_machine_777": ("casino_game_bigwin", "Machine à sous 777", "casino", dict(scale=.875, offset=[0, 13, 0], cells=UP)),
    "casino_blackjack": ("casino_table_blackjack", "Table de blackjack", "casino", dict(offset=[0, 0, 1], cells=ROW3)),
    "casino_roulette": ("casino_table_roulette", "Table de roulette", "casino", dict(cells=ROW3)),
    "casino_poker": ("casino_table_blank", "Table de poker", "casino", dict(cells=ROW3, flip=True)),
    "casino_des": ("casino_table_craps", "Table de dés", "casino", dict(cells=ROW3)),
    "casino_billard": ("casino_table_billiards", "Billard", "casino", dict(cells=ROW3)),
    "casino_queues": ("casino_table_billiards_stick_stand", "Queues de billard", "casino", dict(cells=UP)),
    "casino_enseigne": ("casino_monitor", "Enseigne Casino", "casino", dict(scale=.74, offset=[0, 10, 0], cells=[[0, 1, 0], [0, 2, 0]], light=10, light_at=[0, 1, -1])),
    "casino_tabouret_rouge": ("casino_chair_bar_red", "Tabouret de bar rouge", "casino", dict(seats=[[0, 12, 0]])),
    "casino_tabouret_bois": ("casino_chair_bar_brown", "Tabouret de bar en bois", "casino", dict(seats=[[0, 12, 0]])),
    "casino_tabouret": ("casino_chair_brown", "Tabouret", "casino", dict(seats=[[0, 16, 0]])),
    "casino_canape": ("casino_sofa_red", "Canapé rouge", "casino", dict(cells=[[-1, 0, 0]], seats=[[-16, 9, 0], [0, 9, 0]])),
    "casino_fauteuil": ("casino_sofa_red_single", "Fauteuil rouge", "casino", dict(seats=[[0, 8, 0]])),
    "casino_pouf": ("casino_sofa_red_no_rest", "Pouf rouge", "casino", dict(seats=[[0, 10, 0]])),
    "casino_table_basse": ("casino_table_wood", "Table basse", "casino", dict(cells=[[-1, 0, 0]])),
    "casino_distributeur": ("casino_vending_machine", "Distributeur", "casino", dict(scale=.875, offset=[0, 13, 0], cells=[[-1, 0, 0], [0, 1, 0], [-1, 1, 0]])),
    "casino_cordon": ("casino_barrier", "Cordon rouge", "casino", dict(cells=[[-1, 0, 0]])),
    "casino_buisson": ("casino_bush", "Bac à buisson", "casino", dict(cells=[[-1, 0, 0]])),
    "casino_arbre": ("casino_pot_tree", "Arbre en pot", "casino", dict(scale=.875, offset=[0, -1, 0], cells=UP)),
    "casino_jetons": ("casino_chips", "Piles de jetons", "casino", {}),
    "casino_cartes": ("casino_card_and_token", "Cartes et jetons", "casino", dict(scale=.85, offset=[6, 0, -7])),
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
    credit = "Elite Creatures (achete)" if src.startswith("casino_") else "Lanshan (achete)" if src.startswith("field_") or "streamer" in src else "Workshop Six (achete)"
    return atlas, meta, {"credit": credit, "textures": {"0": tex_id, "particle": tex_id}, "elements": els}


def flip(j):
    """demi-tour du modèle (le côté du croupier passe derrière)"""
    for e in j["elements"]:
        a, b = e["from"], e["to"]
        e["from"], e["to"] = [16 - b[0], a[1], 16 - b[2]], [16 - a[0], b[1], 16 - a[2]]
        r = e.get("rotation")
        if r:
            o = r["origin"]
            e["rotation"] = dict(r, origin=[16 - o[0], o[1], 16 - o[2]], angle=r["angle"] * (1 if r["axis"] == "y" else -1))
        f = e["faces"]
        e["faces"] = {{"north": "south", "south": "north", "east": "west", "west": "east"}.get(k, k): v for k, v in f.items()}
        for k in ("up", "down"):
            if k in e["faces"]:
                e["faces"][k] = dict(e["faces"][k], rotation=(e["faces"][k].get("rotation", 0) + 180) % 360)


# ---------------------------------------------------------------- Bedrock : un bloc fait 30 px au plus, on coupe les grands meubles

AB = {"north": (0, 1, 1, 1), "south": (0, 0, 1, 1), "west": (2, 0, 1, 1), "east": (2, 1, 1, 1), "up": (0, 0, 2, 0), "down": (0, 0, 2, 1)}


def _cut(e, axis, lo, hi):
    """morceau d'un pavé droit entre lo et hi sur un axe, image des faces recoupée"""
    fr, to = list(e["from"]), list(e["to"])
    L, H = fr[axis], to[axis]
    n0, n1 = max(lo, L), min(hi, H)
    fr[axis], to[axis] = n0, n1
    faces = {}
    for k, f in e["faces"].items():
        ax, fa, bx, fb = AB[k]
        t0, t1 = ((n0 - L) / (H - L), (n1 - L) / (H - L)) if H > L else (0, 1)
        a, b = (0, 1), (0, 1)
        if ax == axis:
            a = (1 - t1, 1 - t0) if fa else (t0, t1)
        elif bx == axis:
            b = (1 - t1, 1 - t0) if fb else (t0, t1)
        elif k in {0: ("east", "west"), 1: ("up", "down"), 2: ("north", "south")}[axis]:
            if (k in ("east", "up", "south") and n1 < H) or (k in ("west", "down", "north") and n0 > L):
                continue                       # face cachée par le morceau voisin
        u0, v0, u1, v1 = f["uv"]
        r = f.get("rotation", 0)
        us, vs = {0: (a, b), 90: (b, (1 - a[1], 1 - a[0])), 180: ((1 - a[1], 1 - a[0]), (1 - b[1], 1 - b[0])), 270: ((1 - b[1], 1 - b[0]), a)}[r]
        faces[k] = dict(f, uv=[u0 + us[0] * (u1 - u0), v0 + vs[0] * (v1 - v0), u0 + us[1] * (u1 - u0), v0 + vs[1] * (v1 - v0)])
    return {"from": fr, "to": to, "faces": faces}


def bedrock_parts(j, info):
    """[(case, éléments)] : le meuble à sa vraie taille, un morceau par bloc occupé (base en premier)"""
    s, o = info["scale"], info["offset"]
    T = lambda p: [(p[k] - 8) * s + 8 + o[k] for k in range(3)]
    cells = [[0, 0, 0]] + info["cells"]
    out = {tuple(c): [] for c in cells}
    rng = [[min(c[k] for c in cells), max(c[k] for c in cells)] for k in range(3)]
    for e in j["elements"]:
        e = dict(e, **{"from": T(e["from"]), "to": T(e["to"])})
        r = e.get("rotation")
        if r:
            e["rotation"] = dict(r, origin=T(r["origin"]))
            m = [sum(p[k] for p in corners(e)) / 8 for k in range(3)]
            near = sorted(out, key=lambda q: sum((q[k] * 16 + 8 - m[k]) ** 2 for k in range(3)))
            fits = lambda q: all(0 <= p[1] - 16 * q[1] <= 30 and abs(p[0] - 16 * q[0] - 8) <= 15 and abs(p[2] - 16 * q[2] - 8) <= 15 for p in corners(e))
            c = next((q for q in near if fits(q)), near[0])
            pieces = [(c, e)]
        else:
            pieces = [((), e)]
            for ax in range(3):
                nxt = []
                for c, p in pieces:
                    for n in range(rng[ax][0], rng[ax][1] + 1):
                        lo, hi = -1e9 if n == rng[ax][0] else n * 16, 1e9 if n == rng[ax][1] else n * 16 + 16
                        L, H = p["from"][ax], p["to"][ax]
                        if H > L and (H <= lo or L >= hi) or H == L and not lo <= L < hi:
                            continue
                        nxt.append((c + (n,), _cut(p, ax, lo, hi)))
                pieces = nxt
        for c, p in pieces:
            if c not in out:                       # case vide du rectangle : le voisin le plus proche
                c = min(out, key=lambda q: sum((q[k] - c[k]) ** 2 for k in range(3)))
            q = dict(p, **{"from": [p["from"][k] - 16 * c[k] for k in range(3)], "to": [p["to"][k] - 16 * c[k] for k in range(3)]})
            if p.get("rotation"):
                q["rotation"] = dict(p["rotation"], origin=[p["rotation"]["origin"][k] - 16 * c[k] for k in range(3)])
            out[c].append(q)
    for c, l in out.items():
        for e in l:
            for p in corners(e):
                assert -7.01 <= p[0] <= 23.01 and -7.01 <= p[2] <= 23.01 and -.01 <= p[1] <= 30.01, (info["name"], c, [round(v, 1) for v in p])
    return [(list(c), l) for c, l in out.items() if l]


def furniture():
    """id -> (texture, mcmeta, modèle, infos)"""
    import models3d as M
    out = {}
    for fid, (src, name, cat, x) in TABLE.items():
        tex, meta, j = load(src, f"zenith:item/furniture/{fid}")
        if x.get("flip"):
            flip(j)
        j["display"] = M.block_display(j)
        info = {"name": name, "category": cat, "solid": True, "light": x.get("light", 0), "seat": 0,
                "scale": x.get("scale", 1), "offset": x.get("offset", [0, 0, 0]), "cells": x.get("cells", []),
                "seats": x.get("seats", []), "mount": x.get("mount", "floor")}
        if "light_at" in x:
            info["light_at"] = x["light_at"]
        out[fid] = (tex, meta, j, info)
    import bar3d   # meubles de bar maison
    out.update(bar3d.furniture())
    import nouvelan3d   # décorations du Nouvel An
    out.update(nouvelan3d.decorations())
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
