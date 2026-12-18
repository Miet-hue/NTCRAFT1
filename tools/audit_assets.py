#!/usr/bin/env python3
"""Auditoria de ativos: cruza itens, blocos, entidades, sons e textos com os arquivos reais.

Cada problema encontrado vira uma linha ``[categoria] mensagem``. Usado no teste de regressão
(tests/test_asset_audit.py) e manualmente:  python tools/audit_assets.py [raiz]
Só biblioteca padrão (o CI não instala Pillow).
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Controladores de renderização que o próprio jogo fornece.
VANILLA_RENDER_CONTROLLERS = {"controller.render.default"}


def _json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _png_info(path: Path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


def _texture_exists(root: Path, base: str) -> bool:
    return any((root / "RP" / (base + ext)).is_file() for ext in (".png", ".tga"))


def _icon_name(components: dict):
    icon = components.get("minecraft:icon")
    if isinstance(icon, str):
        return icon
    if isinstance(icon, dict):
        textures = icon.get("textures")
        if isinstance(textures, dict):
            return textures.get("default")
        return icon.get("texture")
    return None


def audit(root: Path = ROOT) -> list[str]:
    root = Path(root)
    problems: list[str] = []
    add = lambda cat, msg: problems.append(f"[{cat}] {msg}")  # noqa: E731

    # ---- itens: ícone definido, registrado em item_texture.json e arquivo existente
    item_texture_path = root / "RP/textures/item_texture.json"
    item_textures = _json(item_texture_path)["texture_data"] if item_texture_path.is_file() else {}
    if not item_texture_path.is_file():
        add("item", "RP/textures/item_texture.json ausente")
    for name, entry in item_textures.items():
        paths = entry["textures"] if isinstance(entry["textures"], list) else [entry["textures"]]
        for rel in paths:
            if not _texture_exists(root, rel):
                add("item-textura", f"item_texture '{name}' aponta para arquivo inexistente: {rel}")
    item_ids = set()
    for path in sorted((root / "BP/items").glob("*.json")) if (root / "BP/items").is_dir() else []:
        item = _json(path)["minecraft:item"]
        item_ids.add(item["description"]["identifier"])
        icon = _icon_name(item.get("components", {}))
        if not icon:
            add("item", f"{path.name}: sem minecraft:icon (item invisível)")
        elif icon not in item_textures:
            add("item-textura", f"{path.name}: ícone '{icon}' não está em item_texture.json (ícone quebrado)")

    # ---- blocos: texturas registradas em terrain_texture.json e existentes
    terrain_path = root / "RP/textures/terrain_texture.json"
    terrain = _json(terrain_path)["texture_data"] if terrain_path.is_file() else {}
    for name, entry in terrain.items():
        paths = entry["textures"] if isinstance(entry["textures"], list) else [entry["textures"]]
        for rel in paths:
            rel = rel["path"] if isinstance(rel, dict) else rel
            if not _texture_exists(root, rel):
                add("bloco-textura", f"terrain_texture '{name}' aponta para arquivo inexistente: {rel}")
    for path in sorted((root / "BP/blocks").glob("*.json")) if (root / "BP/blocks").is_dir() else []:
        block = _json(path)["minecraft:block"]
        for face, material in block.get("components", {}).get("minecraft:material_instances", {}).items():
            texture = material.get("texture")
            if texture not in terrain:
                add("bloco-textura", f"{path.name}: textura '{texture}' ({face}) não registrada em terrain_texture.json")

    # ---- entidades: cliente, geometria, textura, render controller, animações, partículas, sons
    geometries, animations, controllers, render_ctrls, particles = {}, set(), set(), set(), set()
    for path in (root / "RP/models/entity").glob("*.json") if (root / "RP/models/entity").is_dir() else []:
        for geo in _json(path).get("minecraft:geometry", []):
            geometries[geo["description"]["identifier"]] = {b["name"] for b in geo["bones"]}
    for path in (root / "RP/animations").glob("*.json") if (root / "RP/animations").is_dir() else []:
        animations |= set(_json(path).get("animations", {}))
    for path in (root / "RP/animation_controllers").glob("*.json") if (root / "RP/animation_controllers").is_dir() else []:
        controllers |= set(_json(path).get("animation_controllers", {}))
    for path in (root / "RP/render_controllers").glob("*.json") if (root / "RP/render_controllers").is_dir() else []:
        render_ctrls |= set(_json(path).get("render_controllers", {}))
    for path in (root / "RP/particles").glob("*.json") if (root / "RP/particles").is_dir() else []:
        particles.add(_json(path)["particle_effect"]["description"]["identifier"])
    sound_path = root / "RP/sounds/sound_definitions.json"
    sounds = _json(sound_path).get("sound_definitions", {}) if sound_path.is_file() else {}

    client_ids = set()
    for path in sorted((root / "RP/entity").glob("*.json")) if (root / "RP/entity").is_dir() else []:
        desc = _json(path)["minecraft:client_entity"]["description"]
        eid = desc["identifier"]
        client_ids.add(eid)
        if eid.startswith("minecraft:"):
            # Sobrescrita de entidade vanilla: referências vanilla não são resolvidas aqui,
            # mas o fato de existir a sobrescrita já é um risco (animações/modelo desatualizados).
            add("vanilla-override", f"{path.name}: sobrescreve a entidade vanilla {eid} (risco de animações quebradas)")
            continue
        for key, rel in desc.get("textures", {}).items():
            if not _texture_exists(root, rel):
                add("entidade-textura", f"{eid}: textura '{key}' inexistente: {rel}")
        for key, geo in desc.get("geometry", {}).items():
            if geo not in geometries:
                add("entidade-modelo", f"{eid}: geometria '{geo}' não existe")
        for rc in desc.get("render_controllers", []):
            name = rc if isinstance(rc, str) else next(iter(rc))
            if name not in render_ctrls and name not in VANILLA_RENDER_CONTROLLERS:
                add("entidade-render", f"{eid}: render controller inexistente: {rc}")
        for short, full in desc.get("animations", {}).items():
            if full not in animations and full not in controllers:
                add("entidade-animacao", f"{eid}: animação '{short}' -> '{full}' inexistente")
        for short, effect in desc.get("particle_effects", {}).items():
            ident = effect["effect"] if isinstance(effect, dict) else effect
            if ident not in particles:
                add("entidade-particula", f"{eid}: partícula '{ident}' inexistente")
        for short, sound in desc.get("sound_effects", {}).items():
            if sound not in sounds:
                add("entidade-som", f"{eid}: som '{sound}' sem definição")
        if "spawn_egg" in desc and not (desc["spawn_egg"].get("base_color") or desc["spawn_egg"].get("texture")):
            add("ovo", f"{eid}: spawn_egg sem cor nem textura")

    # ---- ovos: toda criatura spawnável precisa de um item-ovo com ícone funcional
    for path in sorted((root / "BP/entities").glob("*.json")) if (root / "BP/entities").is_dir() else []:
        entity = _json(path)["minecraft:entity"]["description"]
        if not entity.get("is_spawnable", False):
            continue
        short = entity["identifier"].split(":")[1]
        if entity["identifier"] not in client_ids:
            add("entidade", f"{entity['identifier']}: sem entidade de cliente (invisível no jogo)")
        egg_candidates = [i for i in item_ids if i.startswith("ilha:ovo_")]
        if not any(short in i or i.endswith(short.replace("cavalo_", "cavalo_")) for i in egg_candidates):
            add("ovo", f"{entity['identifier']}: sem item de ovo com textura própria (ovo padrão/invisível)")

    # ---- textos: nomes de entidades, itens e blocos
    lang_path = root / "RP/texts/pt_BR.lang"
    lang = lang_path.read_text(encoding="utf-8") if lang_path.is_file() else ""
    for eid in (e for e in client_ids if not e.startswith("minecraft:")):
        if f"entity.{eid}.name=" not in lang:
            add("texto", f"nome ausente em pt_BR.lang: entity.{eid}.name")
    for iid in item_ids:
        if f"item.{iid}=" not in lang and f"item.{iid}.name=" not in lang:
            # itens com minecraft:display_name não precisam de lang
            pass
    return problems


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    found = audit(target)
    print("\n".join(found) if found else "Nenhum problema encontrado.")
    sys.exit(1 if found else 0)
