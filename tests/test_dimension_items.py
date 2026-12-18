import json
import tempfile
import unittest
from pathlib import Path
from tools.generate_dimension_items import generate
from tools.village_structures import plan_village_blocks

class DimensionItemsTests(unittest.TestCase):
    def test_generated_drops_recipes_and_hand_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"BP/blocks").mkdir(parents=True)
            (root/"RP/textures").mkdir(parents=True)
            (root/"RP/texts").mkdir(parents=True)
            (root/"RP/textures/terrain_texture.json").write_text(json.dumps({"texture_data":{}}))
            for block in ["cinza_raizes","cinza_fungo","cinza_biolume","cinza_cristal","cristal_luminoso","cristal_portal"]:
                (root/"BP/blocks"/(block+".json")).write_text(json.dumps({"minecraft:block":{"description":{"identifier":"ilha:"+block},"components":{}}}))
            result=generate(root)
            self.assertEqual(result,{"items":6,"recipes":2,"loot_tables":6})
            for item in ["fibra_raiz_sombria","esporo_bioluminescente","fragmento_cristal_sombrio","fragmento_cristal_luminoso","cristal_de_portal","lanterna_biolume"]:
                data=json.loads((root/"BP/items"/(item+".json")).read_text())["minecraft:item"]
                self.assertEqual(data["description"]["identifier"],"ilha:"+item)
                attach=json.loads((root/"RP/attachables"/(item+".attachable.json")).read_text())["minecraft:attachable"]
                self.assertEqual(attach["description"]["identifier"],"ilha:"+item)
                self.assertTrue(attach["description"]["geometry"]["default"].startswith("geometry.ilha."))
                geo=json.loads((root/"RP/models/entity"/(item+".geo.json")).read_text())["minecraft:geometry"][0]
                self.assertIn("q.item_slot_to_bone_name",geo["bones"][0]["binding"])
                self.assertTrue((root/"RP/textures/items"/(item+".png")).read_bytes().startswith(b"\x89PNG"))
            self.assertTrue((root/"BP/recipes/cristal_de_portal.json").is_file())
            self.assertTrue((root/"BP/recipes/lanterna_biolume.json").is_file())
            self.assertIn("minecraft:loot",json.loads((root/"BP/blocks/cinza_cristal.json").read_text())["minecraft:block"]["components"])

    def test_mining_village_has_portal_separate_from_normal_mine(self):
        regions=[{"id":"mining_village","center":{"x":500,"z":250},"anchor_y":78}]
        placements=plan_village_blocks(regions)
        blocks={(x,y,z):name for values in placements.values() for x,y,z,name in values}
        self.assertIn("crying_obsidian",blocks.values())
        self.assertIn("purple_stained_glass",blocks.values())
        self.assertIn("amethyst_block",blocks.values())
        self.assertTrue(any(name=="oak_log" for (x,y,z),name in blocks.items() if 474<=x<=482 and 258<=z<=264))
        self.assertFalse(any(name=="oak_log" for (x,y,z),name in blocks.items() if 458<=x<=462 and z==258))
        self.assertEqual(blocks[(460,79,258)],"amethyst_block")
        access=Path("BP/scripts/dimensions/inverted-world.js").read_text()
        self.assertIn("MINING_GATE={x:460,y:80,z:258}",access)
        self.assertIn("CAVE.entrance",access)

if __name__=="__main__": unittest.main()
