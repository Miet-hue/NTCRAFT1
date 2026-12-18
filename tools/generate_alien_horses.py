#!/usr/bin/env python3
"""Gera três cavalos alienígenas montáveis da Ilha Viva (Bedrock)."""
from pathlib import Path
import json, struct, zlib

ROOT = Path(__file__).resolve().parents[1]
SPECIES = [
    {"id":"cavalo_verdejante","name":"Cavalo Verdejante","en":"Verdant Alien Horse","colors":[(75,190,126),(37,117,82),(147,230,169),(220,255,220),(28,58,42),(255,238,178),(104,224,151),(18,42,32)],"food":["minecraft:glow_berries","minecraft:apple"],"health":30,"speed":0.30,"jump":0.8},
    {"id":"cavalo_violeta","name":"Cavalo Violeta","en":"Violet Alien Horse","colors":[(151,111,220),(91,65,158),(199,174,247),(239,226,255),(48,34,83),(255,224,186),(190,153,246),(31,22,58)],"food":["minecraft:amethyst_shard","minecraft:glow_berries"],"health":32,"speed":0.31,"jump":0.85},
    {"id":"cavalo_rosado","name":"Cavalo Rosado","en":"Rose Alien Horse","colors":[(239,137,177),(184,76,124),(255,190,213),(255,232,241),(91,39,67),(255,235,181),(255,162,202),(64,25,46)],"food":["minecraft:pink_petals","minecraft:apple"],"health":28,"speed":0.32,"jump":0.82},
]

def chunk(kind, data):
    payload=kind+data
    return struct.pack(">I",len(data))+payload+struct.pack(">I",zlib.crc32(payload)&0xffffffff)

def png(path, colors):
    if not colors:
        raise ValueError("A paleta da textura precisa ter ao menos uma cor")
    pixels=[]
    for y in range(64):
        for x in range(64):
            # A paleta possui 8 cores, distribuídas/repetidas na grade UV 4x4.
            palette_index=((y//16)*4+(x//16)) % len(colors)
            c=colors[palette_index]
            n=((x*11+y*7+(x//16)*3)%11)-5
            pixels.append(tuple(max(0,min(255,v+n)) for v in c)+(255,))
    raw=b"".join(b"\x00"+bytes(v for px in pixels[y*64:(y+1)*64] for v in px) for y in range(64))
    data=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",64,64,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b"")
    path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(data)

def cube(origin,size,uv):
    u=(uv%4)*16; v=(uv//4)*16; w,d,h=size
    return {"origin":origin,"size":size,"uv":{
      "north":{"uv":[u,v],"uv_size":[w,h]},"south":{"uv":[u,v],"uv_size":[w,h]},
      "east":{"uv":[u,v],"uv_size":[d,h]},"west":{"uv":[u,v],"uv_size":[d,h]},
      "up":{"uv":[u,v],"uv_size":[w,d]},"down":{"uv":[u,v],"uv_size":[w,d]}}}

def geometry(s):
    bones=[
      {"name":"body","pivot":[0,11,0],"cubes":[cube([-4,8,-7],[8,7,14],0),cube([-3,9,-7.5],[6,4,1],2)]},
      {"name":"neck","parent":"body","pivot":[0,14,-5],"cubes":[cube([-2.5,11,-9],[5,10,5],1)]},
      {"name":"head","parent":"neck","pivot":[0,20,-8],"cubes":[cube([-3,18,-12],[6,6,5],2),cube([-2.5,21,-12.7],[1,1,0.7],4),cube([1.5,21,-12.7],[1,1,0.7],4),cube([-2,23,-10],[1,3,1],6),cube([1,23,-10],[1,3,1],6)]},
      {"name":"mane","parent":"neck","pivot":[0,18,-6],"cubes":[cube([-2,16,-9],[4,8,2],6)]},
      {"name":"tail","parent":"body","pivot":[0,13,7],"cubes":[cube([-1,10,7],[2,7,3],6)]},
      {"name":"leg_front_left","parent":"body","pivot":[-2,10,-4],"cubes":[cube([-3,1,-5],[2,10,2],1)]},
      {"name":"leg_front_right","parent":"body","pivot":[2,10,-4],"cubes":[cube([1,1,-5],[2,10,2],1)]},
      {"name":"leg_back_left","parent":"body","pivot":[-2,10,5],"cubes":[cube([-3,1,4],[2,10,2],1)]},
      {"name":"leg_back_right","parent":"body","pivot":[2,10,5],"cubes":[cube([1,1,4],[2,10,2],1)]}
    ]
    return {"format_version":"1.12.0","minecraft:geometry":[{"description":{"identifier":"geometry.ilha."+s["id"],"texture_width":64,"texture_height":64,"visible_bounds_width":2.2,"visible_bounds_height":2.6,"visible_bounds_offset":[0,1.0,0]},"bones":bones}]}

def behavior(s):
    return {"format_version":"1.21.0","minecraft:entity":{"description":{"identifier":"ilha:"+s["id"],"is_spawnable":True,"is_summonable":True,"is_experimental":False},"components":{
      "minecraft:type_family":{"family":["ilha_alien_horse","animal","mob"]},
      "minecraft:health":{"value":s["health"],"max":s["health"]},"minecraft:collision_box":{"width":1.1,"height":2.0},
      "minecraft:movement":{"value":s["speed"]},"minecraft:movement.basic":{"max_turn":30},
      "minecraft:navigation.walk":{"can_path_over_water":False,"avoid_water":True,"can_pass_doors":False,"can_open_doors":False},
      "minecraft:jump.static":{},"minecraft:horse.jump_strength":{"value":s["jump"]},
      "minecraft:physics":{},"minecraft:pushable":{"is_pushable":True,"is_pushable_by_piston":True},
      "minecraft:breathable":{"total_supply":15,"suffocate_time":0},"minecraft:behavior.float":{"priority":0},
      "minecraft:behavior.random_stroll":{"priority":6,"speed_multiplier":1.0},
      "minecraft:behavior.look_at_player":{"priority":7,"look_distance":8,"probability":0.05},
      "minecraft:behavior.random_look_around":{"priority":8},"minecraft:nameable":{},
      "minecraft:tameable":{"probability":0.35,"tame_items":s["food"],"tame_event":{"event":"ilha:on_tame","target":"self"}}
    },"events":{"ilha:on_tame":{"add":{"component_groups":["ilha:mountable"]}}},
    "component_groups":{"ilha:mountable":{
      "minecraft:is_tamed":{},"minecraft:rideable":{"seat_count":1,"family_types":["player"],"controlling_seat":0,"crouching_skip_interact":True,"interact_text":"action.interact.mount","seats":[{"position":[0,1.45,0],"lock_rider_rotation":0}]},
      "minecraft:input_ground_controlled":{},"minecraft:behavior.controlled_by_player":{"priority":0},
      "minecraft:behavior.follow_owner":{"priority":5,"speed_multiplier":1.1,"start_distance":12,"stop_distance":3}
    }}}}

def client(s):
    sid=s["id"]
    return {"format_version":"1.10.0","minecraft:client_entity":{"description":{
      "identifier":"ilha:"+sid,"materials":{"default":"entity_alphatest"},"textures":{"default":"textures/entity/"+sid},
      "geometry":{"default":"geometry.ilha."+sid},
      "animations":{"movement":"controller.animation.ilha_alien_horse.movement","idle":"animation.ilha."+sid+".idle","walk":"animation.ilha."+sid+".walk","run":"animation.ilha."+sid+".run"},
      "scripts":{"animate":["movement"]},"render_controllers":["controller.render.ilha_alien_horse"],
      "spawn_egg":{"base_color":"#%02X%02X%02X"%s["colors"][0],"overlay_color":"#%02X%02X%02X"%s["colors"][2]}
    }}}

def animations(s):
    sid=s["id"]
    idle={"body":{"position":[0,"math.sin(query.anim_time * 180) * 0.18",0]},"head":{"rotation":["math.sin(query.anim_time * 90) * 2",0,0]},"tail":{"rotation":[0,0,"math.sin(query.anim_time * 180) * 8"]},"mane":{"rotation":["math.sin(query.anim_time * 180) * 2",0,0]}}
    walk={"body":{"position":[0,"math.abs(math.sin(query.anim_time * 360)) * 0.25",0]},"leg_front_left":{"rotation":["math.cos(query.anim_time * 360) * 28",0,0]},"leg_back_right":{"rotation":["math.cos(query.anim_time * 360) * 28",0,0]},"leg_front_right":{"rotation":["math.cos(query.anim_time * 360 + 180) * 28",0,0]},"leg_back_left":{"rotation":["math.cos(query.anim_time * 360 + 180) * 28",0,0]},"tail":{"rotation":[0,0,"math.sin(query.anim_time * 180) * 10"]}}
    run={"body":{"position":[0,"math.abs(math.sin(query.anim_time * 540)) * 0.4",0]},"leg_front_left":{"rotation":["math.cos(query.anim_time * 540) * 48",0,0]},"leg_back_right":{"rotation":["math.cos(query.anim_time * 540) * 48",0,0]},"leg_front_right":{"rotation":["math.cos(query.anim_time * 540 + 180) * 48",0,0]},"leg_back_left":{"rotation":["math.cos(query.anim_time * 540 + 180) * 48",0,0]},"tail":{"rotation":[0,0,"math.sin(query.anim_time * 270) * 15"]}}
    return {"format_version":"1.8.0","animations":{
      "animation.ilha."+sid+".idle":{"loop":True,"animation_length":2.0,"bones":idle},
      "animation.ilha."+sid+".walk":{"loop":True,"anim_time_update":"query.modified_distance_moved","bones":walk},
      "animation.ilha."+sid+".run":{"loop":True,"anim_time_update":"query.modified_distance_moved","bones":run}
    }}

def controller():
    return {"format_version":"1.17.30","animation_controllers":{"controller.animation.ilha_alien_horse.movement":{"initial_state":"default","states":{
      "default":{"animations":["idle"],"transitions":[{"running":"query.modified_move_speed > 0.12"},{"moving":"query.modified_move_speed > 0.01"}]},
      "moving":{"animations":["walk"],"transitions":[{"running":"query.modified_move_speed > 0.12"},{"default":"query.modified_move_speed <= 0.01"}]},
      "running":{"animations":["run"],"transitions":[{"moving":"query.modified_move_speed <= 0.12"}]}
    }}}}

def generate(root=ROOT):
    root=Path(root)
    for s in SPECIES:
        sid=s["id"]
        outputs=[
          (root/"BP/entities"/(sid+".json"),behavior(s)),
          (root/"RP/entity"/(sid+".entity.json"),client(s)),
          (root/"RP/models/entity"/(sid+".geo.json"),geometry(s)),
          (root/"RP/animations"/(sid+".animation.json"),animations(s))
        ]
        for path,data in outputs:
            path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        png(root/"RP/textures/entity"/(sid+".png"),s["colors"])
    for path,data in [
      (root/"RP/animation_controllers/alien_horse.animation_controllers.json",controller()),
      (root/"RP/render_controllers/alien_horse.render_controllers.json",{"format_version":"1.8.0","render_controllers":{"controller.render.ilha_alien_horse":{"geometry":"Geometry.default","materials":[{"*":"Material.default"}],"textures":["Texture.default"]}}})
    ]:
        path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    for lang in ("pt_BR.lang","en_US.lang"):
        path=root/"RP/texts"/lang; path.parent.mkdir(parents=True,exist_ok=True)
        old=path.read_text(encoding="utf-8") if path.exists() else ""
        for s in SPECIES:
            key="entity.ilha:"+s["id"]+".name="
            old="\n".join(line for line in old.splitlines() if not line.startswith(key))
            label=s["name"] if lang=="pt_BR.lang" else s["en"]
            old += ("\n" if old else "")+key+label
            egg_key="item.spawn_egg.entity.ilha:"+s["id"]+".name="
            old="\n".join(line for line in old.splitlines() if not line.startswith(egg_key))
            old += "\n"+egg_key+label
        path.write_text(old.rstrip()+"\n",encoding="utf-8")
    return len(SPECIES)

if __name__=="__main__":
    print(f"{generate()} cavalos alienígenas montáveis gerados.")
