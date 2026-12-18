#!/usr/bin/env python3
"""Gera sons e partículas luminosas originais para os cavalos alienígenas."""
from pathlib import Path
import json, math, subprocess
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RATE = 44100
SPECIES = {
    "cavalo_verdejante": {"freq": 620, "color": [0.28, 1.0, 0.48, 1.0], "timbre": "leaf"},
    "cavalo_violeta": {"freq": 440, "color": [0.66, 0.38, 1.0, 1.0], "timbre": "crystal"},
    "cavalo_rosado": {"freq": 740, "color": [1.0, 0.42, 0.68, 1.0], "timbre": "bell"},
}
EVENTS = {"ambient": 2, "neigh": 2, "step": 3, "gallop": 2, "jump": 1, "tame": 1}
PREFIX = "ilha.horse."
SOUND_ROOT = "sounds/mob/ilha/horses"

def tone(freq, duration, harmonics=(1.0, 0.25, 0.08), sweep_to=None):
    n = max(1, int(RATE * duration))
    t = np.arange(n, dtype=np.float64) / RATE
    end = freq if sweep_to is None else sweep_to
    phase = 2 * math.pi * (freq * t + (end - freq) * t * t / (2 * duration))
    out = sum(a * np.sin(phase * (i + 1)) for i, a in enumerate(harmonics))
    env = np.minimum(1.0, t / 0.015) * np.exp(-t / (duration * 0.72))
    return out * env

def synth(species, event, variant):
    spec = SPECIES[species]
    f = spec["freq"] * (1 + variant * 0.055)
    if event == "ambient":
        a = tone(f * 0.72, 0.48, (1, .32, .08), f * 0.9)
        b = tone(f * 1.12, 0.32, (1, .2), f * 0.94)
        out = np.zeros(int(RATE * 0.75)); out[:len(a)] += a
        out[int(.28*RATE):int(.28*RATE)+len(b)] += b
    elif event == "neigh":
        out = tone(f * 1.7, 0.78, (1, .48, .22, .08), f * (2.25 if variant == 0 else 1.45))
        out += .18 * tone(f * .82, .78, (1, .3), f * .55)
    elif event == "step":
        out = tone(92 + f * .035 + variant * 18, .105, (1, .12), 42 + f * .012)
        t = np.arange(len(out)) / RATE
        out += .08 * np.sin(2 * math.pi * (f * .5) * t) * np.exp(-t * 42)
    elif event == "gallop":
        out = np.zeros(int(RATE * .34))
        for i, at in enumerate((0, .105, .21)):
            hit = tone(118 + f * .045 + 12 * variant + i * 9, .105, (1, .12), 48 + f * .015)
            out[int(at*RATE):int(at*RATE)+len(hit)] += hit
    elif event == "jump":
        out = tone(f * 1.25, .32, (1, .35, .1), f * 2.0)
    else:
        out = tone(f * 1.5, .5, (1, .4, .12), f * 1.1)
    peak = float(np.max(np.abs(out))) or 1.0
    return (out / peak * .68).astype(np.float32)

def encode_ogg(samples, path):
    pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes()
    path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "s16le",
           "-ar", str(RATE), "-ac", "1", "-i", "pipe:0", "-c:a", "libvorbis",
           "-q:a", "4", str(path)]
    result = subprocess.run(cmd, input=pcm, capture_output=True)
    if result.returncode:
        raise RuntimeError("ffmpeg falhou ao gerar " + str(path) + ": " + result.stderr.decode("utf-8", "replace"))

def sound_definition():
    defs = {}
    for sid in SPECIES:
        for event, count in EVENTS.items():
            defs[PREFIX + sid + "." + event] = {
                "category": "neutral",
                "sounds": [{"name": f"{SOUND_ROOT}/{sid}/{event}{i+1}", "volume": 0.8 if event in ("step","gallop") else 1.0}
                           for i in range(count)]
            }
    return defs

def particle_definition(sid, color):
    return {
      "format_version": "1.10.0",
      "particle_effect": {
        "description": {
          "identifier": "ilha:" + sid + "_glow",
          "basic_render_parameters": {
            "material": "particles_add",
            "texture": "textures/particle/particles"
          }
        },
        "components": {
          "minecraft:emitter_rate_steady": {"spawn_rate": 5, "max_particles": 12},
          "minecraft:emitter_lifetime_expression": {"activation_expression": 1, "expiration_expression": 0.0},
          "minecraft:emitter_shape_sphere": {"radius": 0.42, "direction": [0, 1, 0]},
          "minecraft:particle_lifetime_expression": {"max_lifetime": 0.9},
          "minecraft:particle_initial_speed": 0.12,
          "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, 0.025, 0]},
          "minecraft:particle_appearance_billboard": {
            "size": [0.045, 0.045],
            "facing_camera_mode": "lookat_xyz",
            "uv": {"texture_width": 128, "texture_height": 128, "uv": [0, 0], "uv_size": [8, 8]},
            "tinting": {"color": color}
          }
        }
      }
    }

def build_json_assets(root=ROOT):
    root = Path(root)
    definitions_path = root / "RP/sounds/sound_definitions.json"
    definitions_path.parent.mkdir(parents=True, exist_ok=True)
    current = json.loads(definitions_path.read_text()) if definitions_path.exists() else {"format_version":"1.14.0","sound_definitions":{}}
    current.setdefault("format_version", "1.14.0")
    sounds = current.setdefault("sound_definitions", {})
    for key in list(sounds):
        if key.startswith(PREFIX): del sounds[key]
    sounds.update(sound_definition())
    definitions_path.write_text(json.dumps(current, indent=2) + "\n")

    mapping_path = root / "RP/sounds.json"
    mapping_path.parent.mkdir(parents=True, exist_ok=True)
    mapped = json.loads(mapping_path.read_text()) if mapping_path.exists() else {"entity_sounds":{"entities":{}}}
    entities = mapped.setdefault("entity_sounds", {}).setdefault("entities", {})
    for sid in SPECIES:
        entry = entities.setdefault("ilha:" + sid, {"volume":1.0,"pitch":[0.95,1.05],"events":{}})
        entry.setdefault("events", {})
        entry["events"].update({
          "ambient":{"sound":PREFIX+sid+".ambient","volume":0.75,"pitch":[0.92,1.08]},
          "hurt":{"sound":PREFIX+sid+".neigh","volume":0.8,"pitch":[0.94,1.06]},
          "death":{"sound":PREFIX+sid+".neigh","volume":0.9,"pitch":[0.9,1.0]},
          "step":{"sound":PREFIX+sid+".step","volume":0.65,"pitch":[0.92,1.08]}
        })
    mapping_path.write_text(json.dumps(mapped, indent=2) + "\n")

    for sid, spec in SPECIES.items():
        client_path = root / "RP/entity" / (sid + ".entity.json")
        client = json.loads(client_path.read_text())
        desc = client["minecraft:client_entity"]["description"]
        desc["sound_effects"] = {
          "horse_ambient": PREFIX+sid+".ambient",
          "horse_step": PREFIX+sid+".step",
          "horse_gallop": PREFIX+sid+".gallop",
          "horse_jump": PREFIX+sid+".jump",
          "horse_tame": PREFIX+sid+".tame"
        }
        desc["particle_effects"] = {
          "horse_glow": {"effect":"ilha:"+sid+"_glow", "locator":"body"}
        }
        client_path.write_text(json.dumps(client, indent=2, ensure_ascii=False) + "\n")

        animation_path = root / "RP/animations" / (sid + ".animation.json")
        anim_file = json.loads(animation_path.read_text())
        anims = anim_file["animations"]
        idle = anims["animation.ilha."+sid+".idle"]
        idle["particle_effects"] = [{"effect":"horse_glow","locator":"body","time":"0.0"}]
        idle["sound_effects"] = [{"effect":"horse_ambient","time":"0.4"}]
        walk = anims["animation.ilha."+sid+".walk"]
        walk["sound_effects"] = [{"effect":"horse_step","time":"0.0"},{"effect":"horse_step","time":"0.5"}]
        run = anims["animation.ilha."+sid+".run"]
        run["sound_effects"] = [{"effect":"horse_gallop","time":"0.0"},{"effect":"horse_gallop","time":"0.45"}]
        anim_file["animations"] = anims
        animation_path.write_text(json.dumps(anim_file, indent=2, ensure_ascii=False) + "\n")

        particle_path = root / "RP/particles" / (sid + "_glow.particle.json")
        particle_path.parent.mkdir(parents=True, exist_ok=True)
        particle_path.write_text(json.dumps(particle_definition(sid, spec["color"]), indent=2) + "\n")

def generate(root=ROOT):
    root = Path(root)
    build_json_assets(root)
    count = 0
    for sid in SPECIES:
        for event, variants in EVENTS.items():
            for i in range(variants):
                rel = f"{SOUND_ROOT}/{sid}/{event}{i+1}.ogg"
                encode_ogg(synth(sid, event, i), root / "RP" / rel)
                count += 1
    return count

if __name__ == "__main__":
    print(f"Áudio exclusivo gerado: {generate()} arquivos OGG; partículas luminosas: {len(SPECIES)}.")
