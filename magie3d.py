"""Pets « magie noire » faits maison : chat noir, grimoire volant, crâne enflammé -> .bbmodel lisibles par pets3d.py et Blockbench.

    python3 magie3d.py <dossier>     écrit <id>.bbmodel et <id>.png (aperçu)

Tant que le propriétaire n'a pas validé : dossier src/pets_essai, jamais src/pets (sinon ils entrent dans le pack).
Repère : x est, y haut, z sud ; le pet regarde le nord (-z). 1 unité = 1 pixel.
"""
import base64, io, json, math, os, random, sys, uuid
from PIL import Image

N = 128                       # côté des deux textures : normale, et « _glow » (brille dans le noir)
TURQ, CLAIR, FONCE = (47, 243, 224), (190, 255, 247), (12, 138, 146)


def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Pet:
    def __init__(self, pid):
        self.id, self.tex, self.cur = pid, [Image.new("RGBA", (N, N)), Image.new("RGBA", (N, N))], [[0, 0, 0], [0, 0, 0]]
        self.els, self.roots, self.os, self.an, self.r = [], [], {}, {}, random.Random(pid)

    def uid(self): return str(uuid.UUID(int=self.r.getrandbits(128)))

    def bone(self, nom, origine, parent=None, rot=(0, 0, 0)):
        g = {"name": nom, "origin": list(origine), "rotation": list(rot), "uuid": self.uid(), "export": True, "visibility": True, "isOpen": True, "color": 0, "children": []}
        (self.os[parent]["children"] if parent else self.roots).append(g); self.os[nom] = g

    def place(self, t, w, h):
        c = self.cur[t]
        if c[0] + w > N: c[0], c[1], c[2] = 0, c[1] + c[2], 0
        x, y = c[0], c[1]; c[0] += w; c[2] = max(c[2], h)
        assert y + h <= N, "texture pleine"
        return x, y

    def cube(self, os_, frm, to, peint, glow=False, d=1, rot=None, origine=None, faces="north east south west up down"):
        """peint(face, x, y, w, h) -> couleur (r, v, b[, a]) ; d = pixels de texture par unité"""
        s = [abs(to[i] - frm[i]) for i in range(3)]
        dim = {"north": (s[0], s[1]), "south": (s[0], s[1]), "east": (s[2], s[1]), "west": (s[2], s[1]), "up": (s[0], s[2]), "down": (s[0], s[2])}
        e = {"name": "cube", "type": "cube", "uuid": self.uid(), "from": list(frm), "to": list(to), "autouv": 0, "color": 0, "box_uv": False,
             "origin": list(origine or [(a + b) / 2 for a, b in zip(frm, to)]), "rotation": list(rot or (0, 0, 0)), "faces": {}}
        t = int(glow)
        for f in faces.split():
            w, h = (max(1, round(v * d)) for v in dim[f])
            if 0 in dim[f]: continue
            x, y = self.place(t, w, h)
            for i in range(w):
                for j in range(h):
                    c = peint(f, i, j, w, h)
                    if c: self.tex[t].putpixel((x + i, y + j), tuple(max(0, min(255, int(v))) for v in c[:3]) + ((c[3],) if len(c) > 3 else (255,)))
            e["faces"][f] = {"uv": [x, y, x + w, y + h], "texture": t}
        self.els.append(e); self.os[os_]["children"].append(e["uuid"])

    def anim(self, nom, duree, pistes):
        """pistes : {os: {"rotation"|"position"|"scale": fonction(t de 0 à 1) -> (x, y, z)}} en vrais angles ; boucle parfaite si f(0) = f(1)"""
        a = {"uuid": self.uid(), "name": nom, "loop": "loop", "override": False, "length": duree, "snapping": 20, "animators": {}}
        n = round(duree / .1)
        for o, ch in pistes.items():
            k = []
            for c, f in ch.items():
                for i in range(n + 1):
                    v = list(f(i / n)); v = [-v[0], -v[1], v[2]] if c == "rotation" else [-v[0], v[1], v[2]] if c == "position" else v
                    k.append({"channel": c, "time": round(i * .1, 2), "interpolation": "linear", "uuid": self.uid(), "data_points": [dict(zip("xyz", (round(q, 3) for q in v)))]})
            a["animators"][self.os[o]["uuid"]] = {"name": o, "type": "bone", "keyframes": k}
        self.an[nom] = (a, pistes)

    def json(self, pose=None):
        tx = []
        for i, im in enumerate(self.tex):
            b = io.BytesIO(); im.save(b, "PNG")
            tx.append({"name": self.id + ("_glow" if i else "") + ".png", "id": str(i), "uuid": str(uuid.UUID(int=i + 1)), "width": N, "height": N, "uv_width": N, "uv_height": N,
                       "source": "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()})
        j = {"meta": {"format_version": "4.10", "model_format": "free", "box_uv": False}, "name": self.id, "resolution": {"width": N, "height": N},
             "elements": self.els, "outliner": json.loads(json.dumps(self.roots)), "textures": tx, "animations": [a for a, _ in self.an.values()]}
        if pose:                                     # pour l'aperçu : fige une image de l'animation (rotations seulement)
            nom, t = pose; pistes = self.an[nom][1]
            def w(g):
                if isinstance(g, dict):
                    f = pistes.get(g["name"], {}).get("rotation")
                    if f: g["rotation"] = [a + b for a, b in zip(g["rotation"], f(t))]
                    for c in g["children"]: w(c)
            for g in j["outliner"]: w(g)
        return j


S = lambda t, k=1, d=0.: math.sin(2 * math.pi * (k * t + d))


def matiere(p, base, grain=.06, haut=.18, bas=.25):
    """couleur unie vivante : grain, dessus éclairé, bas plus sombre"""
    def f(face, x, y, w, h):
        c = mix(base, (255, 255, 255), p.r.random() * grain); c = mix(c, (0, 0, 0), p.r.random() * grain)
        if face == "up": return mix(c, (255, 255, 255), haut * .5)
        if face == "down": return mix(c, (0, 0, 0), bas)
        k = y / max(1, h - 1)
        return mix(mix(c, (255, 255, 255), haut * max(0, .4 - k)), (0, 0, 0), bas * max(0, k - .5))
    return f


def dessin(fond, par_face):
    """fond + petits dessins : {face: ["lignes de caractères"], ...} et palette"""
    plans, pal = par_face
    def f(face, x, y, w, h):
        L = plans.get(face)
        if L and y < len(L) and x < len(L[y]) and L[y][x] in pal: return pal[L[y][x]]
        return fond(face, x, y, w, h)
    return f


# ------------------------------------------------------------------ chat noir

def chat():
    p = Pet("chat_noir"); N1, N2, V = (30, 24, 42), (44, 35, 62), (126, 62, 196)
    poil, clair, violet, rose = matiere(p, N1, .05, .22), matiere(p, N2, .05, .2), matiere(p, V), matiere(p, (214, 110, 170))
    lueur = lambda *a: TURQ
    p.bone("corps", (0, 6, 0))
    p.cube("corps", (-3.5, 4, -5), (3.5, 10, 5), poil); p.cube("corps", (-3, 4.5, 5), (3, 9.5, 6), poil); p.cube("corps", (-2.5, 4.2, -6), (2.5, 9, -5), clair)
    for x, y, z in ((-3.6, 8, -2), (-3.6, 6, 2), (3.1, 7, 0), (3.1, 8.5, 3), (-1, 9.6, 2), (1.5, 9.6, -1), (-2, 9.6, 4)):      # étoiles dans le poil
        p.cube("corps", (x, y, z), (x + .5, y + .5, z + .5), lueur, True)
    # tête
    p.bone("tete", (0, 10, -5), "corps")
    p.cube("tete", (-5, 8, -12), (5, 16, -4), poil); p.cube("tete", (-5.6, 8.6, -10.5), (5.6, 12.5, -6), clair)                    # joues
    p.cube("tete", (-2, 8.3, -13), (2, 10.8, -12), matiere(p, (62, 50, 84), .05))                                                   # museau
    p.cube("tete", (-.75, 10.1, -13.4), (.75, 11, -12.9), rose, d=2)
    for s in (-1, 1):
        a, b = sorted((s * 1.3, s * 4.1))
        p.cube("tete", (a, 10.8, -12.25), (b, 13.8, -11.9), lambda f, x, y, w, h: CLAIR if y < 2 and x in (1, 2) else (10, 20, 34) if w * .4 <= x < w * .62 else mix(TURQ, (20, 170, 190), y / h), True, 2)      # yeux fendus
        for k in (0, 1):                                                                                                                  # moustaches
            x0, x1 = sorted((s * 2, s * 7)); p.cube("tete", (x0, 9.2 + k, -12.6), (x1, 9.4 + k, -12.4), lambda *q: (206, 196, 232), rot=(0, s * -14, s * (k * 16 - 8)), origine=(s * 2, 9.3 + k, -12.5))
        o = f"oreille{'g' if s < 0 else 'd'}"; p.bone(o, (s * 3.3, 15.5, -8), "tete", (0, 0, -s * 8))
        x = s * 3.3
        p.cube(o, (x - 1.9, 15.5, -9), (x + 1.9, 17.5, -7), poil); p.cube(o, (x - 1.3, 17.5, -8.8), (x + 1.3, 19, -7.2), poil); p.cube(o, (x - .7, 19, -8.6), (x + .7, 20.2, -7.4), poil)
        p.cube(o, (x - 1.1, 15.8, -9.2), (x + 1.1, 18, -8.9), violet, d=2)
    lune = [".###..", "###...", "##....", "##....", "###...", ".####."]                                                              # croissant de lune sur le front
    p.cube("tete", (-1.1, 13.5, -12.2), (1.3, 15.9, -12.05), lambda f, x, y, w, h: CLAIR if lune[y][x] == "#" else None, True, 2.5, faces="north")
    # collier et pendentif
    p.cube("corps", (-3.9, 8.2, -5.4), (3.9, 9.6, -3.6), violet); p.bone("pendentif", (0, 8.4, -6), "corps")
    p.cube("pendentif", (-1, 6, -6.7), (1, 8.2, -6), lambda f, x, y, w, h: (255, 214, 92) if (x + y) % 3 else (255, 240, 170), d=2); p.cube("pendentif", (-.5, 6.5, -6.9), (.5, 7.5, -6.6), lueur, True)
    # pattes
    for nom, x, z in (("avg", -2.3, -3.6), ("avd", 2.3, -3.6), ("arg", -2.3, 3.6), ("ard", 2.3, 3.6)):
        p.bone(nom, (x, 5, z), "corps"); p.cube(nom, (x - 1.2, 1, z - 1.2), (x + 1.2, 6, z + 1.2), poil); p.cube(nom, (x - 1.4, 0, z - 1.9), (x + 1.4, 1.6, z + 1.2), clair)
    # queue en trois morceaux, bout en flamme
    p.bone("q1", (0, 8.5, 5.5), "corps", (-50, 0, 0)); p.cube("q1", (-1, 7.5, 5.5), (1, 9.5, 11), poil)
    p.bone("q2", (0, 8.5, 10.7), "q1", (-35, 0, 0)); p.cube("q2", (-1, 7.5, 10.3), (1, 9.5, 15), poil)
    p.bone("q3", (0, 8.5, 14.7), "q2", (35, 0, 0)); p.cube("q3", (-1.2, 7.3, 14.4), (1.2, 9.7, 17), violet)
    p.cube("q3", (-1.6, 6.9, 16.8), (1.6, 10.1, 19.4), lambda f, x, y, w, h: CLAIR if p.r.random() < .35 else TURQ, True); p.cube("q3", (-1, 7.5, 19.4), (1, 9.5, 21), lambda *a: TURQ, True); p.cube("q3", (-.5, 8, 21), (.5, 9, 22.3), lambda *a: FONCE, True)
    queue = lambda k, a: {"q1": {"rotation": lambda t: (4 * S(t, k), a * S(t, k), 0)}, "q2": {"rotation": lambda t: (0, a * S(t, k, -.15), 0)}, "q3": {"rotation": lambda t: (0, a * 1.3 * S(t, k, -.3), 0)}}
    tic = lambda t, d: max(0, 1 - abs(t - d) / .03)
    p.anim("idle", 4, {"tete": {"rotation": lambda t: (2 * S(t, 2), 9 * S(t), 5 * S(t, 1, .25))}, "corps": {"position": lambda t: (0, .15 * S(t, 2), 0)}, "oreilleg": {"rotation": lambda t: (0, 0, 16 * tic(t, .3))}, "oreilled": {"rotation": lambda t: (0, 0, -16 * tic(t, .7))},
                       "pendentif": {"rotation": lambda t: (0, 0, 5 * S(t, 2))}, **queue(1, 16)})
    pas = lambda d: {"rotation": lambda t: (32 * S(t, 1, d), 0, 0)}
    p.anim("walk", .8, {"corps": {"position": lambda t: (0, .5 * abs(S(t)), 0)}, "tete": {"rotation": lambda t: (3 * S(t, 2), 0, 0)}, "avg": pas(0), "ard": pas(0), "avd": pas(.5), "arg": pas(.5), "pendentif": {"rotation": lambda t: (10 * S(t, 2), 0, 0)}, **queue(1, 10)})
    return p


# ------------------------------------------------------------------ grimoire volant

def grimoire():
    p = Pet("grimoire"); CUIR, OR = (74, 34, 112), (236, 184, 70)
    cuir, orr = matiere(p, CUIR, .07), matiere(p, OR, .12)
    tranche = lambda f, x, y, w, h: (240, 226, 190) if (y if f not in ("up", "down") else 0) % 2 == 0 else (206, 186, 142)
    rune = ["..#.....#...", ".###...#.#..", "..#..#..#...", "............", "##.#.###.##.", "............", "#.###.##.###", "............", "###.#.####..", "............", ".##.###.#.#.", "............", "#.##.##.###.", "............"]
    def papier(f, x, y, w, h):
        c = mix((246, 233, 202), (214, 190, 146), p.r.random() * .25 + (.35 if x in (0, w - 1) or y in (0, h - 1) else 0))
        return c
    p.bone("livre", (0, 10, 0), None, (38, 0, 0))                 # pages tournées vers l'arrière, donc vers son maître
    p.cube("livre", (-1.5, 8.8, -8), (1.5, 10, 8), cuir)
    for z in (-6.5, -.75, 5): p.cube("livre", (-1.8, 8.5, z), (1.8, 10.2, z + 1.5), orr)
    for s, c in ((-1, "g"), (1, "d")):
        X = lambda a, b: sorted((s * a, s * b))
        o = "aile" + c; p.bone(o, (s * 1, 10, 0), "livre", (0, 0, s * 16))
        a, b = X(1, 12.5); p.cube(o, (a, 9, -8.5), (b, 10, 8.5), cuir)
        for z0, z1 in ((-8.8, -5.8), (5.8, 8.8)): a, b = X(9.8, 12.8); p.cube(o, (a, 8.7, z0), (b, 10.3, z1), orr)                         # coins dorés
        a, b = X(4, 9); p.cube(o, (a, 8.6, -2.5), (b, 9.1, 2.5), orr); a, b = X(5, 8); p.cube(o, (a, 8.3, -1.5), (b, 8.7, 1.5), lambda f, x, y, w, h: CLAIR if (x, y) == (1, 1) else TURQ, True)   # gemme dessous
        a, b = X(.4, 11.4); p.cube(o, (a, 10, -7.5), (b, 12, 7.5), lambda f, x, y, w, h: papier(f, x, y, w, h) if f == "up" else tranche(f, x, y, w, h))
        # runes qui brillent, posées sur la page
        for j, L in enumerate(rune):
            k = 0
            while k < len(L):
                if L[k] == "#":
                    n = len(L[k:]) - len(L[k:].lstrip("#")); a, b = X(1.6 + k * .75, 1.6 + (k + n) * .75 - .1)
                    p.cube(o, (a, 12, -6.2 + j * .9), (b, 12.12, -5.6 + j * .9), lambda *q: TURQ if j > 2 else (170, 92, 255), True, faces="up"); k += n
                k += 1
    # trois pages qui tournent l'une après l'autre
    for i in range(3):
        p.bone(f"page{i}", (0, 12 + i * .05, 0), "livre"); p.cube(f"page{i}", (.3, 12.1 + i * .05, -7.2), (11, 12.2 + i * .05, 7.2), lambda f, x, y, w, h: FONCE if y % 2 == 0 and 1 < x < w - 2 and 1 < y < h - 2 and p.r.random() < .5 else papier(f, x, y, w, h))
    # marque-page
    p.bone("ruban", (0, 9.6, 8), "livre"); p.cube("ruban", (-.8, 9.4, 8), (.8, 9.7, 12), lambda *a: TURQ, True); p.bone("ruban2", (0, 9.5, 12), "ruban"); p.cube("ruban2", (-.8, 9.4, 12), (.8, 9.7, 15), lambda f, x, y, w, h: mix(TURQ, FONCE, y / max(1, h)), True)
    # éclats qui tournent autour
    p.bone("ronde", (0, 12, 0))
    for i in range(4):
        a = i * math.pi / 2 + .5; x, z, y = 15.5 * math.cos(a), 15.5 * math.sin(a), 12 + (-1) ** i * 2.5
        p.bone(f"eclat{i}", (x, y, z), "ronde", (0, 45, 0)); c = (170, 92, 255) if i % 2 else TURQ
        p.cube(f"eclat{i}", (x - .8, y - .8, z - .8), (x + .8, y + .8, z + .8), lambda *q, c=c: mix(c, (255, 255, 255), p.r.random() * .4), True); p.cube(f"eclat{i}", (x - .4, y - 1.8, z - .4), (x + .4, y + 1.8, z + .4), lambda *q, c=c: c, True)
    page = lambda i: {"rotation": lambda t: (0, 0, 14 + 152 * (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - .08 - i * .26) / .3))))}
    def vie(v, ampl, duree):
        return {"livre": {"position": lambda t: (0, .9 * S(t, v), 0), "rotation": lambda t: (3 * S(t, v, .2), 0, 0)}, "ailed": {"rotation": lambda t: (0, 0, ampl * S(t, v))}, "aileg": {"rotation": lambda t: (0, 0, -ampl * S(t, v))},
                **{f"page{i}": page(i) for i in range(3)}, "ruban": {"rotation": lambda t: (12 * S(t, v, .3) + 14, 0, 0)}, "ruban2": {"rotation": lambda t: (18 * S(t, v, .1), 0, 0)}, "ronde": {"rotation": lambda t: (0, 360 * t, 0)}}
    p.anim("idle", 4, vie(2, 6, 4)); p.anim("fly", 2.4, vie(4, 17, 2.4))
    return p


# ------------------------------------------------------------------ crâne enflammé

def crane():
    p = Pet("crane"); OS = (226, 216, 190)
    os_, sombre = matiere(p, OS, .09, .25, .3), lambda f, x, y, w, h: (22, 14, 30)
    fissure = ({"up": [], "north": ["..........", ".....#....", "......#...", ".....#....", "....#....."], "east": ["....#.....", "...#......", "...##.....", ".....#...."], "south": ["..#.......", "...#......", "..##......", ".#........"]}, {"#": (120, 102, 92)})
    p.bone("crane", (0, 9, 0))
    p.cube("crane", (-5, 9, -5), (5, 17, 6), dessin(os_, fissure)); p.cube("crane", (-4.2, 17, -4), (4.2, 18, 5), os_); p.cube("crane", (-5.4, 11, -3), (5.4, 15.5, 4.5), os_)
    p.cube("crane", (-4.6, 12.6, -5.8), (4.6, 14.6 + .3, -5), os_)                                                                    # arcade
    p.cube("crane", (-4.4, 7.4, -5.4), (4.4, 10, 1), os_)                                                                               # pommettes et mâchoire du haut
    for s in (-1, 1):
        a, b = sorted((s * .9, s * 4.1)); p.cube("crane", (a, 10, -5.45), (b, 13.1, -4.9), sombre)                                        # orbite
        a, b = sorted((s * .7, s * 4.4)); p.cube("crane", (a, 13.1, -6.2), (b, 14.1, -5), os_, rot=(0, 0, s * 15), origine=(s * 2.4, 13.6, -5.5))   # sourcil fâché
        o = "oeil" + ("g" if s < 0 else "d"); p.bone(o, (s * 2.5, 11.4, -5.5), "crane")
        a, b = sorted((s * 1.6, s * 3.4)); p.cube(o, (a, 10.5, -5.75), (b, 12.3, -5.4), lambda f, x, y, w, h: CLAIR if 0 < x < w - 1 and 0 < y < h - 1 else TURQ, True, 2)
    p.cube("crane", (-.7, 8.9, -5.6), (.7, 10.5, -5.2), sombre)
    dent = matiere(p, (252, 248, 234), .03, .1, .12)
    p.cube("crane", (-4.2, 5.6, -4.6), (4.2, 7.4, -4.2), sombre)                                                                          # noir derrière les dents
    for i in range(5): x = -3.9 + i * 1.6; p.cube("crane", (x, 5.9 if i % 4 else 5.3, -5.3), (x + 1.2, 7.5, -4.4), dent)                # dents du haut, canines plus longues
    p.cube("crane", (-3.2, 6, -3.8), (3.2, 8, 0), lambda *a: FONCE, True)                                                          # feu dans la bouche
    p.bone("machoire", (0, 7.5, 1), "crane", (10, 0, 0))
    p.cube("machoire", (-4, 2.2, -5), (4, 4.2, 0), os_); p.cube("machoire", (-4.4, 2.6, -1.5), (-3.2, 8, 1), os_); p.cube("machoire", (3.2, 2.6, -1.5), (4.4, 8, 1), os_)
    for i in range(4): x = -3.1 + i * 1.65; p.cube("machoire", (x, 4.2, -4.9), (x + 1.2, 5.3, -4), dent)
    # flammes : langues de cubes empilés, blanc à la base, bleu-vert foncé au bout
    def langue(nom, x, y, z, h, l, rot):
        p.bone(nom, (x, y, z), "crane", rot); n = 6
        for i in range(n):
            w = l * (.8, 1, .86, .62, .4, .2)[i]; dx, dz = (0, .12, .22, .05, -.2, -.1)[i] * l, (0, 0, .1, .25, .3, .5)[i] * l * .6
            f = lambda fa, u, v, W, H, i=i: mix(mix(CLAIR, TURQ, min(1, (i + p.r.random() * .5) / 2)), FONCE, max(0, (i - 2.4 + p.r.random() * .6) / 3))
            p.cube(nom, (x - w / 2 + dx, y + h * i / n, z - w / 2 + dz), (x + w / 2 + dx, y + h * (i + 1) / n, z + w / 2 + dz), f, True)
    R = [("f0", 0, 17, 1.2, 15, 4.2, (-10, 0, 0)), ("f1", -3.2, 17, -1, 9.5, 2.8, (2, 30, 16)), ("f2", 3.2, 17, -.6, 11, 2.8, (-4, -30, -14)), ("f3", -3.4, 16.6, 4, 12, 3, (-24, 0, 12)), ("f4", 3.4, 16.6, 4, 9.5, 3, (-26, 0, -14)),
         ("f5", 0, 16, 5.2, 11, 3.4, (-40, 0, 0)), ("f6", 0, 17.4, -2.9, 7, 2.2, (12, 45, 0)), ("f7", -5.2, 15, 3, 7, 2, (-22, 0, 26)), ("f8", 5.2, 15, 3, 7.5, 2, (-22, 0, -26))]
    for r in R: langue(*r)
    def feu(v, vent):
        out = {}
        for i, r in enumerate(R):
            d = i * .37
            out[r[0]] = {"rotation": lambda t, d=d: (vent + 7 * S(t, v, d), 0, 8 * S(t, v, d + .3)), "scale": lambda t, d=d: (1 + .1 * S(t, v * 2, d), 1 + .22 * S(t, v, d + .1), 1 + .1 * S(t, v * 2, d))}
        return out
    claque = lambda t: 13 * max(0, S(t, 4)) if .55 < t < .95 else 0
    cligne = {"scale": lambda t: (1, 1 - .85 * max(0, 1 - abs(t - .4) / .035), 1)}
    p.anim("idle", 4, {"crane": {"position": lambda t: (0, .9 * S(t), 0), "rotation": lambda t: (3 * S(t, 1, .2), 8 * S(t), 4 * S(t, 1, .4))}, "machoire": {"rotation": lambda t: (claque(t), 0, 0)}, "oeilg": cligne, "oeild": cligne, **feu(4, 0)})
    p.anim("fly", 1.6, {"crane": {"position": lambda t: (0, .7 * S(t), 0), "rotation": lambda t: (9, 0, 5 * S(t))}, "machoire": {"rotation": lambda t: (9 + 7 * S(t, 2), 0, 0)}, **feu(3, -24)})
    return p


if __name__ == "__main__":
    import soft3d
    d = sys.argv[1]; os.makedirs(d, exist_ok=True)
    for f, pose in ((chat, ("idle", .12)), (grimoire, ("idle", .42)), (crane, ("idle", .6))):
        p = f(); json.dump(p.json(), open(f"{d}/{p.id}.bbmodel", "w")); json.dump(p.json(pose), open(f"{d}/_pose.json", "w"))
        for n, (y, x) in {"face": (30, 18), "dos": (150, 25) if p.id != "grimoire" else (200, 20)}.items(): soft3d.render(f"{d}/_pose.json", f"{d}/{p.id}_{n}.png", y, x, 420)
        os.remove(f"{d}/_pose.json"); print(p.id, len(p.els), "cubes", len(p.os), "os")
