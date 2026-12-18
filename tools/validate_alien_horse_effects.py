#!/usr/bin/env python3
"""Validação final dos recursos de áudio e brilho dos cavalos."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
species=("cavalo_verdejante","cavalo_violeta","cavalo_rosado")
defs=json.loads((ROOT/"RP/sounds/sound_definitions.json").read_text())["sound_definitions"]
mapped=json.loads((ROOT/"RP/sounds.json").read_text())["entity_sounds"]["entities"]
errors=[]
for sid in species:
    client=json.loads((ROOT/"RP/entity"/(sid+".entity.json")).read_text())["minecraft:client_entity"]["description"]
    animations=json.loads((ROOT/"RP/animations"/(sid+".animation.json")).read_text())["animations"]
    expected={"ambient":2,"neigh":2,"step":3,"gallop":2,"jump":1,"tame":1}
    for event,count in expected.items():
        key="ilha.horse."+sid+"."+event
        entry=defs.get(key)
        if not entry or len(entry.get("sounds",[]))!=count: errors.append("Definição/variações de áudio inválidas: "+key); continue
        for sound in entry["sounds"]:
            if not (ROOT/"RP"/(sound["name"]+".ogg")).is_file(): errors.append("OGG ausente: "+sound["name"])
    for event in ("ambient","hurt","death","step"):
        key=mapped.get("ilha:"+sid,{}).get("events",{}).get(event,{}).get("sound")
        if not key or key not in defs: errors.append("Evento de entidade sem som: "+sid+"/"+event)
    if "horse_glow" not in client.get("particle_effects",{}): errors.append("Partícula não ligada ao cavalo: "+sid)
    particle=ROOT/"RP/particles"/(sid+"_glow.particle.json")
    if not particle.is_file(): errors.append("Arquivo de partícula ausente: "+str(particle))
    for gait in ("idle","walk","run"):
        a=animations.get("animation.ilha."+sid+"."+gait,{})
        if gait=="idle" and not a.get("particle_effects"): errors.append("Brilho idle ausente: "+sid)
        if gait in ("walk","run") and not a.get("sound_effects"): errors.append("Som de movimento ausente: "+sid+"/"+gait)
if errors:
    raise SystemExit("\n".join(errors))
print("Áudio e partículas dos três cavalos validados; 33 arquivos OGG esperados.")
