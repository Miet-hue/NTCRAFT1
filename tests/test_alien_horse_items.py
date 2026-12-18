import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from generate_alien_horses import SPECIES,generate as generate_horses
from generate_alien_horse_items import generate as generate_eggs
class AlienHorseEggItemTests(unittest.TestCase):
    def test_each_horse_has_a_textured_functional_custom_spawn_egg(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);generate_horses(root);self.assertEqual(generate_eggs(root),3)
            atlas=json.loads((root/"RP/textures/item_texture.json").read_text())["texture_data"]
            for s in SPECIES:
                item_id="ovo_"+s["id"];item=json.loads((root/"BP/items"/(item_id+".json")).read_text())["minecraft:item"]
                self.assertEqual(item["components"]["minecraft:entity_placer"]["entity"],"ilha:"+s["id"])
                self.assertIn(item_id,atlas)
                self.assertTrue((root/"RP/textures/items"/(item_id+".png")).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
if __name__=="__main__":unittest.main()
