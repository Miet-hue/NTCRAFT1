import json
import tempfile
import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from generate_terrain import HEADER, MAGIC, SAMPLE, BIOMES, generate, sample_column


class TerrainGenerationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layout = json.loads((ROOT / "world" / "ilha-viva-world.json").read_text(encoding="utf-8"))

    def test_generation_writes_full_2048_heightfield_and_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "island.ivterrain"
            preview = Path(tmp) / "island.pgm"
            result = generate(self.layout, binary, preview)
            self.assertEqual(result["width"], 2048)
            self.assertEqual(result["length"], 2048)
            self.assertEqual(binary.stat().st_size, HEADER.size + 2048 * 2048 * SAMPLE.size)
            self.assertTrue(preview.is_file())
            with binary.open("rb") as stream:
                magic, width, length, ox, oz, sea = HEADER.unpack(stream.read(HEADER.size))
            self.assertEqual((magic, width, length, ox, oz, sea), (MAGIC, 2048, 2048, 0, 0, 63))

    def test_generation_is_deterministic(self):
        a = sample_column(125, -470, 2048, 2048, 63, self.layout["regions"])
        b = sample_column(125, -470, 2048, 2048, 63, self.layout["regions"])
        self.assertEqual(a, b)

    def test_ocean_and_land_are_distinct(self):
        ocean = sample_column(1010, 1010, 2048, 2048, 63, self.layout["regions"])
        center = sample_column(0, 0, 2048, 2048, 63, self.layout["regions"])
        self.assertEqual(ocean[1], BIOMES["ocean"])
        self.assertNotEqual(center[1], BIOMES["ocean"])

    def test_village_centers_are_land_and_have_expected_terrain_classes(self):
        expected = {
            "fishing_coast": BIOMES["beach"],
            "mining_village": BIOMES["hills"],
            "mountain_village": BIOMES["mountain"],
        }
        for region in self.layout["regions"]:
            if region["id"] in expected:
                x, z = region["center"]["x"], region["center"]["z"]
                _, biome = sample_column(x, z, 2048, 2048, 63, self.layout["regions"])
                self.assertNotEqual(biome, BIOMES["ocean"])
                self.assertEqual(biome, expected[region["id"]])

    def test_rejects_other_dimensions(self):
        altered = json.loads(json.dumps(self.layout))
        altered["target"]["width_blocks"] = 1024
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                generate(altered, Path(tmp) / "bad.ivterrain")


if __name__ == "__main__":
    unittest.main()
