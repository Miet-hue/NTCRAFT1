#!/usr/bin/env python3
"""Build grayscale custom blocks and PNG textures for Ilha Viva's Dimensão Vértice."""
from pathlib import Path
import json
import random
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
SPECS = [
    ("cinza_pedra", "stone", "Pedra cinzenta", "Ashen Stone", (83, 139, "stone")),
    ("cinza_terra", "dirt", "Terra cinzenta", "Ashen Dirt", (67, 112, "dirt")),
    ("cinza_grama", "grass", "Grama cinzenta", "Ashen Grass", (91, 132, "moss")),
    ("cinza_areia", "sand", "Areia cinzenta", "Ashen Sand", (126, 164, "sand")),
    ("cinza_madeira", "planks", "Tábuas cinzentas", "Ashen Planks", (75, 132, "wood")),
    ("cinza_deepslate", "deepslate", "Ardósia profunda cinzenta", "Ashen Deepslate", (39, 83, "stone")),
    ("cinza_tuff", "tuff", "Tufo cinzento", "Ashen Tuff", (91, 145, "tuff")),
    ("cinza_basalt", "basalt", "Basalto cinzento", "Ashen Basalt", (48, 99, "basalt")),
    ("cinza_cascalho", "gravel", "Cascalho cinzento", "Ashen Gravel", (82, 145, "gravel")),
    ("cinza_tijolos_deepslate", "bricks", "Tijolos de ardósia cinzentos", "Ashen Deepslate Bricks", (48, 91, "bricks")),
    ("cinza_tronco", "log", "Tronco cinzento", "Ashen Log", (78, 137, "log")),
    ("cinza_pedregulho", "cobble", "Pedregulho cinzento", "Ashen Cobblestone", (70, 132, "cobble")),
    ("cinza_tijolos_pedra", "stone_bricks", "Tijolos de pedra cinzentos", "Ashen Stone Bricks", (91, 143, "bricks")),
    ("cinza_pedra_musgosa", "mossy", "Pedra musgosa cinzenta", "Ashen Mossy Stone", (76, 127, "mossy")),
    ("cinza_folhas", "leaves", "Folhas cinzentas", "Ashen Leaves", (65, 119, "leaves")),
    ("cinza_argila", "clay", "Argila cinzenta", "Ashen Clay", (103, 151, "clay")),
    ("cinza_neve", "snow", "Neve cinzenta", "Ashen Snow", (153, 193, "snow")),
]
PALETTES = {spec[0]: spec[4] for spec in SPECS}
PALETTES.update({
    "cinza_grama_topo": (91, 132, "moss"),
    "cinza_grama_lateral": (72, 119, "grass_side"),
    "cinza_tronco_topo": (101, 151, "log_top"),
})

def chunk(kind, data):
    payload = kind + data
    return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload) & 0xffffffff)

def pixels(name, low, high, pattern):
    rng = random.Random("ilha-viva:" + name)
    result = []
    for y in range(16):
        for x in range(16):
            value = rng.randint(low, high)
            if pattern == "bricks" and (y in (0, 7, 8, 15) or (y < 8 and x in (0, 8)) or (y >= 8 and x in (4, 12))):
                value = max(24, low - 12)
            elif pattern == "wood":
                if y in (3, 4, 11, 12): value = min(185, value + 13)
                if x in (2, 13): value = max(25, value - 12)
            elif pattern == "log":
                if x in (2, 3, 12, 13): value = max(24, value - 20)
                if x in (7, 8): value = min(185, value + 9)
            elif pattern == "log_top":
                if (x - 7.5) ** 2 + (y - 7.5) ** 2 > 45: value = max(24, value - 18)
                elif (x + y) % 5 == 0: value = min(185, value + 12)
            elif pattern == "grass_side":
                if y < 3: value = min(180, value + 23)
                elif y == 3 and x % 3 == 0: value = min(180, value + 12)
            elif pattern == "moss" and (x * 3 + y * 5) % 11 == 0:
                value = min(180, value + 15)
            elif pattern == "mossy":
                if (x * 7 + y * 3) % 9 < 3: value = min(180, value + 20)
                if (x + y) % 13 == 0: value = max(22, value - 22)
            elif pattern == "cobble":
                if x in (0, 7, 8, 15) or y in (0, 7, 8, 15): value = max(25, value - 18)
            elif pattern == "gravel" and rng.random() < 0.18:
                value = max(20, value - 22)
            elif pattern == "sand" and rng.random() < 0.12:
                value = min(190, value + 12)
            elif pattern == "basalt" and (x in (4, 11) or (x + y) % 13 == 0):
                value = max(18, value - 18)
            elif pattern == "tuff" and rng.random() < 0.14:
                value = min(185, value + 17)
            elif pattern == "dirt" and rng.random() < 0.1:
                value = max(20, value - 18)
            elif pattern == "stone" and (x + 2 * y) % 17 == 0:
                value = max(20, value - 20)
            elif pattern == "leaves":
                if (x * 5 + y * 7) % 6 < 2: value = max(22, value - 24)
                elif (x * 3 + y * 2) % 7 == 0: value = min(185, value + 19)
            elif pattern == "clay" and (x * 2 + y * 3) % 19 == 0:
                value = max(35, value - 12)
            elif pattern == "snow" and (x + y) % 8 == 0:
                value = min(215, value + 10)
            result.append((value, value, value, 255))
    return result

def write_png(path, data):
    raw = b"".join(
        b"\x00" + bytes(channel for pixel in data[y * 16:(y + 1) * 16] for channel in pixel)
        for y in range(16)
    )
    ihdr = struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)

def generate_pack(root=ROOT):
    root = Path(root)
    blocks_dir = root / "BP" / "blocks"
    textures_dir = root / "RP" / "textures" / "blocks"
    texts_dir = root / "RP" / "texts"
    blocks_dir.mkdir(parents=True, exist_ok=True)
    textures_dir.mkdir(parents=True, exist_ok=True)
    texts_dir.mkdir(parents=True, exist_ok=True)

    texture_data = {}
    for block_id, _, _, _, _ in SPECS:
        if block_id != "cinza_grama":
            texture_data[block_id] = {"textures": "textures/blocks/" + block_id}
    for name in ("cinza_grama_topo", "cinza_grama_lateral", "cinza_tronco_topo"):
        texture_data[name] = {"textures": "textures/blocks/" + name}

    for block_id, _, _, _, _ in SPECS:
        if block_id == "cinza_grama":
            materials = {
                "up": {"texture": "cinza_grama_topo", "render_method": "opaque"},
                "down": {"texture": "cinza_terra", "render_method": "opaque"},
                "north": {"texture": "cinza_grama_lateral", "render_method": "opaque"},
                "south": {"texture": "cinza_grama_lateral", "render_method": "opaque"},
                "east": {"texture": "cinza_grama_lateral", "render_method": "opaque"},
                "west": {"texture": "cinza_grama_lateral", "render_method": "opaque"},
            }
        elif block_id == "cinza_tronco":
            materials = {
                "up": {"texture": "cinza_tronco_topo", "render_method": "opaque"},
                "down": {"texture": "cinza_tronco_topo", "render_method": "opaque"},
                "north": {"texture": "cinza_tronco", "render_method": "opaque"},
                "south": {"texture": "cinza_tronco", "render_method": "opaque"},
                "east": {"texture": "cinza_tronco", "render_method": "opaque"},
                "west": {"texture": "cinza_tronco", "render_method": "opaque"},
            }
        else:
            materials = {"*": {"texture": block_id, "render_method": "opaque"}}
        definition = {
            "format_version": "1.21.0",
            "minecraft:block": {
                "description": {"identifier": "ilha:" + block_id},
                "components": {
                    "minecraft:geometry": "minecraft:geometry.full_block",
                    "minecraft:material_instances": materials,
                    "minecraft:destructible_by_mining": {"seconds_to_destroy": 1.5},
                    "minecraft:destructible_by_explosion": {"explosion_resistance": 6},
                },
            },
        }
        (blocks_dir / (block_id + ".json")).write_text(json.dumps(definition, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    atlas = {
        "resource_pack_name": "ilha_viva",
        "texture_name": "atlas.terrain",
        "padding": 8,
        "num_mip_levels": 4,
        "texture_data": texture_data,
    }
    (root / "RP" / "textures" / "terrain_texture.json").write_text(json.dumps(atlas, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (texts_dir / "languages.json").write_text(json.dumps(["en_US", "pt_BR"], indent=2) + "\n", encoding="utf-8")
    (texts_dir / "pt_BR.lang").write_text(
        "".join(f"tile.ilha:{block_id}.name={pt}\n" for block_id, _, pt, _, _ in SPECS), encoding="utf-8")
    (texts_dir / "en_US.lang").write_text(
        "".join(f"tile.ilha:{block_id}.name={en}\n" for block_id, _, _, en, _ in SPECS), encoding="utf-8")

    for name, (low, high, pattern) in PALETTES.items():
        write_png(textures_dir / (name + ".png"), pixels(name, low, high, pattern))
    return len(SPECS), len(PALETTES)

if __name__ == "__main__":
    blocks, textures = generate_pack()
    print(f"{blocks} blocos personalizados e {textures} texturas monocromáticas gerados.")
