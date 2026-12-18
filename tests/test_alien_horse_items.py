import json, tempfile, unittest
from pathlib import Path
from tools.generate_alien_horse_items import generate
class SpawnEggItemTests(unittest.TestCase):
    def test_every_spawnable_entity_gets_a_custom_textured_functional_egg(self):
        ids=("lumilu","bolhote","pedrino","cavalo_verdejante","cavalo_violeta","cavalo_rosado")
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            (root/"BP/entities").mkdir(parents=True); (root/"RP/entity").mkdir(parents=True); (root/"RP/texts").mkdir(parents=True)
            names={"lumilu":"Lumilu","bolhote":"Bolhote","pedrino":"Pedrino","cavalo_verdejante":"Cavalo Verdejante","cavalo_violeta":"Cavalo Violeta","cavalo_rosado":"Cavalo Rosado"}
            for sid in ids:
                ident="ilha:"+sid
                behavior={"minecraft:entity":{"description":{"identifier":ident,"is_spawnable":True}}}
                client={"minecraft:client_entity":{"description":{"identifier":ident,"spawn_egg":{"base_color":"#5CBEDE","overlay_color":"#FFE087"}}}}
                (root/"BP/entities"/(sid+".json")).write_text(json.dumps(behavior))
                (root/"RP/entity"/(sid+".entity.json")).write_text(json.dumps(client))
            for lang in ("pt_BR.lang","en_US.lang"):
                (root/"RP/texts"/lang).write_text("\n".join("entity.ilha:"+sid+".name="+names[sid] for sid in ids))
            self.assertEqual(generate(root),6)
            atlas=json.loads((root/"RP/textures/item_texture.json").read_text())["texture_data"]
            for sid in ids:
                item_id="ovo_"+sid
                item=json.loads((root/"BP/items"/(item_id+".json")).read_text())["minecraft:item"]
                self.assertEqual(item["components"]["minecraft:entity_placer"]["entity"],"ilha:"+sid)
                self.assertIn(item_id,atlas)
                self.assertTrue((root/"RP/textures/items"/(item_id+".png")).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
if __name__=="__main__": unittest.main()
