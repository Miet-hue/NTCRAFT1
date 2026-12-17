from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
DIST.mkdir(exist_ok=True)


def pack_folder(folder_name: str, output: Path) -> None:
    """Create one installable Bedrock .mcpack from a pack directory."""
    source = ROOT / folder_name
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(source).as_posix())


bp_pack = DIST / "IlhaViva_BP.mcpack"
rp_pack = DIST / "IlhaViva_RP.mcpack"
addon = DIST / "IlhaViva.mcaddon"

# Build standalone packs first. Each .mcpack contains its manifest at archive root.
pack_folder("BP", bp_pack)
pack_folder("RP", rp_pack)

# Microsoft documents .mcaddon as a ZIP containing .mcpack or .mcworld files.
with ZipFile(addon, "w", ZIP_DEFLATED) as archive:
    archive.write(bp_pack, bp_pack.name)
    archive.write(rp_pack, rp_pack.name)

# Validate both standalone packs and the composite before publishing.
for pack_path in (bp_pack, rp_pack):
    with ZipFile(pack_path, "r") as pack:
        if "manifest.json" not in pack.namelist():
            raise SystemExit(f"{pack_path.name} sem manifest.json na raiz")
        if pack.testzip() is not None:
            raise SystemExit(f"{pack_path.name} contém dados ZIP corrompidos")

with ZipFile(addon, "r") as archive:
    names = set(archive.namelist())
    required = {bp_pack.name, rp_pack.name}
    if not required.issubset(names):
        raise SystemExit(f".mcaddon sem os dois .mcpack: {sorted(names)}")
    if any(name.endswith("manifest.json") for name in names):
        raise SystemExit(".mcaddon deve conter os .mcpack, não pastas de pacote soltas")
    if archive.testzip() is not None:
        raise SystemExit(".mcaddon contém dados ZIP corrompidos")

print(f"Pacotes criados e verificados: {bp_pack.name}, {rp_pack.name}, {addon.name}")
