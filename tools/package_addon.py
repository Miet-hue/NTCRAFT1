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


def add_pack_contents(archive: ZipFile, folder_name: str) -> None:
    """Add a Bedrock pack as a top-level directory inside the .mcaddon."""
    source = ROOT / folder_name
    for path in sorted(source.rglob("*")):
        if path.is_file():
            archive.write(path, (Path(folder_name) / path.relative_to(source)).as_posix())


bp_pack = DIST / "IlhaViva_BP.mcpack"
rp_pack = DIST / "IlhaViva_RP.mcpack"
addon = DIST / "IlhaViva.mcaddon"

# Keep standalone .mcpack files for manual installation/troubleshooting.
pack_folder("BP", bp_pack)
pack_folder("RP", rp_pack)

# A .mcaddon is a ZIP containing pack directories, not nested .mcpack ZIPs.
with ZipFile(addon, "w", ZIP_DEFLATED) as archive:
    add_pack_contents(archive, "BP")
    add_pack_contents(archive, "RP")

with ZipFile(addon, "r") as archive:
    names = set(archive.namelist())
    required = {"BP/manifest.json", "RP/manifest.json"}
    if not required.issubset(names):
        raise SystemExit(f".mcaddon sem manifests na raiz dos pacotes: {sorted(names)}")
    if any(name.endswith(".mcpack") for name in names):
        raise SystemExit(".mcaddon inválido: não deve conter .mcpack aninhado")

print(f"Pacotes criados e verificados: {bp_pack.name}, {rp_pack.name}, {addon.name}")
