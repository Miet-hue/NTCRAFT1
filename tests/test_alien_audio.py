import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import alien_audio as audio  # noqa: E402

RP = ROOT / "RP"


def ogg_vorbis_info(data: bytes):
    """(canais, taxa) do cabeçalho de identificação Vorbis; levanta se não for OGG/Vorbis."""
    if data[:4] != b"OggS":
        raise AssertionError("não começa com OggS")
    i = data.find(b"\x01vorbis")
    if i < 0:
        raise AssertionError("cabeçalho Vorbis ausente")
    return data[i + 11], int.from_bytes(data[i + 12:i + 16], "little")


class SynthesisTests(unittest.TestCase):
    def test_every_sound_is_deterministic_finite_and_audible(self):
        for creature, event, variant, _ in audio.sound_files():
            with self.subTest(creature=creature, event=event, variant=variant):
                a = audio.synthesize(creature, event, variant)
                b = audio.synthesize(creature, event, variant)
                self.assertTrue(np.array_equal(a, b), "síntese não determinística")
                self.assertTrue(np.all(np.isfinite(a)))
                peak = float(np.max(np.abs(a)))
                self.assertGreater(peak, 0.3)
                self.assertLessEqual(peak, 0.99, "risco de clipping")
                self.assertGreater(float(np.sqrt(np.mean(a.astype(np.float64) ** 2))), 0.02, "som quase mudo")
                seconds = len(a) / audio.SAMPLE_RATE
                self.assertTrue(0.04 <= seconds <= 1.3, f"duração fora do esperado: {seconds:.2f}s")

    def test_variants_are_actually_different(self):
        for creature, events in audio.EVENTS.items():
            for event, count in events.items():
                if count < 2:
                    continue
                with self.subTest(creature=creature, event=event):
                    sounds = [audio.synthesize(creature, event, v) for v in range(count)]
                    for i in range(count):
                        for j in range(i + 1, count):
                            same = len(sounds[i]) == len(sounds[j]) and np.array_equal(sounds[i], sounds[j])
                            self.assertFalse(same, "duas variações idênticas")

    def test_each_creature_has_its_own_voice(self):
        for event in ("ambient", "hurt", "death", "step", "happy"):
            clips = [audio.synthesize(c, event, 0) for c in audio.EVENTS]
            for i in range(len(clips)):
                for j in range(i + 1, len(clips)):
                    same = len(clips[i]) == len(clips[j]) and np.array_equal(clips[i], clips[j])
                    self.assertFalse(same, f"duas criaturas com o mesmo som de {event}")

    def test_noise_is_integer_hash_in_range(self):
        n1, n2 = audio.noise(4096, 7), audio.noise(4096, 7)
        self.assertTrue(np.array_equal(n1, n2))
        self.assertFalse(np.array_equal(n1, audio.noise(4096, 8)))
        self.assertTrue(-1.0 <= n1.min() and n1.max() <= 1.0)
        self.assertLess(abs(float(n1.mean())), 0.05)


class DefinitionTests(unittest.TestCase):
    def setUp(self):
        self.definitions = json.loads((RP / "sounds/sound_definitions.json").read_text(encoding="utf-8"))
        self.sounds_json = json.loads((RP / "sounds.json").read_text(encoding="utf-8"))

    def test_definition_format_and_ownership(self):
        self.assertEqual(self.definitions["format_version"], "1.14.0")
        ours = {k: v for k, v in self.definitions["sound_definitions"].items() if k.startswith(audio.DEFINITION_PREFIX)}
        expected = audio.build_definitions()["sound_definitions"]
        self.assertEqual(set(ours), set(expected), "definições do repositório divergem do gerador")
        for key, entry in ours.items():
            self.assertEqual(entry["category"], "neutral", key)
            self.assertEqual(entry["sounds"], expected[key]["sounds"], key)

    def test_every_referenced_file_exists_and_is_mono_vorbis(self):
        for creature, event, variant, rel in audio.sound_files():
            path = RP / (rel + ".ogg")
            with self.subTest(file=rel):
                self.assertTrue(path.is_file(), f"arquivo ausente: {rel}.ogg")
                data = path.read_bytes()
                self.assertTrue(500 < len(data) < 60000, f"tamanho suspeito: {len(data)} bytes")
                self.assertEqual(ogg_vorbis_info(data), (1, audio.SAMPLE_RATE))

    def test_no_orphan_ogg_files(self):
        # Considera todas as definições do RP, inclusive sons adicionados por
        # geradores independentes (como os cavalos alienígenas).
        referenced = set()
        for definition in self.definitions["sound_definitions"].values():
            for sound in definition.get("sounds", []):
                entries = sound if isinstance(sound, list) else [sound]
                for entry in entries:
                    name = entry.get("name") if isinstance(entry, dict) else entry
                    if isinstance(name, str):
                        referenced.add(RP / (name if name.endswith(".ogg") else name + ".ogg"))
        for path in sorted((RP / audio.SOUND_DIR).rglob("*.ogg")):
            self.assertIn(path, referenced, f"arquivo órfão (não está em nenhuma definição): {path}")

    def test_sounds_json_maps_every_creature_to_existing_definitions(self):
        entities = self.sounds_json["entity_sounds"]["entities"]
        defined = self.definitions["sound_definitions"]
        for creature in audio.EVENTS:
            with self.subTest(creature=creature):
                entry = entities["ilha:" + creature]
                self.assertEqual(set(entry["events"]), {"ambient", "hurt", "death", "step"})
                for event, mapping in entry["events"].items():
                    self.assertIn(mapping["sound"], defined)
                    self.assertTrue(0 < mapping["volume"] <= 1.0)
                    low, high = mapping["pitch"]
                    self.assertTrue(0.5 <= low < high <= 1.5)

    def test_merge_preserves_foreign_definitions_and_is_idempotent(self):
        foreign = {"format_version": "1.14.0", "sound_definitions": {
            "ilha.o_reflexo.fala_01": {"category": "hostile", "sounds": [{"name": "sounds/o_reflexo/fala_01", "volume": 1}]},
            "ilha.mob.lumilu.stale": {"category": "neutral", "sounds": []}}}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "RP/sounds/sound_definitions.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(foreign), encoding="utf-8")
            for _ in range(2):
                audio.merge_json(path, audio.build_definitions(), ("sound_definitions",), audio.DEFINITION_PREFIX)
            first = path.read_text(encoding="utf-8")
            audio.merge_json(path, audio.build_definitions(), ("sound_definitions",), audio.DEFINITION_PREFIX)
            self.assertEqual(first, path.read_text(encoding="utf-8"), "merge não é idempotente")
            merged = json.loads(first)["sound_definitions"]
            self.assertIn("ilha.o_reflexo.fala_01", merged, "entrada de terceiros foi apagada")
            self.assertNotIn("ilha.mob.lumilu.stale", merged, "entrada obsoleta não foi removida")
            self.assertIn("ilha.mob.pedrino.step", merged)


if __name__ == "__main__":
    unittest.main()
