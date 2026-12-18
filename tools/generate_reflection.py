#!/usr/bin/env python3
"""Generate O Reflexo: original boss entity, geometry, texture and combat behavior."""
from pathlib import Path
import json, struct, zlib

ROOT = Path(__file__).resolve().parents[1]


def chunk(kind, data):
    payload = kind + data
    return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload) & 0xffffffff)


def png(path):
    width = height = 64
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            if y >= 36 and x < 64:
                # Atlas reservado à espada: aço negro, fio violeta e detalhes escuros.
                if x in (2, 3) and 38 <= y <= 59:
                    color = (150, 91, 210, 255) if y % 4 else (220, 190, 255, 255)
                elif x in (0, 7) or y in (36, 63):
                    color = (82, 54, 112, 255)
                elif (x + y) % 9 == 0:
                    color = (49, 37, 66, 255)
                else:
                    color = (9, 9, 16, 255)
            else:
                edge = (x + y) % 11 == 0
                if 25 < x < 39 and 15 < y < 24:
                    color = (220, 205, 255, 255) if edge else (22, 13, 34, 255)
                elif edge:
                    color = (117, 75, 160, 255)
                else:
                    color = (31 + (x * 3 + y) % 17, 22 + (y * 2) % 13, 43 + (x + y) % 19, 255)
            raw.extend(color)
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def write(root, path, data):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def generate(root=ROOT):
    root = Path(root)
    behavior = {
        "format_version": "1.21.0",
        "minecraft:entity": {
            "description": {
                "identifier": "ilha:o_reflexo",
                "is_spawnable": False,
                "is_summonable": True,
                "is_experimental": False
            },
            "components": {
                "minecraft:type_family": {"family": ["ilha_boss", "monster", "mob"]},
                "minecraft:health": {"value": 180, "max": 180},
                "minecraft:collision_box": {"width": 0.8, "height": 2.6},
                "minecraft:movement": {"value": 0.28},
                "minecraft:navigation.walk": {"can_path_over_water": True, "avoid_water": False},
                "minecraft:movement.basic": {},
                "minecraft:jump.static": {},
                "minecraft:physics": {},
                "minecraft:attack": {"damage": 8},
                "minecraft:teleport": {
                    "random_teleports": True,
                    "min_random_teleport_time": 8,
                    "max_random_teleport_time": 24,
                    "random_teleport_cube": [20, 12, 20],
                    "target_distance": 12,
                    "target_teleport_chance": 0.06,
                    "light_teleport_chance": 0.02,
                    "dark_teleport_chance": 0.04,
                    "teleports_on_projectile_hit": True,
                    "on_teleport_sound": "teleport"
                },
                "minecraft:behavior.float": {"priority": 0},
                "minecraft:behavior.nearest_attackable_target": {
                    "priority": 1,
                    "within_radius": 32,
                    "must_see": True,
                    "entity_types": [{
                        "filters": {"test": "is_family", "subject": "other", "value": "player"},
                        "max_dist": 32
                    }]
                },
                "minecraft:behavior.melee_attack": {
                    "priority": 2,
                    "speed_multiplier": 1.15,
                    "track_target": True
                },
                "minecraft:behavior.ranged_attack": {
                    "priority": 3,
                    "attack_interval_min": 6.0,
                    "attack_interval_max": 8.0,
                    "attack_radius": 18.0
                },
                "minecraft:shooter": {"def": "minecraft:dragon_fireball"},
                "minecraft:behavior.random_stroll": {"priority": 7, "speed_multiplier": 0.7},
                "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 24},
                "minecraft:knockback_resistance": {"value": 0.8},
                "minecraft:follow_range": {"value": 40},
                "minecraft:damage_sensor": {"triggers": [{"cause": "fall", "deals_damage": False}]}
            }
        }
    }
    geo = {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": "geometry.ilha.o_reflexo",
                "texture_width": 64,
                "texture_height": 64,
                "visible_bounds_width": 3.0,
                "visible_bounds_height": 3.8,
                "visible_bounds_offset": [0, 1.2, 0]
            },
            "bones": [
                {"name": "body", "pivot": [0, 12, 0], "cubes": [
                    {"origin": [-4, 4, -2], "size": [8, 13, 4], "uv": [0, 0]}
                ]},
                {"name": "head", "parent": "body", "pivot": [0, 17, 0], "cubes": [
                    {"origin": [-4, 17, -2], "size": [8, 8, 4], "uv": [0, 20]}
                ]},
                {"name": "left_arm", "parent": "body", "pivot": [5, 15, 0], "cubes": [
                    {"origin": [5, 6, -2], "size": [3, 10, 4], "uv": [24, 0]}
                ]},
                {"name": "right_arm", "parent": "body", "pivot": [-5, 15, 0], "cubes": [
                    {"origin": [-8, 6, -2], "size": [3, 10, 4], "uv": [24, 0]}
                ]},
                {
                    "name": "black_sword",
                    "parent": "right_arm",
                    "pivot": [-6, 7, 0],
                    "cubes": [
                        {"origin": [-7.5, -17, -1], "size": [3, 22, 2], "uv": [0, 36]},
                        {"origin": [-7, -20, -0.75], "size": [2, 3, 1.5], "uv": [8, 36]},
                        {"origin": [-10, 5, -2], "size": [8, 2, 4], "uv": [16, 36]},
                        {"origin": [-7, 7, -1], "size": [2, 5, 2], "uv": [40, 36]},
                        {"origin": [-8, 12, -2], "size": [4, 2, 4], "uv": [48, 36]}
                    ]
                },
                {"name": "left_leg", "parent": "body", "pivot": [-2, 5, 0], "cubes": [
                    {"origin": [-4, -5, -2], "size": [4, 10, 4], "uv": [40, 0]}
                ]},
                {"name": "right_leg", "parent": "body", "pivot": [2, 5, 0], "cubes": [
                    {"origin": [0, -5, -2], "size": [4, 10, 4], "uv": [40, 0]}
                ]}
            ]
        }]
    }
    client = {
        "format_version": "1.10.0",
        "minecraft:client_entity": {
            "description": {
                "identifier": "ilha:o_reflexo",
                "materials": {"default": "entity_alphatest"},
                "textures": {"default": "textures/entity/o_reflexo"},
                "geometry": {"default": "geometry.ilha.o_reflexo"},
                "render_controllers": ["controller.render.default"],
                "spawn_egg": {"base_color": "#21172F", "overlay_color": "#A77AD5"}
            }
        }
    }
    write(root, "BP/entities/o_reflexo.json", behavior)
    write(root, "RP/entity/o_reflexo.entity.json", client)
    write(root, "RP/models/entity/o_reflexo.geo.json", geo)
    png(root / "RP/textures/entity/o_reflexo.png")
    dialogue_name = "entity.ilha:o_reflexo.name=O Reflexo\n"
    for filename in ("pt_BR.lang", "en_US.lang"):
        target = root / "RP/texts" / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        previous = target.read_text(encoding="utf-8") if target.exists() else ""
        if "entity.ilha:o_reflexo.name=" not in previous:
            target.write_text(previous.rstrip() + "\n" + dialogue_name, encoding="utf-8")
    return 4


if __name__ == "__main__":
    print(f"Chefe O Reflexo gerado: {generate()} assets.")
