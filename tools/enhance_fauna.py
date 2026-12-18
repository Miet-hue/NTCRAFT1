#!/usr/bin/env python3
"""Add taming and owner companion behaviors to generated Ilha Viva fauna."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
TAMING={
 "lumilu":{"items":["minecraft:glow_berries","minecraft:apple"],"chance":0.35},
 "bolhote":{"items":["minecraft:cod","minecraft:salmon"],"chance":0.40},
 "pedrino":{"items":["minecraft:amethyst_shard","minecraft:iron_ingot"],"chance":0.30}
}
def enhance(root=ROOT):
 root=Path(root);count=0
 for sid,spec in TAMING.items():
  path=root/"BP/entities"/(sid+".json");data=json.loads(path.read_text(encoding="utf-8"))
  entity=data["minecraft:entity"];components=entity["components"]
  components["minecraft:tameable"]={"probability":spec["chance"],"tame_items":spec["items"],"tame_event":{"event":"ilha:on_tame","target":"self"}}
  entity.setdefault("events",{})["ilha:on_tame"]={"add":{"component_groups":["ilha:tamed"]}}
  entity.setdefault("component_groups",{})["ilha:tamed"]={
   "minecraft:is_tamed":{},
   "minecraft:behavior.follow_owner":{"priority":4,"speed_multiplier":1.15,"start_distance":8,"stop_distance":2},
   "minecraft:behavior.owner_hurt_by_target":{"priority":1},
   "minecraft:behavior.owner_hurt_target":{"priority":2}
  }
  path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8");count+=1
 return count
if __name__=="__main__":print(f"Domesticação configurada em {enhance()} espécies.")
