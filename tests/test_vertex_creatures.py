import unittest, tempfile, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from generate_vertex_creatures import generate

class VertexCreaturesTests(unittest.TestCase):
    def test_creatures_have_hostile_ai_and_gray_textures(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/"RP/textures").mkdir(parents=True)
            (root/"RP/textures/item_texture.json").write_text('{"texture_data":{}}', encoding="utf-8")
            generate(root)
            for identifier in ("porco_vertice","lobo_vertice","esqueleto_vertice"):
                entity = json.loads((root/f"BP/entities/{identifier}.json").read_text())["minecraft:entity"]
                self.assertEqual(entity["description"]["identifier"], "ilha:"+identifier)
                self.assertIn("ilha_vertice_hostile", entity["components"]["minecraft:type_family"]["family"])
                texture = root/f"RP/textures/entity/{identifier}.png"
                self.assertTrue(texture.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
    def test_wolf_uses_vertex_bone_and_loses_hostile_ai_when_tamed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/"RP/textures").mkdir(parents=True)
            (root/"RP/textures/item_texture.json").write_text('{"texture_data":{}}', encoding="utf-8")
            generate(root)
            wolf = json.loads((root/"BP/entities/lobo_vertice.json").read_text())["minecraft:entity"]
            tame = wolf["components"]["minecraft:tameable"]
            self.assertEqual(tame["tame_items"], ["ilha:osso_vertice"])
            self.assertIn("ilha:hostile", wolf["component_groups"])
            self.assertEqual(wolf["events"]["minecraft:entity_spawned"]["add"]["component_groups"], ["ilha:hostile"])
            self.assertIn("ilha:tamed", wolf["component_groups"])
            self.assertIn("ilha:hostile", wolf["events"]["ilha:on_tame"]["remove"]["component_groups"])
    def test_skeleton_drops_special_bone(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/"RP/textures").mkdir(parents=True)
            (root/"RP/textures/item_texture.json").write_text('{"texture_data":{}}', encoding="utf-8")
            generate(root)
            skeleton = json.loads((root/"BP/entities/esqueleto_vertice.json").read_text())["minecraft:entity"]
            self.assertEqual(skeleton["components"]["minecraft:loot"], "loot_tables/entities/esqueleto_vertice.json")
            loot = json.loads((root/"BP/loot_tables/entities/esqueleto_vertice.json").read_text())
            self.assertEqual(loot["pools"][0]["entries"][0]["name"], "ilha:osso_vertice")

if __name__ == "__main__":
    unittest.main()
