#!/usr/bin/env python3
"""Generate craftable, droppable Inverted World materials and handheld assets."""
from pathlib import Path
import json, struct, zlib
ROOT=Path(__file__).resolve().parents[1]
ITEMS={
 "fibra_raiz_sombria":{"name":"Fibra de Raiz Sombria","color":(111,72,116),"shape":"fiber"},
 "esporo_bioluminescente":{"name":"Esporo Bioluminescente","color":(90,190,172),"shape":"orb"},
 "fragmento_cristal_sombrio":{"name":"Fragmento de Cristal Sombrio","color":(111,73,165),"shape":"shard"},
 "fragmento_cristal_luminoso":{"name":"Fragmento de Cristal Luminoso","color":(190,155,238),"shape":"shard"},
 "cristal_de_portal":{"name":"Cristal de Portal","color":(124,70,181),"shape":"tall"},
 "lanterna_biolume":{"name":"Lanterna Bioluminescente","color":(105,204,183),"shape":"lantern"}
}
DROPS={
 "cinza_raizes":("fibra_raiz_sombria",1,2),
 "cinza_fungo":("esporo_bioluminescente",1,2),
 "cinza_biolume":("esporo_bioluminescente",1,3),
 "cinza_cristal":("fragmento_cristal_sombrio",1,2),
 "cristal_luminoso":("fragmento_cristal_luminoso",1,2),
 "cristal_portal":("cristal_de_portal",1,1)
}
def png(path,color,shape):
 w=h=32; raw=bytearray()
 for y in range(h):
  raw.append(0)
  for x in range(w):
   cx,cy=x-15.5,y-15.5
   if shape=="fiber": visible=(abs(cx)<(2 if y%8<4 else 1.4) and 4<y<28) or (abs(cx-cy*.18)<1.2 and 7<y<25)
   elif shape=="orb": visible=(cx*cx+cy*cy<95) and ((x*3+y*5)%7!=0)
   elif shape=="shard": visible=(abs(cx)<(2+(y%7)*.8) and 4<y<28) or (abs(cx)<2 and 2<y<30)
   elif shape=="tall": visible=(abs(cx)<(2 if y<22 else 5) and 2<y<30)
   else: visible=((abs(cx)<7 and 7<y<27) or (abs(cx)<10 and 5<y<9) or (abs(cx)<10 and 26<y<30)) and not (abs(cx)<4 and 10<y<23)
   if not visible: rgba=(0,0,0,0)
   else:
    d=((x*7+y*11)%25)-12
    rgba=tuple(max(0,min(255,c+d)) for c in color)+(255,)
   raw.extend(rgba)
 def chunk(t,b):
  p=t+b;return struct.pack(">I",len(b))+p+struct.pack(">I",zlib.crc32(p)&0xffffffff)
 path.parent.mkdir(parents=True,exist_ok=True)
 ih=struct.pack(">IIBBBBB",w,h,8,6,0,0,0)
 path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",ih)+chunk(b"IDAT",zlib.compress(bytes(raw),9))+chunk(b"IEND",b""))
def generate(root=ROOT):
 root=Path(root);bp=root/"BP";rp=root/"RP"
 item_dir=bp/"items";recipe_dir=bp/"recipes";loot_dir=bp/"loot_tables/blocks"
 item_dir.mkdir(parents=True,exist_ok=True);recipe_dir.mkdir(parents=True,exist_ok=True);loot_dir.mkdir(parents=True,exist_ok=True)
 atlas_path=rp/"textures/item_texture.json";atlas_path.parent.mkdir(parents=True,exist_ok=True)
 atlas=json.loads(atlas_path.read_text()) if atlas_path.exists() else {"resource_pack_name":"ilha_viva","texture_name":"atlas.items","texture_data":{}}
 attach_dir=rp/"attachables";attach_dir.mkdir(parents=True,exist_ok=True)
 model_dir=rp/"models/entity";model_dir.mkdir(parents=True,exist_ok=True)
 for sid,spec in ITEMS.items():
  item={"format_version":"1.21.0","minecraft:item":{"description":{"identifier":"ilha:"+sid,"menu_category":{"category":"items"}},"components":{
   "minecraft:icon":{"texture":sid},"minecraft:display_name":{"value":spec["name"]},
   "minecraft:max_stack_size":64,"minecraft:hand_equipped":True,"minecraft:allow_off_hand":True
  }}}
  if sid=="lanterna_biolume":
   item["minecraft:item"]["components"]["minecraft:block_placer"]={"block":"ilha:lanterna_biolume"}
  (item_dir/(sid+".json")).write_text(json.dumps(item,indent=2,ensure_ascii=False)+"\n")
  atlas["texture_data"][sid]={"textures":"textures/items/"+sid}
  png(rp/"textures/items"/(sid+".png"),spec["color"],spec["shape"])
  shapes={
   "fiber":[{"origin":[-1,0,-1],"size":[2,10,2],"uv":[0,0],"rotation":[0,0,-8]},{"origin":[0,3,-1],"size":[2,7,2],"uv":[8,0],"rotation":[0,0,12]}],
   "orb":[{"origin":[-3,1,-3],"size":[6,6,6],"uv":[0,0]}],
   "shard":[{"origin":[-2,0,-1],"size":[4,9,2],"uv":[0,0],"rotation":[0,0,-8]},{"origin":[-1,7,-1],"size":[2,3,2],"uv":[8,0]}],
   "tall":[{"origin":[-2,0,-2],"size":[4,11,4],"uv":[0,0]},{"origin":[-3,4,-2],"size":[6,2,4],"uv":[12,0]}],
   "lantern":[{"origin":[-4,0,-3],"size":[8,2,6],"uv":[0,0]},{"origin":[-3,2,-2],"size":[6,7,4],"uv":[0,8]},{"origin":[-4,9,-3],"size":[8,2,6],"uv":[0,20]}]
  }
  geometry={"format_version":"1.16.0","minecraft:geometry":[{"description":{"identifier":"geometry.ilha."+sid,"texture_width":32,"texture_height":32,"visible_bounds_width":1.6,"visible_bounds_height":1.8,"visible_bounds_offset":[0,0.7,0]},"bones":[{"name":"item","pivot":[0,8,0],"binding":"q.item_slot_to_bone_name(context.item_slot)","rotation":[0,0,12] if spec["shape"] in ("fiber","shard") else [0,0,0],"cubes":shapes[spec["shape"]]}]}]}
  (model_dir/(sid+".geo.json")).write_text(json.dumps(geometry,indent=2)+"\n")
  attach={"format_version":"1.10.0","minecraft:attachable":{"description":{"identifier":"ilha:"+sid,"materials":{"default":"entity_alphatest"},"textures":{"default":"textures/items/"+sid},"geometry":{"default":"geometry.ilha."+sid},"render_controllers":["controller.render.item_default"]}}}
  (attach_dir/(sid+".attachable.json")).write_text(json.dumps(attach,indent=2)+"\n")
 atlas_path.write_text(json.dumps(atlas,indent=2)+"\n")
 # The lantern is both a handheld item and a placeable luminous block.
 blocks=bp/"blocks"; blocks.mkdir(parents=True,exist_ok=True)
 lantern_block={"format_version":"1.21.0","minecraft:block":{
  "description":{"identifier":"ilha:lanterna_biolume","menu_category":{"category":"nature"}},
  "components":{
   "minecraft:geometry":"minecraft:geometry.full_block",
   "minecraft:material_instances":{"*":{"texture":"lanterna_biolume","render_method":"alpha_test"}},
   "minecraft:light_emission":15,
   "minecraft:destructible_by_mining":{"seconds_to_destroy":0.5},
   "minecraft:destructible_by_explosion":{"explosion_resistance":1},
   "minecraft:loot":"loot_tables/blocks/lanterna_biolume.json"
  }}}
 (blocks/"lanterna_biolume.json").write_text(json.dumps(lantern_block,indent=2)+"\n")
 (loot_dir/"lanterna_biolume.json").write_text(json.dumps({"pools":[{"rolls":1,"entries":[{"type":"item","name":"ilha:lanterna_biolume","weight":1}]}]},indent=2)+"\n")
 terrain_path=rp/"textures/terrain_texture.json"
 terrain=json.loads(terrain_path.read_text()) if terrain_path.exists() else {"resource_pack_name":"ilha_viva","texture_name":"atlas.terrain","texture_data":{}}
 terrain.setdefault("texture_data",{})["lanterna_biolume"]={"textures":"textures/items/lanterna_biolume"}
 terrain_path.write_text(json.dumps(terrain,indent=2)+"\n")
 # Materials are real inventory items; breaking their source blocks yields the items below.
 for block,(item,minimum,maximum) in DROPS.items():
  path=bp/"blocks"/(block+".json")
  if not path.exists(): raise FileNotFoundError("Bloco gerador ausente: "+str(path))
  data=json.loads(path.read_text());components=data["minecraft:block"].setdefault("components",{})
  components["minecraft:loot"]="loot_tables/blocks/"+block+".json"
  (loot_dir/(block+".json")).write_text(json.dumps({"pools":[{"rolls":1,"entries":[{"type":"item","name":"ilha:"+item,"weight":1,"functions":[{"function":"set_count","count":{"min":minimum,"max":maximum}}]}]}]},indent=2)+"\n")
  path.write_text(json.dumps(data,indent=2)+"\n")
 # Portal crystal is assembled from dark shards and a luminous shard; lantern uses fungus, root fiber and a stick.
 recipes={
 "cristal_de_portal":{"format_version":"1.20.10","minecraft:recipe_shaped":{"description":{"identifier":"ilha:cristal_de_portal"},"tags":["crafting_table"],"pattern":["ABA","BCB","ABA"],"key":{"A":{"item":"ilha:fragmento_cristal_sombrio"},"B":{"item":"ilha:fragmento_cristal_luminoso"},"C":{"item":"minecraft:amethyst_shard"}},"result":{"item":"ilha:cristal_de_portal","count":1}}},
 "lanterna_biolume":{"format_version":"1.20.10","minecraft:recipe_shaped":{"description":{"identifier":"ilha:lanterna_biolume"},"tags":["crafting_table"],"pattern":[" S ","SFS"," R "],"key":{"S":{"item":"ilha:esporo_bioluminescente"},"F":{"item":"ilha:fibra_raiz_sombria"},"R":{"item":"minecraft:stick"}},"result":{"item":"ilha:lanterna_biolume","count":1}}}
 }
 for sid,data in recipes.items():(recipe_dir/(sid+".json")).write_text(json.dumps(data,indent=2)+"\n")
 # Names are also present in the language files for inventory and recipe UI.
 for lang in ["pt_BR.lang","en_US.lang"]:
  p=rp/"texts"/lang;p.parent.mkdir(parents=True,exist_ok=True);old=p.read_text() if p.exists() else ""
  lines=[]
  for sid,spec in ITEMS.items():
   name=spec["name"] if lang=="pt_BR.lang" else sid.replace("_"," ").title()
   key="item.ilha:"+sid+".name="
   if key not in old:lines.append(key+name)
  if lines:p.write_text(old.rstrip()+"\n"+"\n".join(lines)+"\n")
 return {"items":len(ITEMS),"recipes":len(recipes),"loot_tables":len(DROPS)}
if __name__=="__main__":print(generate())
