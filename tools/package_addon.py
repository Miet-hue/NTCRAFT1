from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
DIST.mkdir(exist_ok=True)

def pack_folder(folder_name: str, output: Path) -> None:
    source = ROOT / folder_name
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(source).as_posix())

bp_pack = DIST / "IlhaViva_BP.mcpack"
rp_pack = DIST / "IlhaViva_RP.mcpack"
addon = DIST / "IlhaViva.mcaddon"

pack_folder("BP", bp_pack)
pack_folder("RP", rp_pack)

with ZipFile(addon, "w", ZIP_DEFLATED) as archive:
    archive.write(bp_pack, bp_pack.name)
    archive.write(rp_pack, rp_pack.name)

with ZipFile(addon, "r") as archive:
    names = set(archive.namelist())
    expected = {bp_pack.name, rp_pack.name}
    if names != expected:
        raise SystemExit(f"Pacote .mcaddon inválido: {names}")

print(f"Pacote criado e verificado: {addon.relative_to(ROOT)}")
