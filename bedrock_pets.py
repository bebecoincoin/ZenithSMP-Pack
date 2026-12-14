"""Pets et capes pour Bedrock (Geyser).

Bedrock n'affiche pas les ItemDisplay des pets Java. À la place, chaque pet devient une vraie entité
Bedrock (zenith:pet_<id>) : géométrie, texture, animations, tirées du même .bbmodel. L'extension
Geyser ZenithGeyser enregistre ces entités et les montre à la place d'un support invisible côté Java
(un porte-armure que ZenithCosmetics fait suivre le joueur et ne montre qu'aux joueurs Bedrock).

Capes : vraie cape Bedrock (image 64x32), donnée par l'extension quand un joueur Bedrock voit le porteur.

Conversion Blockbench (modèle « free », conventions Bedrock) -> géométrie Bedrock :
  os   : pivot [-x, y, z], rotation [-rx, -ry, rz]
  cube : origin [-to.x, from.y, from.z], size to - from, même règle pour pivot / rotation
  faces up/down : uv au coin opposé, taille négative (comme l'export Blockbench)
Les animations Blockbench sont déjà au format Bedrock : on recopie les clés.

Sorties : fichiers dans le pack Bedrock, et out/zenith_entities.json (lu par l'extension).
"""
import base64
import io
import json
import os

from PIL import Image

import pets3d

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = f"{HERE}/src/pets"
CAPES = f"{HERE}/src/capes"
OUT_JSON = f"{HERE}/out/zenith_entities.json"


def _num(v):
    try:
        return round(float(v), 4)
    except (TypeError, ValueError):
        s = str(v).strip()
        return s if s else 0


def _textures(j):
    """atlas vertical des textures utiles (pas les particules) ; renvoie image, {indice: (décalage y, échelle u, échelle v)}"""
    res_w, res_h = j["resolution"]["width"], j["resolution"]["height"]
    imgs, place = [], {}
    for i, t in enumerate(j["textures"]):
        w, h = t.get("width", res_w), t.get("height", res_h)
        name = t.get("name", "")
        if h > w * 2 or "particle" in name:
            continue
        im = Image.open(io.BytesIO(base64.b64decode(t["source"].split(",", 1)[1]))).convert("RGBA")
        uw, uh = t.get("uv_width", res_w), t.get("uv_height", res_h)
        imgs.append((i, im, uw, uh))
    W = max(im.width for _, im, _, _ in imgs)
    H = sum(im.height for _, im, _, _ in imgs)
    atlas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    y = 0
    for i, im, uw, uh in imgs:
        atlas.alpha_composite(im, (0, y))
        place[i] = (y, im.width / uw, im.height / uh)
        y += im.height
    return atlas, place


def _cube(e, place):
    f = [min(e["from"][k], e["to"][k]) for k in range(3)]
    t = [max(e["from"][k], e["to"][k]) for k in range(3)]
    c = {"origin": [round(-t[0], 4), round(f[1], 4), round(f[2], 4)],
         "size": [round(t[k] - f[k], 4) for k in range(3)]}
    if e.get("inflate"):
        c["inflate"] = e["inflate"]
    r = e.get("rotation") or [0, 0, 0]
    if any(r):
        o = e.get("origin", [0, 0, 0])
        c["pivot"] = [-o[0], o[1], o[2]]
        c["rotation"] = [-r[0], -r[1], r[2]]
    uv = {}
    for name, fd in e.get("faces", {}).items():
        ti = fd.get("texture")
        if ti is None or ti not in place:
            continue
        y0, su, sv = place[ti]
        u0, v0, u1, v1 = fd["uv"]
        if u0 == u1 or v0 == v1:
            continue
        u0, u1 = u0 * su, u1 * su
        v0, v1 = v0 * sv + y0, v1 * sv + y0
        if name in ("up", "down"):
            face = {"uv": [round(u1, 4), round(v1, 4)], "uv_size": [round(u0 - u1, 4), round(v0 - v1, 4)]}
        else:
            face = {"uv": [round(u0, 4), round(v0, 4)], "uv_size": [round(u1 - u0, 4), round(v1 - v0, 4)]}
        if fd.get("rotation"):
            face["uv_rotation"] = fd["rotation"]
        uv[name] = face
    if not uv:
        return None
    c["uv"] = uv
    return c


def convert(path, pid, B):
    j = pets3d.load(path)
    atlas, place = _textures(j)
    os.makedirs(f"{B}/textures/zenith/pets", exist_ok=True)
    atlas.save(f"{B}/textures/zenith/pets/{pid}.png")

    bones = pets3d._bones(j)
    elements = {e["uuid"]: e for e in j["elements"]
                if e.get("type", "cube") == "cube" and e.get("visibility") is not False}
    names, used = {}, set()
    for i, b in enumerate(bones):
        if i == 0 or b["skip"]:
            continue
        n = "".join(ch if ch.isalnum() or ch == "_" else "_" for ch in b["name"]) or "bone"
        base, k = n, 1
        while n in used:
            k += 1
            n = f"{base}_{k}"
        used.add(n)
        names[i] = n
    geo_bones, ncubes = [], 0
    for i, b in enumerate(bones):
        if i not in names:
            continue
        o, r = b["origin"], b["rotation"] or [0, 0, 0]
        gb = {"name": names[i], "pivot": [-o[0], o[1], o[2]]}
        if b["parent"] in names:
            gb["parent"] = names[b["parent"]]
        if any(r):
            gb["rotation"] = [-r[0], -r[1], r[2]]
        cubes = [c for u in b["cubes"] if u in elements for c in [_cube(elements[u], place)] if c]
        if cubes:
            gb["cubes"] = cubes
            ncubes += len(cubes)
        geo_bones.append(gb)

    gid = f"geometry.zenith_pet_{pid}"
    os.makedirs(f"{B}/models/entity", exist_ok=True)
    pets3d_json(f"{B}/models/entity/zenith_pet_{pid}.geo.json", {
        "format_version": "1.21.0",
        "minecraft:geometry": [{"description": {
            "identifier": gid, "texture_width": atlas.width, "texture_height": atlas.height,
            "visible_bounds_width": 4, "visible_bounds_height": 4, "visible_bounds_offset": [0, 1, 0]},
            "bones": geo_bones}]})

    # animations
    by_uuid = {b["uuid"]: i for i, b in enumerate(bones) if b["uuid"]}
    by_name = {b["name"]: i for i, b in enumerate(bones)}
    anims = {}
    for an in j.get("animations", []):
        out_bones = {}
        for uid, am in an.get("animators", {}).items():
            if am.get("type", "bone") != "bone":
                continue
            bi = by_uuid.get(uid, by_name.get(am.get("name")))
            if bi not in names:
                continue
            for kf in am.get("keyframes", []):
                ch = kf["channel"]
                if ch not in ("rotation", "position", "scale"):
                    continue
                dp = kf["data_points"][0]
                v = [_num(dp.get(a, 0)) for a in "xyz"]
                val = {"post": v, "lerp_mode": "catmullrom"} if kf.get("interpolation") == "catmullrom" else v
                if am.get("rotation_global"):
                    out_bones.setdefault(names[bi], {})["relative_to"] = {"rotation": "entity"}
                out_bones.setdefault(names[bi], {}).setdefault(ch, {})[f"{float(kf['time']):.4f}"] = val
        loop = an.get("loop", "once")
        anims[f"animation.zenith_pet_{pid}.{an['name']}"] = {
            "loop": True if loop == "loop" else ("hold_on_last_frame" if loop == "hold" else False),
            "animation_length": round(float(an.get("length", 0) or 0), 4),
            "bones": out_bones}
    os.makedirs(f"{B}/animations", exist_ok=True)
    pets3d_json(f"{B}/animations/zenith_pet_{pid}.animation.json", {"format_version": "1.8.0", "animations": anims})
    return [a.split(".")[-1] for a in anims], ncubes, len(geo_bones)


def pets3d_json(p, data):
    with open(p, "w") as f:
        json.dump(data, f, separators=(",", ":"))


def build(B, pet_defs):
    """pet_defs : {id: {"idle": "idle", "move": "walk"}} ; écrit entités clientes + out/zenith_entities.json"""
    if not os.path.isdir(SRC):
        return
    out = {"pets": {}, "capes": {}}
    os.makedirs(f"{B}/entity", exist_ok=True)
    done = []
    for fn in sorted(os.listdir(SRC)):
        if not fn.endswith(".bbmodel"):
            continue
        pid = fn[:-8]
        names, ncubes, nb = convert(f"{SRC}/{fn}", pid, B)
        d = pet_defs.get(pid, {})
        idle = d.get("idle", "idle") if d.get("idle", "idle") in names else ("idle" if "idle" in names else None)
        move = d.get("move", "walk") if d.get("move", "walk") in names else idle
        animations, animate = {}, []
        if idle:
            animations["idle"] = f"animation.zenith_pet_{pid}.{idle}"
        if move and move != idle:
            animations["move"] = f"animation.zenith_pet_{pid}.{move}"
            animate = [{"idle": "query.ground_speed < 0.3"}, {"move": "query.ground_speed >= 0.3"}]
            if "run" in names:
                animations["run"] = f"animation.zenith_pet_{pid}.run"
                animate[1:] = [{"move": "query.ground_speed >= 0.3 && query.ground_speed < 5.0"}, {"run": "query.ground_speed >= 5.0"}]
        elif idle:
            animate = ["idle"]
        ident = f"zenith:pet_{pid}"
        desc = {"identifier": ident,
                "materials": {"default": "entity_alphatest"},
                "textures": {"default": f"textures/zenith/pets/{pid}"},
                "geometry": {"default": f"geometry.zenith_pet_{pid}"},
                "render_controllers": ["controller.render.default"],
                "spawn_egg": {"base_color": "#C77DFF", "overlay_color": "#22B8B8"}}
        if animations:
            desc["animations"] = animations
            desc["scripts"] = {"animate": animate}
        pets3d_json(f"{B}/entity/zenith_pet_{pid}.entity.json",
                    {"format_version": "1.10.0", "minecraft:client_entity": {"description": desc}})
        out["pets"][pid] = ident
        done.append(f"{pid}({nb} os, {ncubes} cubes, {idle}/{move})")

    # capes : image Java (64x32 ou multiple) -> 64x32 RGBA brut pour Bedrock
    if os.path.isdir(CAPES):
        for fn in sorted(os.listdir(CAPES)):
            if fn.endswith(".png"):
                im = Image.open(f"{CAPES}/{fn}").convert("RGBA")
                if im.size != (64, 32):
                    im = im.resize((64, 32), Image.NEAREST)
                out["capes"][fn[:-4]] = base64.b64encode(im.tobytes()).decode()
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    # même chose en .properties pour l'extension Geyser (pas de bibliothèque JSON sûre côté Geyser)
    with open(OUT_JSON.replace(".json", ".properties"), "w") as f:
        for k, v in out["pets"].items():
            f.write(f"pet.{k}={v}\n")
        for k, v in out["capes"].items():
            f.write(f"cape.{k}={v}\n")
        import croupiers
        for k, mk in croupiers.SKINS.items():
            f.write(f"skin.{k}={base64.b64encode(mk().tobytes()).decode()}\n")
    print("bedrock pets :", ", ".join(done), "| capes :", ", ".join(out["capes"]))
