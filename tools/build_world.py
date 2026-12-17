#!/usr/bin/env python3
"""Build the Ilha Viva Bedrock world from a real .mcworld base and IVTRN001 terrain."""
from __future__ import annotations

import argparse
import json
import math
import shutil
import struct
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
HEADER = struct.Struct("<8sHHhhB")
SAMPLE_DTYPE = [("height", "<i2"), ("biome", "u1")]
MAGIC = b"IVTRN001"
DIMENSION = "minecraft:overworld"


def validate_world_dir(world_dir: Path) -> None:
    if not (world_dir / "level.dat").is_file():
        raise SystemExit("Mundo-base inválido: level.dat não encontrado.")
    if not (world_dir / "db").is_dir():
        raise SystemExit("Mundo-base inválido: diretório db/ (LevelDB) não encontrado.")


def safe_extract_mcworld(source: Path, destination: Path) -> Path:
    """Extract a .mcworld without allowing ZIP path traversal."""
    with ZipFile(source, "r") as archive:
        for item in archive.infolist():
            member = Path(item.filename)
            if member.is_absolute() or ".." in member.parts:
                raise SystemExit(f"Arquivo .mcworld contém caminho inseguro: {item.filename}")
        archive.extractall(destination)

    direct = destination / "level.dat"
    if direct.is_file():
        return destination
    candidates = list(destination.rglob("level.dat"))
    if len(candidates) != 1:
        raise SystemExit("O .mcworld precisa conter exatamente um level.dat.")
    root = candidates[0].parent
    validate_world_dir(root)
    return root


def prepare_source_world(source: Path, destination: Path) -> Path:
    source = source.resolve()
    if source.is_dir():
        shutil.copytree(source, destination)
        root = destination
    elif source.is_file():
        try:
            root = safe_extract_mcworld(source, destination)
        except BadZipFile as exc:
            raise SystemExit("Arquivo de mundo inválido: ZIP/.mcworld não pode ser aberto.") from exc
    else:
        raise SystemExit(f"Mundo-base não encontrado: {source}")
    validate_world_dir(root)
    return root


def read_heightfield(path: Path):
    try:
        import numpy as np
    except ImportError as exc:
        raise SystemExit("A geração Bedrock exige numpy; instale requirements-world.txt.") from exc

    with path.open("rb") as stream:
        raw_header = stream.read(HEADER.size)
        if len(raw_header) != HEADER.size:
            raise SystemExit("Heightfield incompleto: cabeçalho ausente.")
        magic, width, length, origin_x, origin_z, sea_level = HEADER.unpack(raw_header)
        if magic != MAGIC:
            raise SystemExit("Formato de terreno inválido: assinatura IVTRN001 ausente.")
        if width != 2048 or length != 2048:
            raise SystemExit("O mapa Ilha Viva exige heightfield 2048×2048.")
        payload = stream.read()

    expected = width * length * 3
    if len(payload) != expected:
        raise SystemExit(f"Heightfield incompleto: esperado {expected} bytes, recebido {len(payload)}.")
    samples = np.frombuffer(payload, dtype=np.dtype(SAMPLE_DTYPE)).reshape((length, width))
    return samples["height"], samples["biome"], width, length, origin_x, origin_z, sea_level


def write_terrain_to_world(level, terrain_file: Path, layout: dict, batch_size: int = 128) -> dict:
    """Materialize terrain into real Bedrock chunks through Amulet Core."""
    try:
        import numpy as np
        from amulet.api.block import Block
    except ImportError as exc:
        raise SystemExit("Amulet Core e numpy são necessários. Instale requirements-world.txt.") from exc

    heights, biome_codes, width, length, origin_x, origin_z, sea_level = read_heightfield(terrain_file)
    target = layout["target"]
    if width != int(target["width_blocks"]) or length != int(target["length_blocks"]):
        raise SystemExit("Dimensões do heightfield não correspondem ao contrato do mundo.")

    palette = level.block_palette
    block_ids = {
        name: palette.get_add_block(Block("minecraft", name))
        for name in (
            "air", "bedrock", "stone", "dirt", "grass_block",
            "sand", "water", "snow_block"
        )
    }
    biome_names = {
        0: "minecraft:deep_ocean",
        1: "minecraft:beach",
        2: "minecraft:plains",
        3: "minecraft:forest",
        4: "minecraft:plains",
        5: "minecraft:stony_peaks",
    }
    biome_ids = {
        code: level.biome_palette.get_add_biome(name)
        for code, name in biome_names.items()
    }

    chunks_written = 0
    land_columns = 0
    max_height = int(heights.max())
    min_height = int(heights.min())

    for zi in range(0, length, 16):
        for xi in range(0, width, 16):
            # Source samples are Z-major; Amulet chunk arrays are indexed X,Y,Z.
            surface = heights[zi:zi + 16, xi:xi + 16].T.astype(np.int16, copy=False)
            codes = biome_codes[zi:zi + 16, xi:xi + 16].T
            land_mask = surface > sea_level
            if not bool(land_mask.any()):
                continue

            land_columns += int(land_mask.sum())
            world_x = origin_x - width // 2 + xi
            world_z = origin_z - length // 2 + zi
            chunk = level.create_chunk(world_x // 16, world_z // 16, DIMENSION)
            chunk_max = int(surface.max())
            top_ids = np.where(
                surface >= 155,
                block_ids["snow_block"],
                np.where(
                    (codes == 5) & (surface >= 115),
                    block_ids["stone"],
                    np.where((codes <= 1), block_ids["sand"], block_ids["grass_block"]),
                ),
            ).astype(np.uint32)

            for section_y in range(0, chunk_max // 16 + 1):
                section = np.full((16, 16, 16), block_ids["air"], dtype=np.uint32)
                for local_y in range(16):
                    y = section_y * 16 + local_y
                    if y == 0:
                        layer = np.full((16, 16), block_ids["bedrock"], dtype=np.uint32)
                    else:
                        layer = np.full((16, 16), block_ids["air"], dtype=np.uint32)
                        stone_mask = surface >= y + 3
                        subsoil_mask = (surface > y) & (surface < y + 3)
                        top_mask = surface == y
                        water_mask = (surface < y) & (y <= sea_level)

                        layer[stone_mask] = block_ids["stone"]
                        sand_subsoil = subsoil_mask & (codes <= 1)
                        dirt_subsoil = subsoil_mask & (codes > 1)
                        layer[sand_subsoil] = block_ids["sand"]
                        layer[dirt_subsoil] = block_ids["dirt"]
                        layer[top_mask] = top_ids[top_mask]
                        layer[water_mask] = block_ids["water"]
                    section[:, local_y, :] = layer

                chunk.blocks.add_section(section_y, section)

            # Bedrock uses a 2D biome grid. Assign real biome palette indices.
            chunk.biomes.convert_to_2d()
            biome_grid = np.empty((16, 16), dtype=np.uint32)
            for code, biome_id in biome_ids.items():
                biome_grid[codes == code] = biome_id
            chunk.biomes[:] = biome_grid
            chunk.changed = True
            chunks_written += 1

            if chunks_written % batch_size == 0:
                level.save()
                level.purge()
                print(f"Chunks de terreno gravados: {chunks_written}", flush=True)

    level.save()
    return {
        "chunks_written": chunks_written,
        "land_columns": land_columns,
        "height_min": min_height,
        "height_max": max_height,
        "sea_level": sea_level,
    }


def install_pack(source: Path, destination: Path) -> None:
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(source, destination)


def package_world(world_dir: Path, output: Path) -> None:
    bp_manifest = json.loads((ROOT / "BP" / "manifest.json").read_text(encoding="utf-8"))
    rp_manifest = json.loads((ROOT / "RP" / "manifest.json").read_text(encoding="utf-8"))
    bp_header, rp_header = bp_manifest.get("header", {}), rp_manifest.get("header", {})
    if not bp_header.get("uuid") or not rp_header.get("uuid"):
        raise SystemExit("Manifestos BP/RP inválidos: UUID ausente.")

    install_pack(ROOT / "BP", world_dir / "behavior_packs" / "IlhaViva_BP")
    install_pack(ROOT / "RP", world_dir / "resource_packs" / "IlhaViva_RP")
    (world_dir / "world_behavior_packs.json").write_text(
        json.dumps([{"pack_id": bp_header["uuid"], "version": bp_header["version"]}], indent=2) + "\n",
        encoding="utf-8",
    )
    (world_dir / "world_resource_packs.json").write_text(
        json.dumps([{"pack_id": rp_header["uuid"], "version": rp_header["version"]}], indent=2) + "\n",
        encoding="utf-8",
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path in sorted(world_dir.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(world_dir).as_posix())

    with ZipFile(output, "r") as archive:
        names = set(archive.namelist())
        required = {
            "level.dat", "db/CURRENT", "world_behavior_packs.json",
            "world_resource_packs.json",
            "behavior_packs/IlhaViva_BP/manifest.json",
            "resource_packs/IlhaViva_RP/manifest.json",
        }
        missing = sorted(required - names)
        if missing:
            raise SystemExit(".mcworld incompleto; faltam: " + ", ".join(missing))
        if archive.testzip() is not None:
            raise SystemExit(".mcworld contém dados ZIP corrompidos.")


def build_world(source_world: Path, output: Path, terrain_file: Path | None = None,
                layout_file: Path = ROOT / "world" / "ilha-viva-world.json") -> dict:
    with tempfile.TemporaryDirectory(prefix="ilha-viva-world-") as temp:
        temp_root = Path(temp)
        source_root = prepare_source_world(source_world, temp_root / "source")
        terrain_report = None

        if terrain_file is not None:
            try:
                import amulet
            except ImportError as exc:
                raise SystemExit("Amulet Core ausente. Instale requirements-world.txt.") from exc
            layout = json.loads(layout_file.read_text(encoding="utf-8"))
            level = amulet.load_level(str(source_root))
            try:
                if DIMENSION not in level.dimensions:
                    raise SystemExit("Mundo-base não possui a dimensão Overworld.")
                terrain_report = write_terrain_to_world(level, terrain_file, layout)
                level.save()
            finally:
                level.close()

        staged = temp_root / "staged"
        shutil.copytree(source_root, staged)
        package_world(staged, output)

    return {"output": str(output), "terrain": terrain_report}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-world", required=True, type=Path,
                        help="Pasta exportada do Bedrock ou arquivo .mcworld")
    parser.add_argument("--terrain-file", type=Path,
                        help="Heightfield IVTRN001; quando informado, grava terreno real nos chunks via Amulet")
    parser.add_argument("--layout", type=Path, default=ROOT / "world" / "ilha-viva-world.json")
    parser.add_argument("--output", type=Path, default=DIST / "IlhaViva.mcworld")
    args = parser.parse_args()
    report = build_world(args.source_world, args.output, args.terrain_file, args.layout)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
