#!/usr/bin/env python3
"""Deep validation of the exact .mcworld artifact that will be published."""
from __future__ import annotations

import json
import stat
import struct
import sys
import tempfile
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile, ZipFile

SAMPLES = ((-41, 21), (31, 15), (-16, -39), (0, 0))


def fail(message: str) -> None:
    raise SystemExit("Validação .mcworld: " + message)


def inspect_archive(path: Path) -> list[str]:
    try:
        archive = ZipFile(path)
    except (BadZipFile, OSError) as exc:
        fail(f"arquivo ZIP inválido: {exc}")

    with archive:
        entries = archive.infolist()
        names = [entry.filename for entry in entries]
        if len(names) != len(set(names)):
            fail("há caminhos duplicados no arquivo.")
        for entry in entries:
            name = entry.filename
            normalized = name.replace("\\", "/")
            member = PurePosixPath(normalized)
            mode = entry.external_attr >> 16
            if (member.is_absolute() or ".." in member.parts or
                    (member.parts and ":" in member.parts[0]) or
                    "\\" in name or stat.S_ISLNK(mode)):
                fail(f"caminho inseguro no ZIP: {name}")
        corrupt = archive.testzip()
        if corrupt:
            fail(f"CRC inválido no arquivo: {corrupt}")

        required = {
            "level.dat", "levelname.txt", "db/CURRENT",
            "world_behavior_packs.json", "world_resource_packs.json",
            "behavior_packs/IlhaViva_BP/manifest.json",
            "resource_packs/IlhaViva_RP/manifest.json",
        }
        missing = sorted(required.difference(names))
        if missing:
            fail("arquivos obrigatórios ausentes: " + ", ".join(missing))
        if "manifest.json" in names:
            fail("manifest.json de world template presente na raiz.")
        if archive.read("levelname.txt").decode("utf-8-sig").strip() != "Ilha Viva":
            fail("levelname.txt não identifica o mundo como Ilha Viva.")

        level_dat = archive.read("level.dat")
        if len(level_dat) < 11:
            fail("level.dat está truncado.")
        version, payload_size = struct.unpack_from("<II", level_dat, 0)
        if version < 1 or payload_size != len(level_dat) - 8:
            fail("cabeçalho/tamanho NBT de level.dat inconsistente.")

        current = archive.read("db/CURRENT").decode("ascii", "strict").strip()
        if not current.startswith("MANIFEST-") or "/" in current or "\\" in current:
            fail("db/CURRENT não aponta para um MANIFEST LevelDB válido.")
        if "db/" + current not in names:
            fail("o MANIFEST apontado por db/CURRENT não está no pacote.")

        for kind, relative, manifest_path in (
            ("behavior", "world_behavior_packs.json", "behavior_packs/IlhaViva_BP/manifest.json"),
            ("resource", "world_resource_packs.json", "resource_packs/IlhaViva_RP/manifest.json"),
        ):
            try:
                references = json.loads(archive.read(relative))
                manifest = json.loads(archive.read(manifest_path))
            except (ValueError, UnicodeDecodeError) as exc:
                fail(f"manifestos {kind} inválidos: {exc}")
            if not isinstance(references, list) or len(references) != 1:
                fail(f"lista de pacotes {kind} deve conter exatamente uma entrada.")
            ref = references[0]
            header = manifest.get("header", {})
            if ref.get("pack_id") != header.get("uuid") or ref.get("version") != header.get("version"):
                fail(f"referência {kind} não corresponde ao manifesto instalado.")

        return names


def main() -> None:
    if len(sys.argv) != 2:
        fail("uso: validate_mcworld_artifact.py CAMINHO.mcworld")
    artifact = Path(sys.argv[1]).resolve()
    if not artifact.is_file():
        fail(f"arquivo não encontrado: {artifact}")
    names = inspect_archive(artifact)

    with tempfile.TemporaryDirectory(prefix="ilha-viva-artifact-check-") as temp:
        root = Path(temp)
        with ZipFile(artifact) as archive:
            archive.extractall(root)
        if not (root / "db" / "CURRENT").is_file():
            fail("LevelDB não foi extraído na raiz esperada.")
        manifest_name = (root / "db" / "CURRENT").read_text(encoding="ascii").strip()
        if not (root / "db" / manifest_name).is_file():
            fail("MANIFEST LevelDB não existe após extração.")

        try:
            import amulet
        except ImportError as exc:
            fail("Amulet Core ausente; não foi possível validar o LevelDB extraído.")

        level = amulet.load_level(str(root))
        try:
            if level.level_wrapper.platform != "bedrock":
                fail(f"plataforma detectada não é Bedrock: {level.level_wrapper.platform!r}")
            if "minecraft:overworld" not in level.dimensions:
                fail("dimensão Overworld ausente no LevelDB extraído.")
            for chunk_x, chunk_z in SAMPLES:
                chunk = level.get_chunk(chunk_x, chunk_z, "minecraft:overworld")
                if chunk is None:
                    fail(f"chunk ({chunk_x}, {chunk_z}) não pôde ser lido do artefato.")
        except SystemExit:
            raise
        except Exception as exc:
            fail(f"Amulet não conseguiu abrir/ler o LevelDB extraído: {exc}")
        finally:
            level.close()

    print(f".mcworld aprovado: {artifact.stat().st_size} bytes; {len(names)} entradas; ZIP, manifests, LevelDB extraído e chunks Bedrock verificados.")


if __name__ == "__main__":
    main()
