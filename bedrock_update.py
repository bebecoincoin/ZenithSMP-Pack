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
