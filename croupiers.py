"""Skins des croupiers du casino (64 x 64, bras larges), dessinés ici.

Java : textures/entity/<id>.png du pack, mis sur le PNJ par un « skin patch ». Bedrock : zenith_entities.properties (ZenithGeyser).

    python3 croupiers.py <dossier>   aperçu
"""
import os
import random

from PIL import Image, ImageDraw

INK, RED, GOLD = (24, 24, 30), (196, 30, 44), (240, 190, 70)
WHITE, VEST, PANTS = (240, 240, 236), (34, 34, 42), (22, 22, 28)


def skin(peau, cheveux, femme, yeux):
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = random.Random(sum(peau))
    dk = lambda c, t=.82: tuple(int(v * t) for v in c)

    def box(x, y, w, h, p, c, f=None):
        """les 6 faces d'un pavé : dessus, dessous, droite, avant, gauche, arrière ; f(face, x, y) -> couleur"""
        for n, (x0, y0, ww, hh) in {"haut": (x + p, y, w, p), "bas": (x + p + w, y, w, p), "droite": (x, y + p, p, h), "avant": (x + p, y + p, w, h),
                                    "gauche": (x + p + w, y + p, p, h), "dos": (x + 2 * p + w, y + p, w, h)}.items():
            for yy in range(hh):
                for xx in range(ww):
                    k = (f(n, xx, yy) if f else None) or c
                    if k == "vide":
                        continue
                    t = r.uniform(.96, 1.03) * (1 if n != "dos" else .95)
                    d.point((x0 + xx, y0 + yy), fill=tuple(min(255, int(v * t)) for v in k) + (255,))

    def tete(n, x, y):
        if n == "haut" or n == "dos" and (y < 7 or femme):
            return cheveux
        if n in ("droite", "gauche"):
            av = x if n == "droite" else 7 - x           # 7 = côté visage
            if y < 2 or av < 4 and y < (8 if femme else 5) or av < 6 and y < 3:
                return cheveux
            if 3 < y < 6 and av == 3 and not femme:
                return dk(peau)
        if n == "avant":
            if y < 1 or y == 1 and (x < 6 if femme else x not in (3, 4)) or femme and x in (0, 7) and y < 7:
                return cheveux
            if y == 3 and x in (1, 2, 5, 6) and not femme:
                return dk(cheveux, .8)
            if y == 4:
                if x in (1, 6):
                    return WHITE
                if x in (2, 5):
                    return yeux
            if y == 5 and x in (3, 4):
                return dk(peau)
            if y == 6 and 2 < x < 5 + (not femme):
                return (190, 60, 70) if femme else dk(peau, .62)
        return None

    def corps(n, x, y):
        if n == "haut":
            return WHITE
        if n == "avant":
            if y == 0 and x in (3, 4):
                return peau
            if y == 1 and x in (2, 3, 4, 5) or y == 0 and x in (2, 5):
                return RED if x in (2, 5) else dk(RED)                # nœud papillon
            if y < 6 and abs(x - 3.5) < 2.6 - y * .4:
                return INK if x == 4 and y % 2 == 0 else WHITE        # chemise et boutons
            if y == 11:
                return (60, 44, 30) if x not in (3, 4) else GOLD      # ceinture
            if x == 4 and y in (7, 9):
                return GOLD
            if y == 5 and x == 6:
                return RED                                            # pochette
            return (48, 48, 60) if x in (0, 7) else None
        if n == "dos" and y == 11:
            return (60, 44, 30)
        if n == "dos" and y == 7 and 1 < x < 6:
            return (58, 58, 72)
        return None

    def bras(n, x, y):
        if n == "bas" or y > 9 and n != "haut":
            return peau
        if n != "haut" and y == 9:
            return GOLD if x == 1 else dk(WHITE, .9)                  # manchette
        if n != "haut" and y in (3, 4):
            return INK if y == 3 else None                            # brassard de croupier
        return None

    jambe = lambda n, x, y: (12, 12, 16) if n == "bas" or n != "haut" and y > 9 else None
    box(0, 0, 8, 8, 8, peau, tete)
    box(16, 16, 8, 12, 4, VEST, corps)
    box(40, 16, 4, 12, 4, WHITE, bras)
    box(32, 48, 4, 12, 4, WHITE, bras)
    box(0, 16, 4, 12, 4, PANTS, jambe)
    box(16, 48, 4, 12, 4, PANTS, jambe)

    # couche du dessus : visière verte (homme) ou chignon et frange (femme)
    def chapeau(n, x, y):
        if femme:
            if n == "dos" and 1 < x < 6 and 0 < y < 5:
                return dk(cheveux, .9)
            if n == "avant" and y == 0:
                return cheveux
            return "vide"
        if n in ("avant", "dos", "droite", "gauche") and y in (1, 2):
            return (30, 150, 84) if n == "avant" and y == 2 else (20, 110, 62)
        if n == "avant" and y == 3 and 0 < x < 7:
            return (70, 210, 130)
        return "vide"
    box(32, 0, 8, 8, 8, cheveux, chapeau)
    return img


SKINS = {
    "croupier": lambda: skin((224, 176, 138), (70, 44, 28), False, (50, 90, 130)),
    "croupiere": lambda: skin((240, 196, 164), (150, 60, 34), True, (46, 120, 80)),
    "croupier2": lambda: skin((136, 88, 60), (26, 20, 20), False, (40, 30, 26)),
    "croupiere2": lambda: skin((206, 152, 112), (34, 26, 32), True, (70, 46, 30)),
}


def build(pack):
    os.makedirs(f"{pack}/assets/zenith/textures/entity", exist_ok=True)
    for n, f in SKINS.items():
        f().save(f"{pack}/assets/zenith/textures/entity/{n}.png")


if __name__ == "__main__":
    import sys
    out = Image.new("RGBA", (len(SKINS) * 210, 290), (90, 96, 110, 255))
    for i, f in enumerate(SKINS.values()):
        s = f()
        for k, dos in enumerate((0, 1)):
            v = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
            c = lambda x, y, w, h: s.crop((x, y, x + w, y + h))
            for im, p in ((c(24 if dos else 8, 8, 8, 8), (4, 0)), (c(56 if dos else 40, 8, 8, 8), (4, 0)), (c(32 if dos else 20, 20, 8, 12), (4, 8)),
                          (c(52 if dos else 44, 20, 4, 12), (12 if dos else 0, 8)), (c(44 if dos else 36, 52, 4, 12), (0 if dos else 12, 8)),
                          (c(12 if dos else 4, 20, 4, 12), (8 if dos else 4, 20)), (c(28 if dos else 20, 52, 4, 12), (4 if dos else 8, 20))):
                v.alpha_composite(im, p)
            out.alpha_composite(v.resize((96, 192), 0).crop((0, 0, 96, 192)), (i * 210 + k * 104 + 4, 50))
    out.save(os.path.join(sys.argv[1], "croupiers.png"))
