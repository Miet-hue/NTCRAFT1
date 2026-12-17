import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from generate_fauna import generate, SPECIES

class FaunaGenerationTests(unittest.TestCase):
    def test_generates_three_complete_original_species(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            files,animals=generate(root)
            self.assertEqual(animals,3)
            self.assertEqual(files,13)
            for spec in SPECIES:
                sid=spec["id"]
                bp=json.loads((root/"BP/entities"/(sid+".json")).read_text())
                spawn=json.loads((root/"BP/spawn_rules"/(sid+".json")).read_text())
                client=json.loads((root/"RP/entity"/(sid+".entity.json")).read_text())
                geo=json.loads((root/"RP/models/entity"/(sid+".geo.json")).read_text())
                self.assertEqual(bp["minecraft:entity"]["description"]["identifier"],"ilha:"+sid)
                self.assertIn("minecraft:behavior.random_stroll",bp["minecraft:entity"]["components"])
                self.assertEqual(spawn["minecraft:spawn_rules"]["description"]["identifier"],"ilha:"+sid)
                self.assertEqual(client["minecraft:client_entity"]["description"]["geometry"]["default"],"geometry.ilha."+sid)
                self.assertEqual(geo["minecraft:geometry"][0]["description"]["identifier"],"geometry.ilha."+sid)
                png=(root/"RP/textures/entity"/(sid+".png")).read_bytes()
                self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertEqual(png[16:24],bytes([0,0,0,64,0,0,0,64]))
            self.assertTrue((root/"RP/render_controllers/fauna.render_controllers.json").exists())

if __name__=="__main__": unittest.main()
