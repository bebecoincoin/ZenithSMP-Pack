"""Pets « magie noire » faits maison : chat noir, grimoire volant, crâne -> .bbmodel lisibles par pets3d.py et Blockbench.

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
        if pose:                                     # pour l'aperçu : fige une image de l'animation (rotations et positions)
            nom, t = pose; pistes = self.an[nom][1]; E = {e["uuid"]: e for e in json.loads(json.dumps(self.els))}; j["elements"] = list(E.values())
            def pousse(g, v):
                o = E[g] if isinstance(g, str) else g
                o["origin"] = [a + b for a, b in zip(o["origin"], v)]
                if isinstance(g, str): o["from"], o["to"] = ([a + b for a, b in zip(o[k], v)] for k in ("from", "to"))
                else: [pousse(c, v) for c in g["children"]]
            def w(g):
                if isinstance(g, dict):
                    for c in g["children"]: w(c)
                    ch = pistes.get(g["name"], {})
                    if "position" in ch: pousse(g, ch["position"](t))
                    if "rotation" in ch: g["rotation"] = [a + b for a, b in zip(g["rotation"], ch["rotation"](t))]
            for g in j["outliner"]: w(g)
        return j


def au_sol(p, os_, toujours, jamais_dessous=(), pieds=()):
    """cale l'animation en hauteur : le point le plus bas du modèle touche le sol (toujours), ou ne passe jamais dessous"""
    import numpy as np, pets3d
    for nom in (*toujours, *jamais_dessous):
        j = p.json(); B = pets3d._bones(j); E = {e["uuid"]: e for e in j["elements"]}; a, pistes = p.an[nom]; ch = pets3d._channels(a, B); n = round(a["length"] / .1); dy = []
        for i in range(n + 1):
            M = pets3d._pose(B, ch, i * .1); bas = 99
            for k, b in enumerate(B):
                if pieds and b["name"] not in pieds: continue
                for u in b["cubes"]:
                    e = E[u]; R = pets3d._T(e["origin"]) @ pets3d._R(e.get("rotation", (0, 0, 0))) @ pets3d._T([-v for v in e["origin"]])
                    for x in (0, 1):
                        for y in (0, 1):
                            for z in (0, 1): bas = min(bas, (M[k] @ R @ np.array([(e["from"], e["to"])[x][0], (e["from"], e["to"])[y][1], (e["from"], e["to"])[z][2], 1.]))[1])
            dy.append(-bas if nom in toujours else max(0, -bas))
        av = pistes.setdefault(os_, {}).get("position", lambda t: (0, 0, 0))
        pistes[os_]["position"] = lambda t, av=av, dy=dy, n=n: (av(t)[0], av(t)[1] + dy[min(n, round(t * n))], av(t)[2])
        p.anim(nom, a["length"], pistes); print(" ", nom, "calé de", round(min(dy), 2), "à", round(max(dy), 2))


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


def quadrupede(p, qk=1., plus=None):
    """animations d'un quatre-pattes bâti comme le chat (mêmes os et mêmes hanches) ; qk : force de la queue ; plus : {animation: {os: piste}}"""
    qx = lambda v: (lambda t: qk * v(t)) if callable(v) else qk * v
    anim = lambda nom, d, pistes: p.anim(nom, d, {o: c for o, c in {**pistes, **(plus or {}).get(nom, {})}.items() if o in p.os})
    # --- animations. Angle x positif : patte vers l'avant, nez vers le haut ; genou négatif : pied replié vers l'arrière.
    R = lambda x=0, y=0, z=0: {"rotation": lambda t: tuple(v(t) if callable(v) else v for v in (x, y, z))}
    P_ = lambda y, z=0: {"position": lambda t: (0, y(t) if callable(y) else y, z(t) if callable(z) else z)}
    def pattes(av, ar, gav=0, gar=0, dec=(0, 0, 0, 0), plat=.75):
        """hanche et genou (fonction de t ou angle) des pattes avant et arrière ; dec : décalage de chaque patte ; plat : part de l'angle que la cheville rattrape (1 = pied à plat)"""
        o = {}
        for (n, h, g), d in zip((("avg", av, gav), ("avd", av, gav), ("arg", ar, gar), ("ard", ar, gar)), dec):
            f = lambda v, d=d: (lambda t: v(t + d)) if callable(v) else v
            h, g = f(h), f(g); va = lambda v, t: v(t) if callable(v) else v
            o[n], o[n + "2"], o[n + "3"] = R(h), R(g), R(lambda t, h=h, g=g: -plat * (va(h, t) + va(g, t)))
        return o
    def queue(q1, balance, k=1, q2=0, q3=0, cote=0):
        return {"q1": R(qx(q1), lambda t: balance * S(t, k) + cote), "q2": R(qx(q2), lambda t: balance * S(t, k, -.15) + cote), "q3": R(qx(q3), lambda t: 1.3 * balance * S(t, k, -.3) + cote)}
    tic = lambda t, d, l=.03: max(0, 1 - abs(t - d) / l)
    ferme = lambda *q: {"scale": lambda t: (1, 1 - .92 * min(1, sum(tic(t, d, .035) for d in q)), 1)}
    leve = lambda t: max(0, math.cos(2 * math.pi * t))                       # la patte avance : on plie le genou
    ot = {"oreilleg": R(0, 0, lambda t: 16 * tic(t, .3)), "oreilled": R(0, 0, lambda t: -16 * tic(t, .7))}
    anim("idle", 4, {"tete": R(lambda t: 2 * S(t, 2), lambda t: 11 * S(t), lambda t: 6 * S(t, 1, .25)), "torse": R(lambda t: 1.2 * S(t, 2)), "yeux": ferme(.2, .75), **ot, "pendentif": R(0, 0, lambda t: 5 * S(t, 2)), **queue(lambda t: 4 * S(t), 18)})
    anim("walk", .6, {"corps": {**P_(lambda t: .35 * abs(S(t))), **R(0, lambda t: 3 * S(t), lambda t: 2 * S(t))}, "torse": R(0, lambda t: -6 * S(t)), "tete": R(lambda t: 3 * S(t, 2), lambda t: 3 * S(t), lambda t: -2 * S(t)), "pendentif": R(lambda t: 10 * S(t, 2)),
                        **pattes(lambda t: 30 * S(t), lambda t: 30 * S(t), lambda t: -48 * leve(t), lambda t: -40 * leve(t), (0, .5, .5, 0)), **queue(0, 14)})
    # course : galop, le dos se plie et se tend, oreilles couchées, queue à l'horizontale
    anim("run", .5, {"corps": {**P_(lambda t: .9 + 1.3 * S(t, 1, .1)), **R(lambda t: 11 * S(t, 1, .3))}, "torse": R(lambda t: 15 * S(t, 1, .05)), "tete": R(lambda t: -6 - 14 * S(t, 1, .15)), "oreilleg": R(26), "oreilled": R(26), "pendentif": R(lambda t: 30 + 20 * S(t)),
                       **pattes(lambda t: 8 + 56 * S(t), lambda t: 4 - 54 * S(t), lambda t: -70 * leve(t), lambda t: -55 * max(0, -math.cos(2 * math.pi * t)), (0, .08, 0, .08)), **queue(lambda t: 44 + 12 * S(t, 1, .3), 5, 1, lambda t: 22 + 12 * S(t, 1, .1), -20)})
    # saut : corps étiré vers le haut ; chute : pattes avant cherchent le sol, queue en l'air ; atterrissage : s'écrase puis se relève
    anim("jump", .4, {"corps": R(lambda t: 24 + 2 * S(t)), "torse": R(8), "tete": R(-12), "oreilleg": R(18), "oreilled": R(18), "pendentif": R(-22), **pattes(48, -52, lambda t: -18 + 5 * S(t), -12, (0, .5, 0, .5), .2), **queue(34, 4, 1, 20, -10)})
    anim("fall", .6, {"corps": R(lambda t: -14 + 2 * S(t)), "torse": R(-4), "tete": R(16), "oreilleg": R(-10, 0, 12), "oreilled": R(-10, 0, -12), "pendentif": R(25), **pattes(lambda t: 32 + 9 * S(t), lambda t: 34 + 9 * S(t), -12, -50, (0, .5, .25, .75)), **queue(-24, 22, 1, -10, 10)})
    ecrase = lambda t: math.sin(math.pi * min(1, t * 1.15 + .25)) if t < .65 else max(0, math.sin(math.pi * min(1, t * 1.15 + .25)))
    anim("land", .5, {"corps": {**P_(lambda t: -1.9 * ecrase(t)), **R(lambda t: -5 * ecrase(t))}, "tete": R(lambda t: -14 * ecrase(t)), "yeux": {"scale": lambda t: (1, 1 - .7 * ecrase(t), 1)}, "pendentif": R(lambda t: 18 * S(t, 2)), **pattes(lambda t: 46 * ecrase(t), lambda t: 46 * ecrase(t), lambda t: -92 * ecrase(t), lambda t: -92 * ecrase(t), plat=1), **queue(lambda t: 22 * ecrase(t), 8)})
    # accroupi en marchant : chasse, ventre au ras du sol
    anim("creep", 1, {"corps": {**P_(lambda t: -2 + .2 * S(t, 2)), **R(-2, lambda t: 4 * S(t))}, "torse": R(-3, lambda t: -7 * S(t)), "tete": R(6, lambda t: 2 * S(t)), "oreilleg": R(20), "oreilled": R(20),
                        **pattes(lambda t: 58 + 20 * S(t), lambda t: 58 + 20 * S(t), lambda t: -100 - 14 * leve(t), lambda t: -100 - 14 * leve(t), (0, .5, .5, 0), 1), **queue(44, 12, 2, 30, -30)})
    # assis : accroupi sans bouger, en véhicule, ou après quelques secondes sans bouger
    anim("sit", 4, {"corps": {**P_(-1.6), **R(24)}, "tete": R(lambda t: -17 + 3 * S(t), lambda t: 16 * S(t), lambda t: 7 * S(t, 1, .2)), "yeux": ferme(.15, .6, .68), **ot, "pendentif": R(-22), **pattes(-24, 60, 0, 6, plat=1), **queue(38, 5, 1, 34, -8, 26)})
    # dodo : pain de mie, yeux fermés, respiration
    anim("sleep", 4, {"corps": {**P_(-3.75), "scale": lambda t: (1 + .02 * S(t), 1 + .03 * S(t), 1)}, "tete": {**P_(-2.1, .6), **R(lambda t: -4 + 2 * S(t), 14, 9)}, "yeux": {"scale": lambda t: (1, .1, 1)}, "oreilleg": R(12, 0, 8), "oreilled": R(12, 0, lambda t: -8 - 14 * tic(t, .6)), "pendentif": R(60), **pattes(84, 84, -8, -8), **queue(46, 3, 1, 40, -30, 48)})
    anim("swim", .8, {"corps": {**P_(lambda t: .5 * S(t)), **R(10, 0, lambda t: 5 * S(t))}, "tete": R(6), "oreilleg": R(0, 0, 14), "oreilled": R(0, 0, -14), **pattes(lambda t: 20 + 42 * S(t), lambda t: -14 + 42 * S(t), lambda t: -55 * leve(t), lambda t: -55 * leve(t), (0, .5, .5, 0)), **queue(38, 16, 1, 22, -10)})
    au_sol(p, "corps", ("idle", "walk", "land", "creep", "sit", "sleep"), ("run",), ("corps", "torse", *(a + b for a in ("avg", "avd", "arg", "ard") for b in ("2", "3"))))


# ------------------------------------------------------------------ chat noir

def chat():
    p = Pet("chat_noir"); N1, N2, V = (30, 24, 42), (44, 35, 62), (126, 62, 196)
    poil, clair, violet, rose = matiere(p, N1, .05, .22), matiere(p, N2, .05, .2), matiere(p, V), matiere(p, (214, 110, 170))
    lueur = lambda *a: TURQ
    p.bone("corps", (0, 6, 0))
    p.cube("corps", (-3.5, 4, -.5), (3.5, 10, 5), poil); p.cube("corps", (-3, 4.5, 5), (3, 9.5, 6), poil)
    p.bone("torse", (0, 7, 0), "corps"); p.cube("torse", (-3.4, 4.1, -5), (3.4, 9.9, 1), poil); p.cube("torse", (-2.5, 4.2, -6), (2.5, 9, -5), clair)
    for x, y, z in ((-3.6, 8, -2), (-3.6, 6, 2), (3.1, 7, 1.5), (3.1, 8.5, 3), (-1, 9.6, 2), (1.5, 9.5, -1.5), (-2, 9.6, 4)):  # étoiles dans le poil
        p.cube("torse" if z < 0 else "corps", (x, y, z), (x + .5, y + .5, z + .5), lueur, True)
    # tête
    p.bone("tete", (0, 10, -5), "torse"); p.bone("yeux", (0, 11.8, -12), "tete")
    p.cube("tete", (-5, 8, -12), (5, 16, -4), poil); p.cube("tete", (-5.6, 8.6, -10.5), (5.6, 12.5, -6), clair)                    # joues
    p.cube("tete", (-2, 8.3, -13), (2, 10.8, -12), matiere(p, (62, 50, 84), .05))                                                   # museau
    p.cube("tete", (-.75, 10.1, -13.4), (.75, 11, -12.9), rose, d=2)
    for s in (-1, 1):
        a, b = sorted((s * 1.3, s * 4.1))
        p.cube("yeux", (a, 10.8, -12.25), (b, 13.8, -11.9), lambda f, x, y, w, h: CLAIR if y < 2 and x in (1, 2) else (10, 20, 34) if w * .4 <= x < w * .62 else mix(TURQ, (20, 170, 190), y / h), True, 2)      # yeux fendus
        for k in (0, 1):                                                                                                                  # moustaches
            x0, x1 = sorted((s * 2, s * 7)); p.cube("tete", (x0, 9.2 + k, -12.6), (x1, 9.4 + k, -12.4), lambda *q: (206, 196, 232), rot=(0, s * -14, s * (k * 16 - 8)), origine=(s * 2, 9.3 + k, -12.5))
        o = f"oreille{'g' if s < 0 else 'd'}"; p.bone(o, (s * 3.3, 15.5, -8), "tete", (0, 0, -s * 8))
        x = s * 3.3
        p.cube(o, (x - 1.9, 15.5, -9), (x + 1.9, 17.5, -7), poil); p.cube(o, (x - 1.3, 17.5, -8.8), (x + 1.3, 19, -7.2), poil); p.cube(o, (x - .7, 19, -8.6), (x + .7, 20.2, -7.4), poil)
        p.cube(o, (x - 1.1, 15.8, -9.2), (x + 1.1, 18, -8.9), violet, d=2)
    lune = [".###..", "###...", "##....", "##....", "###...", ".####."]                                                              # croissant de lune sur le front
    p.cube("tete", (-1.1, 13.5, -12.2), (1.3, 15.9, -12.05), lambda f, x, y, w, h: CLAIR if lune[y][x] == "#" else None, True, 2.5, faces="north")
    # collier et pendentif
    p.cube("torse", (-3.9, 8.2, -5.4), (3.9, 9.6, -3.6), violet); p.bone("pendentif", (0, 8.4, -6), "torse")
    p.cube("pendentif", (-1, 6, -6.7), (1, 8.2, -6), lambda f, x, y, w, h: (255, 214, 92) if (x + y) % 3 else (255, 240, 170), d=2); p.cube("pendentif", (-.5, 6.5, -6.9), (.5, 7.5, -6.6), lueur, True)
    # pattes
    for nom, x, z in (("avg", -2.3, -3.6), ("avd", 2.3, -3.6), ("arg", -2.3, 3.6), ("ard", 2.3, 3.6)):
        p.bone(nom, (x, 5.5, z), "torse" if z < 0 else "corps"); p.cube(nom, (x - 1.25, 2.4, z - 1.25), (x + 1.25, 6, z + 1.25), poil)
        p.bone(nom + "2", (x, 2.9, z), nom); p.cube(nom + "2", (x - 1.15, 1, z - 1.15), (x + 1.15, 3.2, z + 1.15), poil); p.bone(nom + "3", (x, 1.2, z), nom + "2"); p.cube(nom + "3", (x - 1.4, 0, z - 1.9), (x + 1.4, 1.6, z + 1.2), clair)
    # queue en trois morceaux, bout en flamme
    p.bone("q1", (0, 8.5, 5.5), "corps", (-50, 0, 0)); p.cube("q1", (-1, 7.5, 5.5), (1, 9.5, 11), poil)
    p.bone("q2", (0, 8.5, 10.7), "q1", (-35, 0, 0)); p.cube("q2", (-1, 7.5, 10.3), (1, 9.5, 15), poil)
    p.bone("q3", (0, 8.5, 14.7), "q2", (35, 0, 0)); p.cube("q3", (-1.2, 7.3, 14.4), (1.2, 9.7, 17), violet)
    p.cube("q3", (-1.6, 6.9, 16.8), (1.6, 10.1, 19.4), lambda f, x, y, w, h: CLAIR if p.r.random() < .35 else TURQ, True); p.cube("q3", (-1, 7.5, 19.4), (1, 9.5, 21), lambda *a: TURQ, True); p.cube("q3", (-.5, 8, 21), (.5, 9, 22.3), lambda *a: FONCE, True)
    quadrupede(p)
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


# ------------------------------------------------------------------ crâne

def crane():
    p = Pet("crane"); OS = (226, 216, 190)
    os_, sombre = matiere(p, OS, .09, .25, .3), lambda f, x, y, w, h: (22, 14, 30)
    fissure = ({"up": ["..........", "...#......", "....##....", "......#...", ".....#....", "......##.."], "north": ["..........", ".....#....", "......#...", ".....#....", "....#....."], "east": ["....#.....", "...#......", "...##.....", ".....#...."], "south": ["..#.......", "...#......", "..##......", ".#........"]}, {"#": (120, 102, 92)})
    p.bone("crane", (0, 9, 0))
    p.cube("crane", (-5, 9, -5), (5, 17, 6), dessin(os_, fissure)); p.cube("crane", (-4.2, 17, -4), (4.2, 18, 5), dessin(os_, fissure)); p.cube("crane", (-5.4, 11, -3), (5.4, 15.5, 4.5), os_)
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
    p.cube("crane", (-3.2, 6, -3.8), (3.2, 8, 0), sombre)                                                                        # fond de la bouche
    p.bone("machoire", (0, 7.5, 1), "crane", (10, 0, 0))
    p.cube("machoire", (-4, 2.2, -5), (4, 4.2, 0), os_); p.cube("machoire", (-4.4, 2.6, -1.5), (-3.2, 8, 1), os_); p.cube("machoire", (3.2, 2.6, -1.5), (4.4, 8, 1), os_)
    for i in range(4): x = -3.1 + i * 1.65; p.cube("machoire", (x, 4.2, -4.9), (x + 1.2, 5.3, -4), dent)
    claque = lambda t: 13 * max(0, S(t, 4)) if .55 < t < .95 else 0
    cligne = {"scale": lambda t: (1, 1 - .85 * max(0, 1 - abs(t - .4) / .035), 1)}
    p.anim("idle", 4, {"crane": {"position": lambda t: (0, .9 * S(t), 0), "rotation": lambda t: (3 * S(t, 1, .2), 8 * S(t), 4 * S(t, 1, .4))}, "machoire": {"rotation": lambda t: (claque(t), 0, 0)}, "oeilg": cligne, "oeild": cligne})
    p.anim("fly", 1.6, {"crane": {"position": lambda t: (0, .7 * S(t), 0), "rotation": lambda t: (9, 0, 5 * S(t))}, "machoire": {"rotation": lambda t: (9 + 7 * S(t, 2), 0, 0)}})
    return p


if __name__ == "__main__":
    import soft3d
    d = sys.argv[1]; os.makedirs(d, exist_ok=True)
    for f, pose in ((chat, ("idle", .12)), (grimoire, ("idle", .42)), (crane, ("idle", .6))):
        p = f(); json.dump(p.json(), open(f"{d}/{p.id}.bbmodel", "w")); json.dump(p.json(pose), open(f"{d}/_pose.json", "w"))
        for n, (y, x) in {"face": (30, 18), "dos": (150, 25) if p.id != "grimoire" else (200, 20)}.items(): soft3d.render(f"{d}/_pose.json", f"{d}/{p.id}_{n}.png", y, x, 420)
        os.remove(f"{d}/_pose.json"); print(p.id, len(p.els), "cubes", len(p.os), "os")
