#!/usr/bin/env python3
"""Build the Ilha Viva Bedrock world from a real .mcworld base and IVTRN001 terrain."""
from __future__ import annotations

import argparse
import json
import shutil
import struct
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
# Direct execution (python tools/build_world.py) places tools/ rather than the
# repository root on sys.path. Add the root explicitly so package imports work
# consistently in CI, tests, and local invocations.
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DIST = ROOT / "dist"
HEADER = struct.Struct("<8sHHhhB")
SAMPLE_DTYPE = [("height", "<i2"), ("biome", "u1")]
MAGIC = b"IVTRN001"
from tools.village_structures import plan_village_blocks
DIMENSION = "minecraft:overworld"


def _read_nbt_string(data: bytes, offset: int) -> tuple[str, int, int]:
    if offset + 2 > len(data):
        raise ValueError("NBT truncado ao ler tamanho de string.")
    length = struct.unpack_from("<H", data, offset)[0]
    start, end = offset + 2, offset + 2 + length
    if end > len(data):
        raise ValueError("NBT truncado ao ler string.")
    return data[start:end].decode("utf-8"), offset, end


def _skip_nbt_payload(data: bytes, offset: int, tag_type: int) -> int:
    fixed = {1: 1, 2: 2, 3: 4, 4: 8, 5: 4, 6: 8}
    if tag_type in fixed:
        end = offset + fixed[tag_type]
    elif tag_type == 7:
        length = struct.unpack_from("<i", data, offset)[0]
        end = offset + 4 + length
    elif tag_type == 8:
        _, _, end = _read_nbt_string(data, offset)
    elif tag_type == 9:
        element_type = data[offset]
        length = struct.unpack_from("<i", data, offset + 1)[0]
        end = offset + 5
        for _ in range(length):
            end = _skip_nbt_payload(data, end, element_type)
    elif tag_type == 10:
        end = offset
        while True:
            child_type = data[end]
            end += 1
            if child_type == 0:
                break
            _, _, name_end = _read_nbt_string(data, end)
            end = _skip_nbt_payload(data, name_end, child_type)
    elif tag_type == 11:
        length = struct.unpack_from("<i", data, offset)[0]
        end = offset + 4 + length * 4
    elif tag_type == 12:
        length = struct.unpack_from("<i", data, offset)[0]
        end = offset + 4 + length * 8
    else:
        raise ValueError(f"Tipo NBT desconhecido: {tag_type}")
    if end > len(data) or end < offset:
        raise ValueError("Payload NBT inválido ou truncado.")
    return end


def normalize_bedrock_level_dat(world_dir: Path) -> None:
    """Write a valid Ilha Viva name and safe spawn into Bedrock's little-endian level.dat."""
    path = world_dir / "level.dat"
    raw = path.read_bytes()
    if len(raw) < 11:
        raise SystemExit("level.dat inválido: cabeçalho Bedrock ausente.")
    version, payload_length = struct.unpack_from("<II", raw, 0)
    if version < 1 or payload_length != len(raw) - 8:
        raise SystemExit("level.dat inválido: tamanho do NBT não corresponde ao cabeçalho Bedrock.")

    data = raw[8:]
    if data[0] != 10:
        raise SystemExit("level.dat inválido: raiz NBT não é TAG_Compound.")
    root_name, _, pos = _read_nbt_string(data, 1)
    if root_name:
        raise SystemExit("level.dat inválido: nome inesperado no compound raiz.")

    fields = {}
    while pos < len(data):
        tag_type = data[pos]
        pos += 1
        if tag_type == 0:
            break
        name, name_offset, value_offset = _read_nbt_string(data, pos)
        pos = value_offset
        payload_offset = pos
        if tag_type == 8:
            value, length_offset, value_end = _read_nbt_string(data, pos)
            fields[name] = (tag_type, length_offset, value_end, value)
            pos = value_end
        else:
            end = _skip_nbt_payload(data, pos, tag_type)
            fields[name] = (tag_type, payload_offset, end, None)
            pos = end

    required = {"LevelName": 8, "SpawnX": 3, "SpawnY": 3, "SpawnZ": 3}
    for name, expected_type in required.items():
        if name not in fields or fields[name][0] != expected_type:
            raise SystemExit(f"level.dat inválido: campo {name} ausente ou com tipo incorreto.")

    # Replace from the end backwards so changing the LevelName string length
    # cannot invalidate the offsets of the spawn integer fields.
    patches = []
    _, name_length_offset, name_end, _ = fields["LevelName"]
    new_name = b"Ilha Viva"
    patches.append((name_length_offset, name_end, struct.pack("<H", len(new_name)) + new_name))
    for key, value in (("SpawnX", -650), ("SpawnY", 69), ("SpawnZ", 350)):
        _, start, end, _ = fields[key]
        patches.append((start, end, struct.pack("<i", value)))

    patched = bytearray(raw)
    for start, end, replacement in sorted(patches, key=lambda item: item[0], reverse=True):
        absolute_start, absolute_end = start + 8, end + 8
        patched[absolute_start:absolute_end] = replacement
    struct.pack_into("<I", patched, 4, len(patched) - 8)
    path.write_bytes(patched)


def validate_world_dir(world_dir: Path) -> None:
    if not (world_dir / "level.dat").is_file():
        raise SystemExit("Mundo-base inválido: level.dat não encontrado.")
    if not (world_dir / "db").is_dir():
        raise SystemExit("Mundo-base inválido: diretório db/ (LevelDB) não encontrado.")
    if not (world_dir / "db" / "CURRENT").is_file():
        raise SystemExit("Mundo-base inválido: db/CURRENT não encontrado.")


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


def build_block_section(surface, codes, section_y: int, sea_level: int, block_ids: dict):
    """Build one 16³ chunk section with vectorized NumPy masks (no per-block Python loops)."""
    import numpy as np

    y_values = section_y * 16 + np.arange(16, dtype=np.int16)[None, :, None]
    surface_3d = surface[:, None, :]
    section = np.full((16, 16, 16), block_ids["air"], dtype=np.uint32)

    stone_mask = surface_3d >= y_values + 3
    subsoil_mask = (surface_3d > y_values) & (surface_3d < y_values + 3)
    top_mask = surface_3d == y_values
    water_mask = (surface_3d < y_values) & (y_values <= sea_level)

    section[stone_mask] = block_ids["stone"]
    sand_subsoil = subsoil_mask & (codes[:, None, :] <= 1)
    dirt_subsoil = subsoil_mask & (codes[:, None, :] > 1)
    section[sand_subsoil] = block_ids["sand"]
    section[dirt_subsoil] = block_ids["dirt"]

    top_ids = np.where(
        surface >= 155,
        block_ids["snow_block"],
        np.where(
            (codes == 5) & (surface >= 115),
            block_ids["stone"],
            np.where((codes <= 1), block_ids["sand"], block_ids["grass_block"]),
        ),
    ).astype(np.uint32)
    section[top_mask] = np.broadcast_to(top_ids[:, None, :], section.shape)[top_mask]
    section[water_mask] = block_ids["water"]
    if section_y == 0:
        section[:, 0, :] = block_ids["bedrock"]
    return section



def plan_forest_trees(surface, codes, world_x: int, world_z: int, regions: list, sea_level: int):
    """Return deterministic oak-tree anchors for forest columns, away from village footprints."""
    trees = []
    for local_x in range(2, 14):
        for local_z in range(2, 14):
            if int(codes[local_x, local_z]) != 3:
                continue
            x, z = world_x + local_x, world_z + local_z
            if any(
                (x - region["center"]["x"]) ** 2 + (z - region["center"]["z"]) ** 2
                < (region["radius_blocks"] * 0.78) ** 2
                for region in regions
            ):
                continue
            # Stable integer hash: no random module and identical output on every build.
            value = (x * 374761393 + z * 668265263 + 0x51A7) & 0xFFFFFFFF
            value = ((value ^ (value >> 13)) * 1274126177) & 0xFFFFFFFF
            value ^= value >> 16
            if value % 41 != 0:
                continue
            ground_y = int(surface[local_x, local_z])
            if ground_y <= sea_level + 3 or ground_y > sea_level + 55:
                continue
            height = 4 + (value % 3)
            trees.append((local_x, local_z, ground_y, height))
    return trees


def apply_forest_trees(section, section_y: int, trees: list, block_ids: dict):
    """Stamp compact oak trunks and leaf crowns into one 16³ chunk section."""
    section_bottom = section_y * 16
    for local_x, local_z, ground_y, trunk_height in trees:
        trunk_id = block_ids["oak_log"]
        leaves_id = block_ids["oak_leaves"]
        for world_y in range(ground_y + 1, ground_y + trunk_height + 1):
            local_y = world_y - section_bottom
            if 0 <= local_y < 16:
                section[local_x, local_y, local_z] = trunk_id
        crown_base = ground_y + trunk_height - 1
        for world_y in range(crown_base, crown_base + 3):
            local_y = world_y - section_bottom
            if not 0 <= local_y < 16:
                continue
            radius = 1 if world_y == crown_base + 2 else 2
            for dx in range(-radius, radius + 1):
                for dz in range(-radius, radius + 1):
                    x, z = local_x + dx, local_z + dz
                    if 0 <= x < 16 and 0 <= z < 16:
                        if section[x, local_y, z] == block_ids["air"]:
                            section[x, local_y, z] = leaves_id
    return section


def _stable_detail_hash(x: int, z: int) -> int:
    value = (x * 374761393 + z * 668265263 + 0x1A11) & 0xFFFFFFFF
    value = ((value ^ (value >> 13)) * 1274126177) & 0xFFFFFFFF
    return (value ^ (value >> 16)) & 0xFFFFFFFF


def plan_ground_details(surface, codes, world_x: int, world_z: int,
                        regions: list, sea_level: int):
    """Plan deterministic grass, flowers and boulder clusters on suitable land."""
    details = []
    for local_x in range(1, 15):
        for local_z in range(1, 15):
            biome = int(codes[local_x, local_z])
            if biome not in (2, 3, 4, 5):
                continue
            x, z = world_x + local_x, world_z + local_z
            if any(
                (x - region["center"]["x"]) ** 2 + (z - region["center"]["z"]) ** 2
                < (region["radius_blocks"] * 0.78) ** 2
                for region in regions
            ):
                continue
            ground_y = int(surface[local_x, local_z])
            if ground_y <= sea_level + 3 or ground_y > sea_level + 55:
                continue
            value = _stable_detail_hash(x, z)
            if biome in (2, 3):
                # Open grassland gets more short grass; forest undergrowth is lighter.
                if value % (23 if biome == 2 else 31) == 0:
                    details.append((local_x, local_z, ground_y, "short_grass" if value & 1 else "fern"))
                elif value % (101 if biome == 2 else 137) == 0:
                    flowers = ("dandelion", "poppy", "cornflower", "oxeye_daisy")
                    details.append((local_x, local_z, ground_y, flowers[(value >> 8) % len(flowers)]))
            elif value % (320 if biome == 4 else 220) == 0:
                # Rocky outcrops are restricted to hills and mountain biomes.
                details.append((local_x, local_z, ground_y,
                                "boulder" if value & 1 else "mossy_boulder"))
    return details


def apply_ground_details(section, section_y: int, details: list, block_ids: dict):
    """Stamp plants above the surface and compact, irregular stone outcrops."""
    section_bottom = section_y * 16
    for local_x, local_z, ground_y, kind in details:
        local_y = ground_y + 1 - section_bottom
        if not 0 <= local_y < 16:
            continue
        if kind in ("short_grass", "fern", "dandelion", "poppy", "cornflower", "oxeye_daisy"):
            block_id = block_ids[kind]
            if section[local_x, local_y, local_z] == block_ids["air"]:
                section[local_x, local_y, local_z] = block_id
            continue

        stone_id = block_ids["andesite"] if kind == "boulder" else block_ids["mossy_cobblestone"]
        # Sparse outcrops: one main block and at most one deterministic neighbor.
        section[local_x, local_y, local_z] = stone_id
        if (_stable_detail_hash(local_x + section_y * 17, local_z + section_y * 31) % 4) == 0:
            for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                x, z = local_x + dx, local_z + dz
                if 0 <= x < 16 and 0 <= z < 16 and section[x, local_y, z] == block_ids["air"]:
                    section[x, local_y, z] = stone_id
                    break
    return section

def register_universal_block_palette(
    level, block_names: tuple[str, ...], block_class=None
) -> dict[str, int]:
    """Translate Bedrock blockstates to Amulet's universal palette before registering them."""
    if block_class is None:
        from amulet.api.block import Block as block_class

    wrapper = level.level_wrapper
    platform = wrapper.platform
    version = wrapper.version
    if platform != "bedrock":
        raise RuntimeError(
            f"O gerador Ilha Viva exige mundo-base Bedrock; plataforma recebida: {platform!r}."
        )

    translator = level.translation_manager.get_version(platform, version).block
    block_ids = {}
    for name in block_names:
        # Java and Bedrock use different identifiers for the full snow block:
        # Java: minecraft:snow_block; Bedrock: minecraft:snow.
        bedrock_name = "snow" if name == "snow_block" else name
        bedrock_block = block_class("minecraft", bedrock_name)
        universal_block, _, _ = translator.to_universal(bedrock_block)
        if universal_block is None or universal_block.namespace != "universal_minecraft":
            raise RuntimeError(
                f"Falha ao converter minecraft:{bedrock_name} (bloco lógico {name}) para a paleta universal: "
                f"{universal_block!r}."
            )

        # Validate the reverse mapping now, before thousands of chunks are written.
        bedrock_check, _, _ = translator.from_universal(universal_block)
        if (
            bedrock_check is None
            or bedrock_check.namespace != "minecraft"
            or bedrock_check.base_name != bedrock_name
        ):
            raise RuntimeError(
                f"Bloco universal {universal_block} não possui tradução Bedrock "
                f"na versão {version}."
            )

        block_ids[name] = level.block_palette.get_add_block(universal_block)

    print(
        f"Paleta universal validada: {len(block_ids)} blocos convertidos "
        f"para Bedrock {version}.",
        flush=True,
    )
    return block_ids


def required_village_block_names(regions: list[dict]) -> tuple[str, ...]:
    """Return every block identifier used by generated village structures."""
    village_blocks = plan_village_blocks(regions)
    return tuple(sorted({block_name for placements in village_blocks.values()
                         for _, _, _, block_name in placements}))

def required_chunk_max(surface, trees: list, village_blocks: list, sea_level: int | None = None) -> int:
    """Return the highest Y needed for terrain, structures, tree crowns and water."""
    candidates = [
        int(surface.max()),
        max((ground_y + trunk_height + 1 for _, _, ground_y, trunk_height in trees), default=0),
        max((placement[1] for placement in village_blocks), default=0),
    ]
    # A fully underwater/lake chunk still needs sections through sea level.
    if sea_level is not None and int(surface.min()) < sea_level:
        candidates.append(int(sea_level))
    return max(candidates)


def write_terrain_to_world(
    level,
    terrain_file: Path,
    layout: dict,
    progress_interval: int = 128,
    save_interval: int = 1024,
) -> dict:
    """Materialize terrain into Bedrock chunks using vectorized section generation."""
    try:
        import numpy as np
        from amulet.api.block import Block
    except ImportError as exc:
        raise SystemExit("Amulet Core e numpy são necessários. Instale requirements-world.txt.") from exc

    if progress_interval < 1 or save_interval < 1:
        raise ValueError("Os intervalos de progresso e salvamento precisam ser positivos.")

    heights, biome_codes, width, length, origin_x, origin_z, sea_level = read_heightfield(terrain_file)
    target = layout["target"]
    if width != int(target["width_blocks"]) or length != int(target["length_blocks"]):
        raise SystemExit("Dimensões do heightfield não correspondem ao contrato do mundo.")

    regions = layout.get("regions", [])
    village_blocks = plan_village_blocks(regions)
    terrain_block_names = (
        "air", "bedrock", "stone", "dirt", "grass_block",
        "sand", "water", "snow_block", "oak_log", "oak_leaves", "short_grass", "fern", "dandelion", "poppy",
        "cornflower", "oxeye_daisy", "andesite", "mossy_cobblestone",
    )
    # Register every material placed by village structures. This prevents a
    # missing palette key from aborting the chunk build after hours of work.
    village_block_names = required_village_block_names(regions)
    block_names = tuple(dict.fromkeys((*terrain_block_names, *village_block_names)))
    block_ids = register_universal_block_palette(level, block_names)
    biome_names = {
        0: "minecraft:deep_ocean",
        1: "minecraft:beach",
        2: "minecraft:plains",
        3: "minecraft:forest",
        4: "minecraft:plains",
        5: "minecraft:stony_peaks",
        6: "minecraft:river",
    }
    biome_ids = {
        code: level.biome_palette.get_add_biome(name)
        for code, name in biome_names.items()
    }

    chunks_written = 0
    chunks_scanned = 0
    land_columns = 0
    max_height = int(heights.max())
    min_height = int(heights.min())
    total_chunks = (width // 16) * (length // 16)
    trees_written = 0
    ground_details_written = 0
    village_blocks_written = 0

    print(
        f"Iniciando terreno: {width}x{length}; {total_chunks} chunks; "
        f"altura {min_height}..{max_height}; nível do mar {sea_level}.",
        flush=True,
    )

    for zi in range(0, length, 16):
        for xi in range(0, width, 16):
            chunks_scanned += 1
            surface = heights[zi:zi + 16, xi:xi + 16].T.astype(np.int16, copy=False)
            codes = biome_codes[zi:zi + 16, xi:xi + 16].T
            land_mask = surface > sea_level

            chunk_key = ((origin_x - width // 2 + xi) // 16, (origin_z - length // 2 + zi) // 16)
            chunk_village_blocks = village_blocks.get(chunk_key, [])
            # Materialize every tile in the 2 km square, including pure-ocean
            # chunks. Skipping those chunks left the source world's water wall
            # untouched around the generated island.
            should_materialize = True
            if should_materialize:
                land_columns += int(land_mask.sum())
                world_x = origin_x - width // 2 + xi
                world_z = origin_z - length // 2 + zi
                chunk = level.create_chunk(world_x // 16, world_z // 16, DIMENSION)
                trees = plan_forest_trees(surface, codes, world_x, world_z, regions, sea_level)
                chunk_max = required_chunk_max(surface, trees, chunk_village_blocks, sea_level)
                details = plan_ground_details(surface, codes, world_x, world_z, regions, sea_level)
                trees_written += len(trees)
                village_blocks_written += len(chunk_village_blocks)
                ground_details_written += len(details)

                for section_y in range(0, chunk_max // 16 + 1):
                    section = build_block_section(surface, codes, section_y, sea_level, block_ids)
                    if trees:
                        section = apply_forest_trees(section, section_y, trees, block_ids)
                    if details:
                        section = apply_ground_details(section, section_y, details, block_ids)
                    section_bottom = section_y * 16
                    for bx, by, bz, block_name in chunk_village_blocks:
                        local_x, local_z, local_y = bx - world_x, bz - world_z, by - section_bottom
                        if 0 <= local_x < 16 and 0 <= local_z < 16 and 0 <= local_y < 16:
                            section[local_x, local_y, local_z] = block_ids[block_name]
                    chunk.blocks.add_section(section_y, section)

                chunk.biomes.convert_to_2d()
                biome_grid = np.empty((16, 16), dtype=np.uint32)
                for code, biome_id in biome_ids.items():
                    biome_grid[codes == code] = biome_id
                chunk.biomes[:] = biome_grid
                chunk.changed = True
                chunks_written += 1

                if chunks_written % save_interval == 0:
                    print(
                        f"Salvando lote: {chunks_written} chunks gravados "
                        f"({chunks_scanned}/{total_chunks} examinados).",
                        flush=True,
                    )
                    level.save()
                    level.purge()
                    print(f"Salvamento concluído: {chunks_written} chunks.", flush=True)

            if chunks_scanned % progress_interval == 0:
                print(
                    f"Progresso: {chunks_scanned}/{total_chunks} chunks examinados; "
                    f"{chunks_written} gravados.",
                    flush=True,
                )

    print(f"Salvamento final de {chunks_written} chunks...", flush=True)
    level.save()
    print("Salvamento final concluído.", flush=True)
    return {
        "chunks_scanned": chunks_scanned,
        "chunks_written": chunks_written,
        "trees_written": trees_written,
        "ground_details_written": ground_details_written,
        "village_blocks_written": village_blocks_written,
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

    normalize_bedrock_level_dat(world_dir)

    # A world-template manifest inherited from the source .mcworld makes the
    # exported archive ambiguous to Bedrock's content importer. A normal
    # .mcworld is a saved world, not a world-template package.
    template_manifest = world_dir / "manifest.json"
    if template_manifest.exists():
        template_manifest.unlink()
    (world_dir / "levelname.txt").write_text("Ilha Viva", encoding="utf-8")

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
        if "manifest.json" in names:
            raise SystemExit(".mcworld inválido: manifesto de world_template não deve existir na raiz.")
        if archive.read("levelname.txt").decode("utf-8").strip() != "Ilha Viva":
            raise SystemExit(".mcworld inválido: nome interno do mundo não foi atualizado.")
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
        # Reopen the exact staged world after writing and packaging. ZIP integrity
        # alone cannot prove that Bedrock's LevelDB can be read.
        try:
            import amulet
        except ImportError as exc:
            raise SystemExit("Amulet Core ausente para validar o LevelDB final.") from exc
        verification_level = amulet.load_level(str(staged))
        try:
            if DIMENSION not in verification_level.dimensions:
                raise SystemExit("LevelDB final inválido: dimensão Overworld ausente após reabertura.")
            for chunk_x, chunk_z in ((-41, 21), (31, 15), (-16, -39), (0, 0)):
                chunk = verification_level.get_chunk(chunk_x, chunk_z, DIMENSION)
                if chunk is None:
                    raise SystemExit(
                        f"LevelDB final inválido: chunk ({chunk_x}, {chunk_z}) não pôde ser lido."
                    )
        except Exception as exc:
            raise SystemExit(f"Falha ao reabrir/ler o LevelDB do mundo final: {exc}") from exc
        finally:
            verification_level.close()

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
