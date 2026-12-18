import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from generate_alien_horses import generate, SPECIES

class AlienHorseTests(unittest.TestCase):
    def test_three_variants_are_complete_and_mountable_after_taming(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            self.assertEqual(generate(root),3)
            for spec in SPECIES:
                sid=spec["id"]
                bp=json.loads((root/"BP/entities"/(sid+".json")).read_text())["minecraft:entity"]
                client=json.loads((root/"RP/entity"/(sid+".entity.json")).read_text())["minecraft:client_entity"]
                geo=json.loads((root/"RP/models/entity"/(sid+".geo.json")).read_text())["minecraft:geometry"][0]
                anim=json.loads((root/"RP/animations"/(sid+".animation.json")).read_text())["animations"]
                self.assertEqual(bp["description"]["identifier"],"ilha:"+sid)
                self.assertEqual(bp["components"]["minecraft:tameable"]["tame_items"],spec["food"])
                group=bp["component_groups"]["ilha:mountable"]
                self.assertIn("minecraft:rideable",group)
                self.assertIn("minecraft:input_ground_controlled",group)
                self.assertIn("minecraft:behavior.controlled_by_player",group)
                self.assertEqual(bp["events"]["ilha:on_tame"]["add"]["component_groups"],["ilha:mountable"])
                self.assertEqual(client["description"]["geometry"]["default"],"geometry.ilha."+sid)
                self.assertEqual(geo["description"]["identifier"],"geometry.ilha."+sid)
                bones={b["name"] for b in geo["bones"]}
                self.assertTrue({"body","head","tail","leg_front_left","leg_front_right","leg_back_left","leg_back_right"}<=bones)
                for gait in ("idle","walk","run"):
                    self.assertIn("animation.ilha."+sid+"."+gait,anim)
                    self.assertTrue(set(anim["animation.ilha."+sid+"."+gait]["bones"])<=bones)
                png=(root/"RP/textures/entity"/(sid+".png")).read_bytes()
                self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertEqual(png[16:24],bytes([0,0,0,64,0,0,0,64]))
            self.assertTrue((root/"RP/animation_controllers/alien_horse.animation_controllers.json").exists())
            self.assertTrue((root/"RP/render_controllers/alien_horse.render_controllers.json").exists())
            for lang in ("pt_BR.lang", "en_US.lang"):
                translations=(root/"RP/texts"/lang).read_text(encoding="utf-8")
                for spec in SPECIES:
                    key="item.spawn_egg.entity.ilha:"+spec["id"]+".name="
                    self.assertIn(key, translations)

if __name__=="__main__": unittest.main()
