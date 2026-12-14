"""Pets en attente d'accord (src/pets_essai) : pack et jar d'essai pour le banc ~/projects/vrai, rien dans le vrai pack."""
import glob, json, os, shutil, sys, tempfile, zipfile
import pets3d
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.expanduser("~/projects/vrai"); P = tempfile.mkdtemp()
def wj(f, o): os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(o, open(f, "w"), separators=(",", ":"))
os.makedirs(f"{P}/assets/zenith", exist_ok=True); rigs = json.load(open(pets3d.RIGS))
for f in sorted(glob.glob(f"{H}/src/pets_essai/*.bbmodel")):
    i = os.path.basename(f)[:-8]; rigs[i], n, o = pets3d.convert(f, i, P, wj); print(i, n, "cubes", o, "os", {k: len(v) for k, v in rigs[i]["anims"].items()}, "hauteur", rigs[i]["height"])
shutil.copy(f"{H}/out/ZenithPack.zip", f"{B}/pack_essai.zip")
with zipfile.ZipFile(f"{B}/pack_essai.zip", "a", zipfile.ZIP_DEFLATED) as z:
    for r, _, fs in os.walk(P):
        for f in fs: z.write(f"{r}/{f}", os.path.relpath(f"{r}/{f}", P))
src = max(glob.glob(f"{H}/../ZenithCosmetics/target/ZenithCosmetics-*.jar"), key=os.path.getmtime); dst = f"{B}/srv/plugins/{os.path.basename(src)}"
with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as b:
    for x in a.infolist(): b.writestr(x, json.dumps(rigs, separators=(",", ":")) if x.filename == "pet_rigs.json" else a.read(x))
shutil.rmtree(P)
