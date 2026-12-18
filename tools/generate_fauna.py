#!/usr/bin/env python3
"""Generate original cute alien fauna for the Ilha Viva Bedrock add-on."""
from pathlib import Path
import json, random, struct, zlib

ROOT = Path(__file__).resolve().parents[1]
SPECIES = [
    {
        "id":"lumilu","name":"Lumilu","en":"Lumilu","habitat":"forest",
        "colors":[(80,190,151),(49,135,112),(139,226,185),(211,247,225),(255,255,244),(30,55,51),(255,164,185),(246,210,112),(101,218,193),(38,92,79),(255,232,167),(255,255,255),(93,160,138),(180,232,202),(62,118,107),(30,45,44)],
        "scale":0.82,"health":10,"speed":0.18,"weight":8,"herd":[2,4],"biome":"forest",
        "accent":"leaf antennae"
    },
    {
        "id":"bolhote","name":"Bolhote","en":"Bubblit","habitat":"beach",
        "colors":[(92,190,222),(47,139,177),(157,230,245),(219,249,255),(255,255,245),(25,61,82),(255,177,191),(255,224,135),(119,220,231),(37,103,139),(255,245,194),(255,255,255),(96,161,189),(183,232,241),(57,120,154),(23,49,67)],
        "scale":0.78,"health":12,"speed":0.16,"weight":7,"herd":[2,3],"biome":"beach",
        "accent":"fin and bubble crest"
    },
    {
        "id":"pedrino","name":"Pedrino","en":"Pebblit","habitat":"mountain",
        "colors":[(166,145,207),(117,96,164),(208,190,238),(238,228,255),(255,255,246),(52,44,75),(255,177,197),(246,211,139),(194,176,226),(90,75,131),(247,231,184),(255,255,255),(145,126,185),(219,207,239),(107,91,151),(38,33,55)],
        "scale":0.9,"health":14,"speed":0.14,"weight":6,"herd":[2,3],"biome":"mountain",
        "accent":"stone nubs and tail"
    }
]

def png_chunk(kind, data):
    payload=kind+data
    return struct.pack(">I",len(data))+payload+struct.pack(">I",zlib.crc32(payload)&0xffffffff)

def write_png(path, pixels, width=64, height=64):
    raw=b"".join(b"\x00"+bytes(c for px in pixels[y*width:(y+1)*width] for c in px) for y in range(height))
    ihdr=struct.pack(">IIBBBBB",width,height,8,6,0,0,0)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+png_chunk(b"IHDR",ihdr)+png_chunk(b"IDAT",zlib.compress(raw,9))+png_chunk(b"IEND",b""))

def texture(spec):
    colors=spec["colors"]; out=[]
    for y in range(64):
        for x in range(64):
            tile=(y//16)*4+(x//16)
            base=colors[tile]
            n=((x*13+y*7+tile*3)%13)-6
            out.append(tuple(max(0,min(255,c+n)) for c in base)+(255,))
    return out

def cube(name, origin, size, uv_index):
    u=(uv_index%4)*16; v=(uv_index//4)*16
    w,d,h=size
    # Explicit face UV sizes keep each cube mapped inside its own 16x16 color swatch.
    faces={
      "north":{"uv":[u,v],"uv_size":[w,h]},
      "south":{"uv":[u,v],"uv_size":[w,h]},
      "east":{"uv":[u,v],"uv_size":[d,h]},
      "west":{"uv":[u,v],"uv_size":[d,h]},
      "up":{"uv":[u,v],"uv_size":[w,d]},
      "down":{"uv":[u,v],"uv_size":[w,d]}
    }
    return {"origin":origin,"size":size,"uv":faces}

def geometry(spec):
    sid=spec["id"]
    bones=[
      {"name":"body","pivot":[0,8,0],"cubes":[cube("body",[-4,5,-5],[8,7,10],0),cube("belly",[-3,5,-5.2],[6,5,1],3)]},
      {"name":"head","parent":"body","pivot":[0,12,-4],"cubes":[cube("head",[-3.5,10,-8],[7,6,6],2),
        cube("eye_left",[-2.1,13,-8.8],[1.3,1.5,0.7],4),cube("eye_right",[0.8,13,-8.8],[1.3,1.5,0.7],4),
        cube("pupil_left",[-1.75,13.3,-9],[0.55,0.8,0.3],5),cube("pupil_right",[1.15,13.3,-9],[0.55,0.8,0.3],5),
        cube("cheek_left",[-2.7,11.8,-8.65],[1,0.7,0.3],6),cube("cheek_right",[1.7,11.8,-8.65],[1,0.7,0.3],6)]},
      {"name":"leg_front_left","parent":"body","pivot":[-2,6,-3],"cubes":[cube("foot",[-3,1,-4],[2,4,2],1)]},
      {"name":"leg_front_right","parent":"body","pivot":[2,6,-3],"cubes":[cube("foot",[1,1,-4],[2,4,2],1)]},
      {"name":"leg_back_left","parent":"body","pivot":[-2,6,3],"cubes":[cube("foot",[-3,1,2],[2,4,2],1)]},
      {"name":"leg_back_right","parent":"body","pivot":[2,6,3],"cubes":[cube("foot",[1,1,2],[2,4,2],1)]}
    ]
    if sid=="lumilu":
        bones += [{"name":"sprout_left","parent":"head","pivot":[-2,15,-4],"cubes":[cube("sprout",[-3,15,-5],[2,3,2],7)]},
                  {"name":"sprout_right","parent":"head","pivot":[2,15,-4],"cubes":[cube("sprout",[1,15,-5],[2,3,2],7)]}]
    elif sid=="bolhote":
        bones += [{"name":"fin","parent":"body","pivot":[0,10,3],"cubes":[cube("fin",[-2,10,4],[4,3,2],8)]},
                  {"name":"crest","parent":"head","pivot":[0,16,-4],"cubes":[cube("crest",[-1,15,-5],[2,2,2],7)]}]
    else:
        bones += [{"name":"horn_left","parent":"head","pivot":[-2,15,-4],"cubes":[cube("horn",[-3,15,-6],[2,3,2],7)]},
                  {"name":"horn_right","parent":"head","pivot":[2,15,-4],"cubes":[cube("horn",[1,15,-6],[2,3,2],7)]},
                  {"name":"tail","parent":"body","pivot":[0,9,4],"cubes":[cube("tail",[-1,7,4],[2,3,4],9)]}]
    return {"format_version":"1.12.0","minecraft:geometry":[{"description":{
      "identifier":"geometry.ilha."+sid,"texture_width":64,"texture_height":64,
      "visible_bounds_width":2.0,"visible_bounds_height":2.0,"visible_bounds_offset":[0,0.8,0]
    },"bones":bones}]}

def behavior(spec):
    return {"format_version":"1.21.0","minecraft:entity":{"description":{
      "identifier":"ilha:"+spec["id"],"is_spawnable":True,"is_summonable":True,"is_experimental":False
    },"components":{
      "minecraft:type_family":{"family":["ilha_fauna","animal","mob"]},
      "minecraft:health":{"value":spec["health"],"max":spec["health"]},
      "minecraft:collision_box":{"width":0.75,"height":0.85},
      "minecraft:scale":{"value":spec["scale"]},
      "minecraft:movement":{"value":spec["speed"]},
      "minecraft:navigation.walk":{"can_path_over_water":False,"avoid_water":True,"can_pass_doors":False,"can_open_doors":False},
      "minecraft:movement.basic":{},
      "minecraft:jump.static":{},
      "minecraft:physics":{},
      "minecraft:pushable":{"is_pushable":True,"is_pushable_by_piston":True},
      "minecraft:breathable":{"total_supply":15,"suffocate_time":0},
      "minecraft:behavior.float":{"priority":0},
      "minecraft:behavior.random_stroll":{"priority":6,"speed_multiplier":1.0},
      "minecraft:behavior.look_at_player":{"priority":7,"look_distance":6,"probability":0.03},
      "minecraft:behavior.random_look_around":{"priority":8},
      "minecraft:nameable":{}
    }}}

def client_entity(spec):
    return {"format_version":"1.10.0","minecraft:client_entity":{"description":{
      "identifier":"ilha:"+spec["id"],
      "materials":{"default":"entity_alphatest"},
      "textures":{"default":"textures/entity/"+spec["id"]},
      "geometry":{"default":"geometry.ilha."+spec["id"]},
      "animations":{"movement":"controller.animation.ilha_fauna.movement","idle":"animation.ilha."+spec["id"]+".idle","walk":"animation.ilha."+spec["id"]+".walk"},
      "scripts":{"animate":["movement"]},
      "render_controllers":["controller.render.ilha_fauna"],
      "spawn_egg":{"base_color":"#8BC9B5","overlay_color":"#F4E6A8"}
    }}}

def animations(spec):
    sid=spec["id"]
    idle={"body":{"rotation":["math.sin(query.anim_time * 3.14159) * 1.5",0,"math.sin(query.anim_time * 1.5708)"],"position":[0,"math.sin(query.anim_time * 3.14159) * 0.35",0]},"head":{"rotation":["math.sin(query.anim_time * 2.4) * 2.5",0,"math.sin(query.anim_time * 1.7) * 2.0"]}}
    walk={"body":{"rotation":["math.sin(query.anim_time * 38.17) * 2.5",0,0],"position":[0,"math.abs(math.sin(query.anim_time * 38.17)) * 0.45",0]},"leg_front_left":{"rotation":["math.cos(query.anim_time * 38.17) * 28.0",0,0]},"leg_back_right":{"rotation":["math.cos(query.anim_time * 38.17) * 28.0",0,0]},"leg_front_right":{"rotation":["math.cos(query.anim_time * 38.17) * -28.0",0,0]},"leg_back_left":{"rotation":["math.cos(query.anim_time * 38.17) * -28.0",0,0]}}
    if sid=="lumilu":
        idle["sprout_left"]={"rotation":["math.sin(query.anim_time * 3.0) * 5.0",0,0]}
        idle["sprout_right"]={"rotation":["math.sin(query.anim_time * 3.0 + 1.2) * -5.0",0,0]}
        walk["sprout_left"]=idle["sprout_left"]; walk["sprout_right"]=idle["sprout_right"]
    elif sid=="bolhote":
        idle["fin"]={"rotation":["math.sin(query.anim_time * 2.8) * 7.0",0,0]}
        idle["crest"]={"rotation":["math.sin(query.anim_time * 2.1) * 3.0",0,0]}
        walk["fin"]={"rotation":["math.sin(query.anim_time * 38.17) * 9.0",0,0]}; walk["crest"]=idle["crest"]
    else:
        idle["tail"]={"rotation":["math.sin(query.anim_time * 2.5) * 8.0",0,0]}
        idle["horn_left"]={"rotation":[0,0,"math.sin(query.anim_time * 2.0) * 2.0"]}
        idle["horn_right"]={"rotation":[0,0,"math.sin(query.anim_time * 2.0 + 1.0) * -2.0"]}
        walk["tail"]={"rotation":["math.sin(query.anim_time * 38.17) * 10.0",0,0]}
    return {"format_version":"1.8.0","animations":{"animation.ilha."+sid+".idle":{"loop":True,"animation_length":2.0,"bones":idle},"animation.ilha."+sid+".walk":{"loop":True,"anim_time_update":"query.modified_distance_moved","bones":walk}}}

def animation_controller():
    return {"format_version":"1.17.30","animation_controllers":{"controller.animation.ilha_fauna.movement":{"initial_state":"default","states":{"default":{"animations":["idle"],"transitions":[{"moving":"query.modified_move_speed > 0.01"}]},"moving":{"animations":["walk"],"transitions":[{"default":"query.modified_move_speed <= 0.01"}]}}}}}

def spawn_rule(spec):
    return {"format_version":"2.0.0","minecraft:spawn_rules":{"description":{
      "identifier":"ilha:"+spec["id"],"population_control":"animal"
    },"conditions":[{
      "minecraft:spawns_on_surface":{},
      "minecraft:brightness_filter":{"min":7,"max":15,"adjust_for_weather":True},
      "minecraft:weight":{"default":spec["weight"]},
      "minecraft:herd":{"min_size":spec["herd"][0],"max_size":spec["herd"][1]},
      "minecraft:biome_filter":[{"test":"has_biome_tag","operator":"==","value":spec["biome"]}]
    }]}}

def generate(root=ROOT):
    root=Path(root)
    count=0
    for spec in SPECIES:
        sid=spec["id"]
        outputs=[
          (root/"BP/entities"/(sid+".json"),behavior(spec)),
          (root/"BP/spawn_rules"/(sid+".json"),spawn_rule(spec)),
          (root/"RP/entity"/(sid+".entity.json"),client_entity(spec)),
          (root/"RP/models/entity"/(sid+".geo.json"),geometry(spec))
        ]
        for path,data in outputs:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
            count+=1
        write_png(root/"RP/textures/entity"/(sid+".png"),texture(spec))
        animation_path=root/"RP/animations"/(sid+".animation.json")
        animation_path.parent.mkdir(parents=True,exist_ok=True)
        animation_path.write_text(json.dumps(animations(spec),indent=2)+"\n",encoding="utf-8")
        count+=1
    controller_path=root/"RP/animation_controllers/fauna.animation_controllers.json"
    controller_path.parent.mkdir(parents=True,exist_ok=True)
    controller_path.write_text(json.dumps(animation_controller(),indent=2)+"\n",encoding="utf-8")
    count+=1
    rc={"format_version":"1.8.0","render_controllers":{"controller.render.ilha_fauna":{
      "geometry":"Geometry.default","materials":[{"*":"Material.default"}],"textures":["Texture.default"]
    }}}
    p=root/"RP/render_controllers/fauna.render_controllers.json"
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(rc,indent=2)+"\n",encoding="utf-8")
    names="".join("entity.ilha:"+s["id"]+".name="+s["name"]+"\n" for s in SPECIES)
    en="".join("entity.ilha:"+s["id"]+".name="+s["en"]+"\n" for s in SPECIES)
    for lang,content in [("pt_BR.lang",names),("en_US.lang",en)]:
        path=root/"RP/texts"/lang
        path.parent.mkdir(parents=True,exist_ok=True)
        old=path.read_text(encoding="utf-8") if path.exists() else ""
        for line in content.splitlines():
            key=line.split("=",1)[0]
            old="\n".join(x for x in old.splitlines() if not x.startswith(key+"="))
        path.write_text(old.rstrip()+"\n"+content,encoding="utf-8")
    return count+1, len(SPECIES)

if __name__=="__main__":
    files,animals=generate()
    print(f"Fauna gerada: {animals} espécies, {files} arquivos JSON e 3 texturas PNG.")
    from generate_vertex_creatures import generate as generate_vertex_creatures
    print("Criaturas da Dimensão Vértice geradas:", generate_vertex_creatures())
