import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import generate_alien_horse_effects as effects

class AlienHorseEffectsTests(unittest.TestCase):
    def test_species_have_distinct_original_audio(self):
        for event in ("ambient","neigh","step","gallop","jump","tame"):
            clips = [effects.synth(sid,event,0) for sid in effects.SPECIES]
            for i in range(len(clips)):
                for j in range(i+1,len(clips)):
                    self.assertFalse(len(clips[i]) == len(clips[j]) and (clips[i] == clips[j]).all())

    def test_audio_is_finite_and_audible(self):
        for sid in effects.SPECIES:
            for event,count in effects.EVENTS.items():
                for variant in range(count):
                    clip=effects.synth(sid,event,variant)
                    self.assertTrue(clip.size > 1000)
                    self.assertTrue(bool(__import__("numpy").isfinite(clip).all()))
                    self.assertGreater(float(abs(clip).max()),0.5)
                    self.assertLessEqual(float(abs(clip).max()),0.7)

    def test_json_assets_preserve_existing_sounds_and_add_glow(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for sid in effects.SPECIES:
                (root/"RP/entity").mkdir(parents=True,exist_ok=True)
                (root/"RP/animations").mkdir(parents=True,exist_ok=True)
                (root/"RP/entity"/(sid+".entity.json")).write_text(json.dumps({"minecraft:client_entity":{"description":{"animations":{}}}}))
                (root/"RP/animations"/(sid+".animation.json")).write_text(json.dumps({"animations":{
                    "animation.ilha."+sid+".idle":{"loop":True,"bones":{}},
                    "animation.ilha."+sid+".walk":{"loop":True,"bones":{}},
                    "animation.ilha."+sid+".run":{"loop":True,"bones":{}}
                }}))
            (root/"RP/sounds").mkdir(parents=True)
            (root/"RP/sounds/sound_definitions.json").write_text(json.dumps({"format_version":"1.14.0","sound_definitions":{"ilha.o_reflexo.fala_01":{"sounds":[{"name":"boss"}]}}}))
            (root/"RP/sounds.json").write_text(json.dumps({"entity_sounds":{"entities":{"ilha:o_reflexo":{"events":{}}}}}))
            effects.build_json_assets(root)
            defs=json.loads((root/"RP/sounds/sound_definitions.json").read_text())["sound_definitions"]
            self.assertIn("ilha.o_reflexo.fala_01",defs)
            for sid in effects.SPECIES:
                client=json.loads((root/"RP/entity"/(sid+".entity.json")).read_text())["minecraft:client_entity"]["description"]
                self.assertIn("horse_glow",client["particle_effects"])
                self.assertEqual(client["particle_effects"]["horse_glow"]["effect"],"ilha:"+sid+"_glow")
                anim=json.loads((root/"RP/animations"/(sid+".animation.json")).read_text())["animations"]
                self.assertTrue(anim["animation.ilha."+sid+".idle"]["particle_effects"])
                self.assertTrue(anim["animation.ilha."+sid+".walk"]["sound_effects"])
                self.assertTrue(anim["animation.ilha."+sid+".run"]["sound_effects"])
                particle=json.loads((root/"RP/particles"/(sid+"_glow.particle.json")).read_text())
                self.assertEqual(particle["particle_effect"]["description"]["identifier"],"ilha:"+sid+"_glow")

if __name__=="__main__": unittest.main()
