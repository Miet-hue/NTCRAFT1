#!/usr/bin/env python3
"""Gera regras de spawn natural dos cavalos alienígenas no Overworld."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
SPECIES=("cavalo_verdejante","cavalo_violeta","cavalo_rosado")
def generate(root=ROOT):
    root=Path(root)
    for sid in SPECIES:
        biome_tags = ["plains","forest","meadow"] if sid=="cavalo_verdejante" else (["plains","flower_forest","grove"] if sid=="cavalo_violeta" else ["meadow","flower_forest","plains"])
        data={"format_version":"2.0.0","minecraft:spawn_rules":{"description":{"identifier":"ilha:"+sid,"population_control":"animal"},"conditions":[{"minecraft:spawns_on_surface":{},"minecraft:brightness_filter":{"min":7,"max":15,"adjust_for_weather":True},"minecraft:weight":{"default":3},"minecraft:herd":{"min_size":1,"max_size":2},"minecraft:biome_filter":{"any_of":[{"test":"has_biome_tag","operator":"==","value":tag} for tag in biome_tags]}}]}}
        path=root/"BP/spawn_rules"/(sid+".json"); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    return len(SPECIES)
if __name__=="__main__": print(f"{generate()} regras de spawn dos cavalos geradas.")
