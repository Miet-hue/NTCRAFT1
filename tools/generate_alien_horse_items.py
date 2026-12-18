#!/usr/bin/env python3
"""Gera ovos de invocação próprios, texturizados e funcionais para os cavalos alienígenas."""
from __future__ import annotations
import json, struct, zlib
from pathlib import Path
from generate_alien_horses import SPECIES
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
def generate(root:Path=ROOT)->int:
    root=Path(root);items=root/"BP/items";textures=root/"RP/textures";atlas_path=textures/"item_texture.json"
    items.mkdir(parents=True,exist_ok=True);textures.mkdir(parents=True,exist_ok=True)
    atlas=json.loads(atlas_path.read_text()) if atlas_path.exists() else {"resource_pack_name":"ilha_viva","texture_name":"atlas.items","texture_data":{}}
    atlas.setdefault("texture_data",{})
    for s in SPECIES:
        sid=s["id"];item_id="ovo_"+sid
        item={"format_version":"1.21.0","minecraft:item":{"description":{"identifier":"ilha:"+item_id,"menu_category":{"category":"nature"}},"components":{"minecraft:icon":{"texture":item_id},"minecraft:display_name":{"value":"item.ilha:"+item_id+".name"},"minecraft:max_stack_size":16,"minecraft:entity_placer":{"entity":"ilha:"+sid}}}}
        (items/(item_id+".json")).write_text(json.dumps(item,indent=2,ensure_ascii=False)+"\n")
        _egg_png(textures/"items"/(item_id+".png"),s["colors"][0],s["colors"][2])
        atlas["texture_data"][item_id]={"textures":"textures/items/"+item_id}
    atlas_path.write_text(json.dumps(atlas,indent=2,ensure_ascii=False)+"\n")
    for lang in ("pt_BR.lang","en_US.lang"):
        p=root/"RP/texts"/lang;p.parent.mkdir(parents=True,exist_ok=True)
        old=p.read_text() if p.exists() else ""
        lines=[line for line in old.splitlines() if not any(line.startswith("item.ilha:ovo_cavalo_"+s["id"]+".name=") for s in SPECIES)]
        for s in SPECIES:
            label="Ovo de "+s["name"] if lang=="pt_BR.lang" else s["en"]+" Spawn Egg"
            lines.append("item.ilha:ovo_cavalo_"+s["id"]+".name="+label)
        p.write_text("\n".join(lines)+"\n")
    return len(SPECIES)
if __name__=="__main__":print(f"{generate()} ovos de cavalos gerados.")
