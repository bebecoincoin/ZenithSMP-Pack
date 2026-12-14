"""Pets (ZenithCosmetics) : modèles Blockbench (.bbmodel) -> modèles d'objet Java, animés par le plugin.

Source : src/pets/<id>.bbmodel (modèles achetés, pas sur GitHub).
Deux sorties :
- zenith:pet_<id> : le pet entier en un seul modèle (icône des menus, image de la boutique) ;
- zenith:pet/<id>/<n> : un modèle par os qui porte des cubes. Le plugin affiche un ItemDisplay par os
  et leur donne, toutes les 2 ticks, la matrice calculée ici (animations idle/walk/fly... précalculées
  à 10 images par seconde) -> out/pet_rigs.json, copié dans ZenithCosmetics.

Ignorés : groupes emote / hitbox / tag_*, cubes cachés, textures de particules (hautes et fines).
Les textures « _e » ou « _glow » (parties qui brillent) donnent light_emission 15.

Repères : Blockbench a le même repère que les modèles Java (x est, y haut, z sud), le pet regarde
le nord (-z). L'ItemDisplay tourne l'objet de 180° autour de Y avant sa transformation, et une entité
de rotation 0 regarde le sud (+z) : la matrice remet donc le pet face à la direction de l'entité.
"""
import base64
import json
import math
import os

import numpy as np

import models3d

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = f"{HERE}/src/pets"
RIGS = f"{HERE}/out/pet_rigs.json"
ANIMS = ("idle", "walk", "fly", "loop", "run", "jump", "fall", "land", "creep", "sit", "sleep", "swim")   # animations utiles au plugin (en boucle)
STEP = 0.1                                  # secondes entre deux images (2 ticks)
LIMIT = 23.5                                # demi-taille max d'un os autour de son pivot (bornes [-16, 32])


def _skip(name):
    n = name.lower()
    return n.startswith(("emote", "hitbox", "tag_"))


def _bones(j):
    """liste d'os : nom, origine, rotation, parent, cubes ; l'os 0 est une racine virtuelle"""
    groups = {g["uuid"]: g for g in j.get("groups", [])}
    bones = [{"name": "_root", "uuid": None, "origin": [0, 0, 0], "rotation": [0, 0, 0], "parent": None, "cubes": [], "skip": False}]

    def walk(items, parent, skipping):
        for x in items:
            if isinstance(x, dict):
                g = groups.get(x.get("uuid"), x)
                sk = skipping or _skip(g.get("name", "")) or g.get("visibility") is False
                bones.append({"name": g.get("name", "?"), "uuid": g.get("uuid"), "origin": g.get("origin", [0, 0, 0]),
                              "rotation": g.get("rotation", [0, 0, 0]), "parent": parent, "cubes": [], "skip": sk})
                walk(x.get("children", []), len(bones) - 1, sk)
            elif not skipping:
                bones[parent]["cubes"].append(x)

    walk(j.get("outliner", []), 0, False)
    return bones


def _textures(j, pid, tdir):
    res_w, res_h = j["resolution"]["width"], j["resolution"]["height"]
    texmap, glow, uvsize = {}, set(), {}
    for i, t in enumerate(j["textures"]):
        w, h = t.get("width", res_w), t.get("height", res_h)
        name = t.get("name", "").replace(".png", "")
        if h > w * 2 or "particle" in name:      # texture animée : effets de l'emote
            continue
        key = str(len(texmap))
        png = base64.b64decode(t["source"].split(",", 1)[1])
        open(f"{tdir}/{pid}_{key}.png", "wb").write(png)
        texmap[i] = key
        uvsize[i] = (t.get("uv_width", res_w), t.get("uv_height", res_h))
        if name.endswith(("_e", "_glow")):
            glow.add(i)
    return texmap, glow, uvsize


def _element(e, texmap, glow_tex, uvsize, off, k=1.0):
    """cube Blockbench -> élément Java ; coordonnées : (p - off) / k + 8"""
    inf = e.get("inflate", 0) or 0
    tr = lambda v, i: (v - off[i]) / k + 8
    frm = [tr(min(e["from"][i], e["to"][i]) - inf, i) for i in range(3)]
    to = [tr(max(e["from"][i], e["to"][i]) + inf, i) for i in range(3)]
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
        return None
    el = {"from": [round(v, 4) for v in frm], "to": [round(v, 4) for v in to], "faces": faces}
    rx, ry, rz = e.get("rotation", [0, 0, 0])
    if rx or ry or rz:
        o = e.get("origin", [0, 0, 0])
        el["rotation"] = {"origin": [round(tr(o[i], i), 4) for i in range(3)], "x": rx, "y": ry, "z": rz}
    if glow:
        el["light_emission"] = 15
    return el


def _rot(x, y, z):
    (a, b), (c, d), (e, f) = ((math.cos(math.radians(v)), math.sin(math.radians(v))) for v in (x, y, z))
    return (np.array([[1, 0, 0], [0, a, -b], [0, b, a]]), np.array([[c, 0, d], [0, 1, 0], [-d, 0, c]]), np.array([[e, -f, 0], [f, e, 0], [0, 0, 1]]))


def _place(el, W, off):
    """élément posé par la matrice de son os : même boîte, déplacée, avec une seule rotation x/y/z autour de son centre"""
    r = el.get("rotation"); c = (np.array(el["from"]) + el["to"]) / 2; h = (np.array(el["to"]) - el["from"]) / 2
    X, Y, Z = _rot(r["x"], r["y"], r["z"]) if r else (np.eye(3),) * 3
    Re = Z @ Y @ X; o = np.array(r["origin"]) if r else c
    M = W[:3, :3]; k = np.linalg.norm(M, axis=0); R = (M / k) @ Re; h = h * np.linalg.norm(k[:, None] * Re, axis=0)        # k : grossissement de l'os (yeux…)
    dec = np.array(off) - 8
    c = M @ (Re @ (c - o) + o + dec) + W[:3, 3] - dec
    y = math.asin(max(-1, min(1, -R[2, 0])))
    out = dict(el, **{"from": [round(v, 4) for v in c - h], "to": [round(v, 4) for v in c + h]})
    out["rotation"] = {"origin": [round(v, 4) for v in c], "x": round(math.degrees(math.atan2(R[2, 1], R[2, 2])), 3), "y": round(math.degrees(y), 3), "z": round(math.degrees(math.atan2(R[1, 0], R[0, 0])), 3)}
    return out


def _gui(els):
    """icône d'inventaire : remplit la case, de trois quarts face"""
    P = []
    for e in els:
        r = e["rotation"]; X, Y, Z = _rot(r["x"], r["y"], r["z"]); o = np.array(r["origin"])
        P += [Z @ Y @ X @ (np.array([e[("from", "to")[i >> k & 1]][k] for k in range(3)]) - o) + o - 8 for i in range(8)]
    X, Y, Z = _rot(18, 205, 0); Q = np.array(P) @ (X @ Y @ Z).T; lo, hi = Q.min(0), Q.max(0)
    s = min(15.5 / max(hi[0] - lo[0], hi[1] - lo[1]), 4)
    return {"rotation": [18, 205, 0], "translation": [round(float(-(lo[i] + hi[i]) / 2 * s), 3) for i in range(2)] + [0], "scale": [round(float(s), 4)] * 3}


def _extent(els):
    m = 0.0
    for el in els:
        pts = el["from"] + el["to"] + (el["rotation"]["origin"] if "rotation" in el else [])
        m = max(m, max(abs(v - 8) for v in pts))
        # un cube tourné dépasse ses coins : on compte sa demi-diagonale
        if "rotation" in el:
            c = [(a + b) / 2 for a, b in zip(el["from"], el["to"])]
            r = math.dist(el["from"], el["to"]) / 2
            m = max(m, max(abs(c[i] - 8) + r for i in range(3)))
    return m


# ------------------------------------------------------------------ matrices

def _T(v):
    m = np.eye(4)
    m[:3, 3] = v
    return m


def _S(v):
    return np.diag([v[0], v[1], v[2], 1.0])


def _R(deg):
    """Euler Blockbench (three.js, ordre ZYX) : Rz @ Ry @ Rx"""
    x, y, z = (math.radians(a) for a in deg)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    rx = np.array([[1, 0, 0, 0], [0, cx, -sx, 0], [0, sx, cx, 0], [0, 0, 0, 1]])
    ry = np.array([[cy, 0, sy, 0], [0, 1, 0, 0], [-sy, 0, cy, 0], [0, 0, 0, 1]])
    rz = np.array([[cz, -sz, 0, 0], [sz, cz, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    return rz @ ry @ rx


RY180 = np.diag([-1.0, 1.0, -1.0, 1.0])


def load(path):
    """lit un .bbmodel et ramène ses animations au sens de la version 4.10.

    Depuis le format 5.0, Blockbench enregistre la rotation x, la rotation y et la position x dans l'autre sens
    (js/formats/bbmodel.js). Sans cette correction, tout bouge à l'envers : avant/arrière et gauche/droite."""
    j = json.load(open(path))
    ver = tuple(int(x) for x in str(j.get("meta", {}).get("format_version", "4.10")).split(".")[:2])
    if ver >= (5, 0):
        for an in j.get("animations", []):
            for am in an.get("animators", {}).values():
                for kf in am.get("keyframes", []):
                    for a in {"rotation": "xy", "position": "x"}.get(kf["channel"], ""):
                        for dp in kf["data_points"]:
                            dp[a] = -float(dp.get(a, 0) or 0)
                    if kf.get("interpolation") == "bezier":
                        raise ValueError(f"{path} : courbe de Bézier non gérée")
        j["meta"]["format_version"] = "4.10"
    return j


def _channels(anim, bones):
    """os -> canal -> [(temps, interpolation, (x, y, z))]"""
    by_uuid = {b["uuid"]: i for i, b in enumerate(bones) if b["uuid"]}
    by_name = {b["name"]: i for i, b in enumerate(bones)}
    out = {}
    for uid, an in anim.get("animators", {}).items():
        if an.get("type", "bone") != "bone":
            continue
        bi = by_uuid.get(uid, by_name.get(an.get("name")))
        if bi is None:
            continue
        for kf in an.get("keyframes", []):
            dp = kf["data_points"][0]
            v = tuple(float(dp.get(a, 0) or 0) for a in "xyz")
            if an.get("rotation_global"):
                out.setdefault(bi, {})["global"] = True
            out.setdefault(bi, {}).setdefault(kf["channel"], []).append((float(kf["time"]), kf.get("interpolation", "linear"), v))
    for ch in out.values():
        for lst in ch.values():
            if isinstance(lst, list):
                lst.sort(key=lambda k: k[0])
    return out


def _sample(kfs, t):
    if t <= kfs[0][0]:
        return np.array(kfs[0][2])
    if t >= kfs[-1][0]:
        return np.array(kfs[-1][2])
    i = max(n for n in range(len(kfs)) if kfs[n][0] <= t)
    t1, i1, p1 = kfs[i]
    t2, i2, p2 = kfs[i + 1]
    p1, p2 = np.array(p1), np.array(p2)
    if i1 == "step":
        return p1
    a = (t - t1) / (t2 - t1) if t2 > t1 else 0
    if "catmullrom" in (i1, i2):
        p0 = np.array(kfs[i - 1][2]) if i > 0 else p1
        p3 = np.array(kfs[i + 2][2]) if i + 2 < len(kfs) else p2
        return 0.5 * (2 * p1 + (-p0 + p2) * a + (2 * p0 - 5 * p1 + 4 * p2 - p3) * a * a + (-p0 + 3 * p1 - 3 * p2 + p3) * a ** 3)
    return p1 + (p2 - p1) * a


def _pose(bones, chans, t):
    """matrice monde de chaque os (coordonnées de repos -> coordonnées animées), en pixels"""
    world = [np.eye(4)] * len(bones)
    for i, b in enumerate(bones):
        if i == 0:
            continue
        ch = chans.get(i, {})
        r = np.array(b["rotation"], dtype=float)
        pos = np.zeros(3)
        sc = np.ones(3)
        if "rotation" in ch:
            ar = _sample(ch["rotation"], t)
            r = r + np.array([-ar[0], -ar[1], ar[2]])        # convention Blockbench (Bedrock)
        if "position" in ch:
            ap = _sample(ch["position"], t)
            pos = np.array([-ap[0], ap[1], ap[2]])
        if "scale" in ch:
            sc = _sample(ch["scale"], t)
        o = np.array(b["origin"], dtype=float)
        rot = _R(r)
        if ch.get("global"):            # « rotation globale » : l'os ne suit pas la rotation de ses parents
            p = world[b["parent"]][:3, :3]
            n = np.linalg.norm(p, axis=0)
            if n.min() > 1e-4:
                rot = np.array(rot, dtype=float)
                rot[:3, :3] = np.linalg.inv(p / n) @ rot[:3, :3]
        local = _T(o + pos) @ rot @ _S(sc) @ _T(-o)
        world[i] = world[b["parent"]] @ local
    return world


def convert(path, pid, pack, wj):
    j = load(path)
    a = f"{pack}/assets/zenith"
    tdir = f"{a}/textures/item/pet"
    os.makedirs(tdir, exist_ok=True)
    texmap, glow, uvsize = _textures(j, pid, tdir)
    bones = _bones(j)
    elements = {e["uuid"]: e for e in j["elements"]
                if e.get("type", "cube") == "cube" and e.get("visibility") is not False}
    tex = {k: f"zenith:item/pet/{pid}_{k}" for k in texmap.values()}
    tex["particle"] = tex["0"]

    # 1) modèle entier (première image au repos) : icône
    an0 = next((x for n in ("idle", "fly") for x in j.get("animations", []) if x["name"] == n), None)
    W0 = _pose(bones, _channels(an0, bones) if an0 else {}, 0)
    flat = []
    for bi, b in enumerate(bones):
        if not b["skip"]:
            for u in b["cubes"]:
                el = elements.get(u) and _element(elements[u], texmap, glow, uvsize, (0, 8, 0))
                if el:
                    flat.append(_place(el, W0[bi], (0, 8, 0)))
    models3d.fit_bounds(flat)
    model = {"textures": tex, "elements": flat}
    model["display"] = models3d.block_display(model)
    model["display"]["gui"] = _gui(flat)
    wj(f"{a}/models/item/pet/{pid}.json", model)
    wj(f"{a}/items/pet_{pid}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/pet/{pid}"}})

    # 2) un modèle par os
    parts = []      # (indice de l'os, réduction k)
    for bi, b in enumerate(bones):
        if b["skip"]:
            continue
        o = b["origin"]
        els = [el for u in b["cubes"] if u in elements
               for el in [_element(elements[u], texmap, glow, uvsize, o)] if el]
        if not els:
            continue
        k = max(1.0, _extent(els) / LIMIT)
        if k > 1:
            els = [el for u in b["cubes"] if u in elements
                   for el in [_element(elements[u], texmap, glow, uvsize, o, k)] if el]
        n = len(parts)
        wj(f"{a}/models/item/pet/{pid}/{n}.json", {"textures": tex, "elements": els})
        wj(f"{a}/items/pet/{pid}/{n}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/pet/{pid}/{n}"}})
        parts.append((bi, k))

    def frame(world):
        out = []
        for bi, k in parts:
            o = bones[bi]["origin"]
            m = _S([1 / 16] * 3) @ RY180 @ world[bi] @ _T(o) @ _S([16 * k] * 3) @ RY180
            out += [round(float(v), 4) for v in m[:3, :].flatten()]
        return out

    rest = frame(_pose(bones, {}, 0))
    anims = {"rest": [rest]}
    for an in j.get("animations", []):
        if an["name"] not in ANIMS:
            continue
        chans = _channels(an, bones)
        n = max(1, round(float(an.get("length", 0)) / STEP))
        anims[an["name"]] = [frame(_pose(bones, chans, i * STEP)) for i in range(n)]
    ys = [v for el in flat for v in (el["from"][1], el["to"][1])]
    rig = {"parts": [f"zenith:pet/{pid}/{n}" for n in range(len(parts))], "anims": anims,
           "height": round((max(ys) - min(ys)) / 16, 3) if ys else 1}
    return rig, len(flat), len(parts)


def build(pack, wj):
    if not os.path.isdir(SRC):
        return
    done, rigs = [], {}
    for fn in sorted(os.listdir(SRC)):
        if fn.endswith(".bbmodel"):
            pid = fn[:-8]
            rig, n, p = convert(f"{SRC}/{fn}", pid, pack, wj)
            rigs[pid] = rig
            done.append(f"{pid}({n} cubes, {p} os, {'/'.join(k for k in rig['anims'] if k != 'rest')})")
    os.makedirs(os.path.dirname(RIGS), exist_ok=True)
    with open(RIGS, "w") as f:
        json.dump(rigs, f, separators=(",", ":"))
    print("pets :", ", ".join(done))
    print("rigs :", RIGS, os.path.getsize(RIGS) // 1024, "Ko")
