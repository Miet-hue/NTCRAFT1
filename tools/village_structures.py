"""Deterministic block-level village structures for Ilha Viva."""
from __future__ import annotations

from collections import defaultdict

# All dimensions are in blocks. The anchor is the floor level at each village center.
def plan_village_blocks(regions: list[dict]) -> dict[tuple[int, int], list[tuple[int, int, int, str]]]:
    """Return block placements grouped by chunk (chunk_x, chunk_z)."""
    placements: dict[tuple[int, int], list[tuple[int, int, int, str]]] = defaultdict(list)

    def put(x: int, y: int, z: int, block: str) -> None:
        placements[(x // 16, z // 16)].append((x, y, z, block))

    def box(x: int, y: int, z: int, sx: int, sy: int, sz: int, block: str) -> None:
        for dx in range(sx):
            for dy in range(sy):
                for dz in range(sz):
                    put(x + dx, y + dy, z + dz, block)

    def house(cx: int, cz: int, y: int, width: int, depth: int,
              wall: str, roof: str, trim: str = "oak_log") -> None:
        x, z = cx - width // 2, cz - depth // 2
        box(x, y, z, width, 1, depth, "oak_planks")
        for yy in range(1, 4):
            for dx in range(width):
                for dz in range(depth):
                    if dx in (0, width - 1) or dz in (0, depth - 1):
                        block = wall
                        if yy == 2 and ((dx == width // 2 and dz in (0, depth - 1)) or
                                        (dz == depth // 2 and dx in (0, width - 1))):
                            block = "glass"
                        if yy == 1 and dx == width // 2 and dz == 0:
                            block = "air"
                        put(x + dx, y + yy, z + dz, block)
        for dx in range(width):
            put(x + dx, y + 4, z, trim)
            put(x + dx, y + 4, z + depth - 1, trim)
        for dz in range(depth):
            put(x, y + 4, z + dz, trim)
            put(x + width - 1, y + 4, z + dz, trim)
        # Low, stepped roof with a ridge; deliberately compact for Bedrock performance.
        box(x, y + 5, z, width, 1, depth, roof)
        if width >= 7 and depth >= 7:
            for dx in range(1, width - 1):
                put(x + dx, y + 6, z + depth // 2, roof)

    def hall(cx: int, cz: int, y: int, width: int, depth: int,
             wall: str, roof: str) -> None:
        house(cx, cz, y, width, depth, wall, roof, "stone_bricks")
        # Public building porch and signpost.
        for dx in (-2, -1, 0, 1, 2):
            put(cx + dx, y + 1, cz + depth // 2 + 1, "oak_fence")

    for region in regions:
        rid = region["id"]
        cx, cz = int(region["center"]["x"]), int(region["center"]["z"])
        y = int(region["anchor_y"])
        if rid == "fishing_coast":
            # Four homes, fish market, lighthouse, and a 25-block pier.
            for ox, oz in [(-17, -10), (-7, -15), (8, -13), (17, -5)]:
                house(cx + ox, cz + oz, y, 7, 7, "oak_planks", "spruce_planks")
            hall(cx - 1, cz + 7, y, 11, 9, "oak_planks", "spruce_planks")
            # Fish-market counter and stalls.
            for dx in (-3, 0, 3):
                box(cx - 1 + dx, y + 1, cz + 8, 2, 1, 1, "barrel")
            # Lighthouse: stone base, tapered upper lantern room and beacon cap.
            box(cx + 27, y, cz - 9, 7, 2, 7, "stone_bricks")
            for yy in range(2, 15):
                box(cx + 28, y + yy, cz - 8, 5, 1, 5, "stone_bricks")
            box(cx + 28, y + 12, cz - 8, 5, 2, 5, "glass")
            box(cx + 27, y + 14, cz - 9, 7, 1, 7, "oak_planks")
            box(cx + 29, y + 15, cz - 7, 3, 1, 3, "lantern")
            # Piers extend toward the coast (positive Z), with side rails and posts.
            for dz in range(0, 26):
                for dx in (-1, 0, 1):
                    put(cx - 4 + dx, y - 1, cz + 18 + dz, "oak_planks")
                if dz % 4 == 0:
                    for dx in (-2, 2):
                        put(cx - 4 + dx, y, cz + 18 + dz, "oak_fence")
        elif rid == "mining_village":
            for ox, oz in [(-16, -10), (-7, -17), (9, -14), (17, -4)]:
                house(cx + ox, cz + oz, y, 7, 7, "cobblestone", "oak_planks")
            hall(cx - 2, cz + 7, y, 11, 9, "stone_bricks", "oak_planks")
            # Ore depot racks and smeltery chimney.
            for dx in (-3, 0, 3):
                box(cx - 2 + dx, y + 1, cz + 8, 2, 2, 1, "barrel")
            hall(cx + 20, cz + 4, y, 9, 9, "stone_bricks", "stone_bricks")
            box(cx + 22, y + 6, cz + 1, 3, 8, 3, "stone_bricks")
            box(cx + 23, y + 14, cz + 2, 1, 1, 1, "campfire")
            # Mina convencional permanece na vila para mineração no Overworld.
            box(cx - 26, y, cz + 8, 9, 1, 7, "cobblestone")
            for yy in range(1, 5):
                for dx in (0, 8):
                    put(cx - 26 + dx, y + yy, cz + 8, "oak_log")
                    put(cx - 26 + dx, y + yy, cz + 14, "oak_log")
            for dx in range(1, 8):
                put(cx - 26 + dx, y + 5, cz + 8, "oak_log")
            # Portal físico separado da mina. O centro é visual; a transição é automática.
            portal_x, portal_z = cx - 40, cz + 8
            box(portal_x - 2, y, portal_z, 5, 1, 1, "polished_blackstone")
            for yy in range(1, 6):
                put(portal_x - 2, y + yy, portal_z, "crying_obsidian")
                put(portal_x + 2, y + yy, portal_z, "crying_obsidian")
            for dx in range(-2, 3):
                put(portal_x + dx, y + 6, portal_z, "crying_obsidian")
            for dx in range(-1, 2):
                for yy in range(1, 5):
                    put(portal_x + dx, y + yy, portal_z, "purple_stained_glass")
            put(portal_x, y + 1, portal_z, "amethyst_block")
            for dx in (-3, 3):
                put(portal_x + dx, y + 1, portal_z, "amethyst_block")
                put(portal_x + dx, y + 2, portal_z, "glowstone")
            put(portal_x, y + 7, portal_z, "amethyst_block")
        elif rid == "mountain_village":
            for ox, oz in [(-17, -12), (-7, -18), (9, -14), (18, -4)]:
                house(cx + ox, cz + oz, y, 7, 7, "stone_bricks", "stone_bricks")
            # Guard post.
            hall(cx - 2, cz + 8, y, 9, 8, "cobblestone", "stone_bricks")
            # Observatory tower and open viewing deck.
            box(cx + 22, y, cz - 8, 9, 1, 9, "stone_bricks")
            box(cx + 24, y + 1, cz - 6, 5, 10, 5, "stone_bricks")
            box(cx + 23, y + 11, cz - 7, 7, 1, 7, "oak_planks")
            for dx in range(7):
                put(cx + 23 + dx, y + 12, cz - 7, "oak_fence")
                put(cx + 23 + dx, y + 12, cz - 1, "oak_fence")

    # Remove explicit air placements from output; empty doorway/gate cells remain open.
    return {key: [p for p in values if p[3] != "air"] for key, values in placements.items()}
