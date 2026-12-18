"""O jogador deve permanecer 100% vanilla: sobrescrevê-lo quebrava as animações dos personagens."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PlayerStaysVanillaTests(unittest.TestCase):
    def test_no_player_client_entity_override(self):
        self.assertFalse((ROOT / "RP/entity/player.entity.json").exists())

    def test_no_vanilla_player_animation_ids_redefined(self):
        import json
        for folder in ("animations", "animation_controllers"):
            for path in (ROOT / "RP" / folder).glob("*.json"):
                data = json.loads(path.read_text(encoding="utf-8"))
                for ident in data.get("animations", data.get("animation_controllers", {})):
                    self.assertFalse(ident.startswith(("animation.player.", "controller.animation.player.", "animation.humanoid.")),
                                     f"{path.name} redefine ID vanilla {ident}")


if __name__ == "__main__":
    unittest.main()
