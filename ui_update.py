"""Refait seulement les interfaces (menus, boutique) dans le pack Java déjà construit, puis le zip.
Le build complet demande les packs 3D de keyschain ; ici on n'en a pas besoin.

    python3 ui_update.py
"""
import sys

sys.argv[1:] = ["-", "-"]
import build  # noqa: E402
import ui_extras  # noqa: E402
import ui_shop  # noqa: E402
import ui_canvas  # noqa: E402

ui_extras.build_gui(build.PACK, build.wj)
ui_shop.build(build.PACK, build.wj)
import ui_vitrine  # noqa: E402
ui_vitrine.build(build.PACK, build.wj)
ui_canvas.build(build.PACK, build.wj)
import ui_ecran  # noqa: E402
ui_extras.build_capes(build.PACK, build.wj)
ui_ecran.build(build.PACK, build.wj)
import croupiers  # noqa: E402
croupiers.build(build.PACK)
import capes  # noqa: E402
capes.build(build.PACK)
import holo  # noqa: E402
holo.build(build.PACK, build.wj)      # textes flottants des box, des tops et des PNJ
import pistolet3d  # noqa: E402
pistolet3d.build(build.PACK, build.wj)   # pistolet du ban (/owner)
import pets3d  # noqa: E402
pets3d.build(build.PACK, build.wj)        # pets (src/pets) et out/pet_rigs.json
import parures3d  # noqa: E402
parures3d.build(build.PACK, build.wj)     # ailes, auréole portées
import nouvelan3d  # noqa: E402
nouvelan3d.accessoires(build.PACK, build.wj)   # chapeaux et accessoires du Nouvel An
import shaders  # noqa: E402
shaders.build(build.PACK)                 # cosmétiques invisibles en première personne (après capes)
import ui_stone  # noqa: E402
ui_stone.build(build.PACK, build.wj)
build.build_fonts()     # badges de grade (style Custom Ranks)
build.build_lang()      # menu Echap
import hud  # noqa: E402
hud.build(build.PACK, build.wj)   # dialogues, logos, sons (après build_fonts : il réécrit default.json)
build.zip_pack()
