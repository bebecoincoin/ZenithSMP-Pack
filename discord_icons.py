"""Images des grades, rôles et logos pour Discord : python3 discord_icons.py <dossier>

grades/  blason carré 256x256 (icône de rôle ou émoji), dessiné ici
tags/    le tag de grade du jeu, agrandi (fond transparent)
logos/   les petits logos du jeu en 256x256 (émojis)
"""
import os
import sys

from PIL import Image

import hud
import rank_tags

K, L = (22, 24, 32, 255), None
# nom -> (haut, bas, bord clair, emblème). Emblème : 10 colonnes, 9 lignes, '#' clair, 'o' moyen
GRADES = {
    "owner": ((240, 70, 62), (160, 26, 34), (255, 140, 120), [
        "....##....", "#...##...#", "##.####.##", "##########", "##########", "#o##oo##o#", "##########", "..........", "##########"]),
    "superstaff": ((236, 84, 196), (138, 26, 116), (255, 160, 226), [
        "....##....", "....##....", "...####...", "##########", ".########.", "..######..", "..######..", ".###..###.", ".#......#."]),
    "admin": ((255, 134, 48), (190, 66, 12), (255, 196, 120), [
        "...####...", "##.####.##", "##########", ".###oo###.", "###o..o###", "###o..o###", ".###oo###.", "##########", "##.####.##"]),
    "staff": ((76, 160, 216), (34, 78, 128), (156, 214, 246), [
        ".########.", ".########.", ".###oo###.", ".########.", "....oo....", "....##....", "....##....", "....##....", "....##...."]),
    "modo": ((206, 88, 150), (96, 44, 94), (246, 160, 204), [
        "......####", ".....###o#", "....###o##", "...###o##.", "#.###o##..", "####o##...", ".####.....", "#####.....", "##..#....."]),
    "helper": ((82, 226, 132), (26, 138, 66), (170, 255, 196), [
        ".##....##.", "####..####", "##########", "##########", "##########", ".########.", "..######..", "...####...", "....##...."]),
    "empereur": ((255, 206, 74), (146, 52, 176), (255, 236, 160), [
        "....##....", "...####...", "....##....", "#..####..#", "##.#oo#.##", "##########", "#o##oo##o#", "##########", ".########."]),
    "roi": ((255, 156, 52), (222, 72, 24), (255, 214, 120), [
        "..........", "#...##...#", "##.####.##", "##########", "##########", "##########", "..........", "##########", ".........."]),
    "noble": ((214, 76, 252), (88, 30, 156), (246, 164, 255), [
        "..######..", ".##oo##o#.", "##oo##oo##", "##########", ".#o####o#.", "..#o##o#..", "...####...", "....##....", ".........."]),
    "chevalier": ((104, 202, 234), (48, 116, 166), (196, 240, 252), [
        "...####...", "..######..", ".########.", ".########.", ".#......#.", ".###..###.", ".###..###.", ".###..###.", "..##..##.."]),
    "paysan": ((190, 138, 84), (106, 66, 34), (232, 190, 136), [
        "....##....", ".##.##.##.", ".###..###.", "..##..##..", ".##.##.##.", ".###..###.", "..######..", "....##....", "....##...."]),
    "default": ((164, 166, 178), (88, 90, 102), (210, 212, 222), [
        "...####...", "..######..", "..######..", "..######..", "...####...", "..........", "..######..", ".########.", "##########"]),
    "partenaire": ((72, 232, 216), (28, 92, 206), (168, 255, 244), [
        "..........", ".####.....", "##..##....", "##..####..", "##..##.##.", ".####..##.", "...##..##.", "....####..", ".........."]),
    "videaste": ((255, 96, 86), (196, 34, 38), (255, 164, 150), [
        "..........", "..##......", "..####....", "..######..", "..########", "..######..", "..####....", "..##......", ".........."]),
}
NAMES = {"default": "joueur"}


def badge(gid):
    """blason 16x16 : bord clair, deux tons, contour sombre"""
    top, bot, light, art = GRADES[gid]
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    span = [(1, 14)] * 11 + [(1, 14), (2, 13), (3, 12), (5, 10)]       # lignes 0 à 14
    span[0] = (2, 13)
    inside = {(x, y) for y, (a, b) in enumerate(span) for x in range(a, b + 1)}
    for x, y in inside:
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + dx < 16 and 0 <= y + dy < 16:
                img.putpixel((x + dx, y + dy), K)
    body = {(x, y) for x, y in inside if all((x + a, y + b) in inside for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for x, y in body:
        edge = not all((x + a, y + b) in body for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        c = top if y < 7 else bot
        if edge:
            c = light if y < 7 else top
        img.putpixel((x, y), (*c, 255))
    for y, r in enumerate(art):
        for x, ch in enumerate(r):
            if ch == "." or (3 + x, 3 + y) not in body:
                continue
            white = (255, 255, 255) if y < 5 else (226, 230, 240)
            c = white if ch == "#" else tuple((a + b) // 2 for a, b in zip(bot, (60, 50, 70)))
            img.putpixel((3 + x, 3 + y), (*c, 255))
    return img


def main(out):
    for d in ("grades", "tags", "logos"):
        os.makedirs(f"{out}/{d}", exist_ok=True)
    sheet = Image.new("RGBA", (14 * 20 + 8, 76), (49, 51, 56, 255))
    for i, gid in enumerate(GRADES):
        b, n = badge(gid), NAMES.get(gid, gid)
        b.resize((256, 256), Image.NEAREST).save(f"{out}/grades/{n}.png", optimize=True)
        sheet.alpha_composite(b, (4 + i * 20, 4))
        t = rank_tags.rank_image(gid)
        if t:
            t.resize((t.width * 10, t.height * 10), Image.NEAREST).save(f"{out}/tags/{n}.png", optimize=True)
            sheet.alpha_composite(t, (4 + i % 4 * 70, 24 + i // 4 * 12)) if t.width < 70 else None
    for n, rows in hud.LOGOS.items():
        im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        im.paste(hud.logo_img(rows).resize((252, 252), Image.NEAREST), (2, 2))
        im.save(f"{out}/logos/{n}.png", optimize=True)
    strip = Image.new("RGBA", (sheet.width, sheet.height + 14), (49, 51, 56, 255))
    strip.paste(sheet, (0, 0))
    for i, rows in enumerate(hud.LOGOS.values()):
        strip.alpha_composite(hud.logo_img(rows), (4 + i * 13, sheet.height + 1))
    strip.resize((strip.width * 5, strip.height * 5), Image.NEAREST).save(f"{out}/apercu.png")


if __name__ == "__main__":
    main(sys.argv[1])
