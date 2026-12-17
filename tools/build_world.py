#!/usr/bin/env python3
"""Assemble a real Bedrock world directory with Ilha Viva BP/RP into .mcworld.

The input must be an exported Bedrock world containing level.dat and db/.
This tool deliberately does not fabricate LevelDB or level.dat files.
"""
from __future__ import annotations

import argparse
import json
import shutil
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def read_manifest(pack_dir: Path) -> tuple[str, list[int]]:
    manifest_path = pack_dir / "manifest.json"
    if not manifest_path.is_file():
        raise SystemExit(f"Pacote sem manifest.json: {pack_dir}")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    header = data.get("header", {})
    pack_uuid = header.get("uuid")
    version = header.get("version")
    if not isinstance(pack_uuid, str) or not isinstance(version, list) or len(version) != 3:
        raise SystemExit(f"Manifesto inválido: {manifest_path}")
    return pack_uuid, version


def install_pack(source: Path, destination: Path) -> None:
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(source, destination)


def build_world(source_world: Path, output: Path) -> None:
    source_world = source_world.resolve()
    if not (source_world / "level.dat").is_file():
        raise SystemExit("Mundo-base inválido: level.dat não encontrado.")
    if not (source_world / "db").is_dir():
        raise SystemExit("Mundo-base inválido: diretório db/ (LevelDB) não encontrado.")

    bp_uuid, bp_version = read_manifest(ROOT / "BP")
    rp_uuid, rp_version = read_manifest(ROOT / "RP")

    with tempfile.TemporaryDirectory(prefix="ilha-viva-world-") as temp:
        staged = Path(temp) / "IlhaViva"
        shutil.copytree(source_world, staged)
        install_pack(ROOT / "BP", staged / "behavior_packs" / "IlhaViva_BP")
        install_pack(ROOT / "RP", staged / "resource_packs" / "IlhaViva_RP")

        (staged / "world_behavior_packs.json").write_text(
            json.dumps([{"pack_id": bp_uuid, "version": bp_version}], indent=2) + "\n",
            encoding="utf-8",
        )
        (staged / "world_resource_packs.json").write_text(
            json.dumps([{"pack_id": rp_uuid, "version": rp_version}], indent=2) + "\n",
            encoding="utf-8",
        )

        output.parent.mkdir(parents=True, exist_ok=True)
        if output.exists():
            output.unlink()
        with ZipFile(output, "w", ZIP_DEFLATED) as archive:
            for path in sorted(staged.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(staged).as_posix())

        with ZipFile(output, "r") as archive:
            names = set(archive.namelist())
            required = {
                "level.dat",
                "world_behavior_packs.json",
                "world_resource_packs.json",
                "behavior_packs/IlhaViva_BP/manifest.json",
                "resource_packs/IlhaViva_RP/manifest.json",
            }
            missing = sorted(required - names)
            if missing:
                raise SystemExit(".mcworld incompleto; faltam: " + ", ".join(missing))
            if archive.testzip() is not None:
                raise SystemExit(".mcworld contém dados ZIP corrompidos.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-world", required=True, type=Path, help="Pasta de um mundo Bedrock exportado (level.dat + db/)")
    parser.add_argument("--output", type=Path, default=DIST / "IlhaViva.mcworld")
    args = parser.parse_args()
    build_world(args.source_world, args.output)
    print(f"Mundo empacotado e estrutura ZIP verificada: {args.output}")


if __name__ == "__main__":
    main()
