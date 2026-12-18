import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from generate_inverted_pack import generate_pack

class InvertedGrayscalePackTests(unittest.TestCase):
    def test_generates_seventeen_blocks_and_monochrome_png_textures(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            blocks, textures = generate_pack(root)
            self.assertEqual(blocks, 17)
            self.assertEqual(textures, 20)
            ids = ["cinza_pedra","cinza_terra","cinza_grama","cinza_areia","cinza_madeira",
                   "cinza_deepslate","cinza_tuff","cinza_basalt","cinza_cascalho","cinza_tijolos_deepslate",
                   "cinza_tronco","cinza_pedregulho","cinza_tijolos_pedra","cinza_pedra_musgosa",
                   "cinza_folhas","cinza_argila","cinza_neve"]
            for block_id in ids:
                path = root / "BP" / "blocks" / (block_id + ".json")
                data = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(data["minecraft:block"]["description"]["identifier"], "ilha:" + block_id)
                self.assertEqual(data["minecraft:block"]["components"]["minecraft:geometry"], "minecraft:geometry.full_block")
            atlas = json.loads((root / "RP/textures/terrain_texture.json").read_text(encoding="utf-8"))
            self.assertIn("cinza_grama_topo", atlas["texture_data"])
            self.assertIn("cinza_tronco_topo", atlas["texture_data"])
            for png_name in ["cinza_pedra.png","cinza_folhas.png","cinza_tronco_topo.png"]:
                png = root / "RP/textures/blocks" / png_name
                self.assertTrue(png.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

if __name__ == "__main__":
    unittest.main()
