#!/usr/bin/env python3
"""Generate original custom flora/crystal blocks for the Inverted World."""
from pathlib import Path
import json,struct,zlib
ROOT=Path(__file__).resolve().parents[1]
SPECS={
 "cinza_raizes":((77,49,94),"Raízes de Cinza","Ashen Roots"),
 "cinza_fungo":((118,74,151),"Fungo Violeta","Violet Fungus"),
 "cinza_biolume":((91,183,173),"Musgo Bioluminescente","Bioluminescent Moss"),
 "cinza_cristal":((117,78,177),"Cristal Sombrio","Dark Crystal"),
 "cristal_luminoso":((179,137,235),"Cristal Luminoso","Luminous Crystal"),
 "cristal_portal":((91,46,132),"Cristal de Portal","Portal Crystal")
}
def png(path,color):
 w=h=16;raw=bytearray()
 for y in range(h):
  raw.append(0)
  for x in range(w):
   d=((x*7+y*11)%29)-14
   raw.extend((*[max(0,min(255,c+d)) for c in color],255))
 def ch(t,b):
  p=t+b;return struct.pack(">I",len(b))+p+struct.pack(">I",zlib.crc32(p)&0xffffffff)
 ih=struct.pack(">IIBBBBB",w,h,8,6,0,0,0);path.parent.mkdir(parents=True,exist_ok=True)
 path.write_bytes(b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",ih)+ch(b"IDAT",zlib.compress(bytes(raw),9))+ch(b"IEND",b""))
def generate(root=ROOT):
 root=Path(root); atlas=root/"RP/textures/terrain_texture.json"
 data=json.loads(atlas.read_text(encoding="utf-8")) if atlas.exists() else {"resource_pack_name":"ilha_viva","texture_name":"atlas.terrain","texture_data":{}}
 for sid,(color,pt,en) in SPECS.items():
  block={"format_version":"1.21.0","minecraft:block":{"description":{"identifier":"ilha:"+sid},"components":{
   "minecraft:geometry":"minecraft:geometry.full_block",
   "minecraft:material_instances":{"*":{"texture":sid,"render_method":"opaque"}},
   "minecraft:destructible_by_mining":{"seconds_to_destroy":1.2},
   "minecraft:destructible_by_explosion":{"explosion_resistance":5}}}}
  p=root/"BP/blocks"/(sid+".json");p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(block,indent=2)+"\n",encoding="utf-8")
  data["texture_data"][sid]={"textures":"textures/blocks/"+sid};png(root/"RP/textures/blocks"/(sid+".png"),color)
  for file,name in [("pt_BR.lang",pt),("en_US.lang",en)]:
   q=root/"RP/texts"/file;q.parent.mkdir(parents=True,exist_ok=True);old=q.read_text(encoding="utf-8") if q.exists() else ""
   q.write_text(old.rstrip()+f"\ntile.ilha:{sid}.name={name}\n",encoding="utf-8")
 atlas.parent.mkdir(parents=True,exist_ok=True);atlas.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
 return len(SPECS)
if __name__=="__main__":print(f"{generate()} blocos de flora/cristais originais gerados.")
