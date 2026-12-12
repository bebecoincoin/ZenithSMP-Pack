"""Boss (ZenithBoss) : modèles Blockbench -> un modèle Java par os + animations précalculées.

    python3 boss3d.py            pack Java + Bedrock déjà construits, puis le zip

Source : src/boss/<id>.bbmodel (achetés, pas sur GitHub). Même principe que pets3d.py, avec en plus :
- textures d'effets animées (bandes verticales) -> .mcmeta ; Bedrock garde une seule image ;
- os d'effets cachés hors des attaques (le « partvis » de MythicMobs) ;
- place de l'os « damage » au moment des coups (images-clés « timeline ») ;
- sortie binaire out/boss_rigs.bin (gzip), copiée dans ZenithBoss avec boss_rigs.json.
"""
import base64
import gzip
import io
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image

import pets3d as P

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = f"{HERE}/src/boss"
OUT = f"{HERE}/out"
PLUGIN = os.path.expanduser("~/projects/ZenithBoss/src/main/resources")
MAIN = "moldar"
# effets cachés : toujours dans ces animations, et avant ce tick dans les autres (délais de MythicMobs)
FX = ("hands_main", "soul_ring", "edge_vfx_main", "cut_vfx_main", "sword_death")
HIDDEN = {"rest": 1e9, "idle": 1e9, "walk": 1e9, "aura": 1e9, "attack": 15, "spin_combo": 2, "swing_combo": 10, "spirit_attack": 10,
          "spirit_prison": 10, "spirit_shoot": 5, "spirit_summon": 5, "leg_attack": 1e9, "spawn": 1, "death": 2}
SLOW = ("rest", "idle", "walk", "aura")     # 10 images par seconde ; les autres (attaques) : 20
LEGS = 1.6                                  # marche : foulée agrandie (celle d'origine est minuscule pour un boss qui avance)
TINY = 0.001        # jamais 0 : une matrice nulle ne se décompose pas


def step(name):
    return 0.1 if name in SLOW else 0.05


def source(pid):
    """modèle, avec les jambes de la marche qui vont plus loin"""
    j = json.load(open(f"{SRC}/{pid}.bbmodel"))
    for an in j.get("animations", []):
        if an["name"] != "walk":
            continue
        for am in an["animators"].values():
            if am.get("name") not in ("left_leg", "right_leg"):
                continue
            ks = [k for k in am["keyframes"] if k["channel"] == "rotation"]
            xs = [float(k["data_points"][0]["x"]) for k in ks]
            mid = (min(xs) + max(xs)) / 2
            for k, x in zip(ks, xs):
                k["data_points"][0]["x"] = mid + (x - mid) * LEGS
    return j


def textures(j, pid, tdir):
    res = j["resolution"]
    texmap, glow, uvsize = {}, set(), {}
    for i, t in enumerate(j["textures"]):
        w, h = t.get("width", res["width"]), t.get("height", res["height"])
        key = str(len(texmap))
        im = Image.open(io.BytesIO(base64.b64decode(t["source"].split(",", 1)[1]))).convert("RGBA")
        fn = f"{tdir}/{pid}_{key}.png"
        im.save(fn)
        if h > w and h % w == 0:
            json.dump({"animation": {"frametime": max(1, int(t.get("frame_time") or 1)), "interpolate": False}}, open(fn + ".mcmeta", "w"))
        texmap[i] = key
        uvsize[i] = (t.get("uv_width") or res["width"], t.get("uv_height") or res["height"])
        if t.get("name", "").replace(".png", "").endswith("_e"):
            glow.add(i)
    return texmap, glow, uvsize


def under(bones, names):
    out = set()
    for i, b in enumerate(bones):
        if b["name"] in names or b["parent"] in out:
            out.add(i)
    return out


def convert(pid, pack, wj):
    j = source(pid)
    a = f"{pack}/assets/zenith"
    tdir = f"{a}/textures/item/boss"
    os.makedirs(tdir, exist_ok=True)
    texmap, glow, uvsize = textures(j, pid, tdir)
    bones = P._bones(j)
    fx = under(bones, FX)
    els = {e["uuid"]: e for e in j["elements"] if e.get("type", "cube") == "cube"}   # effets masqués dans l'éditeur : gardés
    tex = {k: f"zenith:item/boss/{pid}_{k}" for k in texmap.values()}
    tex["particle"] = tex["0"]
    parts = []
    for bi, b in enumerate(bones):
        if b["skip"] or b["name"] == "damage":
            continue
        mk = lambda k: [el for u in b["cubes"] if u in els for el in [P._element(els[u], texmap, glow, uvsize, b["origin"], k)] if el]
        e = mk(1.0)
        if not e:
            continue
        k = max(1.0, P._extent(e) / P.LIMIT)
        if k > 1:
            e = mk(k)
        n = len(parts)
        wj(f"{a}/models/item/boss/{pid}/{n}.json", {"textures": tex, "elements": e})
        wj(f"{a}/items/boss/{pid}/{n}.json", {"model": {"type": "minecraft:model", "model": f"zenith:item/boss/{pid}/{n}"}})
        parts.append((bi, k))

    def frame(world, name, tick):
        out = []
        for bi, k in parts:
            o = bones[bi]["origin"]
            hide = bi in fx and tick < HIDDEN.get(name, 0)
            m = P._S([1 / 16] * 3) @ P.RY180 @ world[bi] @ P._T(o) @ P._S([16 * k * (TINY if hide else 1)] * 3) @ P.RY180
            # un os réduit à zéro par l'animation : taille minuscule à la place
            for c in range(3):
                if np.linalg.norm(m[:3, c]) < 1e-4:
                    m[c, c] += TINY
            out += [float(v) for v in m[:3, :].flatten()]
        return out

    anims, hits = {"rest": [frame(P._pose(bones, {}, 0), "rest", 0)]}, {}
    dmg = next((i for i, b in enumerate(bones) if b["name"] == "damage"), None)
    for an in j.get("animations", []):
        ch = P._channels(an, bones)
        st = step(an["name"])
        n = max(1, round(float(an["length"]) / st))
        anims[an["name"]] = [frame(P._pose(bones, ch, i * st), an["name"], i * st * 20) for i in range(n)]
        for am in an["animators"].values():
            for kf in am.get("keyframes", []):
                if kf["channel"] == "timeline" and dmg is not None:
                    t = float(kf["time"])
                    v = P.RY180 @ P._pose(bones, ch, t)[dmg] @ np.array([*bones[dmg]["origin"], 1.0]) / 16
                    hits.setdefault(an["name"], []).append([round(t * 20), *(round(float(x), 2) for x in v[:3])])
    return {"parts": len(parts), "anims": anims, "hits": hits}


def bedrock(pid, B):
    """entité Bedrock zenith:pet_boss_<id> ; le boss a un contrôleur piloté par la propriété zenith:anim"""
    import bedrock_pets as BP
    j = source(pid)
    for t in j["textures"]:             # effets animés : une seule image (Bedrock n'anime pas ces textures)
        w, h = t["width"], t["height"]
        if h > w and h % w == 0:
            im = Image.open(io.BytesIO(base64.b64decode(t["source"].split(",", 1)[1]))).convert("RGBA")
            n = h // w
            best = max(range(n), key=lambda i: sum(im.crop((0, i * w, w, i * w + w)).split()[3].histogram()[128:]))
            buf = io.BytesIO()
            im.crop((0, best * w, w, best * w + w)).save(buf, "PNG")
            t.update(source="data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(), height=w)
    for e in j["elements"]:
        e["visibility"] = True
    tmp = f"{OUT}/_boss.bbmodel"
    json.dump(j, open(tmp, "w"))
    bid = f"boss_{pid}"
    names, nc, nb = BP.convert(tmp, bid, B)
    os.remove(tmp)
    gp = f"{B}/models/entity/zenith_pet_{bid}.geo.json"
    g = json.load(open(gp))
    size = 16 if pid == MAIN else 6
    g["minecraft:geometry"][0]["description"].update(visible_bounds_width=size, visible_bounds_height=size, visible_bounds_offset=[0, size / 4, 0])
    g["minecraft:geometry"][0]["bones"] = [b for b in g["minecraft:geometry"][0]["bones"] if b["name"] != "damage"]
    BP.pets3d_json(gp, g)
    ap = f"{B}/animations/zenith_pet_{bid}.animation.json"
    A = json.load(open(ap))
    for k, an in A["animations"].items():
        an["bones"].pop("damage", None)
        until = HIDDEN.get(k.split(".")[-1], 0) if pid == MAIN else 0
        if until > 1000:
            for f in FX:
                an["bones"][f] = {"scale": 0}
        elif until > 2:
            t = until / 20
            for f in FX:
                ch = an["bones"].setdefault(f, {})
                old = ch.get("scale")
                if not isinstance(old, dict):
                    old = {"0.0": old if old is not None else [1, 1, 1]}
                later = {x: v for x, v in old.items() if float(x) > t}
                before = [v for x, v in sorted(old.items(), key=lambda z: float(z[0])) if float(x) <= t]
                cur = before[-1] if before else next(iter(old.values()))
                cur = cur["post"] if isinstance(cur, dict) else cur
                ch["scale"] = {"0.0": [0, 0, 0], f"{t - .01:.4f}": [0, 0, 0], f"{t:.4f}": cur, **later}
        if pid == MAIN and k.endswith(".walk"):
            an["anim_time_update"] = "query.anim_time + query.delta_time * 1.9"
        if pid != MAIN:
            an["loop"] = "hold_on_last_frame" if pid == "moldar_dust_vfx" else True
    BP.pets3d_json(ap, A)
    desc = {"identifier": f"zenith:pet_{bid}", "materials": {"default": "entity_alphatest"},
            "textures": {"default": f"textures/zenith/pets/{bid}"}, "geometry": {"default": f"geometry.zenith_pet_{bid}"},
            "render_controllers": ["controller.render.default"], "spawn_egg": {"base_color": "#55FFFF", "overlay_color": "#103040"}}
    if pid == MAIN:
        order = anim_order(names)
        cid = f"controller.animation.zenith_{bid}"
        q = "q.property('zenith:anim')"
        states = {n: {"animations": [n], "blend_transition": 0.1,
                      "transitions": [{m: f"{q} == {i}"} for i, m in enumerate(order) if m != n]} for n in order}
        os.makedirs(f"{B}/animation_controllers", exist_ok=True)
        BP.pets3d_json(f"{B}/animation_controllers/zenith_{bid}.json",
                       {"format_version": "1.10.0", "animation_controllers": {cid: {"initial_state": "idle", "states": states}}})
        desc["animations"] = {n: f"animation.zenith_pet_{bid}.{n}" for n in order} | {"ctrl": cid}
        desc["scripts"] = {"animate": ["ctrl"]}
    else:
        desc["animations"] = {"a": f"animation.zenith_pet_{bid}.{names[0]}"}
        desc["scripts"] = {"animate": ["a"]}
    BP.pets3d_json(f"{B}/entity/zenith_pet_{bid}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": desc}})
    return f"{bid}({nb} os, {nc} cubes)"


def anim_order(names):
    return ["idle", "walk"] + sorted(n for n in names if n not in ("idle", "walk", "rest"))


def ids():
    return sorted(f[:-8] for f in os.listdir(SRC) if f.endswith(".bbmodel")) if os.path.isdir(SRC) else []


def java(pack, wj):
    head, blob = {}, []
    off = 0
    for pid in ids():
        r = convert(pid, pack, wj)
        h = head[pid] = {"parts": r["parts"], "hits": r["hits"], "anims": {}}
        for n, fr in r["anims"].items():
            arr = np.array(fr, dtype=">f4")
            assert np.isfinite(arr).all(), (pid, n)
            h["anims"][n] = [off, len(fr), round(step(n) * 20)]
            blob.append(arr.tobytes())
            off += arr.size
        print(pid, r["parts"], "os", {k: len(v) for k, v in r["anims"].items()}, r["hits"])
    head[MAIN]["bedrock"] = anim_order([n for n in head[MAIN]["anims"]])
    open(f"{OUT}/boss_rigs.bin", "wb").write(gzip.compress(b"".join(blob), 9, mtime=0))
    json.dump(head, open(f"{OUT}/boss_rigs.json", "w"))
    print("rigs", os.path.getsize(f"{OUT}/boss_rigs.bin") // 1024, "Ko")


def add_entities():
    """ajoute les entités du boss à la liste lue par l'extension Geyser (après bedrock_pets.build)"""
    p = f"{OUT}/zenith_entities.properties"
    s = [l for l in open(p).read().splitlines() if not l.startswith("pet.boss_")]
    s += [f"pet.boss_{pid}=zenith:pet_boss_{pid}" for pid in ids()]
    open(p, "w").write("\n".join(s) + "\n")


if __name__ == "__main__":
    sys.argv[1:] = ["-", "-"]
    import build
    B = os.path.join(build.OUT, "ZenithPack-bedrock")
    java(build.PACK, build.wj)
    print("bedrock :", ", ".join(bedrock(p, B) for p in ids()))
    import bedrock_update  # noqa: F401  (refait les pets, la version et le .mcpack)
    add_entities()
    build.zip_pack()
    for d in (PLUGIN,):
        os.makedirs(d, exist_ok=True)
        for f in ("boss_rigs.bin", "boss_rigs.json"):
            shutil.copyfile(f"{OUT}/{f}", f"{d}/{f}")
    shutil.copyfile(f"{OUT}/zenith_entities.properties", os.path.expanduser("~/projects/ZenithGeyser/src/main/resources/zenith_entities.properties"))
