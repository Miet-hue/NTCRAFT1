"""Deterministic fantasy landmarks for the Ilha Viva Overworld."""
from __future__ import annotations

from collections import defaultdict
import math


def _world_to_index(x: int, z: int, width: int, length: int,
                    origin_x: int, origin_z: int) -> tuple[int, int]:
    return x - (origin_x - width // 2), z - (origin_z - length // 2)


def _protected(x: int, z: int, regions: list[dict], margin: float = 1.2) -> bool:
    return any(
        (x - int(region["center"]["x"])) ** 2 + (z - int(region["center"]["z"])) ** 2
        < (float(region["radius_blocks"]) * margin) ** 2
        for region in regions
    )


def _find_biome_anchor(heights, biomes, *, target: tuple[int, int],
                       accepted: tuple[int, ...], min_y: int,
                       width: int, length: int, origin_x: int, origin_z: int,
                       regions: list[dict], used: list[tuple[int, int]],
                       max_distance: float = 620.0) -> tuple[int, int, int] | None:
    """Find a deterministic, suitable land cell near a design target."""
    best = None
    best_score = float("inf")
    target_x, target_z = target
    for iz in range(4, length - 4, 4):
        for ix in range(4, width - 4, 4):
            if int(biomes[iz, ix]) not in accepted:
                continue
            y = int(heights[iz, ix])
            if y < min_y:
                continue
            x = origin_x - width // 2 + ix
            z = origin_z - length // 2 + iz
            if _protected(x, z, regions):
                continue
            if any((x - ux) ** 2 + (z - uz) ** 2 < 150 ** 2 for ux, uz in used):
                continue
            distance = math.hypot(x - target_x, z - target_z)
            if distance > max_distance:
                continue
            score = distance - min(24, max(0, y - min_y)) * 0.35
            if score < best_score:
                best_score, best = score, (x, z, y)
    if best:
        used.append((best[0], best[1]))
    return best


def _put(chunks: dict, x: int, y: int, z: int, block: str) -> None:
    chunks[(x // 16, z // 16)].append((x, y, z, block))


def plan_nature_landmark_blocks(heights, biomes, origin_x: int, origin_z: int,
                                regions: list[dict], sea_level: int) -> dict:
    """Create the Lantern Grove, Veil Waterfall, Breeze Garden, lookout and river bridge."""
    length, width = heights.shape
    chunks: dict[tuple[int, int], list[tuple[int, int, int, str]]] = defaultdict(list)
    used: list[tuple[int, int]] = []
    landmarks = {}

    # 2. Bosque das Lanternas: a small, illuminated forest clearing.
    grove = _find_biome_anchor(
        heights, biomes, target=(0, 0), accepted=(3,), min_y=sea_level + 5,
        width=width, length=length, origin_x=origin_x, origin_z=origin_z,
        regions=regions, used=used,
    )
    if grove:
        gx, gz, gy = grove
        landmarks["bosque_das_lanternas"] = grove
        for dx, dz in ((-7, 0), (-5, -5), (0, -7), (5, -5),
                       (7, 0), (5, 5), (0, 7), (-5, 5)):
            ix, iz = _world_to_index(gx + dx, gz + dz, width, length, origin_x, origin_z)
            ground = int(heights[iz, ix]) if 0 <= ix < width and 0 <= iz < length else gy
            _put(chunks, gx + dx, ground + 1, gz + dz, "oak_fence")
            _put(chunks, gx + dx, ground + 2, gz + dz, "lantern")
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if abs(dx) == 2 or abs(dz) == 2:
                    _put(chunks, gx + dx, gy + 1, gz + dz, "mossy_cobblestone")
        _put(chunks, gx, gy + 1, gz, "glowstone")
        for dx, dz in ((-3, 0), (3, 0), (0, -3), (0, 3)):
            _put(chunks, gx + dx, gy + 1, gz + dz, "mossy_cobblestone")

    # 3. Cachoeira do Véu: a framed cascade on a mountain slope.
    waterfall = _find_biome_anchor(
        heights, biomes, target=(520, -820), accepted=(5,), min_y=sea_level + 24,
        width=width, length=length, origin_x=origin_x, origin_z=origin_z,
        regions=regions, used=used,
    )
    if waterfall:
        wx, wz, top_y = waterfall
        # Pick the downhill direction with the lowest terrain sample eight blocks away.
        directions = ((1, 0), (-1, 0), (0, 1), (0, -1))
        downhill = None
        for dx, dz in directions:
            ix, iz = _world_to_index(wx + dx * 8, wz + dz * 8, width, length, origin_x, origin_z)
            if 0 <= ix < width and 0 <= iz < length:
                low_y = int(heights[iz, ix])
                if low_y <= top_y - 3 and (downhill is None or low_y < downhill[0]):
                    downhill = (low_y, dx, dz)
        if downhill:
            low_y, dx, dz = downhill
            landmarks["cachoeira_do_veu"] = waterfall
            fall_x, fall_z = wx + dx * 8, wz + dz * 8
            # Build the cascade in the open air above the lower landing, not
            # inside the solid mountain column at the upper source.
            for side in (-2, -1, 1, 2):
                for y in range(low_y + 1, top_y + 2):
                    _put(chunks, fall_x + dz * side, y, fall_z + dx * side, "stone")
            for y in range(low_y + 1, top_y + 2):
                _put(chunks, fall_x, y, fall_z, "water")
            for side in (-3, 3):
                _put(chunks, fall_x + dz * side, top_y + 1, fall_z + dx * side, "mossy_cobblestone")
            for offset in range(1, 5):
                _put(chunks, fall_x - dz * offset, low_y + 1, fall_z - dx * offset, "mossy_cobblestone")

    # 5. Jardim das Brisas: patterned flower beds and a short stone path.
    garden = _find_biome_anchor(
        heights, biomes, target=(650, 360), accepted=(2,), min_y=sea_level + 4,
        width=width, length=length, origin_x=origin_x, origin_z=origin_z,
        regions=regions, used=used,
    )
    if garden:
        bx, bz, by = garden
        landmarks["jardim_das_brisas"] = garden
        flowers = ("dandelion", "poppy", "cornflower", "oxeye_daisy")
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                ix, iz = _world_to_index(bx + dx, bz + dz, width, length, origin_x, origin_z)
                if not (0 <= ix < width and 0 <= iz < length):
                    continue
                ground = int(heights[iz, ix])
                if abs(ground - by) > 3:
                    continue
                if dx == 0 or dz == 0:
                    _put(chunks, bx + dx, ground + 1, bz + dz, "stone_bricks")
                elif (dx * dx + dz * dz) <= 25 and (dx + dz) % 2 == 0:
                    flower = flowers[(abs(dx * 3 + dz * 5)) % len(flowers)]
                    _put(chunks, bx + dx, ground + 1, bz + dz, flower)
        for dx, dz in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
            _put(chunks, bx + dx, by + 1, bz + dz, "oak_leaves")
            _put(chunks, bx + dx, by + 2, bz + dz, "lantern")

    # 6. Elevated lookout on a mountain shoulder, with safe rails and lanterns.
    lookout = _find_biome_anchor(
        heights, biomes, target=(-700, -180), accepted=(4, 5), min_y=sea_level + 22,
        width=width, length=length, origin_x=origin_x, origin_z=origin_z,
        regions=regions, used=used,
    )
    if lookout:
        lx, lz, ly = lookout
        landmarks["mirante"] = lookout
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                _put(chunks, lx + dx, ly + 1, lz + dz, "stone_bricks")
                if abs(dx) == 4 or abs(dz) == 4:
                    if (dx, dz) not in ((-4, 0), (4, 0), (0, -4), (0, 4)):
                        _put(chunks, lx + dx, ly + 2, lz + dz, "stone_bricks")
        for dx, dz in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
            _put(chunks, lx + dx, ly + 2, lz + dz, "lantern")

    # 6. Natural bridge over a narrow section of the inland lake/river channel.
    # Search for a short water run with solid, elevated banks on both sides.
    best_bridge = None
    target_x, target_z = 120, -80
    for axis in ("x", "z"):
        for fixed in range(8, length - 8, 2):
            cursor = 8
            while cursor < width - 8:
                iz, ix = (fixed, cursor) if axis == "x" else (cursor, fixed)
                if int(biomes[iz, ix]) != 6:
                    cursor += 1
                    continue
                start = cursor
                while cursor < width - 8:
                    iz2, ix2 = (fixed, cursor) if axis == "x" else (cursor, fixed)
                    if int(biomes[iz2, ix2]) != 6:
                        break
                    cursor += 1
                run = cursor - start
                if 3 <= run <= 34:
                    before = start - 1
                    after = cursor
                    iz_a, ix_a = (fixed, before) if axis == "x" else (before, fixed)
                    iz_b, ix_b = (fixed, after) if axis == "x" else (after, fixed)
                    if (int(heights[iz_a, ix_a]) > sea_level and
                            int(heights[iz_b, ix_b]) > sea_level):
                        wx = origin_x - width // 2 + (start + cursor - 1) // 2 if axis == "x" else origin_x - width // 2 + fixed
                        wz = origin_z - length // 2 + fixed if axis == "x" else origin_z - length // 2 + (start + cursor - 1) // 2
                        if _protected(wx, wz, regions):
                            continue
                        score = abs(wx - target_x) + abs(wz - target_z) + run * 0.4
                        if best_bridge is None or score < best_bridge[0]:
                            best_bridge = (score, axis, fixed, start, cursor, wx, wz, int(heights[iz_a, ix_a]), int(heights[iz_b, ix_b]))
                cursor += 1
    if best_bridge:
        _, axis, fixed, start, end, cx, cz, bank_a, bank_b = best_bridge
        landmarks["ponte_natural"] = (cx, cz, max(bank_a, bank_b))
        deck_y = max(bank_a, bank_b) + 1
        for position in range(start - 1, end + 1):
            for side in (-1, 0, 1):
                x, z = ((origin_x - width // 2 + position, origin_z - length // 2 + fixed + side)
                        if axis == "x" else
                        (origin_x - width // 2 + fixed + side, origin_z - length // 2 + position))
                _put(chunks, x, deck_y, z, "stone_bricks" if side == 0 else "mossy_cobblestone")
            if position in (start - 1, end):
                for side in (-1, 1):
                    x, z = ((origin_x - width // 2 + position, origin_z - length // 2 + fixed + side)
                            if axis == "x" else
                            (origin_x - width // 2 + fixed + side, origin_z - length // 2 + position))
                    _put(chunks, x, deck_y + 1, z, "oak_fence")
        mid = (start + end - 1) // 2
        for side in (-1, 1):
            x, z = ((origin_x - width // 2 + mid, origin_z - length // 2 + fixed + side)
                    if axis == "x" else
                    (origin_x - width // 2 + fixed + side, origin_z - length // 2 + mid))
            _put(chunks, x, deck_y + 1, z, "lantern")

    return {key: values for key, values in chunks.items()}, landmarks
