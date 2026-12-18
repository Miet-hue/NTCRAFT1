import json
import math
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import enhance_alien_mobs as enhancer  # noqa: E402
import enhance_fauna  # noqa: E402
import generate_fauna  # noqa: E402

SPECIES_IDS = [s["id"] for s in generate_fauna.SPECIES]


def molang(expression, anim_time=0.0, tx=0.0, ty=0.0):
    """Avalia o subconjunto de Molang usado nas animações. math.sin/cos recebem GRAUS, como no jogo."""
    if not isinstance(expression, str):
        return float(expression)
    text = expression.replace("query.anim_time", "anim_time")
    text = text.replace("query.target_x_rotation", "tx").replace("query.target_y_rotation", "ty")
    text = re.sub(r"math\.(\w+)\(", r"m_\1(", text)
    env = {
        "anim_time": anim_time, "tx": tx, "ty": ty,
        "m_sin": lambda x: math.sin(math.radians(x)), "m_cos": lambda x: math.cos(math.radians(x)),
        "m_abs": abs, "m_clamp": lambda v, lo, hi: max(lo, min(hi, v)),
    }
    return float(eval(text, {"__builtins__": {}}, env))  # noqa: S307 - entrada controlada pelo teste


def channel(bone, name, t, **kw):
    return [molang(v, t, **kw) for v in bone.get(name, [0, 0, 0])]


class AlienMobTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls._tmp.name)
        generate_fauna.generate(cls.root)
        enhance_fauna.enhance(cls.root)
        enhancer.enhance(cls.root)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def load(self, rel):
        return json.loads((self.root / rel).read_text(encoding="utf-8"))

    def animations(self, sid):
        return self.load(f"RP/animations/{sid}.animation.json")["animations"]

    def bones(self, sid):
        return {b["name"] for b in self.load(f"RP/models/entity/{sid}.geo.json")["minecraft:geometry"][0]["bones"]}

    def test_idle_motion_is_visible_and_loops_cleanly(self):
        """Regressão: o idle antigo usava radianos em Molang (graus) e oscilava ~0,2°."""
        for sid in SPECIES_IDS:
            idle = self.animations(sid)[f"animation.ilha.{sid}.idle"]
            length = idle["animation_length"]
            samples = [i * length / 40 for i in range(41)]
            with self.subTest(species=sid):
                body_y = [channel(idle["bones"]["body"], "position", t)[1] for t in samples]
                self.assertGreaterEqual(max(body_y) - min(body_y), 0.5, "respiração imperceptível")
                head_pitch = [channel(idle["bones"]["head"], "rotation", t)[0] for t in samples]
                self.assertGreaterEqual(max(head_pitch) - min(head_pitch), 3.0, "cabeça parada")
                for name, bone in idle["bones"].items():
                    for prop in ("rotation", "position"):
                        first, last = channel(bone, prop, 0.0), channel(bone, prop, length)
                        for a, b in zip(first, last):
                            self.assertAlmostEqual(a, b, places=4, msg=f"salto no loop: {name}.{prop}")
                accents = [n for n in idle["bones"] if n not in ("body", "head")]
                self.assertTrue(accents, "acessórios sem movimento")
                for name in accents:
                    swing = [max(abs(v) for v in channel(idle["bones"][name], "rotation", t)) for t in samples]
                    self.assertGreaterEqual(max(swing), 3.0, f"{name} quase parado")

    def test_every_animated_bone_exists_in_the_model(self):
        for sid in SPECIES_IDS:
            existing = self.bones(sid)
            for anim_id, anim in self.animations(sid).items():
                for bone in anim["bones"]:
                    with self.subTest(species=sid, animation=anim_id, bone=bone):
                        self.assertIn(bone, existing, "animação referencia osso inexistente (não faz nada)")

    def test_eyes_are_a_separate_bone_so_they_can_blink(self):
        for sid in SPECIES_IDS:
            bones = {b["name"]: b for b in self.load(f"RP/models/entity/{sid}.geo.json")["minecraft:geometry"][0]["bones"]}
            with self.subTest(species=sid):
                self.assertEqual(bones["eyes"]["parent"], "head")
                self.assertEqual(len(bones["eyes"]["cubes"]), 4, "2 olhos + 2 pupilas")
                self.assertEqual(len(bones["head"]["cubes"]), 3, "cabeça + 2 bochechas")
                pivot = bones["eyes"]["pivot"]
                for cube in bones["eyes"]["cubes"]:
                    self.assertTrue(pivot[1] - 3 <= cube["origin"][1] <= pivot[1] + 3)

    def test_blink_closes_eyes_briefly_and_reopens(self):
        rhythms = set()
        for sid in SPECIES_IDS:
            blink = self.animations(sid)[f"animation.ilha.{sid}.blink"]
            frames = blink["bones"]["eyes"]["scale"]
            times = [float(k) for k in frames]
            with self.subTest(species=sid):
                self.assertEqual(times, sorted(times))
                self.assertEqual(times[0], 0.0)
                self.assertAlmostEqual(times[-1], blink["animation_length"], places=3)
                self.assertEqual(frames[next(iter(frames))], [1, 1, 1])
                self.assertEqual(frames[list(frames)[-1]], [1, 1, 1])
                closed = [v for v in frames.values() if v[1] < 0.2]
                self.assertTrue(closed, "olhos nunca fecham")
                self.assertTrue(all(v[0] == 1 and v[2] == 1 for v in frames.values()), "piscar só escala Y")
            rhythms.add((blink["animation_length"], tuple(frames)))
        self.assertEqual(len(rhythms), len(SPECIES_IDS), "espécies piscam em sincronia idêntica")

    def test_look_follows_target_within_limits(self):
        for sid in SPECIES_IDS:
            head = self.animations(sid)[f"animation.ilha.{sid}.look"]["bones"]["head"]
            self.assertEqual(channel(head, "rotation", 0, tx=90, ty=-170), [30.0, -45.0, 0.0])
            self.assertEqual(channel(head, "rotation", 0, tx=10, ty=20), [10.0, 20.0, 0.0])

    def test_client_entity_wires_new_animations_and_keeps_movement(self):
        for sid in SPECIES_IDS:
            description = self.load(f"RP/entity/{sid}.entity.json")["minecraft:client_entity"]["description"]
            animations = self.animations(sid)
            with self.subTest(species=sid):
                self.assertEqual(description["animations"]["movement"], "controller.animation.ilha_fauna.movement")
                for short, full in description["animations"].items():
                    if short != "movement":
                        self.assertIn(full, animations, f"{short} aponta para animação inexistente")
                animate = description["scripts"]["animate"]
                self.assertIn("movement", animate)
                self.assertIn("look", animate)
                self.assertIn("blink", animate)
                joy = [e for e in animate if isinstance(e, dict)]
                self.assertEqual(joy, [{"joy": "q.property('ilha:tamed')"}], "joy só quando domesticado")

    def test_tamed_property_is_synced_and_taming_is_preserved(self):
        for sid in SPECIES_IDS:
            entity = self.load(f"BP/entities/{sid}.json")["minecraft:entity"]
            with self.subTest(species=sid):
                prop = entity["description"]["properties"]["ilha:tamed"]
                self.assertEqual(prop, {"type": "bool", "default": False, "client_sync": True})
                event = entity["events"]["ilha:on_tame"]
                self.assertEqual(event["set_property"], {"ilha:tamed": True})
                self.assertEqual(event["add"], {"component_groups": ["ilha:tamed"]}, "domesticação original perdida")
                self.assertIn("minecraft:tameable", entity["components"])
                self.assertIn("minecraft:behavior.follow_owner", entity["component_groups"]["ilha:tamed"])

    def test_each_species_has_its_own_spawn_egg_colors(self):
        eggs = []
        for spec in generate_fauna.SPECIES:
            egg = self.load(f"RP/entity/{spec['id']}.entity.json")["minecraft:client_entity"]["description"]["spawn_egg"]
            for key in ("base_color", "overlay_color"):
                self.assertRegex(egg[key], r"^#[0-9A-F]{6}$")
            eggs.append((egg["base_color"], egg["overlay_color"]))
        self.assertEqual(len(set(eggs)), len(eggs), "ovos de spawn iguais")

    def test_enhancement_is_idempotent(self):
        def snapshot():
            return {str(p.relative_to(self.root)): p.read_bytes() for p in sorted(self.root.rglob("*")) if p.is_file()}

        before = snapshot()
        enhancer.enhance(self.root)
        self.assertEqual(before, snapshot())


if __name__ == "__main__":
    unittest.main()
