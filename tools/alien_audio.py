#!/usr/bin/env python3
"""Sintetiza os sons ORIGINAIS dos mobs alienígenas da Ilha Viva (sem amostras de terceiros).

Cada espécie tem uma "voz" própria, gerada por síntese aditiva/subtrativa com NumPy:
  * Lumilu  - gorjeio de folha: glissandos senoidais suaves com vibrato;
  * Bolhote - bolhas: senoides com subida exponencial de frequência e queda rápida;
  * Pedrino - ronronar pedregoso: onda serrilhada grave modulada + tilintar de gema.

Tudo é determinístico: o ruído vem de um hash inteiro (nunca de ``random``) e o codificador
usa flags bitexact. Os .ogg resultantes ficam VERSIONADOS em ``RP/sounds/mob/ilha``; as
Actions só validam, não regeneram (não dependem de ffmpeg no runner).

Uso (precisa de ffmpeg com libvorbis):  python tools/alien_audio.py
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SAMPLE_RATE = 44100
SOUND_DIR = "sounds/mob/ilha"          # relativo a RP/
DEFINITION_PREFIX = "ilha.mob."        # evita colisão com "ilha.o_reflexo.*" (branch de áudio do chefe)

# Quantas variações de cada evento existem por criatura.
EVENTS = {
    "lumilu":  {"ambient": 2, "hurt": 2, "death": 1, "step": 3, "happy": 1},
    "bolhote": {"ambient": 2, "hurt": 2, "death": 1, "step": 3, "happy": 1},
    "pedrino": {"ambient": 2, "hurt": 2, "death": 1, "step": 3, "happy": 1},
}
# Pico alvo por tipo de evento (0..1): passos baixos, gritos mais fortes.
TARGET_PEAK = {"ambient": 0.60, "hurt": 0.75, "death": 0.70, "step": 0.45, "happy": 0.55,
               "jump": 0.55, "land": 0.60, "gallop": 0.55}
# Volume/pitch aplicados no sounds.json (por evento).
EVENT_MIX = {
    "ambient": {"volume": 0.85, "pitch": [0.94, 1.08]},
    "hurt": {"volume": 1.0, "pitch": [0.95, 1.06]},
    "death": {"volume": 1.0, "pitch": [0.97, 1.03]},
    "step": {"volume": 0.55, "pitch": [0.92, 1.1]},
}


# ------------------------------------------------------------------ blocos básicos de síntese
def time_axis(duration: float) -> np.ndarray:
    return np.arange(int(round(SAMPLE_RATE * duration)), dtype=np.float64) / SAMPLE_RATE


def noise(count: int, seed: int) -> np.ndarray:
    """Ruído branco em [-1, 1] por hash inteiro: idêntico em qualquer máquina/versão de NumPy."""
    idx = np.arange(count, dtype=np.uint64)
    mask = np.uint64(0xFFFFFFFF)
    x = (idx * np.uint64(374761393) + np.uint64(seed & 0xFFFFFFFF) * np.uint64(668265263)) & mask
    x = ((x ^ (x >> np.uint64(13))) * np.uint64(1274126177)) & mask
    x = x ^ (x >> np.uint64(16))
    return x.astype(np.float64) / 2147483647.5 - 1.0


def sweep(f0: float, f1: float, t: np.ndarray, curve: float = 1.0) -> np.ndarray:
    """Curva de frequência de f0 a f1 ao longo de ``t`` (curve>1 concentra a mudança no início)."""
    if len(t) == 0:
        return t
    pos = (t / max(t[-1], 1e-9)) ** (1.0 / curve)
    return f0 * (f1 / f0) ** pos


def tone(freq, harmonics=((1, 1.0),), vibrato=(0.0, 0.0)) -> np.ndarray:
    """Oscilador por soma de harmônicos; ``freq`` pode ser escalar ou curva por amostra."""
    freq = np.asarray(freq, dtype=np.float64)
    n = len(freq)
    t = np.arange(n) / SAMPLE_RATE
    rate, depth = vibrato
    if np.any(np.asarray(depth)):               # depth pode ser escalar ou curva por amostra
        freq = freq * (1.0 + depth * np.sin(2 * math.pi * rate * t))
    phase = 2 * math.pi * np.cumsum(freq) / SAMPLE_RATE
    out = np.zeros(n)
    for number, amp in harmonics:
        out += amp * np.sin(number * phase)
    return out


def envelope(n: int, attack: float, decay: float, floor: float = 0.0) -> np.ndarray:
    """Ataque linear + queda exponencial (``decay`` = constante de tempo em segundos)."""
    t = np.arange(n) / SAMPLE_RATE
    rise = np.clip(t / max(attack, 1e-4), 0.0, 1.0)
    return (rise * (floor + (1.0 - floor) * np.exp(-t / max(decay, 1e-4))))


def lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    a = 1.0 - math.exp(-2 * math.pi * cutoff / SAMPLE_RATE)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc)
        y[i] = acc
    return y


def highpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    return x - lowpass(x, cutoff)


def bandpass(x: np.ndarray, low: float, high: float) -> np.ndarray:
    return lowpass(highpass(x, low), high)


def place(canvas: np.ndarray, sound: np.ndarray, start: float) -> None:
    i = int(round(start * SAMPLE_RATE))
    j = min(len(canvas), i + len(sound))
    if j > i:
        canvas[i:j] += sound[: j - i]


def finish(x: np.ndarray, peak: float) -> np.ndarray:
    """Fades curtos (sem cliques), remove DC e normaliza o pico para ``peak``."""
    x = x - np.mean(x)
    fade_in = min(len(x) // 8, int(0.003 * SAMPLE_RATE))
    fade_out = min(len(x) // 4, int(0.012 * SAMPLE_RATE))
    if fade_in:
        x[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    if fade_out:
        x[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)
    top = float(np.max(np.abs(x))) or 1.0
    return (x * (peak / top)).astype(np.float32)


def bubble(f0: float, duration: float, rise: float = 1.9, seed: int = 0) -> np.ndarray:
    """Estouro de bolha: senoide que sobe exponencialmente e some rápido."""
    t = time_axis(duration)
    freq = f0 * (1.0 + (rise - 1.0) * (1.0 - np.exp(-t / (duration * 0.35))))
    body = tone(freq, ((1, 1.0), (2, 0.18)))
    return body * envelope(len(t), 0.004, duration * 0.32)


def chime(f0: float, duration: float) -> np.ndarray:
    """Sino cristalino: parciais inarmônicos com queda exponencial."""
    t = time_axis(duration)
    base = tone(np.full(len(t), f0), ((1, 1.0), (2.76, 0.30), (5.4, 0.10)))
    return base * envelope(len(t), 0.003, duration * 0.35)


# ------------------------------------------------------------------ Lumilu (folhas / gorjeio)
def _chirp(f0, f1, dur, vib_rate=11.0, vib_depth=0.02, soft=0.2):
    t = time_axis(dur)
    voice = tone(sweep(f0, f1, t), ((1, 1.0), (2, 0.25), (3, 0.07)), (vib_rate, vib_depth))
    envelope_shape = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.8
    air = highpass(noise(len(t), int(f0)), 3000.0) * soft * 0.08
    return (voice + air) * envelope_shape


def lumilu_sound(event: str, v: int) -> np.ndarray:
    if event == "ambient":
        out = np.zeros(int(SAMPLE_RATE * 0.48))
        notes = ((620, 860, 0.15, 0.0), (860, 700, 0.12, 0.16)) if v == 0 else \
                ((720, 980, 0.10, 0.0), (980, 560, 0.20, 0.11))
        for f0, f1, dur, at in notes:
            place(out, _chirp(f0, f1, dur), at)
        return out
    if event == "hurt":
        return _chirp(1150 - v * 120, 520, 0.2, 30.0, 0.04)
    if event == "death":
        t = time_axis(0.85)
        freq = sweep(820, 170, t, 0.8)
        voice = tone(freq, ((1, 1.0), (2, 0.3)), (7.0, 0.05 + 0.08 * (t / t[-1])))
        return voice * (1.0 - t / t[-1]) ** 1.3
    if event == "step":
        t = time_axis(0.075)
        thump = tone(sweep(190 - v * 22, 105, t), ((1, 1.0),)) * envelope(len(t), 0.002, 0.018)
        leaf = lowpass(noise(len(t), 40 + v), 1100.0) * envelope(len(t), 0.001, 0.014) * 0.9
        return thump * 0.8 + leaf
    out = np.zeros(int(SAMPLE_RATE * 0.55))          # happy: arpejo de sinos
    for k, f in enumerate((660, 880, 1100, 1320)):
        place(out, chime(f, 0.2), k * 0.085)
    return out


# ------------------------------------------------------------------ Bolhote (bolhas)
def bolhote_sound(event: str, v: int) -> np.ndarray:
    if event == "ambient":
        out = np.zeros(int(SAMPLE_RATE * 0.55))
        plan = ((420, 0.0, 0.09), (560, 0.12, 0.08), (690, 0.26, 0.11)) if v == 0 else \
               ((380, 0.0, 0.16), (620, 0.22, 0.07))
        for f0, at, dur in plan:
            place(out, bubble(f0, dur, 1.9, v), at)
        return out
    if event == "hurt":
        out = np.zeros(int(SAMPLE_RATE * 0.32))
        t = time_axis(0.3)
        gurgle = bandpass(noise(len(t), 9 + v), 280.0, 1100.0) * (0.55 + 0.45 * np.sin(2 * math.pi * 19 * t))
        place(out, gurgle * envelope(len(t), 0.004, 0.12), 0.0)
        place(out, bubble(760 - v * 90, 0.18, 0.55, v), 0.02)       # bolha que "cai" (rise < 1)
        return out
    if event == "death":
        out = np.zeros(int(SAMPLE_RATE * 1.05))
        at, f0 = 0.0, 620.0
        for k in range(7):
            dur = 0.07 + 0.012 * k
            place(out, bubble(f0, dur, 1.7, k) * (1.0 - k / 8.0), at)
            at += 0.09 + 0.025 * k
            f0 *= 0.86
        t = time_axis(0.9)
        place(out, bandpass(noise(len(t), 77), 200.0, 800.0) * envelope(len(t), 0.01, 0.35) * 0.35, 0.0)
        return out
    if event == "step":
        t = time_axis(0.07)
        out = lowpass(noise(len(t), 15 + v), 700.0 + v * 150) * envelope(len(t), 0.002, 0.02)
        pop = bubble(330 + v * 60, 0.05, 1.5, v)
        out[: len(pop)] += 0.5 * pop[: len(out)]
        return out
    out = np.zeros(int(SAMPLE_RATE * 0.5))           # happy: bolhas ascendentes
    for k, f in enumerate((440, 554, 660, 880)):
        place(out, bubble(f, 0.1, 1.6, k), k * 0.09)
    return out


# ------------------------------------------------------------------ Pedrino (pedra / ronronar)
def _purr(f0, dur, rate=22.0):
    t = time_axis(dur)
    freq = f0 * (1.0 + 0.12 * t / dur)
    voice = tone(freq, ((1, 1.0), (2, 0.6), (3, 0.4), (4, 0.25), (5, 0.15)))
    voice = lowpass(voice, 900.0)
    am = 0.5 + 0.45 * (np.sin(2 * math.pi * rate * t) > 0)      # pulsos do ronronar
    gem = tone(np.full(len(t), 1800.0), ((1, 1.0),)) * envelope(len(t), 0.02, dur * 0.4) * 0.07
    return (voice * am) * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.6 + gem


def pedrino_sound(event: str, v: int) -> np.ndarray:
    if event == "ambient":
        if v == 0:
            return _purr(150, 0.55)
        out = np.zeros(int(SAMPLE_RATE * 0.5))
        place(out, _purr(170, 0.2, 26.0), 0.0)
        place(out, _purr(140, 0.24, 26.0), 0.26)
        return out
    if event == "hurt":
        t = time_axis(0.24)
        grunt = tone(sweep(230 - v * 25, 120, t), ((1, 1.0), (2, 0.7), (3, 0.4)))
        grunt = lowpass(grunt, 1200.0) + lowpass(noise(len(t), 5 + v), 900.0) * 0.25
        return grunt * envelope(len(t), 0.004, 0.14)
    if event == "death":
        t = time_axis(0.95)
        rumble = lowpass(tone(sweep(165, 55, t), ((1, 1.0), (2, 0.6), (3, 0.3))), 700.0)
        crumble = np.zeros(len(t))
        for k in range(9):                                   # cliques de pedrinhas caindo
            place(crumble, bandpass(noise(900, 300 + k), 1500.0, 4200.0) * 0.5 * np.hanning(900),
                  0.1 + 0.09 * k)
        return rumble * (1.0 - t / t[-1]) ** 1.2 + crumble * 0.6
    if event == "step":
        t = time_axis(0.06)
        tap = bandpass(noise(len(t), 61 + v), 1400.0, 3600.0) * envelope(len(t), 0.001, 0.008)
        thud = tone(sweep(110 - v * 10, 70, t), ((1, 1.0),)) * envelope(len(t), 0.002, 0.02)
        return tap * 0.9 + thud
    out = np.zeros(int(SAMPLE_RATE * 0.6))                   # happy: ronronar + sino de gema
    place(out, _purr(165, 0.4, 24.0), 0.0)
    place(out, chime(1568, 0.25), 0.1)
    place(out, chime(2093, 0.25), 0.22)
    return out


VOICES = {"lumilu": lumilu_sound, "bolhote": bolhote_sound, "pedrino": pedrino_sound}


# ------------------------------------------------------------------ catálogo, definições e gravação
def synthesize(creature: str, event: str, variant: int) -> np.ndarray:
    """Amostras float32 mono, normalizadas, de um som específico."""
    raw = VOICES[creature](event, variant)
    return finish(np.asarray(raw, dtype=np.float64), TARGET_PEAK[event])


def sound_files(registry: dict | None = None):
    """Itera ``(criatura, evento, variante, caminho_relativo_ao_RP_sem_extensão)``."""
    for creature, events in (registry or EVENTS).items():
        for event, count in events.items():
            for variant in range(count):
                yield creature, event, variant, f"{SOUND_DIR}/{creature}/{event}{variant + 1}"


def definition_name(creature: str, event: str) -> str:
    return f"{DEFINITION_PREFIX}{creature}.{event}"


def build_definitions(registry: dict | None = None) -> dict:
    definitions: dict = {}
    for creature, event, variant, path in sound_files(registry):
        entry = definitions.setdefault(definition_name(creature, event), {"category": "neutral", "sounds": []})
        entry["sounds"].append({"name": path, "volume": 1.0})
    return {"format_version": "1.14.0", "sound_definitions": definitions}


def build_sounds_json(registry: dict | None = None) -> dict:
    entities = {}
    for creature, events in (registry or EVENTS).items():
        mapped = {}
        for event in ("ambient", "hurt", "death", "step"):
            if event in events:
                mapped[event] = {"sound": definition_name(creature, event), **EVENT_MIX[event]}
        entities[f"ilha:{creature}"] = {"volume": 1.0, "pitch": [0.95, 1.05], "events": mapped}
    return {"entity_sounds": {"entities": entities}}


def encode_ogg(samples: np.ndarray, destination: Path) -> None:
    pcm = (np.clip(samples, -1.0, 1.0) * 32767.0).astype("<i2").tobytes()
    destination.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "s16le", "-ar", str(SAMPLE_RATE),
               "-ac", "1", "-i", "pipe:0", "-c:a", "libvorbis", "-q:a", "4",
               "-fflags", "+bitexact", "-flags:a", "+bitexact", str(destination)]
    result = subprocess.run(command, input=pcm, capture_output=True)
    if result.returncode != 0:
        raise SystemExit("ffmpeg falhou: " + result.stderr.decode("utf-8", "replace"))


def merge_json(path: Path, generated: dict, section: tuple, owned_prefix: str) -> None:
    """Atualiza só as chaves que começam com ``owned_prefix``; entradas de terceiros ficam intactas
    (ex.: ``ilha.o_reflexo.*`` da branch de áudio do chefe)."""
    current = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    node, fresh = current, generated
    for key in section:
        node = node.setdefault(key, {})
        fresh = fresh[key]
    for stale in [key for key in node if key.startswith(owned_prefix)]:
        del node[stale]
    node.update(fresh)
    for key, value in generated.items():
        current.setdefault(key, value)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(current, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def generate(root: Path = ROOT, registry: dict | None = None) -> int:
    root = Path(root)
    count = 0
    for creature, event, variant, rel in sound_files(registry):
        encode_ogg(synthesize(creature, event, variant), root / "RP" / (rel + ".ogg"))
        count += 1
    merge_json(root / "RP/sounds/sound_definitions.json", build_definitions(registry),
               ("sound_definitions",), DEFINITION_PREFIX)
    merge_json(root / "RP/sounds.json", build_sounds_json(registry), ("entity_sounds", "entities"), "ilha:")
    return count


if __name__ == "__main__":
    print(f"Sons gerados: {generate()} arquivos .ogg + sound_definitions.json + sounds.json")
