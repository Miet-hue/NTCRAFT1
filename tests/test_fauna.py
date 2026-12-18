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
            self.assertEqual(files,17)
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
                animations=json.loads((root/"RP/animations"/(sid+".animation.json")).read_text())["animations"]
                self.assertEqual(set(animations),{"animation.ilha."+sid+".idle","animation.ilha."+sid+".walk"})
                self.assertTrue(animations["animation.ilha."+sid+".idle"]["loop"])
                self.assertEqual(animations["animation.ilha."+sid+".walk"]["anim_time_update"],"query.modified_distance_moved")
                self.assertIn("leg_front_left",animations["animation.ilha."+sid+".walk"]["bones"])
                self.assertEqual(client["minecraft:client_entity"]["description"]["animations"]["movement"],"controller.animation.ilha_fauna.movement")
                self.assertIn("movement",client["minecraft:client_entity"]["description"]["scripts"]["animate"])
                png=(root/"RP/textures/entity"/(sid+".png")).read_bytes()
                self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertEqual(png[16:24],bytes([0,0,0,64,0,0,0,64]))
            self.assertTrue((root/"RP/render_controllers/fauna.render_controllers.json").exists())
            controller=json.loads((root/"RP/animation_controllers/fauna.animation_controllers.json").read_text())["animation_controllers"]["controller.animation.ilha_fauna.movement"]
            self.assertIn("moving",controller["states"]["default"]["transitions"][0])
            self.assertIn("default",controller["states"]["moving"]["transitions"][0])

if __name__=="__main__": unittest.main()
