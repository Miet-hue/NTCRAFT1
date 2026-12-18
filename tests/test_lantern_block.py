import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from generate_dimension_items import generate, DROPS


class LanternBlockTests(unittest.TestCase):
    def test_lantern_is_a_placeable_luminous_block_with_texture_and_drop(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bp = root / "BP"
            rp = root / "RP"
            (bp / "blocks").mkdir(parents=True)
            (rp / "textures").mkdir(parents=True)
            for block in DROPS:
                (bp / "blocks" / (block + ".json")).write_text(json.dumps({
                    "format_version": "1.21.0",
                    "minecraft:block": {"description": {"identifier": "ilha:" + block}, "components": {}}
                }), encoding="utf-8")
            (rp / "textures" / "terrain_texture.json").write_text(json.dumps({
                "resource_pack_name": "ilha_viva",
                "texture_name": "atlas.terrain",
                "texture_data": {}
            }), encoding="utf-8")

            result = generate(root)
            self.assertEqual(result["items"], 6)

            item = json.loads((bp / "items" / "lanterna_biolume.json").read_text())["minecraft:item"]
            block = json.loads((bp / "blocks" / "lanterna_biolume.json").read_text())["minecraft:block"]
            atlas = json.loads((rp / "textures" / "terrain_texture.json").read_text())
            loot = json.loads((bp / "loot_tables" / "blocks" / "lanterna_biolume.json").read_text())

            self.assertEqual(item["components"]["minecraft:block_placer"]["block"], "ilha:lanterna_biolume")
            self.assertEqual(block["components"]["minecraft:light_emission"], 15)
            self.assertEqual(block["components"]["minecraft:material_instances"]["*"]["texture"], "lanterna_biolume")
            self.assertIn("lanterna_biolume", atlas["texture_data"])
            self.assertEqual(loot["pools"][0]["entries"][0]["name"], "ilha:lanterna_biolume")
            self.assertTrue((rp / "textures" / "items" / "lanterna_biolume.png").is_file())


if __name__ == "__main__":
    unittest.main()
