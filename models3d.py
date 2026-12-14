"""Modèles 3D en jeu de ZenithSMP : box (socle, couvercle, décor), clés et meubles.

Les formes sont décrites avec la classe Model de ZenithModels/generate.py (repère centré, Y en haut,
1 unité = 1/16 de bloc), puis converties au format des modèles Java (0..16, rotations libres x/y/z
acceptées depuis 26.x). Utilisé par build.py.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.expanduser("~/projects/ZenithModels"))
import generate as g  # noqa: E402

T = g.TILE          # 32 px par tuile
UVT = g.UVT         # 16 unités UV par tuile, atlas 64x64 unités

# éléments qui brillent dans le noir
GLOW_NAMES = ("lumière", "rayon", "étincelle", "flamme", "étoile", "lueur", "braise")


# ============================================================ conversion vers le format Java

def to_java(model, tex_id, keep=None, shift=(8.0, 0.0, 8.0), display=None):
    """Model -> dict de modèle Java. keep(el) -> bool filtre les éléments."""
    els = []
    for e in model.elements:
        if keep and not keep(e):
            continue
        frm = [e["from"][i] + shift[i] for i in range(3)]
        to = [e["to"][i] + shift[i] for i in range(3)]
        faces = {}
        for f, fd in e["faces"].items():
            u0, v0, u1, v1 = fd["uv"]
            k = 16.0 / g.RES
            face = {"uv": [round(u0 * k, 4), round(v0 * k, 4), round(u1 * k, 4), round(v1 * k, 4)], "texture": "#0"}
            if fd.get("rotation"):
                face["rotation"] = fd["rotation"]
            faces[f] = face
        if not faces:
            continue
        j = {"from": [round(v, 4) for v in frm], "to": [round(v, 4) for v in to], "faces": faces}
        rx, ry, rz = e.get("rotation", [0, 0, 0])
        if rx or ry or rz:
            o = [e["origin"][i] + shift[i] for i in range(3)]
            j["rotation"] = {"origin": [round(v, 4) for v in o], "x": rx, "y": ry, "z": rz}
        if any(n in e["name"] for n in GLOW_NAMES):
            j["light_emission"] = 15
        els.append(j)
    fit_bounds(els)
    m = {"textures": {"0": tex_id, "particle": tex_id}, "elements": els}
    if display:
        m["display"] = display
    return m


def fit_bounds(els, lo=-16.0, hi=32.0):
    """Les coordonnées Java doivent rester dans [-16, 32] : sinon on réduit autour de (8, 0, 8)."""
    pts = [v for e in els for k in ("from", "to") for v in e[k]]
    if not pts or (min(pts) >= lo and max(pts) <= hi):
        return
    c = (8.0, 0.0, 8.0)
    s = 1.0
    for e in els:
        for k in ("from", "to"):
            for i, v in enumerate(e[k]):
                d = v - c[i]
                if d > 0 and c[i] + d * s > hi:
                    s = min(s, (hi - c[i]) / d)
                if d < 0 and c[i] + d * s < lo:
                    s = min(s, (lo - c[i]) / d)
    s *= 0.999

    def sc(p):
        return [round(c[i] + (p[i] - c[i]) * s, 4) for i in range(3)]

    for e in els:
        e["from"], e["to"] = sc(e["from"]), sc(e["to"])
        if "rotation" in e:
            e["rotation"]["origin"] = sc(e["rotation"]["origin"])


def bounds(model_json):
    els = model_json["elements"]
    lo = [min(min(e["from"][i], e["to"][i]) for e in els) for i in range(3)]
    hi = [max(max(e["from"][i], e["to"][i]) for e in els) for i in range(3)]
    return lo, hi


def block_display(model_json, gui_scale=0.62):
    """Affichage façon bloc (inventaire en 3/4, petit au sol), adapté à la taille du modèle."""
    lo, hi = bounds(model_json)
    size = max(hi[i] - lo[i] for i in range(3))
    k = 16.0 / max(16.0, size)
    cy = (lo[1] + hi[1]) / 2
    ty = round((8 - cy) * gui_scale * k, 3)
    return {
        "gui": {"rotation": [30, 225, 0], "translation": [0, ty, 0], "scale": [gui_scale * k] * 3},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.25 * k] * 3},
        "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.5 * k] * 3},
        "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375 * k] * 3},
        "thirdperson_lefthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375 * k] * 3},
        "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 0, 0], "scale": [0.4 * k] * 3},
        "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0], "scale": [0.4 * k] * 3},
        "head": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.8 * k] * 3},
    }


KEY_DISPLAY = {
    "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4, 0.5], "scale": [0.85, 0.85, 0.85]},
    "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 4, 0.5], "scale": [0.85, 0.85, 0.85]},
    "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    "gui": {"rotation": [20, -35, -40], "translation": [0, 0, 0], "scale": [0.95, 0.95, 0.95]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
    "fixed": {"rotation": [0, 180, -45], "translation": [0, 0, 0], "scale": [1, 1, 1]},
    "head": {"rotation": [0, 0, 0], "translation": [0, 10, 0], "scale": [1, 1, 1]},
}


# ============================================================ box

LID = ("couvercle", "bord couvercle", "bombé", "loquet", "coin couvercle")
# ce qui sort de la box pendant l'ouverture (caché quand elle est fermée)
INNER = ("lumière", "rayon", "bulletin", "étincelle", "carte", "diamant", "pointe", "orbe", "Z ",
         "couronne", "rubis", "étoile", "piece", "pile", "tas")
BOX_HINGE = (0.0, 9.0, 6.0)   # charnière du couvercle (repère centré), cf. generate.build_box


def is_lid(e):
    return e["name"] in LID or e["name"].startswith("couvercle")


def is_inner(e):
    return not is_lid(e) and any(e["name"].startswith(n) for n in INNER)


def crates():
    """id -> (texture PNG, {part: modèle Java}, thème) pour les 6 box (modèles crates2), couvercle fermé."""
    import crates2
    import crates_mcmobs as MC
    out = {}
    if MC.available():   # modèles achetés (src/achats) ; sinon les box maison
        for name in crates2.THEMES:
            tex, parts, hinge = MC.crate(name)
            parts[""]["display"] = block_display(parts[""], 0.55)
            for k in ("_base", "_lid", "_inner"):
                parts[k]["display"] = parts[""]["display"]
            c = dict(g.BOXES[name], accent=crates2.THEMES[name]["acc"], gem=crates2.THEMES[name]["gem"], hinge=hinge)
            out[name] = (tex, parts, c)
        import nouvelan3d   # box du Nouvel An, faite maison
        tex, parts, hinge = nouvelan3d.crate()
        parts[""]["display"] = block_display(parts[""], 0.55)
        for k in ("_base", "_lid", "_inner"):
            parts[k]["display"] = parts[""]["display"]
        out["nouvelan"] = (tex, parts, dict(g.BOXES["zenith"], accent="#F7C957", gem="#C4233B", hinge=hinge))
        return out
    for name, (tex, m, (hy, hz)) in crates2.all_crates().items():
        tid = f"zenith:item/crate/{name}"
        base = to_java(m, tid, lambda e: not is_lid(e) and not is_inner(e))
        lid = to_java(m, tid, is_lid)
        inner = to_java(m, tid, is_inner)
        full = to_java(m, tid, lambda e: not is_inner(e))
        full["display"] = block_display(full, 0.55)
        for p in (base, lid, inner):
            p["display"] = full["display"]
        c = dict(g.BOXES[name], accent=crates2.THEMES[name]["acc"], gem=crates2.THEMES[name]["gem"])
        c["hinge"] = (0.0, hy, hz)
        out[name] = (tex, {"": full, "_base": base, "_lid": lid, "_inner": inner}, c)
    return out


def key_model(name, c):
    """Clé 3D assortie à sa box v5 (même atlas que crates2). Debout en Y, à plat en X/Y."""
    import crates2 as C2
    m = g.Model("key_" + name)
    FR, FD, GEM, GLO, ACC, HORN, BONE, SK, GOLD, FIRE = C2.FRAME, C2.FRAME_D, C2.GEM, C2.GLOW, C2.ACC, C2.HORN, C2.BONE, C2.SKULL, C2.GOLD, C2.FIRE
    cy = 12.0
    # tête : anneau en losange + gemme (toutes les clés)
    for i in range(4):
        a = i * 90 + 45
        r = 2.6
        m.center_cube("anneau", (math.cos(math.radians(a)) * r, cy + math.sin(math.radians(a)) * r, 0), (4.6, 1.5, 1.4), FR, "clé",
                      rotation=(0, 0, a + 90))
    m.center_cube("gemme", (0, cy, 0), (2.2, 2.2, 1.8), GEM, "clé", rotation=(0, 0, 45))
    m.center_cube("lueur gemme", (0, cy, 0), (1.0, 1.0, 2.2), GLO, "clé", rotation=(0, 0, 45))
    # décor de la tête selon le thème
    if name in ("zenith", "spawner", "vote"):
        m.center_cube("crâne", (0, cy + 4.4, 0), (3.0, 2.6, 2.0), {"north": SK, "south": SK, "all": BONE}, "clé")
        if name != "vote":
            for sd in (-1, 1):
                m.center_cube("corne", (sd * 2.0, cy + 5.6, 0), (1.0, 1.0, 1.0), HORN, "clé", rotation=(0, 0, -sd * 20))
                m.center_cube("corne", (sd * 2.6, cy + 6.5, 0), (0.8, 0.8, 0.8), HORN, "clé", rotation=(0, 0, -sd * 35))
    elif name == "epic":
        for sd in (-1, 1):
            m.center_cube("corne", (sd * 3.6, cy + 2.0, 0), (1.0, 1.0, 1.0), HORN, "clé", rotation=(0, 0, -sd * 25))
            m.center_cube("corne", (sd * 4.0, cy + 3.0, 0), (0.8, 0.8, 0.8), HORN, "clé", rotation=(0, 0, -sd * 40))
    elif name == "rare":
        for k, (dx, dy, h) in enumerate(((-2.4, 4.0, 2.4), (0, 4.6, 3.2), (2.4, 4.0, 2.4))):
            m.center_cube("flamme", (dx, cy + dy, 0), (1.2, h, 1.0), FIRE if k != 1 else ACC, "clé", rotation=(0, 0, -dx * 6))
    elif name == "quete":
        for dx in (-1.6, 0, 1.6):
            m.center_cube("pic", (dx, cy + 4.2 + (0.6 if dx == 0 else 0), 0), (0.8, 2.0 + (1.0 if dx == 0 else 0), 0.8), HORN, "clé")
    # collier, tige, dents
    m.center_cube("collier", (0, 8.2, 0), (2.8, 1.0, 1.8), GOLD if name in ("zenith", "epic") else ACC, "clé")
    m.center_cube("tige", (0, 4.4, 0), (1.2, 7.0, 1.2), FR, "clé")
    m.center_cube("bout", (0, 0.9, 0), (1.6, 0.8, 1.6), FD, "clé")
    m.center_cube("dent", (1.4, 2.0, 0), (1.8, 1.0, 1.0), FR, "clé")
    m.center_cube("dent", (1.1, 3.8, 0), (1.2, 1.0, 1.0), FR, "clé")
    m.center_cube("dent", (1.6, 5.4, 0), (2.2, 0.9, 1.0), ACC, "clé")
    return to_java(m, f"zenith:item/crate/{name}", shift=(8.0, 1.5, 8.0), display=KEY_DISPLAY)


# ============================================================ textures des meubles

def hexc(h, a=255):
    return g.hexc(h, a)


def meat_end(rnd):
    """Tranche de jambon : rose, couche de gras, os au centre."""
    img = g.new_tile(hexc("C8605A"))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 31, 31], outline=hexc("8A3424"), width=3)
    d.rectangle([3, 3, 28, 28], outline=hexc("F0D8C8"), width=2)
    d.rectangle([13, 13, 18, 18], fill=hexc("F4F0E4"))
    g.noise(img, rnd, 0.06, 0.5)
    return img


def tile(base, rnd, amount=0.07):
    img = g.new_tile(base)
    g.noise(img, rnd, amount, 0.6)
    return img


def fire(rnd, low="C8341A", high="FFB23A"):
    """feu opaque (pas de transparence : un item de bloc coupe les pixels à moitié transparents)"""
    img = g.new_tile(hexc(low))
    px = img.load()
    lo, hi = hexc(low), hexc(high)
    for y in range(g.TILE):
        for x in range(g.TILE):
            t = min(1, max(0, (1 - y / (g.TILE - 1)) * 0.7 + rnd.uniform(-0.15, 0.35)))
            px[x, y] = tuple(int(lo[i] + (hi[i] - lo[i]) * t) for i in range(3)) + (255,)
    return img


def glass(c, rnd, alpha=150):
    img = g.new_tile(hexc(c, alpha))
    d = ImageDraw.Draw(img)
    d.line([(6, 2), (6, 29)], fill=(255, 255, 255, 120), width=3)
    d.line([(11, 4), (11, 14)], fill=(255, 255, 255, 80), width=1)
    d.rectangle([0, 0, 31, 31], outline=g.shade(hexc(c, 220), 0.6))
    return img


def liquid(c, rnd):
    img = tile(hexc(c, 215), rnd, 0.05)
    ImageDraw.Draw(img).line([(0, 3), (31, 3)], fill=g.shade(hexc(c), 1.4), width=2)
    return img


def label(bg, fg, rnd):
    img = tile(hexc(bg), rnd, 0.04)
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, 29, 29], outline=hexc(fg), width=2)
    for y in (11, 16, 21):
        d.line([(8, y), (24, y)], fill=hexc(fg), width=2)
    return img


def cloth(c, rnd):
    img = tile(hexc(c), rnd, 0.06)
    d = ImageDraw.Draw(img)
    for i in range(0, 32, 4):
        d.line([(i, 0), (i, 31)], fill=g.shade(hexc(c), 0.9))
        d.line([(0, i), (31, i)], fill=g.shade(hexc(c), 1.06))
    return img


def hay(rnd):
    img = tile(hexc("C9A63A"), rnd, 0.05)
    d = ImageDraw.Draw(img)
    for _ in range(70):
        x, y = rnd.randint(0, 31), rnd.randint(0, 31)
        col = rnd.choice([hexc("E8CB5C"), hexc("A8842A"), hexc("D9B84A"), hexc("8E6E1E")])
        d.line([(x, y), (x + rnd.randint(-2, 2), y + rnd.randint(3, 7))], fill=col)
    d.line([(0, 10), (31, 10)], fill=hexc("7A1E1E"), width=2)
    d.line([(0, 22), (31, 22)], fill=hexc("7A1E1E"), width=2)
    return img


def hay_loose(rnd):
    img = hay(rnd)
    ImageDraw.Draw(img).rectangle([0, 9, 31, 11], fill=hexc("C9A63A"))
    ImageDraw.Draw(img).rectangle([0, 21, 31, 23], fill=hexc("C9A63A"))
    return img


def book(c, rnd):
    img = tile(hexc(c), rnd, 0.05)
    d = ImageDraw.Draw(img)
    for y in (5, 26):
        d.line([(0, y), (31, y)], fill=hexc("E6C35C"), width=2)
    d.rectangle([10, 11, 21, 20], outline=hexc("E6C35C"))
    return img


def pages(rnd):
    img = tile(hexc("EFE4C8"), rnd, 0.03)
    d = ImageDraw.Draw(img)
    for y in range(3, 32, 3):
        d.line([(0, y), (31, y)], fill=hexc("D8CBA8"))
    return img


def text_page(rnd):
    img = tile(hexc("F2E8CE"), rnd, 0.03)
    d = ImageDraw.Draw(img)
    for y in range(5, 29, 4):
        d.line([(4, y), (rnd.randint(18, 28), y)], fill=hexc("5A4A3A"))
    return img


def wax(c, rnd):
    img = tile(hexc(c), rnd, 0.03)
    d = ImageDraw.Draw(img)
    for _ in range(4):
        x = rnd.randint(2, 29)
        d.line([(x, 0), (x, rnd.randint(4, 12))], fill=g.shade(hexc(c), 1.12), width=2)
    return img


def flame(rnd):
    img = g.new_tile(hexc("FFB43A"))
    d = ImageDraw.Draw(img)
    d.ellipse([6, 6, 25, 25], fill=hexc("FFE27A"))
    d.ellipse([11, 11, 20, 20], fill=hexc("FFFFFF"))
    return img


def foam(rnd):
    img = tile(hexc("F4EEDC"), rnd, 0.05)
    d = ImageDraw.Draw(img)
    for _ in range(25):
        x, y, r = rnd.randint(0, 31), rnd.randint(0, 31), rnd.randint(1, 3)
        d.ellipse([x - r, y - r, x + r, y + r], outline=hexc("FFFFFF"))
    return img


def cheese(rnd, rind=False):
    img = tile(hexc("E9B83A" if rind else "F7D560"), rnd, 0.04)
    d = ImageDraw.Draw(img)
    if not rind:
        for _ in range(7):
            x, y, r = rnd.randint(2, 29), rnd.randint(2, 29), rnd.randint(1, 3)
            d.ellipse([x - r, y - r, x + r, y + r], fill=hexc("D9AE3A"))
    return img


def bread(rnd):
    img = tile(hexc("B9772E"), rnd, 0.06)
    d = ImageDraw.Draw(img)
    for x in (8, 16, 24):
        d.line([(x - 3, 6), (x + 3, 26)], fill=hexc("E7B66A"), width=2)
    return img


def leaves(rnd, c="3E8A3A"):
    img = g.new_tile((0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for _ in range(90):
        x, y = rnd.randint(0, 31), rnd.randint(0, 31)
        d.rectangle([x, y, x + 2, y + 2], fill=g.shade(hexc(c), rnd.uniform(0.7, 1.3)))
    return img


def soil(rnd):
    return tile(hexc("4A3322"), rnd, 0.12)


def stone(rnd, c="8A8A8A"):
    img = tile(hexc(c), rnd, 0.1)
    return g.bevel(img, 1.15, 0.8, 1)


def bricks(rnd, c="A0503A"):
    img = g.new_tile(hexc("8A8070"))
    d = ImageDraw.Draw(img)
    for row in range(4):
        off = 0 if row % 2 == 0 else 8
        for col in range(-1, 3):
            x = col * 16 + off
            cc = g.shade(hexc(c), 0.85 + 0.25 * rnd.random())
            d.rectangle([x + 1, row * 8 + 1, x + 15, row * 8 + 6], fill=cc)
            d.line([x + 1, row * 8 + 1, x + 15, row * 8 + 1], fill=g.shade(cc, 1.2))
    g.noise(img, rnd, 0.04, 0.4)
    return img


def target_face(rnd):
    img = g.new_tile(hexc("F2EEE2"))
    d = ImageDraw.Draw(img)
    for i, col in enumerate(("C02A2A", "F2EEE2", "C02A2A", "F2EEE2", "E8B020")):
        m = 2 + i * 3
        d.ellipse([m, m, 31 - m, 31 - m], fill=hexc(col))
    g.noise(img, rnd, 0.03, 0.4)
    return img


def clockface(rnd):
    img = tile(hexc("F2E8CE"), rnd, 0.02)
    d = ImageDraw.Draw(img)
    d.ellipse([2, 2, 29, 29], outline=hexc("3A2A1A"), width=2)
    for i in range(12):
        a = i * math.tau / 12
        d.point([(16 + math.cos(a) * 11, 16 + math.sin(a) * 11)], fill=hexc("3A2A1A"))
    d.line([(16, 16), (16, 7)], fill=hexc("3A2A1A"), width=2)
    d.line([(16, 16), (23, 16)], fill=hexc("3A2A1A"), width=2)
    return img


def banner_z(rnd):
    img = g.bevel(g.gradient_tile(hexc("0E6A70"), hexc("06363A")), 1.2, 0.7, 2)
    sh = g.new_tile()
    g.draw_symbol(ImageDraw.Draw(sh), "Z", (0, 0, 0, 140), (0, 0, 0, 140))
    img.alpha_composite(sh, (1, 1))
    g.draw_symbol(ImageDraw.Draw(img), "Z", hexc("FFD700"), hexc("A06A00"))
    return img


def apple(rnd):
    img = tile(hexc("C3262B"), rnd, 0.06)
    ImageDraw.Draw(img).ellipse([6, 5, 12, 10], fill=hexc("F06A6A"))
    return img


def skull(rnd):
    img = tile(hexc("E8E2D0"), rnd, 0.04)
    d = ImageDraw.Draw(img)
    d.rectangle([6, 12, 13, 19], fill=hexc("1A1410"))
    d.rectangle([18, 12, 25, 19], fill=hexc("1A1410"))
    d.rectangle([14, 21, 17, 24], fill=hexc("1A1410"))
    return img


# palette commune : nom -> fabrique de tuile (rnd) ; chaque meuble en prend au plus 16
MATS = {
    "chene": lambda r: g.planks(hexc("9C6B3C"), r),
    "chene_bout": lambda r: g.wood_end(hexc("9C6B3C"), r),
    "sombre": lambda r: g.planks(hexc("5A3A22"), r),
    "sombre_bout": lambda r: g.wood_end(hexc("5A3A22"), r),
    "acajou": lambda r: g.planks(hexc("7A2E22"), r),
    "fer": lambda r: g.metal(hexc("6B6F75"), r),
    "fer_noir": lambda r: g.metal(hexc("2E3034"), r),
    "or": lambda r: g.metal(hexc("D9A520"), r),
    "cuivre": lambda r: g.metal(hexc("B8683A"), r),
    "verre": lambda r: glass("CFE8EE", r, 110),
    "verre_vert": lambda r: glass("2F6B2F", r, 200),
    "verre_ambre": lambda r: glass("8A4E14", r, 210),
    "verre_bleu": lambda r: glass("2C5BC8", r, 170),
    "verre_brun": lambda r: glass("4A2A12", r, 225),
    "vin": lambda r: liquid("7A0F22", r),
    "biere": lambda r: liquid("D89A22", r),
    "potion": lambda r: liquid("3FA9FF", r),
    "potion_rose": lambda r: liquid("E04FB8", r),
    "mousse": foam,
    "etiquette": lambda r: label("EFE4C8", "7A1E1E", r),
    "etiquette_noire": lambda r: label("1E1E22", "D9A520", r),
    "liege": lambda r: tile(hexc("B08A5A"), r, 0.1),
    "foin": hay,
    "foin_vrac": hay_loose,
    "livre_rouge": lambda r: book("7A1E1E", r),
    "livre_bleu": lambda r: book("1E3A7A", r),
    "livre_vert": lambda r: book("1E5A2E", r),
    "livre_violet": lambda r: book("4A1E6A", r),
    "pages": pages,
    "page_texte": text_page,
    "bougie": lambda r: wax("F1E6C8", r),
    "bougie_rouge": lambda r: wax("A32424", r),
    "flamme": flame,
    "lueur_zenith": lambda r: g.glow(hexc("3FE0D0")),
    "lueur_chaude": lambda r: g.glow(hexc("FFC35A")),
    "papier_rouge": lambda r: cloth("C0302A", r),
    "tissu_vert": lambda r: cloth("2E6B3A", r),
    "tissu_bleu": lambda r: cloth("2A4A8A", r),
    "toile": lambda r: cloth("CDB98E", r),
    "cuir": lambda r: tile(hexc("6A3E22"), r, 0.08),
    "pierre_sombre": lambda r: stone(r, "4E4E52"),
    "terre": soil,
    "feuilles": leaves,
    "fleurs": lambda r: leaves(r, "D04A8A"),
    "fromage": cheese,
    "fromage_croute": lambda r: cheese(r, True),
    "pain": bread,
    "pomme": apple,
    "lait": lambda r: tile(hexc("F4F4F0"), r, 0.02),
    "viande": lambda r: tile(hexc("9A3E2C"), r, 0.09),
    "brique": lambda r: bricks(r),
    "terre_cuite": lambda r: g.bevel(tile(hexc("B5653A"), r, 0.06), 1.15, 0.8, 1),
    "cible": lambda r: target_face(r),
    "braise": lambda r: fire(r),
    "feu_jaune": lambda r: fire(r, "FF8A1E", "FFE76A"),
    "pierre": lambda r: stone(r, "8A8A8A"),
    "viande_bout": lambda r: meat_end(r),
    "crane": skull,
    "horloge": clockface,
    "banniere": banner_z,
    "piece": g.coin_face,
    "piece_bord": g.coin_edge,
    "tas_or": g.heap_tile,
    "noir": lambda r: g.dark(r),
}


class Furni:
    """Petit atelier : Model + palette, une texture par meuble."""

    def __init__(self, fid):
        self.id = fid
        self.m = g.Model(fid)
        self.names = []
        self.rnd = random.Random("furni-" + fid)

    def t(self, name):
        if name not in self.names:
            if len(self.names) >= 16:
                raise ValueError(self.id + " : plus de 16 matières")
            self.names.append(name)
        return self.names.index(name)

    def tiles(self, spec):
        if isinstance(spec, str):
            return self.t(spec)
        spec = dict(spec)
        # "side" sans "ud"/"all" : le dessus et le dessous tombaient sur la case 0 de l'atlas
        # (= la première matière du meuble, n'importe laquelle). On prend la matière des côtés.
        if "side" in spec and "ud" not in spec and "all" not in spec:
            spec["ud"] = spec["side"]
        return {k: (self.t(v) if isinstance(v, str) else v) for k, v in spec.items()}

    def box(self, name, frm, to, spec, rot=(0, 0, 0), origin=None):
        return self.m.cube(name, frm, to, self.tiles(spec), "main", origin=origin, rotation=rot)

    def c(self, name, center, size, spec, rot=(0, 0, 0), origin=None):
        return self.m.center_cube(name, center, size, self.tiles(spec), "main", rotation=rot, origin=origin)

    def cyl(self, name, cx, cz, y0, h, r, spec, n=2, top=None):
        """Cylindre approché par un octogone régulier (rayon intérieur ~r) : 4 pavés,
        deux droits en croix et deux tournés de 45°. Chaque face extérieure tombe sur un côté
        de l'octogone (l'ancienne version, 2 carrés, donnait une étoile à 8 branches)."""
        a = r * 0.95
        t = a * 0.4142          # demi-côté de l'octogone (tan 22.5°)
        k = 0
        for rot in (0, 45):
            for sx, sz in ((a, t), (t, a)):
                sp = dict(spec) if isinstance(spec, dict) else {"side": spec, "ud": top or spec}
                k += 1
                d = 0.004 * k   # dessus/dessous à des hauteurs un peu différentes : pas de scintillement
                self.c(name, (cx, y0 + h / 2, cz), (sx * 2, h - d, sz * 2), sp, rot=(0, rot, 0))

    def cyl_x(self, name, cy, cz, x0, l, r, spec):
        """Même octogone, couché le long de X (tonneaux)."""
        a = r * 0.95
        t = a * 0.4142
        k = 0
        for rot in (0, 45):
            for sy, sz in ((a, t), (t, a)):
                k += 1
                d = 0.004 * k
                self.c(name, (x0 + l / 2, cy, cz), (l - d, sy * 2, sz * 2), dict(spec), rot=(rot, 0, 0), origin=(0, cy, cz))

    def texture(self):
        tiles = [MATS[n](random.Random(self.id + n)) for n in self.names]
        return g.atlas(tiles + [None] * (16 - len(tiles)))


# ============================================================ meubles
# chaque fonction remplit un Furni ; FURNITURE : id -> (nom affiché, catégorie, options, fonction)

def bottle(f, glass_mat, liquid_mat, label_mat, x=0, z=0, h=11, r=2.4, neck=4, rot=0, cork="liege"):
    f.cyl("bouteille", x, z, 0, h, r, {"side": glass_mat, "ud": glass_mat}, n=2)
    f.cyl("liquide", x, z, 0.3, h * 0.72, r - 0.5, {"side": liquid_mat, "ud": liquid_mat}, n=2)
    f.c("étiquette", (x, h * 0.42, z - r * 0.93 + 0.05), (r * 1.5, h * 0.38, 0.2), {"all": label_mat}, rot=(0, rot, 0),
        origin=(x, 0, z))
    f.c("épaule", (x, h + 0.6, z), (r * 1.3, 1.2, r * 1.3), {"all": glass_mat})
    f.c("goulot", (x, h + 1.2 + neck / 2, z), (1.4, neck, 1.4), {"all": glass_mat})
    f.c("bouchon", (x, h + 1.2 + neck + 0.6, z), (1.2, 1.4, 1.2), {"all": cork})


def f_bouteille_vin(f):
    bottle(f, "verre_vert", "vin", "etiquette")


def f_bouteille_biere(f):
    bottle(f, "verre_ambre", "biere", "etiquette", h=9, r=2.0, neck=3.5, cork="or")


def f_bouteille_rhum(f):
    f.c("corps", (0, 4.5, 0), (5.6, 9, 3.6), {"all": "verre_brun"})
    f.c("étiquette", (0, 4.5, -1.85), (4.4, 4.5, 0.2), {"all": "etiquette_noire"})
    f.c("goulot", (0, 10.5, 0), (1.6, 3.5, 1.6), {"all": "verre_brun"})
    f.c("bouchon", (0, 12.8, 0), (2.0, 1.4, 2.0), {"all": "or"})


def f_trio_bouteilles(f):
    bottle(f, "verre_vert", "vin", "etiquette", x=-3.2, z=1.2)
    bottle(f, "verre_ambre", "biere", "etiquette", x=2.6, z=2.0, h=9, r=2.0, neck=3.5, cork="or")
    f.c("rhum", (0.5, 4, -3.2), (5, 8, 3.2), {"all": "verre_brun"})
    f.c("étiquette", (0.5, 4, -4.85), (3.6, 3.6, 0.2), {"all": "etiquette_noire"})
    f.c("goulot", (0.5, 9.5, -3.2), (1.5, 3, 1.5), {"all": "verre_brun"})


def f_potion_bleue(f):
    f.c("fiole", (0, 3.2, 0), (6.4, 6.4, 6.4), {"all": "verre_bleu"}, rot=(0, 45, 0))
    f.c("liquide", (0, 2.6, 0), (5.2, 4.6, 5.2), {"all": "potion"}, rot=(0, 45, 0))
    f.c("col", (0, 7.6, 0), (2.2, 2.8, 2.2), {"all": "verre"})
    f.c("bouchon", (0, 9.5, 0), (2.6, 1.4, 2.6), {"all": "liege"})
    f.c("lueur", (0, 3, 0), (2, 2, 2), {"all": "lueur_zenith"}, rot=(45, 45, 0))


def f_potion_rose(f):
    f.c("fiole", (0, 2.5, 0), (5, 5, 5), {"all": "verre"}, rot=(0, 45, 0))
    f.c("liquide", (0, 2.2, 0), (4.2, 4, 4.2), {"all": "potion_rose"}, rot=(0, 45, 0))
    f.c("col", (0, 6.5, 0), (1.8, 3.6, 1.8), {"all": "verre"})
    f.c("bouchon", (0, 8.8, 0), (2.2, 1.2, 2.2), {"all": "liege"})


def f_chope_biere(f):
    f.cyl("chope", 0, 0, 0, 8, 3, {"side": "chene", "ud": "chene_bout"})
    for y in (1.1, 6.1):
        f.cyl("cerclage", 0, 0, y, 0.8, 3.2, {"side": "fer_noir", "ud": None})
    # mousse : octogone qui déborde un peu, avec une coulure
    f.cyl("mousse", 0, 0, 8, 1.2, 3.1, {"side": "mousse", "ud": "mousse"})
    f.cyl("mousse", 0, 0, 9.2, 0.6, 2.2, {"side": "mousse", "ud": "mousse"})
    f.c("coulure", (-1.2, 7.4, -2.95), (1.0, 1.6, 0.3), {"all": "mousse"})
    # anse en fer d'un seul tenant (les petits bouts en planches montraient les joints noirs)
    f.c("anse", (4.2, 4.2, 0), (1.0, 5.2, 1.2), {"all": "fer_noir"})
    f.c("anse", (3.4, 6.3, 0), (2.4, 1.0, 1.2), {"all": "fer_noir"})
    f.c("anse", (3.4, 2.1, 0), (2.4, 1.0, 1.2), {"all": "fer_noir"})


def f_verre_vin(f):
    f.c("pied", (0, 0.2, 0), (3.6, 0.4, 3.6), {"all": "verre"})
    f.c("tige", (0, 2.4, 0), (0.6, 4, 0.6), {"all": "verre"})
    f.c("coupe", (0, 6.2, 0), (3.6, 3.6, 3.6), {"all": "verre"})
    f.c("vin", (0, 5.6, 0), (3.0, 2.0, 3.0), {"all": "vin"})


def barrel_lying(f, s=1.0, y=0.0, liquid="biere"):
    cy = y + 6 * s
    f.cyl_x("douelles", cy, 0, -6 * s, 12 * s, 5.6 * s, {"side": "chene", "east": "chene_bout", "west": "chene_bout"})
    f.cyl_x("ventre", cy, 0, -3 * s, 6 * s, 5.9 * s, {"side": "chene", "east": None, "west": None})
    for x in (-4, 4):
        f.cyl_x("cerclage", cy, 0, x * s - 0.5 * s, 1 * s, 6.05 * s, {"side": "fer_noir", "east": "fer_noir", "west": "fer_noir"})
    f.c("robinet", (-6.6 * s, y + 3 * s, 0), (1.6 * s, 1 * s, 1 * s), {"all": "cuivre"})
    f.c("robinet", (-7.2 * s, y + 2.2 * s, 0), (0.8 * s, 1.6 * s, 0.8 * s), {"all": "cuivre"})


def f_tonneau_biere(f):
    barrel_lying(f)
    for z in (-4.5, 4.5):
        f.box("support", [-5, 0, z - 1], [5, 2.5, z + 1], {"all": "sombre"})


def f_tonnelet(f):
    barrel_lying(f, s=0.6)
    for z in (-2.8, 2.8):
        f.box("support", [-3, 0, z - 0.7], [3, 1.6, z + 0.7], {"all": "sombre"})


def f_tonneau_debout(f):
    f.cyl("douelles", 0, 0, 0, 14, 6.5, {"side": "chene", "ud": "chene_bout"})
    for y in (2.5, 11.5):
        f.cyl("cerclage", 0, 0, y - 0.5, 1, 6.8, {"side": "fer_noir", "ud": None})
    f.cyl("plateau", 0, 0, 14, 0.8, 7.2, {"side": "sombre", "ud": "sombre_bout"})


def f_caisse_bouteilles(f):
    f.box("caisse", [-7, 0, -5], [7, 5, 5], {"side": "chene", "up": None, "down": "chene"})
    f.box("fond", [-6.5, 0.5, -4.5], [6.5, 1, 4.5], {"all": "sombre"})
    for i, x in enumerate((-4.6, -1.5, 1.5, 4.6)):
        for z in (-2.3, 2.3):
            mat = ("verre_vert", "verre_ambre")[(i + int(z > 0)) % 2]
            f.c("bouteille", (x, 4.5, z), (2.6, 8, 2.6), {"all": mat})
            f.c("goulot", (x, 9.5, z), (1.1, 2.2, 1.1), {"all": mat})


def f_pile_livres(f):
    mats = ["livre_rouge", "livre_bleu", "livre_vert", "livre_violet", "livre_rouge"]
    y = 0
    for i, mat in enumerate(mats):
        h = 1.6 + (i % 2) * 0.4
        w, d = 9 - i * 0.6, 6.5 - i * 0.3
        f.c("livre", (0, y + h / 2, 0), (w, h, d), {"up": mat, "down": mat, "north": "pages", "south": "pages", "east": mat, "west": "pages"},
            rot=(0, (i * 17) % 40 - 20, 0))
        y += h


def f_livre_ouvert(f):
    f.c("socle", (0, 0.4, 0), (8, 0.8, 6), {"all": "sombre"})
    for sx in (-1, 1):
        f.c("couverture", (sx * 2.9, 1.0, 0), (5.6, 0.4, 7), {"all": "livre_rouge"}, rot=(0, 0, sx * -8), origin=(0, 1, 0))
        f.c("pages", (sx * 2.7, 1.5, 0), (5, 0.8, 6.4), {"up": "page_texte", "all": "pages"}, rot=(0, 0, sx * -8), origin=(0, 1, 0))
    f.c("ruban", (0.8, 0.9, -3.6), (0.6, 0.2, 2), {"all": "papier_rouge"})


def f_etagere_livres(f):
    f.box("dos", [-7, 0, 4.2], [7, 16, 5.8], {"all": "sombre"})
    for sx in (-8, 7):
        f.box("montant", [sx, 0, -3], [sx + 1, 16, 6], {"all": "sombre"})
    for y in (0, 7.5, 15):
        f.box("planche", [-7, y, -3], [7, y + 1, 4], {"all": "chene"})
    rnd = random.Random("etagere")
    mats = ["livre_rouge", "livre_bleu", "livre_vert", "livre_violet"]
    for row, y0 in enumerate((1, 8.5)):
        x = -6.8
        while x < 6:
            w = rnd.uniform(1.0, 1.8)
            h = rnd.uniform(4.6, 6.2)
            mat = rnd.choice(mats)
            f.box("livre", [x, y0, -2.5], [x + w, y0 + h, 3.5], {"north": mat, "up": "pages", "all": mat})
            x += w + 0.15


def f_parchemins(f):
    for i, (x, z, a) in enumerate([(-2, 0, 10), (2, 1, -15), (0, -2.5, 80)]):
        f.c("parchemin", (x, 1.2 + (i == 2) * 2.2, z), (9, 2.2, 2.2), {"side": "pages", "east": "toile", "west": "toile"}, rot=(0, a, 0))
        f.c("ruban", (x, 1.2 + (i == 2) * 2.2, z), (1, 2.4, 2.4), {"all": "papier_rouge"}, rot=(0, a, 0))


def lantern_body(f, glow, frame="fer_noir", y=0.0, s=1.0, glassm="verre"):
    f.box("base", [-3.5 * s, y, -3.5 * s], [3.5 * s, y + 1.2 * s, 3.5 * s], {"all": frame})
    f.box("verre", [-3 * s, y + 1.2 * s, -3 * s], [3 * s, y + 7 * s, 3 * s], {"all": glassm})
    f.c("lueur", (0, y + 3.6 * s, 0), (2.6 * s, 3.6 * s, 2.6 * s), {"all": glow})
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.box("montant", [sx * 3.2 * s - 0.5 * s, y + 1.2 * s, sz * 3.2 * s - 0.5 * s],
                  [sx * 3.2 * s + 0.5 * s, y + 7 * s, sz * 3.2 * s + 0.5 * s], {"all": frame})
    f.box("toit", [-3.8 * s, y + 7 * s, -3.8 * s], [3.8 * s, y + 8.2 * s, 3.8 * s], {"all": frame})
    f.box("chapeau", [-2.2 * s, y + 8.2 * s, -2.2 * s], [2.2 * s, y + 9.4 * s, 2.2 * s], {"all": frame})
    f.c("anneau", (0, y + 10.4 * s, 0), (2.4 * s, 2 * s, 0.6 * s), {"side": frame, "ud": frame})


def f_lanterne_zenith(f):
    lantern_body(f, "lueur_zenith", "or")


def f_lanterne_chaude(f):
    lantern_body(f, "lueur_chaude", "fer_noir")


def f_lanterne_suspendue(f):
    lantern_body(f, "lueur_chaude", "fer_noir", y=2)
    f.box("chaîne", [-0.4, 12.4, -0.4], [0.4, 16, 0.4], {"all": "fer_noir"})


def f_lanterne_papier(f):
    f.cyl("papier", 0, 0, 2, 8, 4.3, {"side": "papier_rouge", "ud": "papier_rouge"})
    f.c("lueur", (0, 6, 0), (4, 5, 4), {"all": "lueur_chaude"})
    f.box("haut", [-2.5, 10, -2.5], [2.5, 11, 2.5], {"all": "noir"})
    f.box("bas", [-2.5, 1, -2.5], [2.5, 2, 2.5], {"all": "noir"})
    f.box("pompon", [-0.5, -1.5, -0.5], [0.5, 1, 0.5], {"all": "or"})
    f.box("fil", [-0.3, 11, -0.3], [0.3, 16, 0.3], {"all": "noir"})


def f_lampadaire(f):
    # réverbère en fer forgé : socle à gradins, poteau bagué, volutes sous la lanterne
    f.box("socle", [-3.5, 0, -3.5], [3.5, 1.2, 3.5], {"all": "fer_noir"})
    f.box("socle", [-2.7, 1.2, -2.7], [2.7, 2.4, 2.7], {"all": "fer_noir"})
    f.box("socle", [-1.8, 2.4, -1.8], [1.8, 4.5, 1.8], {"all": "fer_noir"})
    f.box("bague", [-1.3, 4.5, -1.3], [1.3, 5.2, 1.3], {"all": "or"})
    f.box("poteau", [-0.8, 5.2, -0.8], [0.8, 22, 0.8], {"all": "fer_noir"})
    f.box("bague", [-1.2, 13, -1.2], [1.2, 13.8, 1.2], {"all": "fer_noir"})
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        f.box("volute", [min(0, dx * 2.6) - 0.35 * (dx == 0), 19.5, min(0, dz * 2.6) - 0.35 * (dz == 0)],
              [max(0, dx * 2.6) + 0.35 * (dx == 0), 20.2, max(0, dz * 2.6) + 0.35 * (dz == 0)], {"all": "fer_noir"})
        f.box("volute", [dx * 2.3 - 0.35, 20.2, dz * 2.3 - 0.35], [dx * 2.3 + 0.35, 21.6, dz * 2.3 + 0.35], {"all": "fer_noir"})
    f.box("collier", [-1.5, 21, -1.5], [1.5, 22.5, 1.5], {"all": "or"})
    lantern_body(f, "lueur_chaude", "fer_noir", y=22.5, s=0.9)


def f_bougies(f):
    for x, z, h, mat in [(-2.5, -1, 7, "bougie"), (1.5, -2, 5, "bougie"), (0, 2.2, 9, "bougie_rouge"), (3, 1.5, 4, "bougie")]:
        f.box("bougie", [x - 1, 0, z - 1], [x + 1, h, z + 1], {"all": mat})
        f.c("flamme", (x, h + 0.9, z), (0.8, 1.6, 0.8), {"all": "flamme"}, rot=(0, 45, 0))
    f.box("cire", [-4.5, 0, -3.5], [4.5, 0.4, 3.8], {"all": "bougie"})


def f_chandelier(f):
    f.box("pied", [-2.5, 0, -2.5], [2.5, 0.8, 2.5], {"all": "or"})
    f.box("tige", [-0.6, 0.8, -0.6], [0.6, 8, 0.6], {"all": "or"})
    f.box("bras", [-5, 7.5, -0.5], [5, 8.5, 0.5], {"all": "or"})
    for x in (-4.5, 0, 4.5):
        f.box("coupelle", [x - 1.3, 8.5, -1.3], [x + 1.3, 9.2, 1.3], {"all": "or"})
        f.box("bougie", [x - 0.8, 9.2, -0.8], [x + 0.8, 13 + (x == 0) * 1.5, 0.8], {"all": "bougie"})
        f.c("flamme", (x, 14 + (x == 0) * 1.5, 0), (0.7, 1.4, 0.7), {"all": "flamme"}, rot=(0, 45, 0))


def f_comptoir(f):
    # comptoir de taverne : caisson à panneaux, plateau qui déborde, tiroirs à boutons, chope et bouteille posées
    f.box("corps", [-7.5, 0, -5.5], [7.5, 13.5, 6], {"north": "sombre", "side": "sombre", "up": "sombre"})
    f.box("socle", [-8, 0, -6.2], [8, 1.5, 6.5], {"all": "sombre_bout"})
    f.box("plateau", [-8, 13.5, -7.2], [8, 15.5, 7], {"up": "acajou", "all": "acajou"})
    f.box("moulure", [-8, 12.6, -6.4], [8, 13.5, -5.5], {"all": "acajou"})
    for x in (-5, 0, 5):
        f.box("panneau", [x - 2, 2.5, -5.9], [x + 2, 11.5, -5.5], {"all": "acajou"})
        f.box("cadre", [x - 2.4, 11.5, -6.0], [x + 2.4, 12.0, -5.5], {"all": "sombre_bout"})
        f.box("cadre", [x - 2.4, 2.0, -6.0], [x + 2.4, 2.5, -5.5], {"all": "sombre_bout"})
    for x in (-4, 4):
        f.box("tiroir", [x - 3, 9.5, 6], [x + 3, 12.5, 6.4], {"all": "acajou"})
        f.box("bouton", [x - 0.5, 10.6, 6.4], [x + 0.5, 11.4, 6.9], {"all": "cuivre"})
    f.box("repose-pieds", [-8, 3, -7.4], [8, 4, -6.4], {"all": "cuivre"})
    for x in (-7, 7):
        f.box("support", [x - 0.4, 3, -6.6], [x + 0.4, 4, -5.5], {"all": "cuivre"})
    # chope de bière
    f.cyl("chope", -3.5, 1, 15.5, 4.0, 1.6, {"side": "chene", "ud": "chene_bout"})
    f.cyl("bière", -3.5, 1, 19.3, 0.6, 1.4, {"side": "mousse", "ud": "mousse"})
    f.box("anse", [-1.9, 16.3, 0.6], [-1.1, 18.8, 1.4], {"all": "chene"})
    # bouteille de vin
    f.cyl("bouteille", 4, -0.5, 15.5, 5.0, 1.3, {"side": "verre_vert", "ud": "verre_vert"})
    f.cyl("goulot", 4, -0.5, 20.5, 2.0, 0.5, {"side": "verre_vert", "ud": None})
    f.box("bouchon", [3.6, 22.5, -0.9], [4.4, 23.2, -0.1], {"all": "liege"})


def f_tabouret(f):
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.c("pied", (sx * 3, 5, sz * 3), (1.2, 10.5, 1.2), {"all": "sombre"}, rot=(sz * -6, 0, sx * 6), origin=(sx * 3, 10, sz * 3))
    f.c("assise", (0, 10.6, 0), (8.5, 1.6, 8.5), {"side": "sombre", "up": "cuir", "down": "sombre"}, rot=(0, 45, 0))
    f.box("barre", [-3.4, 4, -3.4], [3.4, 4.8, 3.4], {"side": "cuivre", "ud": None})


def f_table_taverne(f):
    f.box("plateau", [-8, 13, -8], [8, 16, 8], {"up": "chene", "down": "sombre", "side": "chene_bout"})
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.box("pied", [sx * 6 - 1.2, 0, sz * 6 - 1.2], [sx * 6 + 1.2, 13, sz * 6 + 1.2], {"all": "sombre"})
    f.box("traverse", [-6, 3, -0.8], [6, 4.6, 0.8], {"all": "sombre"})


def f_chaise(f):
    f.box("assise", [-6, 7, -6], [6, 9, 6], {"up": "chene", "all": "sombre"})
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.box("pied", [sx * 5 - 1, 0, sz * 5 - 1], [sx * 5 + 1, 7, sz * 5 + 1], {"all": "sombre"})
    for sx in (-1, 1):
        f.box("montant", [sx * 5 - 1, 9, 4], [sx * 5 + 1, 20, 6], {"all": "sombre"})
    f.box("dossier", [-4, 12, 4.5], [4, 18, 5.5], {"all": "chene"})
    f.box("haut", [-6, 19, 4], [6, 21, 6], {"all": "chene"})


def f_banc(f):
    f.box("assise", [-8, 7, -4], [8, 9, 4], {"up": "chene", "all": "sombre"})
    for x in (-6, 6):
        f.box("pied", [x - 1, 0, -3.5], [x + 1, 7, 3.5], {"all": "sombre"})
    f.box("traverse", [-6, 2, -0.8], [6, 3.4, 0.8], {"all": "sombre"})


def f_botte_foin(f):
    # botte de foin pressée : deux ficelles qui font le tour, bords un peu ébouriffés, brins qui dépassent
    f.box("botte", [-7, 0, -5], [7, 9, 5], {"side": "foin", "ud": "foin_vrac"})
    f.box("bord", [-7.3, 0.5, -4.6], [7.3, 8.5, 4.6], {"side": "foin_vrac", "ud": None})
    for x in (-3.5, 3.5):
        f.box("ficelle", [x - 0.35, -0.05, -5.15], [x + 0.35, 9.15, 5.15], {"all": "toile"})
    rnd = random.Random("paille")
    for _ in range(7):
        f.c("paille", (rnd.uniform(-6, 6), 9.1, rnd.uniform(-4, 4)), (rnd.uniform(2, 4), 0.3, 0.6), {"all": "foin_vrac"},
            rot=(0, rnd.choice((0, 22.5, 45, -22.5, -45)), 0))
    for z in (-3, 1, 3.5):
        f.c("brin", (7.6, rnd.uniform(2, 7), z), (1.6, 0.3, 0.4), {"all": "foin_vrac"}, rot=(0, 0, rnd.choice((-22.5, 22.5))))


def f_tas_foin(f):
    # tas de foin en vrac : base large et basse, mottes décalées de tailles différentes, brins qui dépassent
    f.cyl("tas", 0, 0, 0, 2.2, 7.4, {"side": "foin_vrac", "ud": "foin_vrac"})
    for (x, y, z, w, h, d, r) in ((-2.5, 3.2, -1.5, 8, 4.5, 7, 22.5), (2.8, 3.0, 1.8, 7, 4, 7.5, -22.5),
                                  (1.5, 3.5, -3.0, 6, 3.5, 5, 45), (-2.0, 3.0, 3.0, 6, 3.5, 5.5, 0),
                                  (0.5, 6.2, 0.2, 7, 4, 6, 67.5), (-1.2, 8.6, -0.6, 4.5, 2.6, 4, 22.5),
                                  (1.4, 8.2, 1.2, 3.5, 2.2, 3.5, -45), (0, 10.2, 0, 2.6, 1.4, 2.4, 0)):
        f.c("motte", (x, y, z), (w, h, d), {"all": "foin_vrac"}, rot=(0, r, 0))
    rnd = random.Random("tasfoin")
    for i in range(10):
        a = i * math.tau / 10 + rnd.uniform(-0.2, 0.2)
        r = rnd.choice((7.0, 5.6, 3.9))
        y = {7.0: 1.5, 5.6: 4.4, 3.9: 7.0}[r] + rnd.uniform(-0.8, 0.8)
        f.c("brin", (math.cos(a) * r, y, math.sin(a) * r), (2.4, 0.3, 0.5), {"all": "foin_vrac"},
            rot=(0, rnd.choice((0, 22.5, 45, -22.5, -45, 67.5)), 0))
    for x, z in ((-4.5, 4), (5, 3), (-3, -5.5)):
        f.c("touffe", (x, 0.6, z), (2.6, 1.2, 2.2), {"all": "foin_vrac"}, rot=(0, 22.5, 0))
    # fourche plantée dans le tas
    f.c("manche", (2.5, 12.5, 1.5), (0.8, 11, 0.8), {"all": "chene"}, rot=(0, 0, -22.5), origin=(2.5, 7, 1.5))


def f_fourche(f):
    f.c("manche", (0, 9, 2), (1, 18, 1), {"all": "chene"}, rot=(-12, 0, 0), origin=(0, 0, 0))
    f.c("tête", (0, 1.6, 0), (5, 0.8, 0.8), {"all": "fer"}, rot=(-12, 0, 0), origin=(0, 0, 0))
    for x in (-2.1, 0, 2.1):
        f.c("dent", (x, -1.2, -0.6), (0.6, 5, 0.6), {"all": "fer"}, rot=(-12, 0, 0), origin=(0, 0, 0))


def f_sac_ble(f):
    # sac en toile bombé, col noué, épis qui dépassent et grains renversés au sol
    f.cyl("sac", 0, 0, 0, 2.0, 4.0, {"side": "toile", "ud": "toile"})
    f.cyl("sac", 0, 0, 2.0, 5.0, 4.7, {"side": "toile", "ud": "toile"})
    f.cyl("sac", 0, 0, 7.0, 2.0, 3.6, {"side": "toile", "ud": "toile"})
    f.cyl("col", 0, 0, 9.0, 1.6, 2.0, {"side": "toile", "ud": "toile"})
    f.cyl("lien", 0, 0, 9.2, 0.7, 2.25, {"side": "cuir", "ud": None})
    f.c("couture", (0, 4.5, -4.45), (0.4, 6.0, 0.2), {"all": "cuir"})
    rnd = random.Random("ble")
    for _ in range(6):
        f.c("épi", (rnd.uniform(-1.2, 1.2), 11.8, rnd.uniform(-1, 1)), (0.5, 3, 0.5), {"all": "foin"},
            rot=(rnd.choice((-22.5, 0, 22.5)), 0, 0))
    for _ in range(7):
        f.c("grain", (rnd.uniform(-3, 4), 0.2, rnd.uniform(-7.2, -4.8)), (0.8, 0.4, 0.6), {"all": "foin"}, rot=(0, rnd.choice((0, 22.5, 45)), 0))


def f_panier_pommes(f):
    f.box("panier", [-5, 0, -5], [5, 5, 5], {"side": "chene", "up": None, "down": "chene"})
    f.box("fond", [-4.5, 0.5, -4.5], [4.5, 1, 4.5], {"all": "sombre"})
    rnd = random.Random("pommes")
    for _ in range(9):
        f.c("pomme", (rnd.uniform(-3, 3), rnd.uniform(4.2, 6.0), rnd.uniform(-3, 3)), (1.9, 1.9, 1.9), {"all": "pomme"},
            rot=(0, rnd.uniform(0, 90), 0))
    f.c("anse", (0, 8.5, 0), (10, 1, 1), {"all": "chene"})
    for x in (-4.6, 4.6):
        f.c("anse", (x, 6.8, 0), (1, 3.5, 1), {"all": "chene"})


def f_seau_lait(f):
    f.cyl("seau", 0, 0, 0, 8, 4, {"side": "chene", "ud": "lait"})
    for y in (1.5, 6.5):
        f.cyl("cerclage", 0, 0, y - 0.4, 0.8, 4.25, {"side": "fer", "ud": None})
    f.c("anse", (0, 11, 0), (8, 0.8, 0.8), {"all": "fer"})
    for x in (-3.8, 3.8):
        f.c("anse", (x, 9.5, 0), (0.8, 3, 0.8), {"all": "fer"})


def f_meule_fromage(f):
    f.cyl("meule", 0, 0, 0, 5, 6, {"side": "fromage_croute", "ud": "fromage"})
    f.c("part", (6, 1.5, -5), (5, 3, 3), {"side": "fromage", "up": "fromage_croute"}, rot=(0, 30, 0))


def f_panier_pain(f):
    f.box("panier", [-6, 0, -4], [6, 3.5, 4], {"side": "chene", "up": None, "down": "chene"})
    f.c("pain", (-1.5, 4, 0), (9, 3, 3.6), {"all": "pain"}, rot=(0, 15, 0))
    f.c("pain", (2, 4.5, 1.2), (7, 2.8, 3.2), {"all": "pain"}, rot=(0, -20, 10))
    f.c("torchon", (0, 3.4, -2.6), (11, 0.4, 3), {"all": "papier_rouge"})


def f_jambon(f):
    # jambon fuselé suspendu à un crochet : 3 octogones de plus en plus fins vers l'os
    f.cyl("jambon", 0, 0, 2.0, 2.0, 2.6, {"side": "viande", "ud": "viande_bout"})
    f.cyl("jambon", 0, 0, 4.0, 4.5, 3.4, {"side": "viande", "ud": "viande"})
    f.cyl("jambon", 0, 0, 8.5, 2.5, 2.4, {"side": "viande", "ud": "viande"})
    f.cyl("ficelle", 0, 0, 6.0, 0.6, 3.55, {"side": "toile", "ud": None})
    f.cyl("ficelle", 0, 0, 9.4, 0.6, 2.55, {"side": "toile", "ud": None})
    f.c("os", (0, 12.2, 0), (1.4, 2.6, 1.4), {"all": "lait"})
    f.c("os bout", (0, 13.6, 0), (2.2, 1.0, 1.4), {"all": "lait"})
    f.c("corde", (0, 14.9, 0), (0.4, 1.8, 0.4), {"all": "toile"})
    f.c("crochet", (0, 16.0, 0), (2.4, 0.6, 0.6), {"all": "fer_noir"})


def f_pot_plante(f):
    f.box("pot", [-3.5, 0, -3.5], [3.5, 6, 3.5], {"side": "cuivre", "up": "terre", "down": "cuivre"})
    f.box("rebord", [-4, 5, -4], [4, 6.5, 4], {"side": "cuivre", "up": None, "down": None})
    for i in range(4):
        f.c("feuillage", (0, 10, 0), (9, 8, 0.01), {"north": "feuilles", "south": "feuilles", "all": None}, rot=(0, i * 45, 0))


def f_fleurs(f):
    f.box("pot", [-3, 0, -3], [3, 5, 3], {"side": "pierre", "up": "terre", "down": "pierre"})
    for i in range(4):
        f.c("bouquet", (0, 8.5, 0), (8, 7, 0.01), {"north": "fleurs", "south": "fleurs", "all": None}, rot=(0, i * 45, 0))


def f_caisse_bois(f):
    # caisse de transport : planches, cadre sombre sur chaque arête, croix de renfort sur les 4 côtés, poignées en corde
    f.box("caisse", [-7, 0, -7], [7, 12, 7], {"all": "chene"})
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.box("coin", [sx * 7.2 - (sx > 0) * 1.7, -0.01, sz * 7.2 - (sz > 0) * 1.7], [sx * 7.2 + (sx < 0) * 1.7, 12.01, sz * 7.2 + (sz < 0) * 1.7],
                  {"all": "sombre"})
    for y in (0, 10.6):
        f.box("cadre", [-7.25, y, -7.25], [7.25, y + 1.4, 7.25], {"side": "sombre", "ud": None})
    for z in (-7.25, 7.25):
        f.c("croix", (0, 6, z), (14, 1.5, 0.4), {"all": "sombre"}, rot=(0, 0, 37.5 if z < 0 else -37.5))
    for x in (-7.25, 7.25):
        f.c("croix", (x, 6, 0), (0.4, 1.5, 14), {"all": "sombre"}, rot=(37.5 if x < 0 else -37.5, 0, 0))
    for x in (-7.6, 7.6):
        f.box("poignée", [x - 0.4, 7.5, -2], [x + 0.4, 8.3, 2], {"all": "toile"})
    f.box("couvercle", [-6.4, 12, -6.4], [6.4, 12.4, 6.4], {"up": "chene", "all": "sombre"})


def f_sac_pieces(f):
    # bourse en cuir bombée, col noué d'or, pièces qui débordent et tombent au sol
    f.cyl("sac", 0, 0, 0, 1.5, 3.6, {"side": "cuir", "ud": "cuir"})
    f.cyl("sac", 0, 0, 1.5, 4.5, 4.6, {"side": "cuir", "ud": "cuir"})
    f.cyl("sac", 0, 0, 6.0, 1.8, 3.4, {"side": "cuir", "ud": "cuir"})
    f.cyl("col", 0, 0, 7.8, 1.6, 1.8, {"side": "cuir", "ud": "cuir"})
    f.cyl("lien", 0, 0, 7.9, 0.7, 2.05, {"side": "or", "ud": None})
    for x, z, h in ((-0.6, -0.4, 10.0), (0.8, 0.5, 10.4), (0.1, 0.9, 9.9)):
        f.c("piece haut", (x, h, z), (2.2, 0.5, 2.2), {"up": "piece", "all": "piece_bord"}, rot=(0, 0, 22.5 if x > 0 else -22.5))
    f.c("ouverture", (0, 9.5, 0), (2.8, 0.6, 2.8), {"up": "piece", "all": "cuir"})
    rnd = random.Random("sacp")
    for i in range(7):
        f.c("piece", (rnd.uniform(-6, 6), 0.25 + (i % 3) * 0.5, rnd.uniform(-7.5, -4.5)), (2.4, 0.5, 2.4),
            {"up": "piece", "all": "piece_bord"}, rot=(0, rnd.choice((0, 22.5, 45)), 0))


def f_coffre_tresor(f):
    f.box("corps", [-7, 0, -5], [7, 8, 5], {"side": "acajou", "up": "tas_or", "down": "acajou"})
    for x in (-5, 5):
        f.box("cerclage", [x - 0.8, 0, -5.3], [x + 0.8, 8.3, 5.3], {"all": "or"})
    f.c("couvercle", (0, 11, 4), (14, 1.5, 10), {"side": "acajou", "up": "acajou", "down": "tas_or"}, rot=(-70, 0, 0), origin=(0, 8, 5))
    f.c("tas", (0, 8.6, 0), (12, 2, 8), {"all": "tas_or"})
    f.box("serrure", [-1.2, 4, -5.6], [1.2, 7, -5], {"all": "or"})
    rnd = random.Random("tresor")
    for _ in range(7):
        f.c("piece", (rnd.uniform(-8, 8), 0.25, rnd.uniform(-8, -6)), (2.4, 0.5, 2.4), {"up": "piece", "all": "piece_bord"},
            rot=(rnd.uniform(-15, 15), rnd.uniform(0, 90), 0))


def f_crane_bougie(f):
    # crâne : boîte crânienne arrondie, orbites creuses, pommettes, mâchoire et dents ; bougie qui coule dessus
    f.box("crâne", [-3.5, 2, -3], [3.5, 7.5, 3.5], {"all": "lait"})
    f.box("dôme", [-2.8, 7.5, -2.4], [2.8, 8.4, 2.9], {"all": "lait"})
    f.box("tempes", [-3.8, 3, -2.2], [3.8, 6.8, 2.6], {"all": "lait"})
    f.box("orbite", [-2.9, 4.0, -3.15], [-0.6, 6.0, -2.9], {"all": "noir"})
    f.box("orbite", [0.6, 4.0, -3.15], [2.9, 6.0, -2.9], {"all": "noir"})
    f.box("nez", [-0.5, 2.9, -3.15], [0.5, 3.8, -2.9], {"all": "noir"})
    f.box("mâchoire", [-2.6, 0, -3.2], [2.6, 2, 1.5], {"all": "lait"})
    for x in (-1.8, -0.6, 0.6, 1.8):
        f.box("dent", [x - 0.4, 1.5, -3.35], [x + 0.4, 2.4, -3.05], {"all": "lait"})
    f.box("fente", [-2.2, 1.9, -3.3], [2.2, 2.05, -3.15], {"all": "noir"})
    f.box("bougie", [-1.2, 8.4, -1.0], [1.2, 12, 1.4], {"all": "bougie"})
    f.box("coulure", [-1.8, 8.4, -1.6], [1.8, 9.0, 2.0], {"all": "bougie"})
    f.box("coulure", [1.2, 6.5, -0.6], [1.9, 8.4, 0.2], {"all": "bougie"})
    f.box("coulure", [-2.4, 7.2, -2.6], [-1.6, 8.4, -1.9], {"all": "bougie"})
    f.c("flamme", (0, 12.9, 0.2), (0.8, 1.6, 0.8), {"all": "flamme"}, rot=(0, 45, 0))


def f_ratelier_epees(f):
    f.box("socle", [-8, 0, -3], [8, 2, 3], {"all": "sombre"})
    f.box("barre", [-8, 12, 1], [8, 14, 3], {"all": "sombre"})
    for x in (-8, 6):
        f.box("montant", [x, 2, 1], [x + 2, 14, 3], {"all": "sombre"})
    for i, x in enumerate((-4.5, 0, 4.5)):
        f.box("lame", [x - 0.7, 2, -0.3], [x + 0.7, 13, 0.3], {"all": "fer"})
        f.box("garde", [x - 2, 13, -0.6], [x + 2, 13.8, 0.6], {"all": "or" if i == 1 else "fer_noir"})
        f.box("poignée", [x - 0.5, 13.8, -0.5], [x + 0.5, 17, 0.5], {"all": "cuir"})
        f.box("pommeau", [x - 0.8, 17, -0.8], [x + 0.8, 18, 0.8], {"all": "or"})


def f_drapeau_zenith(f):
    f.box("socle", [-3, 0, -3], [3, 1.5, 3], {"all": "fer_noir"})
    f.box("mât", [-0.6, 1.5, -0.6], [0.6, 30, 0.6], {"all": "sombre"})
    f.box("pointe", [-1, 30, -1], [1, 31.5, 1], {"all": "or"})
    f.box("barre", [-0.5, 28, -0.5], [10, 29, 0.5], {"all": "sombre"})
    f.box("bannière", [0.6, 10, -0.2], [10, 28, 0.2], {"north": "banniere", "south": "banniere", "all": "tissu_vert"})


def f_horloge(f):
    f.box("corps", [-5, 0, -3], [5, 26, 4], {"side": "acajou", "ud": "sombre"})
    f.box("cadran", [-4, 18, -3.4], [4, 25, -3], {"north": "horloge", "all": "or"})
    f.box("vitre", [-3, 4, -3.3], [3, 16, -3], {"north": "verre", "all": "sombre"})
    f.box("balancier", [-0.3, 7, -2.5], [0.3, 15, -2.2], {"all": "or"})
    f.box("disque", [-1.5, 6, -2.6], [1.5, 9, -2.2], {"all": "or"})
    f.box("toit", [-5.5, 26, -3.5], [5.5, 28, 4.5], {"all": "sombre"})


def f_enclume(f):
    f.box("socle", [-4, 0, -3], [4, 2, 3], {"all": "pierre_sombre"})
    f.box("pied", [-2.5, 2, -1.8], [2.5, 6, 1.8], {"all": "fer_noir"})
    f.box("table", [-6, 6, -2.8], [5, 9, 2.8], {"all": "fer_noir"})
    f.c("bec", (6.6, 7.8, 0), (3.5, 1.8, 2.4), {"all": "fer_noir"}, rot=(0, 0, -15))
    f.c("marteau", (-1, 9.8, 0), (1, 1.4, 6), {"all": "chene"}, rot=(0, 30, 0))
    f.c("tête", (-1.6, 10, -2.6), (2.2, 1.8, 1.8), {"all": "fer"}, rot=(0, 30, 0), origin=(-1, 9.8, 0))


def f_feu_camp(f):
    # feu de camp : lit de braises qui luit, bûches croisées sur deux étages, grandes flammes croisées, cercle de pierres
    f.cyl("braises", 0, 0, 0, 1.2, 4.2, {"side": "braise", "ud": "braise"})
    for z in (-3, 3):
        f.c("bûche", (0, 1.6, z), (12, 2.4, 2.4), {"side": "sombre", "east": "sombre_bout", "west": "sombre_bout"}, rot=(0, 0, 0))
    for x in (-3, 3):
        f.c("bûche", (x, 4.0, 0), (2.4, 2.4, 12), {"side": "sombre", "north": "sombre_bout", "south": "sombre_bout"}, rot=(0, 0, 0))
    # langues de feu en volume : base orange large, pointes jaunes fines, hauteurs variées
    for x, z, h in ((0, 0, 9), (-1.8, 1.2, 6), (1.7, -1.0, 7), (1.2, 1.8, 5), (-1.4, -1.6, 5.5)):
        f.c("flamme", (x, 3 + h * 0.3, z), (2.6, h * 0.6, 2.6), {"all": "braise"}, rot=(0, 45, 0))
        f.c("flamme", (x, 3 + h * 0.6 + h * 0.15, z), (1.6, h * 0.3, 1.6), {"all": "feu_jaune"}, rot=(0, 45, 0))
        f.c("flamme", (x, 3 + h * 0.9 + h * 0.08, z), (0.8, h * 0.16, 0.8), {"all": "feu_jaune"}, rot=(0, 45, 0))
    for i in range(10):
        a = i * math.tau / 10
        f.c("pierre", (math.cos(a) * 7, 1, math.sin(a) * 7), (2.8, 2, 2.8), {"all": "pierre"}, rot=(0, (i % 4) * 22.5, 0))


def f_chaudron(f):
    f.cyl("chaudron", 0, 0, 1.5, 8, 5.5, {"side": "fer_noir", "ud": "potion"})
    f.c("bord", (0, 9.6, 0), (10.6, 0.8, 10.6), {"side": "fer_noir", "ud": None}, rot=(0, 45, 0))
    for i in range(3):
        a = i * math.tau / 3
        f.c("pied", (math.cos(a) * 3.5, 0.8, math.sin(a) * 3.5), (1.4, 1.6, 1.4), {"all": "fer_noir"})
    f.c("lueur", (0, 9.4, 0), (6, 0.4, 6), {"up": "lueur_zenith", "all": None}, rot=(0, 20, 0))


def f_tapis(f):
    f.box("tapis", [-8, 0, -8], [8, 0.4, 8], {"up": "tissu_bleu", "all": "tissu_bleu"})
    f.box("bord", [-8, 0.02, -8], [8, 0.45, -7], {"all": "or"})
    f.box("bord", [-8, 0.02, 7], [8, 0.45, 8], {"all": "or"})
    f.c("motif", (0, 0.46, 0), (6, 0.02, 6), {"up": "banniere", "all": None})


def f_tableau_noir(f):
    for x in (-6, 6):
        f.c("pied", (x, 8, 1), (1.2, 17, 1.2), {"all": "chene"}, rot=(-8, 0, 0), origin=(x, 0, 0))
    f.c("ardoise", (0, 11, 0), (11, 9, 0.6), {"north": "noir", "south": "sombre", "all": "chene"}, rot=(-8, 0, 0), origin=(0, 0, 0))
    f.c("craie", (2, 6.6, -1.4), (2, 0.5, 0.5), {"all": "lait"})


# ------------------------------------------------------------ v5 : cuisine, jardin, médiéval

def f_four_pain(f):
    # four à pain en briques : voûte en gradins, bouche lumineuse, cheminée, pelle
    f.box("socle", [-7, 0, -6], [7, 3, 6], {"all": "pierre"})
    f.box("four", [-6.5, 3, -5.5], [6.5, 9, 5.5], {"all": "brique"})
    f.box("voûte", [-5.5, 9, -4.5], [5.5, 11, 4.5], {"all": "brique"})
    f.box("voûte", [-4, 11, -3.5], [4, 12.5, 3.5], {"all": "brique"})
    f.box("bouche", [-2.5, 3.5, -5.8], [2.5, 7.5, -5.4], {"north": "braise", "all": "noir"})
    f.box("linteau", [-3.2, 7.5, -6.0], [3.2, 8.5, -5.3], {"all": "pierre"})
    f.box("cheminée", [1.5, 12.5, 0.5], [3.5, 16, 2.5], {"all": "brique"})
    f.box("braises", [-2, 3.1, -5.2], [2, 3.5, -3], {"up": "braise", "all": "noir"})
    f.c("pelle manche", (5.5, 7, -6.6), (0.6, 12, 0.6), {"all": "chene"}, rot=(0, 0, -22.5))
    f.c("pelle", (7.6, 1.6, -6.6), (2.6, 2.4, 0.3), {"all": "chene"}, rot=(0, 0, -22.5))


def f_planche_decouper(f):
    f.box("planche", [-6, 0, -4], [6, 1, 4], {"side": "chene", "up": "chene", "down": "chene"})
    f.box("poignée", [6, 0, -1], [7.5, 1, 1], {"all": "chene"})
    f.c("pain", (-2, 2.4, 0), (6, 2.8, 3.4), {"all": "pain"}, rot=(0, 22.5, 0))
    f.c("tranche", (2.2, 1.6, 1.5), (0.8, 2.8, 3), {"all": "pain"}, rot=(0, 22.5, 0))
    f.c("tranche", (3.4, 1.6, 1.5), (0.8, 2.8, 3), {"all": "pain"}, rot=(0, 22.5, 0))
    f.c("lame", (2.5, 1.2, -2.6), (5, 0.3, 1.0), {"all": "fer"}, rot=(0, -22.5, 0))
    f.c("manche", (-1.2, 1.3, -1.1), (2.4, 0.6, 0.9), {"all": "sombre"}, rot=(0, -22.5, 0))
    f.c("fromage", (-4, 1.9, -2.5), (2.4, 1.8, 2), {"all": "fromage_croute"})


def f_etagere_pots(f):
    f.box("dos", [-7, 0, 2], [7, 16, 3], {"all": "sombre"})
    for x in (-7, 6):
        f.box("côté", [x, 0, -3], [x + 1, 16, 3], {"all": "sombre"})
    for y in (0, 7.5, 15):
        f.box("tablette", [-7, y, -3], [7, y + 1, 3], {"all": "chene"})
    mats = ("verre_vert", "verre_ambre", "verre_bleu", "terre_cuite", "verre_brun", "terre_cuite")
    for i, x in enumerate((-4.5, -1, 2.5, 5)):
        f.cyl("pot", x - 0.5 if i == 3 else x, -0.4, 1, 4.5 - (i % 2), 1.4, {"side": mats[i], "ud": "liege"})
        f.c("bouchon", (x - (0.5 if i == 3 else 0), 6.3 - (i % 2), -0.4), (1.4, 1, 1.4), {"all": "liege"})
    for i, x in enumerate((-4, 0, 4)):
        f.cyl("bocal", x, -0.4, 8.5, 4 + (i % 2), 1.7, {"side": mats[i + 3], "ud": "toile"})


def f_jarre(f):
    f.cyl("jarre", 0, 0, 0, 2, 3.2, {"side": "terre_cuite", "ud": "terre_cuite"})
    f.cyl("jarre", 0, 0, 2, 6, 4.6, {"side": "terre_cuite", "ud": "terre_cuite"})
    f.cyl("jarre", 0, 0, 8, 2, 3.4, {"side": "terre_cuite", "ud": "terre_cuite"})
    f.cyl("col", 0, 0, 10, 2, 2.2, {"side": "terre_cuite", "ud": "noir"})
    f.cyl("lèvre", 0, 0, 11.4, 0.8, 2.8, {"side": "terre_cuite", "ud": "noir"})
    f.cyl("frise", 0, 0, 5.2, 1.0, 4.75, {"side": "noir", "ud": None})
    for sd in (-1, 1):
        f.c("anse", (sd * 3.6, 9.4, 0), (1.0, 2.4, 1.0), {"all": "terre_cuite"})


def f_arrosoir(f):
    f.cyl("cuve", 0, 0, 0, 6, 3.2, {"side": "cuivre", "ud": "cuivre"})
    f.cyl("cerclage", 0, 0, 4.6, 0.6, 3.35, {"side": "fer", "ud": None})
    # bec en escalier (pavés droits collés les uns aux autres, part du bas de la cuve vers le haut)
    for i in range(4):
        f.c("bec", (-3.4 - i * 1.0, 2.2 + i * 1.0, 0), (1.4, 1.4, 1.2), {"all": "cuivre"})
    f.c("pomme", (-7.6, 6.4, 0), (1.0, 2.4, 2.4), {"west": "fer", "all": "cuivre"})
    f.c("anse", (0, 8.6, 0), (5.4, 0.8, 0.8), {"all": "cuivre"})
    for x in (-2.4, 2.4):
        f.c("anse", (x, 7.2, 0), (0.8, 2.6, 0.8), {"all": "cuivre"})
    f.c("eau", (0, 5.9, 0), (4.4, 0.2, 4.4), {"up": "potion", "all": None})


def f_cible_tir(f):
    f.cyl_x("cible", 9, 0, -1.2, 2.4, 6.5, {"side": "foin", "east": "cible", "west": "cible"})
    for sd in (-1, 1):
        f.c("pied", (0, 5, sd * 4.2), (1.2, 11, 1.2), {"all": "sombre"}, rot=(sd * 22.5, 0, 0), origin=(0, 0, sd * 4.2))
    f.c("pied arrière", (3, 5, 0), (1.2, 11, 1.2), {"all": "sombre"}, rot=(0, 0, 22.5))
    for (y, z, a) in ((10.2, 1.0, 22.5), (8.2, -2.0, -22.5)):
        f.c("flèche", (-3.0, y, z), (5, 0.4, 0.4), {"all": "chene"}, rot=(0, 0, a / 2))
        f.c("plume", (-5.6, y, z), (1.4, 0.8, 0.2), {"all": "lait"})


def f_bouclier_mural(f):
    # bouclier du Zénith accroché au mur (dos au sud), deux épées croisées derrière
    for a in (45, -45):
        f.c("épée", (0, 8, 6.6), (1.0, 16, 0.4), {"all": "fer"}, rot=(0, 0, a))
        f.c("garde", (0, 8, 6.4), (3.6, 0.8, 0.6), {"all": "or"}, rot=(0, 0, a))
    f.box("bouclier", [-5, 2, 5], [5, 14, 6], {"north": "banniere", "all": "sombre"})
    f.box("bord", [-5.5, 13, 4.6], [5.5, 14.5, 6.2], {"all": "or"})
    f.box("bord", [-5.5, 1.5, 4.6], [-4.5, 14.5, 6.2], {"all": "or"})
    f.box("bord", [4.5, 1.5, 4.6], [5.5, 14.5, 6.2], {"all": "or"})
    f.box("pointe", [-3, 0.5, 4.8], [3, 2.5, 6], {"all": "or"})
    f.box("ombon", [-1.2, 6.8, 4.4], [1.2, 9.2, 5], {"all": "or"})


def f_trone_zenith(f):
    f.box("estrade", [-7, 0, -7], [7, 2, 7], {"up": "tissu_bleu", "all": "pierre"})
    f.box("assise", [-5.5, 2, -5], [5.5, 6.5, 5], {"up": "tissu_bleu", "all": "sombre"})
    f.box("dossier", [-5.5, 6.5, 3], [5.5, 22, 5.5], {"north": "tissu_bleu", "all": "sombre"})
    f.box("dossier or", [-6, 21, 2.6], [6, 23, 6], {"all": "or"})
    for x in (-6.5, 4.5):
        f.box("accoudoir", [x, 6.5, -5], [x + 2, 9, 3], {"all": "sombre"})
        f.box("pommeau", [x - 0.2, 9, -5.4], [x + 2.2, 10.6, -3.4], {"all": "or"})
    for x in (-5, -1.5, 1.5, 5):
        f.c("pointe", (x, 24 + (1.2 if abs(x) < 2 else 0), 4.3), (1.2, 2.4 + (1.2 if abs(x) < 2 else 0), 1.2), {"all": "or"})
    f.box("emblème", [-2, 14, 2.6], [2, 18, 3], {"north": "banniere", "all": "or"})



def f_brouette(f):
    f.box("caisse", [-5, 4, -4], [5, 9, 4], {"side": "chene", "up": None, "down": "chene"})
    f.box("fond", [-4.5, 4.5, -3.5], [4.5, 5, 3.5], {"all": "sombre"})
    f.box("terre", [-4.5, 7.5, -3.5], [4.5, 8.4, 3.5], {"up": "terre", "all": "sombre"})
    f.c("roue", (-7, 3, 0), (1.2, 6, 3.6), {"all": "fer_noir"})
    f.c("roue", (-7, 3, 0), (1.2, 3.6, 6), {"all": "fer_noir"})
    f.c("moyeu", (-7, 3, 0), (1.6, 1.6, 1.6), {"all": "fer"})
    for z in (-3.2, 3.2):
        f.c("brancard", (2.5, 5.2, z), (13, 1, 1), {"all": "sombre"}, rot=(0, 0, 22.5))
        f.c("pied", (3.5, 2.2, z), (1, 4.4, 1), {"all": "sombre"})
    for i, (x, z) in enumerate(((-2, -1), (1.5, 1.5), (-0.5, 1.8))):
        f.c("fleur", (x, 9.6, z), (1.6, 1.6, 1.6), {"all": "fleurs" if i != 1 else "feuilles"}, rot=(0, 45, 0))


def f_nichoir(f):
    f.box("poteau", [-0.8, 0, -0.8], [0.8, 10, 0.8], {"all": "sombre"})
    f.box("maison", [-3.5, 10, -3], [3.5, 15, 3], {"north": "chene", "all": "chene"})
    f.c("trou", (0, 13, -3.05), (1.8, 1.8, 0.2), {"all": "noir"})
    f.c("perchoir", (0, 11.4, -3.8), (0.5, 0.5, 1.6), {"all": "sombre"})
    for sd in (-1, 1):
        f.c("toit", (sd * 2.2, 16.2, 0), (5.4, 0.8, 7.4), {"all": "acajou"}, rot=(0, 0, -sd * 22.5))
    f.c("oiseau", (2.2, 15.4, -3.6), (1.6, 1.4, 2.0), {"all": "papier_rouge"})


def f_banc_jardin(f):
    for x in (-6.5, 5):
        f.box("pied", [x, 0, -3], [x + 1.5, 7, -1.5], {"all": "fer_noir"})
        f.box("pied", [x, 0, 2], [x + 1.5, 13, 3.5], {"all": "fer_noir"})
        f.box("accoudoir", [x, 7, -3], [x + 1.5, 8, 3.5], {"all": "fer_noir"})
    for z in (-2.6, -0.6, 1.4):
        f.box("latte", [-6.5, 5.5, z], [6.5, 6.5, z + 1.6], {"all": "chene"})
    for y in (8, 10.2):
        f.box("dossier", [-6.5, y, 2.4], [6.5, y + 1.6, 3.2], {"all": "chene"})


def f_etabli(f):
    f.box("plateau", [-7.5, 12, -5], [7.5, 14, 5], {"up": "chene", "all": "sombre"})
    for x in (-7, 5.5):
        for z in (-4.5, 3):
            f.box("pied", [x, 0, z], [x + 1.5, 12, z + 1.5], {"all": "sombre"})
    f.box("étagère", [-7, 3, -4.5], [7, 4, 4.5], {"all": "chene"})
    f.box("étau", [5, 14, -5.6], [7.5, 16, -3], {"all": "fer_noir"})
    f.c("marteau", (-2, 14.4, -1), (5, 0.6, 0.8), {"all": "chene"}, rot=(0, 22.5, 0))
    f.c("tête", (-4.4, 14.8, -2), (1.2, 1.4, 2.2), {"all": "fer"}, rot=(0, 22.5, 0))
    f.c("scie", (2.5, 14.2, 2), (6, 0.3, 2.2), {"all": "fer"}, rot=(0, -22.5, 0))
    f.box("planches", [-6, 4, -3.5], [2, 5.6, 3.5], {"all": "chene"})


def f_mannequin(f):
    # mannequin d'armure en bois avec plastron et casque du Zénith (2 blocs de haut)
    f.box("socle", [-4, 0, -4], [4, 1.5, 4], {"all": "pierre"})
    f.box("pied", [-0.8, 1.5, -0.8], [0.8, 12, 0.8], {"all": "sombre"})
    f.box("hanches", [-4, 11, -2], [4, 13, 2], {"all": "sombre"})
    f.box("plastron", [-4.5, 13, -2.6], [4.5, 22, 2.6], {"all": "fer"})
    f.box("ceinture", [-4.7, 13, -2.8], [4.7, 14.2, 2.8], {"all": "cuir"})
    f.box("col", [-3.5, 21.2, -2.8], [3.5, 22.2, 2.8], {"all": "or"})
    f.box("épaulière", [-6.5, 20, -2.8], [-4.2, 22.6, 2.8], {"all": "or"})
    f.box("épaulière", [4.2, 20, -2.8], [6.5, 22.6, 2.8], {"all": "or"})
    f.box("bras", [-6, 13, -1], [-4.5, 20, 1], {"all": "sombre"})
    f.box("bras", [4.5, 13, -1], [6, 20, 1], {"all": "sombre"})
    f.box("cou", [-0.8, 22, -0.8], [0.8, 23.5, 0.8], {"all": "sombre"})
    f.box("casque", [-3, 23.5, -3], [3, 29, 3], {"north": "fer_noir", "all": "fer"})
    f.box("visière", [-2.4, 25.5, -3.2], [2.4, 26.3, -3], {"all": "noir"})
    f.box("crête", [-0.6, 29, -2.5], [0.6, 31, 2.5], {"all": "papier_rouge"})
    f.box("emblème", [-1.5, 16, -2.8], [1.5, 19, -2.6], {"north": "banniere", "all": "or"})


FURNITURE = {
    # id : (nom, catégorie, solide, lumière, assise)
    "bouteille_vin": ("Bouteille de vin", "boissons", False, 0, 0, f_bouteille_vin),
    "bouteille_biere": ("Bouteille de bière", "boissons", False, 0, 0, f_bouteille_biere),
    "bouteille_rhum": ("Bouteille de rhum", "boissons", False, 0, 0, f_bouteille_rhum),
    "trio_bouteilles": ("Trio de bouteilles", "boissons", False, 0, 0, f_trio_bouteilles),
    "potion_bleue": ("Potion bleue", "boissons", False, 6, 0, f_potion_bleue),
    "potion_rose": ("Fiole rose", "boissons", False, 0, 0, f_potion_rose),
    "chope_biere": ("Chope de bière", "boissons", False, 0, 0, f_chope_biere),
    "verre_vin": ("Verre de vin", "boissons", False, 0, 0, f_verre_vin),
    "tonneau_biere": ("Tonneau de bière", "boissons", True, 0, 0, f_tonneau_biere),
    "tonnelet": ("Tonnelet", "boissons", False, 0, 0, f_tonnelet),
    "caisse_bouteilles": ("Caisse de bouteilles", "boissons", False, 0, 0, f_caisse_bouteilles),
    "pile_livres": ("Pile de livres", "livres", False, 0, 0, f_pile_livres),
    "livre_ouvert": ("Livre ouvert", "livres", False, 0, 0, f_livre_ouvert),
    "etagere_livres": ("Étagère à livres", "livres", True, 0, 0, f_etagere_livres),
    "parchemins": ("Parchemins", "livres", False, 0, 0, f_parchemins),
    "lanterne_zenith": ("Lanterne du Zénith", "lumières", False, 15, 0, f_lanterne_zenith),
    "lanterne_chaude": ("Lanterne", "lumières", False, 15, 0, f_lanterne_chaude),
    "lanterne_suspendue": ("Lanterne suspendue", "lumières", False, 15, 0, f_lanterne_suspendue),
    "lanterne_papier": ("Lanterne en papier", "lumières", False, 13, 0, f_lanterne_papier),
    "lampadaire": ("Lampadaire", "lumières", True, 15, 0, f_lampadaire),
    "bougies": ("Bougies", "lumières", False, 10, 0, f_bougies),
    "chandelier": ("Chandelier", "lumières", False, 12, 0, f_chandelier),
    "crane_bougie": ("Crâne à bougie", "lumières", False, 9, 0, f_crane_bougie),
    "feu_camp": ("Feu de camp", "lumières", False, 15, 0, f_feu_camp),
    "comptoir": ("Comptoir de bar", "taverne", True, 0, 0, f_comptoir),
    "tabouret": ("Tabouret de bar", "taverne", True, 0, 11, f_tabouret),
    "table_taverne": ("Table de taverne", "taverne", True, 0, 0, f_table_taverne),
    "chaise": ("Chaise", "taverne", True, 0, 8, f_chaise),
    "banc": ("Banc", "taverne", True, 0, 8, f_banc),
    "tonneau_debout": ("Tonneau-table", "taverne", True, 0, 0, f_tonneau_debout),
    "horloge": ("Horloge", "taverne", True, 0, 0, f_horloge),
    "tapis": ("Tapis du Zénith", "taverne", False, 0, 0, f_tapis),
    "tableau_noir": ("Tableau des prix", "taverne", False, 0, 0, f_tableau_noir),
    "botte_foin": ("Botte de foin", "ferme", True, 0, 9, f_botte_foin),
    "tas_foin": ("Tas de foin", "ferme", False, 0, 0, f_tas_foin),
    "fourche": ("Fourche", "ferme", False, 0, 0, f_fourche),
    "sac_ble": ("Sac de blé", "ferme", False, 0, 0, f_sac_ble),
    "panier_pommes": ("Panier de pommes", "ferme", False, 0, 0, f_panier_pommes),
    "seau_lait": ("Seau de lait", "ferme", False, 0, 0, f_seau_lait),
    "meule_fromage": ("Meule de fromage", "ferme", False, 0, 0, f_meule_fromage),
    "panier_pain": ("Panier de pain", "ferme", False, 0, 0, f_panier_pain),
    "jambon": ("Jambon suspendu", "ferme", False, 0, 0, f_jambon),
    "pot_plante": ("Plante en pot", "déco", False, 0, 0, f_pot_plante),
    "pot_fleurs": ("Pot de fleurs", "déco", False, 0, 0, f_fleurs),
    "caisse_bois": ("Caisse en bois", "déco", True, 0, 0, f_caisse_bois),
    "sac_pieces": ("Sac de pièces", "déco", False, 0, 0, f_sac_pieces),
    "coffre_tresor": ("Coffre au trésor", "déco", True, 0, 0, f_coffre_tresor),
    "ratelier_epees": ("Râtelier d'épées", "déco", True, 0, 0, f_ratelier_epees),
    "drapeau_zenith": ("Drapeau du Zénith", "déco", True, 0, 0, f_drapeau_zenith),
    "enclume": ("Petite enclume", "déco", True, 0, 0, f_enclume),
    "chaudron": ("Chaudron magique", "déco", True, 8, 0, f_chaudron),
    # v5 (numéros de blocs ajoutés à la fin de block_ids.json, aucun ancien meuble ne bouge)
    "four_pain": ("Four à pain", "cuisine", True, 10, 0, f_four_pain),
    "planche_decouper": ("Planche à découper", "cuisine", False, 0, 0, f_planche_decouper),
    "etagere_pots": ("Étagère à bocaux", "cuisine", True, 0, 0, f_etagere_pots),
    "jarre": ("Jarre en terre cuite", "cuisine", False, 0, 0, f_jarre),
    "arrosoir": ("Arrosoir", "jardin", False, 0, 0, f_arrosoir),
    "cible_tir": ("Cible de tir", "médiéval", True, 0, 0, f_cible_tir),
    "bouclier_mural": ("Bouclier du Zénith", "médiéval", False, 0, 0, f_bouclier_mural),
    "trone_zenith": ("Trône du Zénith", "médiéval", True, 0, 6, f_trone_zenith),
    "brouette": ("Brouette fleurie", "jardin", True, 0, 0, f_brouette),
    "nichoir": ("Nichoir", "jardin", False, 0, 0, f_nichoir),
    "banc_jardin": ("Banc de jardin", "jardin", True, 0, 6, f_banc_jardin),
    "etabli": ("Établi", "médiéval", True, 0, 0, f_etabli),
    "mannequin": ("Mannequin d'armure", "médiéval", True, 0, 0, f_mannequin),
}


def furniture():
    """id -> (texture, modèle Java, infos)."""
    out = {}
    for fid, (name, cat, solid, light, seat, fn) in FURNITURE.items():
        f = Furni(fid)
        fn(f)
        tid = f"zenith:item/furniture/{fid}"
        j = to_java(f.m, tid)
        j["display"] = block_display(j)
        out[fid] = (f.texture(), j, {"name": name, "category": cat, "solid": solid, "light": light, "seat": seat}, f)
    # les 6 packs de pièces de la boutique servent aussi de déco
    for n, title in g.PACKS.items():
        rnd = random.Random("pack-%d" % n)
        tex = g.pack_texture(n, rnd)
        m = g.build_pack(n, rnd)
        fid = f"pieces_{n}"
        tid = f"zenith:item/furniture/{fid}"
        j = to_java(m, tid)
        j["display"] = block_display(j)
        out[fid] = (tex, j, {"name": title, "category": "trésors", "solid": n >= 3, "light": 0, "seat": 0}, None)
    return out
