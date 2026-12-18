#!/usr/bin/env python3
"""Gera ovos texturizados para todas as entidades spawnáveis do add-on."""
from __future__ import annotations
import json, struct, zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def _chunk(kind:bytes,data:bytes)->bytes:
    payload=kind+data
    return struct.pack(">I",len(data))+payload+struct.pack(">I",zlib.crc32(payload)&0xffffffff)
def _egg_png(path:Path,base:tuple[int,int,int],accent:tuple[int,int,int])->None:
    rows=[]
    for y in range(32):
        row=bytearray([0])
        for x in range(32):
            dx,dy=(x-15.5)/8.2,(y-15.5)/12.5
            if dx*dx+dy*dy>1.0: rgba=(0,0,0,0)
            else:
                edge=dx*dx+dy*dy>0.78
                stripe=y in range(10,13) or y in range(20,23)
                highlight=x<13 and 7<y<20
                color=tuple(max(0,c-55) for c in base) if edge else accent if stripe else tuple(min(255,c+28) for c in base) if highlight else base
                rgba=color+(255,)
            row.extend(rgba)
        rows.append(bytes(row))
    path.parent.mkdir(parents=True,exist_ok=True)
    ihdr=struct.pack(">IIBBBBB",32,32,8,6,0,0,0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+_chunk(b"IHDR",ihdr)+_chunk(b"IDAT",zlib.compress(b"".join(rows),9))+_chunk(b"IEND",b""))
def _translations(path:Path)->dict[str,str]:
    if not path.exists(): return {}
    result={}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key,value=line.split("=",1);result[key]=value
    return result
def generate(root:Path=ROOT)->int:
    root=Path(root);bp_entities=root/"BP/entities";rp_entities=root/"RP/entity"
    bp_items=root/"BP/items";rp_textures=root/"RP/textures";atlas_path=rp_textures/"item_texture.json"
    bp_items.mkdir(parents=True,exist_ok=True);rp_textures.mkdir(parents=True,exist_ok=True)
    atlas=json.loads(atlas_path.read_text(encoding="utf-8")) if atlas_path.exists() else {"resource_pack_name":"ilha_viva","texture_name":"atlas.items","texture_data":{}}
    atlas.setdefault("texture_data",{})
    pt=_translations(root/"RP/texts/pt_BR.lang");en=_translations(root/"RP/texts/en_US.lang")
    generated=[]
    for behavior_path in sorted(bp_entities.glob("*.json")):
        behavior=json.loads(behavior_path.read_text(encoding="utf-8")).get("minecraft:entity",{})
        description=behavior.get("description",{})
        if description.get("is_spawnable") is not True: continue
        identifier=description.get("identifier","")
        if ":" not in identifier: raise ValueError("Entidade spawnável sem namespace: "+behavior_path.name)
        _,short_id=identifier.split(":",1)
        client_path=rp_entities/(behavior_path.stem+".entity.json")
        if not client_path.is_file(): raise FileNotFoundError("Client entity ausente: "+str(client_path))
        client=json.loads(client_path.read_text(encoding="utf-8")).get("minecraft:client_entity",{}).get("description",{})
        if client.get("identifier")!=identifier: raise ValueError("Client entity não corresponde: "+identifier)
        egg=client.get("spawn_egg",{});colors=[]
        for key in ("base_color","overlay_color"):
            value=egg.get(key,"")
            if not isinstance(value,str) or len(value)!=7 or value[0]!="#": raise ValueError("Cor do ovo inválida: "+identifier+"/"+key)
            colors.append(tuple(int(value[i:i+2],16) for i in (1,3,5)))
        item_id="ovo_"+short_id
        item={"format_version":"1.21.0","minecraft:item":{"description":{"identifier":"ilha:"+item_id,"menu_category":{"category":"nature"}},"components":{"minecraft:icon":{"texture":item_id},"minecraft:display_name":{"value":"item.ilha:"+item_id+".name"},"minecraft:max_stack_size":16,"minecraft:entity_placer":{"entity":identifier}}}}
        (bp_items/(item_id+".json")).write_text(json.dumps(item,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        _egg_png(rp_textures/"items"/(item_id+".png"),colors[0],colors[1])
        atlas["texture_data"][item_id]={"textures":"textures/items/"+item_id}
        pt_name=pt.get("entity."+identifier+".name",short_id.replace("_"," ").title())
        en_name=en.get("entity."+identifier+".name",pt_name)
        generated.append((item_id,pt_name,en_name))
    atlas_path.write_text(json.dumps(atlas,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    for lang,path in (("pt_BR.lang",root/"RP/texts/pt_BR.lang"),("en_US.lang",root/"RP/texts/en_US.lang")):
        path.parent.mkdir(parents=True,exist_ok=True)
        old=path.read_text(encoding="utf-8") if path.exists() else ""
        keys={"item.ilha:"+item_id+".name=" for item_id,_,_ in generated}
        lines=[line for line in old.splitlines() if not any(line.startswith(key) for key in keys)]
        for item_id,pt_name,en_name in generated:
            label=("Ovo de "+pt_name) if lang=="pt_BR.lang" else (en_name+" Spawn Egg")
            lines.append("item.ilha:"+item_id+".name="+label)
        path.write_text("\n".join(lines)+"\n",encoding="utf-8")
    return len(generated)
if __name__=="__main__": print(f"{generate()} ovos texturizados de entidades spawnáveis gerados.")
