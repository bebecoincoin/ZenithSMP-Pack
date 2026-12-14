"""Shaders du pack : une parure (parures3d) ou une cape collée à la caméra n'est pas dessinée.

En première personne, les cosmétiques du joueur sont à moins de PROCHE blocs de son oeil ; en F5 la caméra est à 4 blocs.
Même effet, voulu, pour les ailes d'un autre joueur collé à nous.
- objets (core/item) : reconnus par la teinte parures3d.TEINTE, lue avant l'éclairage ;
- capes (core/entity) : reconnues par le dernier pixel de leur image (MARQUE), hors du dessin de la cape.
Base : les shaders de Minecraft 26.3 (src/shaders), à refaire à chaque version du jeu.
"""
import os

from PIL import Image

import parures3d

HERE = os.path.dirname(os.path.abspath(__file__))
PROCHE = 1.65
MARQUE = (83, 77, 80, 255)


def remplace(s, a, b):
    if s.count(a) != 1: raise SystemExit(f"shader du jeu changé, à revoir : {a!r}")
    return s.replace(a, b)


def build(pack):
    lis = lambda n: open(f"{HERE}/src/shaders/{n}", encoding="utf-8").read()
    d = f"{pack}/assets/minecraft/shaders/core"
    os.makedirs(d, exist_ok=True)
    r, g, b = parures3d.TEINTE
    v = remplace(lis("item.vsh"), "void main() {\n", f"""layout(location = 7) out vec4 zenithPos;

void main() {{
    // parure Zenith, seulement dans le monde (dans un menu, la projection est plate)
    ivec3 zc = ivec3(Color.rgb * 255.0 + 0.5);
    zenithPos = vec4(Position, zc == ivec3({r}, {g}, {b}) && ProjMat[3][3] == 0.0 ? 1.0 : 0.0);
""")
    f = remplace(lis("item.fsh"), "void main() {\n", f"""layout(location = 7) in vec4 zenithPos;

void main() {{
    if (zenithPos.w > 0.5 && length(zenithPos.xyz) < {PROCHE}) discard;
""")
    e = remplace(lis("entity.fsh"), "void main() {\n", f"""void main() {{
    if (sphericalVertexDistance < {PROCHE}) {{
        ivec2 zt = textureSize(Sampler0, 0);
        if (zt == ivec2(512, 256) && ivec4(texelFetch(Sampler0, zt - 1, 0) * 255.0 + 0.5) == ivec4{MARQUE}) discard;
    }}
""")
    for n, t in (("item.vsh", v), ("item.fsh", f), ("entity.fsh", e)): open(f"{d}/{n}", "w", encoding="utf-8").write(t)
    c = f"{pack}/assets/zenith/textures/entity/cape"
    for n in os.listdir(c):
        im = Image.open(f"{c}/{n}").convert("RGBA")
        if im.size != (512, 256): raise SystemExit(f"cape {n} : {im.size}")
        im.putpixel((511, 255), MARQUE)
        im.save(f"{c}/{n}")
