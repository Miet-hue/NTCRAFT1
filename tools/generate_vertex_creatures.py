#!/usr/bin/env python3
"""Gera porco, lobo e esqueleto hostis da Dimensão Vértice e o osso de domesticação."""
from pathlib import Path
import json, struct, zlib

ROOT = Path(__file__).resolve().parents[1]
CREATURES = {
    "porco_vertice": {
        "name": "Porco Cinzento", "health": 24, "damage": 4, "speed": 0.23,
        "sound": {"ambient":"mob.pig.say","hurt":"mob.pig.say","death":"mob.pig.death","step":"mob.pig.step"},
        "shape": "pig"
    },
    "lobo_vertice": {
        "name": "Lobo Cinzento", "health": 30, "damage": 5, "speed": 0.28,
        "sound": {"ambient":"mob.wolf.growl","hurt":"mob.wolf.hurt","death":"mob.wolf.death","step":"mob.wolf.step"},
        "shape": "wolf"
    },
    "esqueleto_vertice": {
        "name": "Esqueleto Vértice", "health": 26, "damage": 5, "speed": 0.22,
        "sound": {"ambient":"mob.skeleton.say","hurt":"mob.skeleton.hurt","death":"mob.skeleton.death","step":"mob.skeleton.step"},
        "shape": "skeleton"
    }
}

def chunk(kind, data):
    payload = kind + data
    return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload) & 0xffffffff)

def write_png(path, palette, shape):
    width = height = 64
    pixels = bytearray()
    for y in range(height):
        pixels.append(0)
        for x in range(width):
            noise = ((x * 7 + y * 11) % 13) - 6
            if shape == "pig":
                base = 174 if 10 < y < 52 else 128
                if 24 < x < 40 and 22 < y < 38: base = 105
                if (x in (20, 43) and 18 < y < 26): base = 45
            elif shape == "wolf":
                base = 155 if y < 42 else 110
                if 22 < x < 42 and 24 < y < 44: base = 205
                if (x in (23, 40) and 20 < y < 28): base = 38
            else:
                base = 195 if (x + y) % 7 else 110
                if 19 < x < 46 and (y < 14 or 48 < y < 58): base = 215
                if (x in (23, 40) and 20 < y < 29): base = 45
            value = max(24, min(230, base + noise))
            pixels.extend((value, value, value, 255))
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(bytes(pixels), 9)) + chunk(b"IEND", b""))

def write_json(root, path, data):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def geometry(identifier, shape):
    bones = []
    if shape == "pig":
        bones = [
            {"name":"body","pivot":[0,10,0],"cubes":[{"origin":[-5,7,-7],"size":[10,7,14],"uv":[0,0]}]},
            {"name":"head","parent":"body","pivot":[0,13,-6],"cubes":[{"origin":[-4,10,-11],"size":[8,7,6],"uv":[0,24]},{"origin":[-2,11,-13],"size":[4,3,2],"uv":[32,24]}]},
            {"name":"leg_front_left","parent":"body","pivot":[-3,8,-5],"cubes":[{"origin":[-4,2,-6],"size":[2,6,2],"uv":[32,0]}]},
            {"name":"leg_front_right","parent":"body","pivot":[3,8,-5],"cubes":[{"origin":[2,2,-6],"size":[2,6,2],"uv":[32,0]}]},
            {"name":"leg_back_left","parent":"body","pivot":[-3,8,5],"cubes":[{"origin":[-4,2,4],"size":[2,6,2],"uv":[32,0]}]},
            {"name":"leg_back_right","parent":"body","pivot":[3,8,5],"cubes":[{"origin":[2,2,4],"size":[2,6,2],"uv":[32,0]}]}
        ]
    elif shape == "wolf":
        bones = [
            {"name":"body","pivot":[0,10,0],"cubes":[{"origin":[-3,7,-7],"size":[6,6,14],"uv":[0,0]}]},
            {"name":"head","parent":"body","pivot":[0,13,-6],"cubes":[{"origin":[-3,11,-11],"size":[6,6,5],"uv":[0,20]},{"origin":[-1.5,11,-14],"size":[3,3,3],"uv":[24,20]},{"origin":[-3,16,-9],"size":[2,3,2],"uv":[40,20]},{"origin":[1,16,-9],"size":[2,3,2],"uv":[40,20]}]},
            {"name":"leg_front_left","parent":"body","pivot":[-2,8,-5],"cubes":[{"origin":[-3,1,-6],"size":[2,7,2],"uv":[0,40]}]},
            {"name":"leg_front_right","parent":"body","pivot":[2,8,-5],"cubes":[{"origin":[1,1,-6],"size":[2,7,2],"uv":[0,40]}]},
            {"name":"leg_back_left","parent":"body","pivot":[-2,8,5],"cubes":[{"origin":[-3,1,4],"size":[2,7,2],"uv":[0,40]}]},
            {"name":"leg_back_right","parent":"body","pivot":[2,8,5],"cubes":[{"origin":[1,1,4],"size":[2,7,2],"uv":[0,40]}]},
            {"name":"tail","parent":"body","pivot":[0,11,6],"cubes":[{"origin":[-1,9,6],"size":[2,3,5],"uv":[32,40]}]}
        ]
    else:
        bones = [
            {"name":"body","pivot":[0,12,0],"cubes":[{"origin":[-3,5,-2],"size":[6,12,4],"uv":[0,0]}]},
            {"name":"head","parent":"body","pivot":[0,18,0],"cubes":[{"origin":[-4,17,-2],"size":[8,8,4],"uv":[0,20]}]},
            {"name":"arm_left","parent":"body","pivot":[-4,16,0],"cubes":[{"origin":[-6,5,-1],"size":[2,11,2],"uv":[24,0]}]},
            {"name":"arm_right","parent":"body","pivot":[4,16,0],"cubes":[{"origin":[4,5,-1],"size":[2,11,2],"uv":[24,0]}]},
            {"name":"leg_front_left","parent":"body","pivot":[-2,5,0],"cubes":[{"origin":[-3,-5,-1],"size":[2,10,2],"uv":[40,0]}]},
            {"name":"leg_front_right","parent":"body","pivot":[2,5,0],"cubes":[{"origin":[1,-5,-1],"size":[2,10,2],"uv":[40,0]}]}
        ]
    return {"format_version":"1.12.0","minecraft:geometry":[{"description":{
        "identifier":"geometry.ilha."+identifier,"texture_width":64,"texture_height":64,
        "visible_bounds_width":2.2,"visible_bounds_height":2.4,"visible_bounds_offset":[0,1,0]
    },"bones":bones}]}

def behavior(identifier, spec):
    components = {
        "minecraft:type_family":{"family":["ilha_vertice_hostile","monster","mob"]},
        "minecraft:health":{"value":spec["health"],"max":spec["health"]},
        "minecraft:collision_box":{"width":0.8,"height":1.2 if spec["shape"] != "skeleton" else 1.9},
        "minecraft:movement":{"value":spec["speed"]},
        "minecraft:navigation.walk":{"can_path_over_water":False,"avoid_water":True},
        "minecraft:movement.basic":{},"minecraft:jump.static":{},"minecraft:physics":{},
        "minecraft:attack":{"damage":spec["damage"]},
        "minecraft:behavior.float":{"priority":0},
        "minecraft:behavior.nearest_attackable_target":{"priority":1,"within_radius":24,"must_see":True,
            "entity_types":[{"filters":{"test":"is_family","subject":"other","value":"player"},"max_dist":24}]},
        "minecraft:behavior.random_stroll":{"priority":6,"speed_multiplier":0.8},
        "minecraft:behavior.look_at_player":{"priority":7,"look_distance":16},
        "minecraft:follow_range":{"value":28}
    }
    if identifier == "esqueleto_vertice":
        components["minecraft:behavior.ranged_attack"]={"priority":2,"attack_interval_min":2.0,"attack_interval_max":3.0,"attack_radius":18.0}
        components["minecraft:shooter"]={"def":"minecraft:arrow"}
        components["minecraft:loot"]="loot_tables/entities/esqueleto_vertice.json"
    else:
        components["minecraft:behavior.melee_attack"]={"priority":2,"speed_multiplier":1.1,"track_target":True}
    groups = {}
    events = {}
    if identifier == "lobo_vertice":
        components.pop("minecraft:behavior.nearest_attackable_target")
        components.pop("minecraft:behavior.melee_attack")
        components["minecraft:tameable"]={"probability":1.0,"tame_items":["ilha:osso_vertice"],
            "tame_event":{"event":"ilha:on_tame","target":"self"}}
        groups["ilha:hostile"]={
            "minecraft:behavior.nearest_attackable_target":{"priority":1,"within_radius":24,"must_see":True,
                "entity_types":[{"filters":{"test":"is_family","subject":"other","value":"player"},"max_dist":24}]},
            "minecraft:behavior.melee_attack":{"priority":2,"speed_multiplier":1.1,"track_target":True}
        }
        groups["ilha:tamed"]={
            "minecraft:is_tamed":{},
            "minecraft:behavior.follow_owner":{"priority":2,"speed_multiplier":1.15,"start_distance":8,"stop_distance":2}
        }
        events["minecraft:entity_spawned"]={"add":{"component_groups":["ilha:hostile"]}}
        events["ilha:on_tame"]={"remove":{"component_groups":["ilha:hostile"]},"add":{"component_groups":["ilha:tamed"]}}
        components["minecraft:behavior.random_stroll"]={"priority":6,"speed_multiplier":0.7}
    return {"format_version":"1.21.0","minecraft:entity":{
        "description":{"identifier":"ilha:"+identifier,"is_spawnable":False,"is_summonable":True,"is_experimental":False},
        "components":components,"component_groups":groups,"events":events
    }}

def client_entity(identifier, spec):
    return {"format_version":"1.10.0","minecraft:client_entity":{"description":{
        "identifier":"ilha:"+identifier,"materials":{"default":"entity_alphatest"},
        "textures":{"default":"textures/entity/"+identifier},
        "geometry":{"default":"geometry.ilha."+identifier},
        "render_controllers":["controller.render.default"],
        "sound_effects":spec["sound"]
    }}}

def generate(root=ROOT):
    root = Path(root)
    for identifier, spec in CREATURES.items():
        write_json(root,"BP/entities/"+identifier+".json",behavior(identifier,spec))
        write_json(root,"RP/entity/"+identifier+".entity.json",client_entity(identifier,spec))
        write_json(root,"RP/models/entity/"+identifier+".geo.json",geometry(identifier,spec["shape"]))
        write_png(root/"RP/textures/entity"/(identifier+".png"),None,spec["shape"])
    write_json(root,"BP/items/osso_vertice.json",{
        "format_version":"1.21.0","minecraft:item":{"description":{"identifier":"ilha:osso_vertice","menu_category":{"category":"items"}},
        "components":{"minecraft:icon":{"texture":"osso_vertice"},"minecraft:display_name":{"value":"Osso da Dimensão Vértice"},
        "minecraft:max_stack_size":64}}
    })
    write_png(root/"RP/textures/items/osso_vertice.png",None,"skeleton")
    atlas_path=root/"RP/textures/item_texture.json"
    atlas=json.loads(atlas_path.read_text(encoding="utf-8"))
    atlas.setdefault("texture_data",{})["osso_vertice"]={"textures":"textures/items/osso_vertice"}
    atlas_path.write_text(json.dumps(atlas,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    write_json(root,"BP/loot_tables/entities/esqueleto_vertice.json",{
        "pools":[{"rolls":1,"entries":[{"type":"item","name":"ilha:osso_vertice","weight":1,
        "functions":[{"function":"set_count","count":{"min":1,"max":2}}]}]}]
    })
    for filename, names in [
        ("pt_BR.lang",["Porco Cinzento","Lobo Cinzento","Esqueleto Vértice"]),
        ("en_US.lang",["Ashen Pig","Ashen Wolf","Vertex Skeleton"])
    ]:
        path=root/"RP/texts"/filename
        old=path.read_text(encoding="utf-8") if path.exists() else ""
        lines=[]
        for identifier,name in zip(CREATURES,names):
            key="entity.ilha:"+identifier+".name="
            old="\n".join(line for line in old.splitlines() if not line.startswith(key))
            lines.append(key+name)
        item_key="item.ilha:osso_vertice.name="
        old="\n".join(line for line in old.splitlines() if not line.startswith(item_key))
        lines.append(item_key+("Osso da Dimensão Vértice" if filename=="pt_BR.lang" else "Vertex Bone"))
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(old.rstrip()+"\n"+"\n".join(lines)+"\n",encoding="utf-8")
    return len(CREATURES)

if __name__ == "__main__":
    print("Criaturas da Dimensão Vértice geradas:",generate())
