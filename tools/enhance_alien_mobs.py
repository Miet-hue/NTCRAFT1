#!/usr/bin/env python3
"""Melhora os alienígenas fofos (Lumilu, Bolhote, Pedrino) DEPOIS de generate_fauna + enhance_fauna.

Roda no CI em sequência com os outros geradores (os JSONs gerados são sobrescritos a cada
execução, então melhorias precisam viver aqui, e não em edições manuais). É idempotente.

O que faz
  * corrige o ``idle``: Molang usa GRAUS em math.sin/cos; as constantes antigas eram radianos
    (oscilação de ~0,2°, invisível). Frequências agora fecham o ciclo da animação;
  * ``look``: a cabeça acompanha o alvo (jogador) ao olhar;
  * ``blink``: osso ``eyes`` separado da cabeça para piscar (escala Y), com ritmo por espécie;
  * ``joy``: pulinho e abanar de acessórios quando domesticado (propriedade ``ilha:tamed``);
  * cor própria do ovo de spawn por espécie (antes os três usavam a mesma).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_fauna import SPECIES  # noqa: E402

TAMED_PROPERTY = "ilha:tamed"
TAMED_QUERY = "q.property('" + TAMED_PROPERTY + "')"
IDLE_ANGLE = "query.anim_time * 180"      # 180°/s -> ciclo de 2 s, igual ao animation_length do idle
STRIDE = "query.anim_time * 38.17"        # passada: mesma fase que as pernas (distância percorrida)

# Ossos de acessório por espécie (já existem na geometria gerada).
ACCENTS = {
    "lumilu": ("sprout_left", "sprout_right"),
    "bolhote": ("fin", "crest"),
    "pedrino": ("horn_left", "horn_right", "tail"),
}
# (ciclo total, [(início do piscar, duração)]) em segundos: cada espécie pisca num ritmo diferente.
BLINK = {
    "lumilu": (4.0, [(3.55, 0.22)]),
    "bolhote": (3.0, [(2.2, 0.16), (2.52, 0.16)]),          # pisca duas vezes seguidas
    "pedrino": (5.0, [(4.5, 0.3)]),                            # piscar lento e sonolento
}
EYE_PIVOT = [0, 13.75, -8.5]


def _rot(x=0, y=0, z=0):
    return {"rotation": [x, y, z]}


def idle_bones(species: str) -> dict:
    a = IDLE_ANGLE
    bones = {
        "body": {"rotation": [f"math.sin({a}) * 1.4", 0, f"math.cos({a}) * 1.2"],
                 "position": [0, f"math.sin({a}) * 0.45", 0]},
        "head": _rot(f"math.sin({a} + 60) * 2.6", f"math.sin({a} * 2) * 3.0", f"math.sin({a}) * 2.0"),
    }
    if species == "lumilu":
        bones["sprout_left"] = _rot(f"math.sin({a} * 2) * 8.0")
        bones["sprout_right"] = _rot(f"math.sin({a} * 2 + 70) * -8.0")
    elif species == "bolhote":
        bones["fin"] = _rot(f"math.sin({a} * 2) * 9.0")
        bones["crest"] = _rot(f"math.sin({a} + 90) * 5.0")
    else:
        bones["tail"] = _rot(0, f"math.sin({a} * 2) * 14.0")
        bones["horn_left"] = _rot(0, 0, f"math.sin({a}) * 5.0")
        bones["horn_right"] = _rot(0, 0, f"math.sin({a} + 60) * -5.0")
    return bones


def walk_accents(species: str) -> dict:
    """Acessórios acompanham a passada (a versão antiga oscilava ~0,3° por bloco andado)."""
    s = STRIDE
    if species == "lumilu":
        return {"sprout_left": _rot(f"math.sin({s} * 2) * 12.0"),
                "sprout_right": _rot(f"math.sin({s} * 2 + 70) * -12.0")}
    if species == "bolhote":
        return {"fin": _rot(f"math.sin({s} * 2) * 14.0"), "crest": _rot(f"math.sin({s} + 90) * 6.0")}
    return {"tail": _rot(0, f"math.sin({s}) * 18.0")}


def look_bones() -> dict:
    return {"head": _rot("math.clamp(query.target_x_rotation, -30, 30)",
                         "math.clamp(query.target_y_rotation, -45, 45)")}


def blink_keyframes(species: str) -> tuple[float, dict]:
    cycle, blinks = BLINK[species]
    frames = {"0.0": [1, 1, 1]}
    for start, length in blinks:
        frames[f"{start:.2f}"] = [1, 1, 1]
        frames[f"{start + length * 0.45:.2f}"] = [1, 0.08, 1]
        frames[f"{start + length:.2f}"] = [1, 1, 1]
    frames[f"{cycle:.1f}"] = [1, 1, 1]
    return cycle, frames


def joy_bones(species: str) -> dict:
    b = "query.anim_time * 360"             # 1 ciclo por segundo
    bones = {
        "body": {"position": [0, "math.abs(math.sin(query.anim_time * 180)) * 1.1", 0],
                 "rotation": [0, 0, f"math.sin({b}) * 2.5"]},
        "head": _rot(f"math.sin({b} * 2) * 3.0", 0, f"math.sin({b}) * 4.0"),
    }
    for name in ACCENTS[species]:
        flip = -1 if name.endswith("right") else 1
        if name == "tail":
            bones[name] = _rot(0, f"math.sin({b} * 3) * 28.0")
        else:
            bones[name] = _rot(f"math.sin({b} * 2) * {18 * flip}.0")
    return bones


def enhanced_animations(species: str, base: dict) -> dict:
    """Devolve o arquivo de animações com idle corrigido, walk refinado e look/blink/joy novos."""
    data = json.loads(json.dumps(base))
    prefix = f"animation.ilha.{species}."
    animations = data["animations"]
    animations[prefix + "idle"]["bones"] = idle_bones(species)
    walk = animations[prefix + "walk"]["bones"]
    walk.update(walk_accents(species))
    walk["head"] = _rot(f"math.sin({STRIDE} * 2) * 3.5", 0, f"math.sin({STRIDE}) * 2.0")
    animations[prefix + "look"] = {"loop": True, "bones": look_bones()}
    cycle, frames = blink_keyframes(species)
    animations[prefix + "blink"] = {"loop": True, "animation_length": cycle, "bones": {"eyes": {"scale": frames}}}
    animations[prefix + "joy"] = {"loop": True, "animation_length": 1.0, "bones": joy_bones(species)}
    return data


def patched_geometry(geometry: dict) -> dict:
    """Move olhos e pupilas da cabeça para o osso ``eyes`` (permite piscar sem deformar a cabeça)."""
    data = json.loads(json.dumps(geometry))
    bones = data["minecraft:geometry"][0]["bones"]
    if any(bone["name"] == "eyes" for bone in bones):
        return data
    head = next(bone for bone in bones if bone["name"] == "head")
    eyes = [cube for cube in head["cubes"] if cube["origin"][1] >= 13 and cube["origin"][2] <= -8.5]
    head["cubes"] = [cube for cube in head["cubes"] if cube not in eyes]
    head_index = bones.index(head)
    bones.insert(head_index + 1, {"name": "eyes", "parent": "head", "pivot": list(EYE_PIVOT), "cubes": eyes})
    return data


def patched_client(client: dict, species: str, spec: dict) -> dict:
    data = json.loads(json.dumps(client))
    description = data["minecraft:client_entity"]["description"]
    animations = description["animations"]
    animations.update({name: f"animation.ilha.{species}.{name}" for name in ("look", "blink", "joy")})
    animate = ["movement", "look", "blink", {"joy": TAMED_QUERY}]
    description["scripts"]["animate"] = animate
    colors = spec["colors"]
    description["spawn_egg"] = {"base_color": "#%02X%02X%02X" % colors[0],
                                "overlay_color": "#%02X%02X%02X" % colors[7]}
    return data


def patched_behavior(behavior: dict) -> dict:
    """Propriedade sincronizada com o cliente que diz se o mob já foi domesticado."""
    data = json.loads(json.dumps(behavior))
    entity = data["minecraft:entity"]
    entity["description"]["properties"] = {TAMED_PROPERTY: {"type": "bool", "default": False, "client_sync": True}}
    event = entity.setdefault("events", {}).setdefault("ilha:on_tame", {})
    event["set_property"] = {TAMED_PROPERTY: True}
    return data


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _save(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def enhance(root: Path = ROOT) -> int:
    root = Path(root)
    count = 0
    for spec in SPECIES:
        sid = spec["id"]
        paths = {
            "bp": root / "BP/entities" / f"{sid}.json",
            "client": root / "RP/entity" / f"{sid}.entity.json",
            "geo": root / "RP/models/entity" / f"{sid}.geo.json",
            "anim": root / "RP/animations" / f"{sid}.animation.json",
        }
        _save(paths["bp"], patched_behavior(_load(paths["bp"])))
        _save(paths["client"], patched_client(_load(paths["client"]), sid, spec))
        _save(paths["geo"], patched_geometry(_load(paths["geo"])))
        _save(paths["anim"], enhanced_animations(sid, _load(paths["anim"])))
        count += 1
    return count


if __name__ == "__main__":
    print(f"Animações e detalhes aprimorados em {enhance()} espécies.")
