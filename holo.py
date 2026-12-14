"""Textes flottants des box et des classements : titre pixel (dégradé net, contour, ombre), icônes, souris, médailles.

Deux polices, pack Java seulement :
  zenith:holo   une image par caractère (titres entiers, icônes) + espaces de 1 à 128 px
  zenith:petit  lettres capitales fines 5x5 ; ce sont les vraies lettres, donc lisibles même sans le pack
Les plugins lisent out/holo.json (copié dans ZenithCrates et ZenithCore) : caractères et largeurs.

    python3 holo.py
"""
import json
import os
import shutil
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DARK = (30, 33, 43, 255)

PAL = {
    "w": (255, 255, 255), "e": (222, 226, 236), "s": (172, 179, 194), "d": (112, 120, 138), "k": (46, 50, 62),
    "y": (255, 222, 92), "o": (247, 178, 34), "O": (196, 120, 16), "Y": (255, 244, 178),
    "g": (126, 240, 110), "G": (62, 190, 66), "c": (150, 246, 255), "b": (70, 200, 246), "B": (30, 120, 214),
    "p": (240, 160, 255), "m": (200, 84, 250), "M": (124, 36, 190), "r": (255, 92, 84), "R": (190, 36, 44),
    "t": (236, 164, 108), "T": (190, 108, 60), "n": (146, 92, 52), "N": (98, 58, 34), "l": (250, 238, 206),
}
ICONS = {
    "coche": [
        "..........g",
        ".........gg",
        "........ggG",
        ".g.....ggG.",
        ".gg...ggG..",
        ".Ggg.ggG...",
        "..GgggG....",
        "...GgG.....",
        "....G......"],
    "livre": [
        ".rrrr.rrrr.",
        "rllllRllllr",
        "rlsslRlsslr",
        "rllllRllllr",
        "rlsslRlsslr",
        "rllllRllllr",
        "rlsslRlsslr",
        "rrrrrRrrrrr",
        ".RRRR.RRRR."],
    "diamant": [
        "..ccccccc..",
        ".cwwcbbbBc.",
        "cwwcbbbbbBc",
        "bbbbcbbBBBB",
        ".bbbcbbBBB.",
        "..bbcbbBB..",
        "...bcbBB...",
        "....bbB....",
        ".....B....."],
    "etoile": [
        ".....p.....",
        "....pwp....",
        "....pwm....",
        "pppppwmmmmm",
        ".mpwwwwmmM.",
        "..mpwwmMM..",
        "..mpwmmMM..",
        ".mmmM.MmMM.",
        ".mM.....MM."],
    "flamme": [
        ".....r.....",
        "....rr..r..",
        ".r..roo.rr.",
        ".rrroyorro.",
        ".rooyyyoor.",
        "rroyYYYyorr",
        "rroyYwYyorr",
        ".rroyYyorr.",
        "..rroooR..."],
    "couronne": [
        ".....y.....",
        "y...yYy...y",
        "yy..yyy..oy",
        "yYy.yyo.yoO",
        "yYyyyyoyyoO",
        "yYyyyyooooO",
        "yyryybyygoO",
        "yyyyyooooOO",
        ".OOOOOOOOO."],
    "epee": [
        "........wee",
        ".......wess",
        "......wess.",
        ".....wess..",
        "O...wess...",
        "oO.wess....",
        ".oOess.....",
        "..oOs......",
        ".NnoO......",
        "Nn..oO....."],
    "piece": [
        "...yyyyy...",
        "..yYYyyoo..",
        ".yYyyOyyoo.",
        ".yYyOOOyoO.",
        ".yYyOyyyoO.",
        ".yyyOOOyoO.",
        ".yyyyyOyoO.",
        ".oyyOOOyoO.",
        "..ooyOyoO..",
        "...OOOOO..."],
    "montre": [
        "...ooooo...",
        "..oeeeeeO..",
        ".oewwrwweO.",
        ".oewwrwweO.",
        ".oewwrwweO.",
        ".oewwrrreO.",
        ".oewwwwweO.",
        "..oeeeeeO..",
        "...OOOOO..."],
    "crane": [
        "..wwwwwww..",
        ".wwwwwwwee.",
        ".wwwwwwwes.",
        ".wkkwwkkes.",
        ".wkkwwkkes.",
        ".wwwwkwees.",
        "..wwwweess.",
        "...wkwks...",
        "...ekeks..."],
    "fleches": [
        "....ccg....",
        "...cgggG...",
        "..cggGggG..",
        ".cggG.GggG.",
        ".ggG...GgG.",
        "....cgg....",
        "...cgggG...",
        "..cggGggG..",
        ".cggG.GggG.",
        ".gGG...GGG."],
    "roue": [
        "...OyyyO...",
        ".OykrrkgyO.",
        ".yrrkkgggy.",
        "OkrrkykkkkO",
        "ykkkyYykkry",
        "yrrkkykkrry",
        "OkkkkkkrrkO",
        ".yggkrrkky.",
        ".OygkrrkyO.",
        "...OyyyO..."],
    "cartes": [
        "..wwwwww...",
        "..wrwwww.ww",
        "..wwwwww.we",
        "..wwrwww.we",
        "..wrrrww.we",
        "..wrrrww.we",
        "..wwrwww.we",
        "..wwwwrw.we",
        "..wwwwww.ee",
        "....eeeeee."],
    "jeton": [
        "...rwwwr...",
        "..rrwwwrr..",
        ".rrReeeRrr.",
        "wwRrrrrrRww",
        "wwerywyrewR",
        "wweryyyrewR",
        "wwRrrrrrRwR",
        ".rrReeeRrR.",
        "..rrwwwrR..",
        "...rwwwR..."],
    "de": [
        ".rrrrrrrrr.",
        "rrrrrrrrrrR",
        "rrwwrrrwwrR",
        "rrwwrrrwwrR",
        "rrrrrwrrrrR",
        "rrrrwwwrrrR",
        "rrwwrwrwwrR",
        "rrwwrrrwwrR",
        "rrrrrrrrrrR",
        ".RRRRRRRRR."],
    "machine": [
        ".yyyyyyyyy..",
        "yrrrrrrrrry.",
        "yrYrYrYrrry.",
        "yyyyyyyyyyyr",
        "ywwywwywwyeR",
        "ywrywrywrye.",
        "ywwywwywwye.",
        "yyyyyyyyyyy.",
        "yrrrkkkrrry.",
        "yyyyyyyyyyy."],
    "boussole": [
        "...eeeee...",
        "..ewwwwwe..",
        ".ewwwwwrwe.",
        "ewwwwwrrwwe",
        "ewwwwRrwwws",
        "ewwwkRwwwws",
        "ewwkkwwwwws",
        ".ewkwwwwws.",
        "..ewwwwws..",
        "...sssss..."],
    "sac": [
        "....NnN....",
        "...n...n...",
        "..nn...nn..",
        ".tttttttttn",
        ".tTTTTTTTTn",
        ".tTTyyyTTTn",
        ".tTTyyyTTTn",
        ".tTTTTTTTTn",
        ".tTTTTTTTTn",
        ".nnnnnnnnnn"],
    "bulle": [
        ".BBBBBBBBB.",
        "BbbbbbbbbbB",
        "BbbbbbbbbbB",
        "BbwwbbbwwbB",
        "BbwwbbbwwbB",
        "BbbbbbbbbbB",
        "BbbwwwwwbbB",
        ".BBBbbbBBB.",
        "...BbbB....",
        "...BBB....."],
    "question": [
        "...yyyyy...",
        "..yyYYyyo..",
        "..yyo.oyyo.",
        "..ooo..yyo.",
        ".....oyyo..",
        "....oyyo...",
        "....oyyo...",
        "....oooo...",
        "....oyyo...",
        "....oyyo..."],
    "parchemin": [
        ".lllllllll.",
        "ltllllllltl",
        "lttllllllll",
        "..lnnnnnl..",
        "..lllllll..",
        "..lnnnnnl..",
        "..lllllll..",
        "..lnnnnlll.",
        ".lllllllttl",
        ".llllllllll"],
    "gemme": [
        "..ppppppp..",
        ".pwwppmmMm.",
        "pwwppppmmMM",
        "wwwppppmmMM",
        ".pppwppmMM.",
        "..ppwpmMM..",
        "...pwpMM...",
        "....pmM....",
        ".....M....."],
    "coffre": [
        "..nnnnnnn..",
        ".nttttttTn.",
        "ntttttttTTn",
        "ntttttttTTn",
        "yyyyyyyyyyy",
        "nTTTyOyTTTn",
        "ntttyyytTTn",
        "ntttttttTTn",
        "ntttttttTTn",
        "nnnnnnnnnnn"],
    "verre": [
        "ccccccccccc",
        ".c.......b.",
        ".cggggggbb.",
        "..cgggrgb..",
        "...cgrRb...",
        "....cbb....",
        ".....c.....",
        ".....b.....",
        ".....b.....",
        "...ccbbb..."],
    "lingots": [
        "....YYYy...",
        "...YyyyyO..",
        "...yyyyoO..",
        "..OOOOOOOO.",
        ".YYYy.YYYy.",
        "YyyyyOyyyyO",
        "yyyyoOyyyoO",
        "yyyooOyyooO",
        "OOOOOOOOOOO"],
    "cape": [
        "..yy...yy..",
        "..mmyyymm..",
        "..mmmmmmM..",
        ".mmpmmmmMM.",
        ".mmpmmwmMM.",
        ".mpmmwwwMM.",
        "mmpmmmwmmMM",
        "mmpmmmmmmMM",
        "mpmmmmmmMMM",
        ".MMMMMMMMM."],
    "trophee": [
        "..yyyyyyy..",
        "yyyYyyyooyy",
        "y.yYyyyoo.y",
        "y.yYyyyoo.y",
        ".yyYyyyooy.",
        "...yyyoo...",
        "....yoo....",
        ".....o.....",
        "....yoo....",
        "..nnnnnnn.."],
}
MEDAL = [           # r R = ruban, 1 2 3 = métal clair, moyen, foncé
    "rr...rr",
    "rRr.rRr",
    ".rRrRr.",
    ".12223.",
    "1122233",
    "1122233",
    ".12233."]
MEDALS = {
    "medaille1": {"r": (236, 74, 66), "R": (170, 34, 42), "1": (255, 246, 170), "2": (252, 204, 60), "3": (206, 136, 24)},
    "medaille2": {"r": (82, 146, 250), "R": (36, 84, 190), "1": (255, 255, 255), "2": (208, 216, 230), "3": (142, 152, 174)},
    "medaille3": {"r": (182, 108, 246), "R": (112, 50, 178), "1": (255, 206, 160), "2": (226, 142, 84), "3": (162, 88, 44)},
}
MOUSE = [           # g gauche, D droite (jaune si c'est le bon bouton)
    ".gg.DD.",
    "ggg.DDD",
    "ggg.DDD",
    ".......",
    "wwwwwww",
    "wwwwwww",
    ".eeeee."]
# titre -> (texte, icône, haut des lettres, bas, contour, ombre)
TITLES = {
    "box_vote": ("Box Vote", "coche", (52, 244, 60), (34, 178, 48), (10, 66, 18), (4, 32, 8)),
    "box_quete": ("Box Quête", "livre", (255, 255, 255), (186, 194, 210), (64, 70, 86), (30, 33, 44)),
    "box_rare": ("Box Rare", "diamant", (112, 246, 255), (36, 172, 246), (10, 56, 118), (4, 26, 60)),
    "box_epic": ("Box Épique", "etoile", (250, 138, 255), (186, 62, 244), (70, 14, 116), (34, 4, 60)),
    "box_spawner": ("Box Spawner", "flamme", (255, 206, 62), (255, 122, 24), (116, 36, 6), (58, 16, 2)),
    "box_zenith": ("Box Zenith", "couronne", (255, 232, 92), (240, 100, 222), (84, 16, 112), (40, 6, 56)),
    "topkill": ("Top Kills", "epee", (255, 126, 104), (232, 48, 48), (98, 12, 18), (48, 4, 8)),
    "topmoney": ("Top Argent", "piece", (255, 232, 92), (246, 172, 30), (110, 60, 4), (54, 28, 2)),
    "topheure": ("Top Temps de jeu", "montre", (134, 246, 255), (46, 182, 240), (8, 62, 112), (4, 28, 56)),
    "topmort": ("Top Morts", "crane", (255, 255, 255), (178, 184, 200), (58, 62, 76), (26, 28, 36)),
    "topjump": ("Top Jump", "fleches", (150, 255, 146), (48, 196, 104), (8, 78, 44), (4, 38, 20)),
    "box_nouvelan": ("Box Nouvel An", "montre", (255, 236, 150), (247, 178, 46), (30, 38, 92), (10, 14, 44)),
    # au-dessus des PNJ (ZenithNPC)
    "pnj_casino": ("Casino", "jeton", (255, 232, 92), (246, 172, 30), (110, 60, 4), (54, 28, 2)),
    "pnj_roulette": ("Roulette", "roue", (255, 126, 104), (232, 48, 48), (98, 12, 18), (48, 4, 8)),
    "pnj_blackjack": ("Blackjack", "cartes", (150, 255, 146), (48, 196, 104), (8, 78, 44), (4, 38, 20)),
    "pnj_poker": ("Poker", "jeton", (140, 255, 240), (40, 196, 184), (6, 82, 84), (2, 40, 44)),
    "pnj_des": ("Dés", "de", (255, 206, 62), (255, 122, 24), (116, 36, 6), (58, 16, 2)),
    "pnj_machine": ("Machine à sous", "machine", (255, 232, 92), (246, 172, 30), (110, 60, 4), (54, 28, 2)),
    "pnj_piece": ("Pile ou face", "piece", (255, 232, 92), (246, 172, 30), (110, 60, 4), (54, 28, 2)),
    "pnj_barman": ("Barman", "verre", (134, 246, 255), (46, 182, 240), (8, 62, 112), (4, 28, 56)),
    "pnj_rtp": ("RTP", "boussole", (150, 255, 146), (48, 196, 104), (8, 78, 44), (4, 38, 20)),
    "pnj_shop": ("Shop", "sac", (255, 206, 62), (255, 122, 24), (116, 36, 6), (58, 16, 2)),
    "pnj_discord": ("Discord", "bulle", (172, 182, 255), (96, 110, 246), (26, 30, 110), (12, 14, 56)),
    "pnj_tuto": ("Tuto", "question", (134, 246, 255), (46, 182, 240), (8, 62, 112), (4, 28, 56)),
    "pnj_regles": ("Règles", "parchemin", (255, 232, 92), (246, 172, 30), (110, 60, 4), (54, 28, 2)),
    "pnj_boutique": ("Boutique", "gemme", (250, 138, 255), (186, 62, 244), (70, 14, 116), (34, 4, 60)),
    "pnj_crates": ("Crates", "coffre", (255, 206, 62), (255, 122, 24), (116, 36, 6), (58, 16, 2)),
    "pnj_banque": ("Banque", "lingots", (255, 232, 92), (246, 172, 30), (110, 60, 4), (54, 28, 2)),
    "pnj_capes": ("Capes", "cape", (250, 138, 255), (186, 62, 244), (70, 14, 116), (34, 4, 60)),
    "pnj_primes": ("Primes", "epee", (255, 126, 104), (232, 48, 48), (98, 12, 18), (48, 4, 8)),
    "pnj_passe": ("Passe", "etoile", (250, 138, 255), (186, 62, 244), (70, 14, 116), (34, 4, 60)),
}
# grosses lettres : traits de 2 px, 9 lignes (7 de capitale, 2 pour les accents au-dessus ou la jambe en dessous)
BIG = {
    "B": ["#####.", "##..##", "#####.", "##..##", "##..##", "##..##", "#####."],
    "V": ["##..##", "##..##", "##..##", "##..##", "##..##", ".####.", "..##.."],
    "Q": [".####.", "##..##", "##..##", "##..##", "##..##", "##.##.", ".##.##"],
    "R": ["#####.", "##..##", "##..##", "#####.", "##.##.", "##..##", "##..##"],
    "E": ["######", "##....", "####..", "##....", "##....", "##....", "######"],
    "S": [".#####", "##....", ".####.", "....##", "....##", "##..##", ".####."],
    "Z": ["######", "....##", "...##.", "..##..", ".##...", "##....", "######"],
    "T": ["######", "..##..", "..##..", "..##..", "..##..", "..##..", "..##.."],
    "K": ["##..##", "##..##", "##.##.", "####..", "##.##.", "##..##", "##..##"],
    "A": [".####.", "##..##", "##..##", "######", "##..##", "##..##", "##..##"],
    "M": ["##...##", "###.###", "#######", "##.#.##", "##...##", "##...##", "##...##"],
    "J": ["....##", "....##", "....##", "....##", "....##", "##..##", ".####."],
    "v": ["......", "......", "##..##", "##..##", "##..##", ".####.", "..##.."],
    "N": ["##..##", "###.##", "######", "######", "##.###", "##..##", "##..##"],
    "a": ["......", "......", ".####.", "....##", ".#####", "##..##", ".#####"],
    "d": ["....##", "....##", ".#####", "##..##", "##..##", "##..##", ".#####"],
    "e": ["......", "......", ".####.", "##..##", "######", "##....", ".#####"],
    "g": ["......", "......", ".#####", "##..##", "##..##", ".#####", "....##", "#####."],
    "h": ["##....", "##....", "#####.", "##..##", "##..##", "##..##", "##..##"],
    "i": ["##", "..", "##", "##", "##", "##", "##"],
    "j": ["....##", "......", "....##", "....##", "....##", "##..##", "##..##", ".####."],
    "l": ["##", "##", "##", "##", "##", "##", "##"],
    "m": ["........", "........", "#######.", "##.##.##", "##.##.##", "##.##.##", "##.##.##"],
    "n": ["......", "......", "#####.", "##..##", "##..##", "##..##", "##..##"],
    "o": ["......", "......", ".####.", "##..##", "##..##", "##..##", ".####."],
    "p": ["......", "......", "#####.", "##..##", "##..##", "#####.", "##....", "##...."],
    "q": ["......", "......", ".#####", "##..##", "##..##", ".#####", "....##", "....##"],
    "r": [".....", ".....", "##.##", "###..", "##...", "##...", "##..."],
    "s": ["......", "......", ".#####", "##....", ".####.", "....##", "#####."],
    "t": [".##..", ".##..", "#####", ".##..", ".##..", ".##..", "..###"],
    "u": ["......", "......", "##..##", "##..##", "##..##", "##..##", ".#####"],
    "w": ["........", "........", "##.##.##", "##.##.##", "##.##.##", "########", ".##..##."],
    "x": ["......", "......", "##..##", ".####.", "..##..", ".####.", "##..##"],
    "C": [".####.", "##..##", "##....", "##....", "##....", "##..##", ".####."],
    "D": ["#####.", "##..##", "##..##", "##..##", "##..##", "##..##", "#####."],
    "P": ["#####.", "##..##", "##..##", "#####.", "##....", "##....", "##...."],
    "b": ["##....", "##....", "#####.", "##..##", "##..##", "##..##", "#####."],
    "c": [".....", ".....", ".####", "##...", "##...", "##...", ".####"],
    "k": ["##....", "##....", "##..##", "##.##.", "####..", "##.##.", "##..##"],
    "f": ["..###", ".##..", "#####", ".##..", ".##..", ".##..", ".##.."],
}
ACCENTS = {"É": ("E", ["...##.", "..##.."], -3), "ê": ("e", ["..##..", ".#..#."], -1),
           "é": ("e", ["...##.", "..##.."], -1), "è": ("e", [".##...", "..##.."], -1), "à": ("a", [".##...", "..##.."], -1)}
# petites capitales fines
SMALL = {
    "A": ".###.#...########...##...#", "B": "####.#...#####.#...#####.", "C": ".#####....#....#.....####",
    "D": "####.#...##...##...#####.", "E": "######....####.#....#####", "F": "######....####.#....#....",
    "G": ".#####....#..###...#.####", "H": "#...##...#######...##...#", "I": "###.#..#..#.###",
    "J": "..###...#....#.#..#..##..", "K": "#...##..#.###..#..#.#...#", "L": "#....#....#....#....#####",
    "M": "#...###.###.#.##...##...#", "N": "#...###..##.#.##..###...#", "O": ".###.#...##...##...#.###.",
    "P": "####.#...#####.#....#....", "Q": ".###.#...##.#.##..#..##.#", "R": "####.#...#####.#..#.#...#",
    "S": ".#####.....###.....#####.", "T": "#####..#....#....#....#..", "U": "#...##...##...##...#.###.",
    "V": "#...##...##...#.#.#...#..", "W": "#...##...##.#.###.###...#", "X": "#...#.#.#...#...#.#.#...#",
    "Y": "#...#.#.#...#....#....#..", "Z": "#####...#...#...#...#####",
    "(": ".##.#.#..#.", ")": "#..#.#.##.", "0": ".###.#..###.#.###..#.###.",
}
SMALL["A"] = ".###." "#...#" "#####" "#...#" "#...#"
SMALL["("] = ".#" "#." "#." "#." ".#"
SMALL[")"] = "#." ".#" ".#" ".#" "#."


def bitmap(rows, pal):
    img = Image.new("RGBA", (max(map(len, rows)), len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                img.putpixel((x, y), (*pal[c][:3], 255))
    return img


def outline(img, col, shadow=None):
    """contour de 1 px (coins compris) ; ombre : le tout décalé d'1 px en bas à droite"""
    w, h = img.width + 2, img.height + 2
    out = Image.new("RGBA", (w + bool(shadow), h + bool(shadow)), (0, 0, 0, 0))
    a = img.getchannel("A").load()
    pts = {(x + 1 + dx, y + 1 + dy) for y in range(img.height) for x in range(img.width) if a[x, y]
           for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    if shadow:
        for x, y in pts:
            out.putpixel((x + 1, y + 1), (*shadow[:3], 255))
    for p in pts:
        out.putpixel(p, (*col[:3], 255))
    out.alpha_composite(img, (1, 1))
    return out


def word(text, top, bottom, edge, shade):
    """hauteur fixe : 3 lignes d'accent, 7 de lettre, 1 de jambe"""
    cells = []
    for ch in text:
        if ch == " ":
            cells.append((None, 4, 0))
            continue
        base, acc, up = ACCENTS.get(ch, (ch, None, 0))
        cells.append((BIG[base], len(BIG[base][0]), (acc, up) if acc else None))
    W = sum(c[1] for c in cells) + 2 * (len(cells) - 1)
    img = Image.new("RGBA", (W, 11), (0, 0, 0, 0))
    x = 0
    for g, w, acc in cells:
        if g:
            for y, r in enumerate(g):
                for i, c in enumerate(r):
                    if c == "#":
                        img.putpixel((x + i, 3 + y), (*(top if y < 4 else bottom), 255))
            if acc:
                for y, r in enumerate(acc[0]):
                    for i, c in enumerate(r):
                        if c == "#":
                            img.putpixel((x + i, 3 + acc[1] + y), (*top, 255))
        x += w + 2
    return outline(img, edge, shade)


def title(key):
    text, icon, top, bottom, edge, shade = TITLES[key]
    ic, wd = outline(bitmap(ICONS[icon], PAL), DARK), word(text, top, bottom, edge, shade)
    img = Image.new("RGBA", (wd.width + 2 * (ic.width + 4), 14), (0, 0, 0, 0))
    y = 7 + 1 - ic.height // 2
    img.alpha_composite(ic, (0, max(0, min(14 - ic.height, y))))
    img.alpha_composite(wd, (ic.width + 4, 0))
    right = ic if icon != "epee" else ic.transpose(Image.FLIP_LEFT_RIGHT)
    img.alpha_composite(right, (img.width - ic.width, max(0, min(14 - ic.height, y))))
    return img


def glyphs():
    """nom -> (image, ascent)"""
    out = {k: (title(k), 13) for k in TITLES if not k.startswith("pnj_") and k != "box_nouvelan"}      # dépasse au-dessus de sa ligne : ne touche pas celle du dessous
    grey, gold = (236, 240, 248), (255, 196, 40)
    for n, l, r in (("souris_droite", grey, gold), ("souris_gauche", gold, grey)):
        out[n] = (outline(bitmap(MOUSE, {"g": l, "D": r, "w": PAL["e"], "e": PAL["s"]}), (58, 64, 80, 255)), 8)
    for n, pal in MEDALS.items():
        out[n] = (outline(bitmap(MEDAL, pal), DARK), 8)
    line = Image.new("RGBA", (120, 2), (0, 0, 0, 0))        # trait sous le titre, plus transparent aux bouts
    for x in range(119):
        a = min(255, 60 + min(x, 118 - x) * 12)
        line.putpixel((x, 0), (236, 240, 248, a))
        line.putpixel((x + 1, 1), (40, 44, 56, a))
    out["trait"] = (line, 5)
    out.update({k: (title(k), 13) for k in TITLES if k.startswith("pnj_")} | {"box_nouvelan": (title("box_nouvelan"), 13)})      # à la fin : les anciens caractères ne bougent pas
    return out


def advance(img):
    return img.getbbox()[2] + 1


def build(pack, wj):
    tdir = f"{pack}/assets/zenith/textures/holo"
    shutil.rmtree(tdir, ignore_errors=True)
    os.makedirs(tdir)
    prov, meta = [], {"glyphs": {}, "widths": {}, "petit": {" ": 4}}
    spaces = {chr(0xE7E0 + b): 1 << b for b in range(8)}
    prov.append({"type": "space", "advances": {**spaces, " ": 4}})
    for i, (n, (img, asc)) in enumerate(glyphs().items()):
        assert img.width < 256 and asc <= img.height or n == "trait", n
        if n == "trait":
            full = Image.new("RGBA", (img.width, 5), (0, 0, 0, 0))
            full.paste(img, (0, 0))
            img = full
        img.save(f"{tdir}/{n}.png")
        ch = chr(0xE700 + i)
        prov.append({"type": "bitmap", "file": f"zenith:holo/{n}.png", "height": img.height, "ascent": asc, "chars": [ch]})
        meta["glyphs"][n], meta["widths"][n] = ch, advance(img)
    wj(f"{pack}/assets/zenith/font/holo.json", {"providers": prov})
    meta["espace"] = chr(0xE7E0)

    # petites capitales : une planche, 16 cases de 6 px
    letters = sorted(SMALL)
    while len(letters) % 16:
        letters.append("\0")
    rows = ["".join(letters[k:k + 16]) for k in range(0, len(letters), 16)]
    sheet = Image.new("RGBA", (16 * 6, len(rows) * 8), (0, 0, 0, 0))
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == "\0":
                continue
            bits = SMALL[ch]
            w = len(bits) // 5
            assert len(bits) == w * 5, ch
            for k, b in enumerate(bits):
                if b == "#":
                    sheet.putpixel((c * 6 + k % w, r * 8 + 1 + k // w), (255, 255, 255, 255))
            meta["petit"][ch] = 1 + max(k % w for k, b in enumerate(bits) if b == "#") + 1
    sheet.save(f"{tdir}/petit.png")
    wj(f"{pack}/assets/zenith/font/petit.json", {"providers": [
        {"type": "space", "advances": {" ": 4}},
        {"type": "bitmap", "file": "zenith:holo/petit.png", "height": 8, "ascent": 7, "chars": rows},
        {"type": "reference", "id": "minecraft:default"}]})
    for d in (f"{HERE}/out", f"{HERE}/../ZenithCrates/src/main/resources", f"{HERE}/../ZenithCore/src/main/resources", f"{HERE}/../ZenithNPC/src/main/resources"):
        with open(f"{d}/holo.json", "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=True)
    return meta


if __name__ == "__main__":
    if len(sys.argv) > 1:           # planche de contrôle
        g = glyphs()
        W, y = 2 + max(i.width for i, _ in g.values()), 2
        sheet = Image.new("RGBA", (W + 4, sum(i.height + 4 for i, _ in g.values())), (124, 158, 214, 255))
        for i, _ in g.values():
            sheet.alpha_composite(i, ((sheet.width - i.width) // 2, y))
            y += i.height + 4
        sheet.resize((sheet.width * 5, sheet.height * 5), Image.NEAREST).save(sys.argv[1])
    else:
        sys.argv[1:] = ["-", "-"]
        import build as b
        build(b.PACK, b.wj)
        b.zip_pack()
