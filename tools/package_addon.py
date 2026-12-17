from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
DIST.mkdir(exist_ok=True)

# Documentation belongs in the repository, never inside an installable pack.
NON_PACK_FILES = {".md", ".txt", ".gitkeep"}


def pack_folder(folder_name: str, output: Path) -> None:
    """Create an installable Bedrock .mcpack with manifest.json at its root."""
    source = ROOT / folder_name
    manifest = source / "manifest.json"
    if not manifest.is_file():
        raise SystemExit(f"{folder_name}: manifest.json ausente")

    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path in sorted(source.rglob("*")):
            if not path.is_file() or path.suffix.lower() in NON_PACK_FILES:
                continue
            archive.write(path, path.relative_to(source).as_posix())


bp_pack = DIST / "IlhaViva_BP.mcpack"
rp_pack = DIST / "IlhaViva_RP.mcpack"
addon = DIST / "IlhaViva.mcaddon"

pack_folder("BP", bp_pack)
pack_folder("RP", rp_pack)

# A .mcaddon is a ZIP containing the individual .mcpack files.
with ZipFile(addon, "w", ZIP_DEFLATED) as archive:
    archive.write(bp_pack, bp_pack.name)
    archive.write(rp_pack, rp_pack.name)

for pack_path in (bp_pack, rp_pack):
    with ZipFile(pack_path, "r") as pack:
        names = pack.namelist()
        if names.count("manifest.json") != 1:
            raise SystemExit(f"{pack_path.name}: deve conter exatamente um manifest.json na raiz")
        if pack.testzip() is not None:
            raise SystemExit(f"{pack_path.name}: arquivo ZIP corrompido")
        if any(name.lower().endswith((".md", ".txt")) for name in names):
            raise SystemExit(f"{pack_path.name}: documentação indevida dentro do pacote")

with ZipFile(addon, "r") as archive:
    names = archive.namelist()
    required = {bp_pack.name, rp_pack.name}
    if set(names) != required:
        raise SystemExit(f".mcaddon deve conter somente os dois .mcpack: {sorted(names)}")
    if archive.testzip() is not None:
        raise SystemExit(".mcaddon contém dados ZIP corrompidos")
    for inner_name in required:
        from io import BytesIO
        with ZipFile(BytesIO(archive.read(inner_name)), "r") as inner:
            if "manifest.json" not in inner.namelist():
                raise SystemExit(f"{inner_name} sem manifest.json na raiz")
            if inner.testzip() is not None:
                raise SystemExit(f"{inner_name} contém dados ZIP corrompidos")

print(f"Pacotes criados e verificados: {bp_pack.name}, {rp_pack.name}, {addon.name}")
