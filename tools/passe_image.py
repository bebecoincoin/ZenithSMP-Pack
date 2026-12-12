"""Image du passe de saison dans la boutique : cape en volume + ticket doré."""
import os
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t = Image.open(f"{H}/src/capes/saison1.png").convert("RGBA")
k = t.width // 64
cape = t.crop((k, k, 11 * k, 17 * k)).resize((140, 224), Image.LANCZOS)
out = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
# cape penchée, avec une épaisseur sombre
side = Image.new("RGBA", cape.size, (6, 28, 40, 255))
def tilt(im, a=-8): return im.rotate(a, expand=True, resample=Image.BICUBIC)
for d in range(9, 0, -1):
    s = tilt(side); out.alpha_composite(s, (30 + d, 4 + d // 2))
out.alpha_composite(tilt(cape), (30, 4))
# ticket
tk = Image.new("RGBA", (56, 28), (0, 0, 0, 0))
d = ImageDraw.Draw(tk)
d.rectangle([1, 0, 54, 27], fill=(70, 38, 6)); d.rectangle([0, 1, 55, 26], fill=(70, 38, 6))
d.rectangle([1, 1, 54, 24], fill=(255, 196, 40)); d.rectangle([1, 1, 54, 4], fill=(255, 236, 150)); d.rectangle([1, 21, 54, 24], fill=(214, 138, 20))
for y in range(3, 24, 4): d.rectangle([40, y, 40, y + 1], fill=(150, 88, 10))
for x, y in ((0, 11), (0, 12), (0, 13), (55, 11), (55, 12), (55, 13)): tk.putpixel((x, y), (0, 0, 0, 0))
F = {"P": ["###", "#.#", "###", "#..", "#.."], "A": ["###", "#.#", "###", "#.#", "#.#"], "S": ["###", "#..", "###", "..#", "###"], "E": ["###", "#..", "##.", "#..", "###"]}
for i, c in enumerate("PASSE"):
    for y, row in enumerate(F[c]):
        for x, ch in enumerate(row):
            if ch == "#": d.rectangle([5 + i * 7 + x * 2 - (x and 0), 8 + y * 2, 5 + i * 7 + x * 2 + 1, 9 + y * 2], fill=(92, 46, 6))
star = ["...#...", "...#...", "#######", ".#####.", "..###..", ".##.##.", ".#...#."]
for y, row in enumerate(star):
    for x, ch in enumerate(row):
        if ch == "#": d.point((44 + x, 9 + y), fill=(92, 46, 6))
tk = tk.resize((56 * 4, 28 * 4), Image.NEAREST).rotate(10, expand=True, resample=Image.BICUBIC).resize((190, 118), Image.LANCZOS)
sh = Image.new("RGBA", tk.size, (0, 0, 0, 150)); sh.putalpha(tk.getchannel("A").point(lambda v: v * 150 // 255))
out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)), (64, 136))
out.alpha_composite(tk, (62, 130))
out.save(f"{H}/src/shop/3d/passe.png")
