import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from generate_inverted_pack import generate_pack

class InvertedGrayscalePackTests(unittest.TestCase):
    def test_generates_ten_blocks_and_monochrome_png_textures(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            blocks, textures = generate_pack(root)
            self.assertEqual(blocks, 10)
            self.assertEqual(textures, 12)
            ids = ["cinza_pedra","cinza_terra","cinza_grama","cinza_areia","cinza_madeira",
                   "cinza_deepslate","cinza_tuff","cinza_basalt","cinza_cascalho","cinza_tijolos_deepslate"]
            for block_id in ids:
                path = root / "BP" / "blocks" / (block_id + ".json")
                data = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(data["minecraft:block"]["description"]["identifier"], "ilha:" + block_id)
            atlas = json.loads((root / "RP/textures/terrain_texture.json").read_text(encoding="utf-8"))
            self.assertIn("cinza_grama_topo", atlas["texture_data"])
            png = root / "RP/textures/blocks/cinza_pedra.png"
            self.assertTrue(png.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

if __name__ == "__main__":
    unittest.main()
