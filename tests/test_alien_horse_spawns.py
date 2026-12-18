import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from generate_alien_horse_spawns import generate, SPECIES
class AlienHorseSpawnTests(unittest.TestCase):
    def test_all_horses_have_overworld_spawn_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            self.assertEqual(generate(root),3)
            for sid in SPECIES:
                data=json.loads((root/"BP/spawn_rules"/(sid+".json")).read_text())["minecraft:spawn_rules"]
                self.assertEqual(data["description"]["identifier"],"ilha:"+sid)
                self.assertTrue(data["conditions"][0]["minecraft:spawns_on_surface"]=={})
                self.assertTrue(data["conditions"][0]["minecraft:biome_filter"])
if __name__=="__main__": unittest.main()
