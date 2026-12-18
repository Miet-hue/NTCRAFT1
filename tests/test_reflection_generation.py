import json
import tempfile
import unittest
from pathlib import Path

from tools.generate_reflection import generate


class ReflectionGenerationTests(unittest.TestCase):
    def test_boss_has_long_black_sword_attached_to_right_hand(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            generate(root)
            geometry = json.loads((root / "RP/models/entity/o_reflexo.geo.json").read_text(encoding="utf-8"))
            bones = geometry["minecraft:geometry"][0]["bones"]
            sword = next((bone for bone in bones if bone["name"] == "black_sword"), None)

            self.assertIsNotNone(sword)
            self.assertEqual(sword["parent"], "right_arm")
            cubes = sword["cubes"]
            self.assertGreaterEqual(max(cube["size"][1] for cube in cubes), 20)
            self.assertGreaterEqual(len(cubes), 5)

    def test_boss_keeps_native_melee_attack(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            generate(root)
            entity = json.loads((root / "BP/entities/o_reflexo.json").read_text(encoding="utf-8"))
            components = entity["minecraft:entity"]["components"]
            self.assertEqual(components["minecraft:attack"]["damage"], 8)
            self.assertIn("minecraft:behavior.melee_attack", components)

    def test_generator_creates_png_texture(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            generate(root)
            texture = root / "RP/textures/entity/o_reflexo.png"
            self.assertTrue(texture.is_file())
            self.assertTrue(texture.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    def test_boss_uses_vanilla_enderman_teleport_and_dragon_breath(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            generate(root)
            entity = json.loads((root / "BP/entities/o_reflexo.json").read_text(encoding="utf-8"))
            components = entity["minecraft:entity"]["components"]
            teleport = components["minecraft:teleport"]
            self.assertTrue(teleport["random_teleports"])
            self.assertTrue(teleport["teleports_on_projectile_hit"])
            self.assertEqual(teleport["on_teleport_sound"], "teleport")
            self.assertEqual(components["minecraft:shooter"]["def"], "minecraft:dragon_fireball")
            self.assertIn("minecraft:behavior.ranged_attack", components)


if __name__ == "__main__":
    unittest.main()
