#!/usr/bin/env python3
"""Gera o heightfield determinístico da Ilha Viva sem depender do Minecraft/Amulet.

Formato binário IVTRN001: cabeçalho little-endian + uma amostra (altura, bioma)
por coluna, em ordem Z-major. Não é um save Bedrock; é entrada verificável
para um adaptador de chunks Bedrock compatível com a versão-alvo.
"""
from __future__ import annotations

import argparse
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = ROOT / "world" / "ilha-viva-world.json"
MAGIC = b"IVTRN001"
HEADER = struct.Struct("<8sHHhhB")
SAMPLE = struct.Struct("<hB")
BIOMES = {"ocean": 0, "beach": 1, "plains": 2, "forest": 3, "hills": 4, "mountain": 5}


def smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lattice(ix: int, iz: int, seed: int) -> float:
    n = (ix * 374761393 + iz * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n ^= n >> 16
    return (n / 2147483647.5) - 1.0


def noise(x: float, z: float, scale: float, seed: int) -> float:
    gx, gz = x / scale, z / scale
    ix, iz = math.floor(gx), math.floor(gz)
    tx, tz = smooth(gx - ix), smooth(gz - iz)
    a, b = lattice(ix, iz, seed), lattice(ix + 1, iz, seed)
    c, d = lattice(ix, iz + 1, seed), lattice(ix + 1, iz + 1, seed)
    top = a + (b - a) * tx
    bottom = c + (d - c) * tx
    return top + (bottom - top) * tz


def village_influence(x: int, z: int, regions: list[dict]) -> tuple[float, str | None]:
    best = 0.0
    chosen = None
    for region in regions:
        cx, cz = region["center"]["x"], region["center"]["z"]
        radius = region["radius_blocks"]
        distance = math.hypot(x - cx, z - cz)
        influence = 1.0 - smooth(distance / (radius * 1.55))
        if influence > best:
            best, chosen = influence, region["id"]
    return best, chosen


def sample_column(x: int, z: int, width: int, length: int, sea: int,
                  regions: list[dict]) -> tuple[int, int]:
    # Costa oval irregular, mantendo corredores de água e área suficiente às vilas.
    nx = x / (width * 0.47)
    nz = z / (length * 0.46)
    radial = math.sqrt(nx * nx + nz * nz)
    edge_noise = noise(x, z, 115.0, 11) * 0.035 + noise(x, z, 37.0, 23) * 0.012
    coast = radial + edge_noise
    if coast > 1.0:
        return sea - 12, BIOMES["ocean"]

    inland = smooth((1.0 - coast) / 0.30)
    broad = noise(x, z, 180.0, 31) * 5.5
    detail = noise(x, z, 52.0, 47) * 2.0
    ridge = max(0.0, noise(x + 430, z - 270, 125.0, 59))
    north = max(0.0, -z / (length * 0.5))
    mountain = ridge * north * 34.0
    hill = max(0.0, noise(x - 210, z + 90, 210.0, 71)) * 13.0
    elevation = sea + 2 + inland * (5 + broad + detail + hill + mountain)

    influence, region_id = village_influence(x, z, regions)
    # Pequeno platô suave de implantação, sem transformar vilas em superfícies planas.
    if region_id == "mountain_village":
        target = sea + 29
    elif region_id == "mining_village":
        target = sea + 17
    else:
        target = sea + 5
    elevation = elevation * (1.0 - influence * 0.42) + target * (influence * 0.42)
    height = max(sea + 1, min(190, round(elevation)))

    if coast > 0.88 or height <= sea + 3 or (region_id == "fishing_coast" and influence > 0.15):
        biome = BIOMES["beach"]
    elif region_id == "mountain_village" or height >= sea + 34:
        biome = BIOMES["mountain"]
    elif region_id == "mining_village" or height >= sea + 18:
        biome = BIOMES["hills"]
    elif noise(x, z, 95.0, 83) > 0.05:
        biome = BIOMES["forest"]
    else:
        biome = BIOMES["plains"]
    return height, biome


def generate(layout: dict, output: Path, preview: Path | None = None) -> dict:
    target = layout["target"]
    width, length = int(target["width_blocks"]), int(target["length_blocks"])
    if width != 2048 or length != 2048:
        raise ValueError("A primeira versão do gerador exige layout 2048x2048.")
    origin = target["origin"]
    ox, oz = int(origin["x"]), int(origin["z"])
    sea = int(target["sea_level"])
    regions = [r for r in layout["regions"] if r["id"] in
               {"fishing_coast", "mining_village", "mountain_village"}]

    output.parent.mkdir(parents=True, exist_ok=True)
    counts = [0] * len(BIOMES)
    min_y, max_y = 32767, -32768
    with output.open("wb") as stream:
        stream.write(HEADER.pack(MAGIC, width, length, ox, oz, sea))
        for z_index in range(length):
            z = oz - length // 2 + z_index
            for x_index in range(width):
                x = ox - width // 2 + x_index
                height, biome = sample_column(x, z, width, length, sea, regions)
                stream.write(SAMPLE.pack(height, biome))
                counts[biome] += 1
                min_y, max_y = min(min_y, height), max(max_y, height)

    if preview:
        scale = 4
        pwidth, pheight = width // scale, length // scale
        pixels = bytearray()
        with output.open("rb") as stream:
            stream.seek(HEADER.size)
            for py in range(pheight):
                row = bytearray()
                for px in range(pwidth):
                    stream.seek(HEADER.size + ((py * scale) * width + px * scale) * SAMPLE.size)
                    height, biome = SAMPLE.unpack(stream.read(SAMPLE.size))
                    # Preview PGM: ocean dark, coast mid, highlands bright.
                    value = 20 if biome == 0 else 95 if biome == 1 else min(245, 105 + max(0, height - sea) * 3)
                    row.append(value)
                pixels.extend(row)
        preview.parent.mkdir(parents=True, exist_ok=True)
        preview.write_bytes(f"P5\n{pwidth} {pheight}\n255\n".encode("ascii") + pixels)

    return {
        "width": width, "length": length, "sea_level": sea,
        "height_min": min_y, "height_max": max_y,
        "biome_counts": {name: counts[idx] for name, idx in BIOMES.items()},
        "binary_bytes": output.stat().st_size,
        "preview": str(preview) if preview else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", type=Path, default=LAYOUT)
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "ilha-viva.ivterrain")
    parser.add_argument("--preview", type=Path, default=ROOT / "dist" / "ilha-viva-heightmap.pgm")
    args = parser.parse_args()
    result = generate(json.loads(args.layout.read_text(encoding="utf-8")), args.output, args.preview)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
