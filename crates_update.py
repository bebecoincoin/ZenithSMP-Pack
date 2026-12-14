"""Refait seulement les box et les clés 3D (+ meubles) dans le pack déjà construit, puis le zip.

    python3 crates_update.py
"""
import os
import shutil
import sys

sys.argv[1:] = ["-", "-"]
import build  # noqa: E402

build.build_models3d(os.path.join(build.SRC, "icons"))
build.legacy_rotations()
build.build_furniture_blocks()
build.zip_pack()
B = os.path.join(build.OUT, "ZenithPack-bedrock")
build.bedrock_blocks(B)
# icônes Bedrock des box : rendus 3D (src/icons/crate_*.png, faits par soft3d depuis les modèles achetés)
from PIL import Image  # noqa: E402
for name in ("vote", "quete", "rare", "epic", "spawner", "zenith", "nouvelan"):
    ip = os.path.join(build.SRC, "icons", f"crate_{name}.png")
    icon = Image.open(ip).convert("RGBA")
    icon = icon.crop(icon.split()[3].getbbox())
    side = max(icon.size)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.alpha_composite(icon, ((side - icon.width) // 2, (side - icon.height) // 2))
    sq.resize((64, 64), Image.LANCZOS).save(f"{B}/textures/zenith/crate_{name}.png")
reg = os.path.join(build.OUT, "furniture.json")
for dst in ("~/projects/ZenithItems/src/main/resources/furniture.json",
            "~/projects/ZenithCrates/src/main/resources/bedrock_blocks.json"):
    dst = os.path.expanduser(dst)
    if os.path.isdir(os.path.dirname(dst)):
        shutil.copyfile(reg, dst)
        print("registre copié ->", dst)
