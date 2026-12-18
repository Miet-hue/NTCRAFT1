import json,tempfile,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"tools"))
from generate_terrain import HEADER,MAGIC,SAMPLE,BIOMES,generate,sample_column
class TerrainGenerationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.layout=json.loads((ROOT/"world"/"ilha-viva-world.json").read_text(encoding="utf-8"))
 def test_generation_writes_full_2048_heightfield_and_preview(self):
  with tempfile.TemporaryDirectory() as tmp:
   binary=Path(tmp)/"island.ivterrain"; preview=Path(tmp)/"island.pgm"
   def fixture(x,z,width,length,sea,regions):return sea+((x+z)%7),BIOMES["plains"]
   result=generate(self.layout,binary,preview,sample_fn=fixture)
   self.assertEqual((result["width"],result["length"]),(2048,2048))
   self.assertEqual(binary.stat().st_size,HEADER.size+2048*2048*SAMPLE.size)
   self.assertEqual(preview.stat().st_size,len(b"P5\n512 512\n255\n")+512*512)
   with binary.open("rb") as stream:header=HEADER.unpack(stream.read(HEADER.size))
   self.assertEqual(header,(MAGIC,2048,2048,0,0,63))
 def test_generation_is_deterministic(self):
  self.assertEqual(sample_column(125,-470,2048,2048,63,self.layout["regions"]),sample_column(125,-470,2048,2048,63,self.layout["regions"]))
 def test_ocean_and_land_are_distinct(self):
  self.assertEqual(sample_column(1010,1010,2048,2048,63,self.layout["regions"])[1],BIOMES["ocean"])
  self.assertNotEqual(sample_column(0,0,2048,2048,63,self.layout["regions"])[1],BIOMES["ocean"])
 def test_village_centers_have_expected_terrain_classes(self):
  expected={"fishing_coast":BIOMES["beach"],"mining_village":BIOMES["hills"],"mountain_village":BIOMES["mountain"]}
  for r in self.layout["regions"]:
   if r["id"] in expected:
    x,z=r["center"]["x"],r["center"]["z"]; _,biome=sample_column(x,z,2048,2048,63,self.layout["regions"])
    self.assertNotEqual(biome,BIOMES["ocean"]); self.assertEqual(biome,expected[r["id"]])
 def test_rejects_other_dimensions(self):
  altered=json.loads(json.dumps(self.layout)); altered["target"]["width_blocks"]=1024
  with tempfile.TemporaryDirectory() as tmp:
   with self.assertRaises(ValueError):generate(altered,Path(tmp)/"bad.ivterrain")
if __name__=="__main__":unittest.main()
