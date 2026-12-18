import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PlayerAnimationPackTests(unittest.TestCase):
    def test_vanilla_player_definition_is_overridden_and_keeps_base_controller(self):
        path = ROOT / "RP" / "entity" / "player.entity.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        description = data["minecraft:client_entity"]["description"]
        self.assertEqual(description["identifier"], "minecraft:player")
        self.assertEqual(description["geometry"]["default"], "geometry.humanoid.custom")
        self.assertIn("root", description["scripts"]["animate"])
        self.assertIn("ilha_movement", description["scripts"]["animate"])
        self.assertTrue(description["enable_attachables"])

    def test_all_custom_player_animation_references_exist(self):
        entity = json.loads((ROOT / "RP" / "entity" / "player.entity.json").read_text())
        desc = entity["minecraft:client_entity"]["description"]
        animations = json.loads((ROOT / "RP" / "animations" / "player.animation.json").read_text())["animations"]
        controllers = json.loads((ROOT / "RP" / "animation_controllers" / "player.animation_controllers.json").read_text())["animation_controllers"]
        self.assertIn(desc["animations"]["ilha_movement"], controllers)
        controller = controllers[desc["animations"]["ilha_movement"]]
        for state in controller["states"].values():
            for alias in state["animations"]:
                animation_id = desc["animations"][alias]
                self.assertIn(animation_id, animations)


if __name__ == "__main__":
    unittest.main()
