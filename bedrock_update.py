"""Met à jour seulement le pack Bedrock déjà construit (out/ZenithPack-bedrock) avec les pets et capes
Bedrock, sans refaire tout le pack Java (qui demande les packs 3D de keyschain).

    python3 bedrock_update.py
"""
import json
import os
import time
import uuid
import zipfile

import sys
sys.argv[1:] = ["-", "-"]   # build.py attend les dossiers 3D : inutiles ici
import build  # noqa: E402
import bedrock_pets

B = os.path.join(build.OUT, "ZenithPack-bedrock")
bedrock_pets.build(B, build.bedrock_pet_defs())
import boss3d  # noqa: E402
boss3d.add_entities()   # bedrock_pets réécrit la liste : sans ça le boss disparaît chez les joueurs Bedrock
# badges de grade : build_fonts calcule les images (le pack Java est refait par ui_update.py)
_pack = build.PACK
build.PACK = os.path.join(build.OUT, "_tmp_fonts")
build.build_fonts()
build.PACK = _pack
import shutil  # noqa: E402
shutil.rmtree(os.path.join(build.OUT, "_tmp_fonts"), ignore_errors=True)
build.bedrock_font_sheet(B)
import hud  # noqa: E402
hud.bedrock_sheet(B)
t = time.gmtime()
ver = [2, t.tm_yday, t.tm_hour * 60 + t.tm_min]
mf = json.load(open(f"{B}/manifest.json"))
mf["header"]["version"] = ver
for m in mf["modules"]:
    m["version"] = ver
build.wj(f"{B}/manifest.json", mf)
mp = os.path.join(build.OUT, "ZenithPack.mcpack")
if os.path.exists(mp):
    os.remove(mp)
with zipfile.ZipFile(mp, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(B):
        for fn in sorted(files):
            full = os.path.join(root, fn)
            z.write(full, os.path.relpath(full, B))
print("mcpack", mp, os.path.getsize(mp), "version", ver)
