import tempfile
import unittest
from pathlib import Path

import numpy as np

from tools.build_world import plan_forest_trees, plan_ground_details
from tools.generate_overworld_sky import generate
from tools.nature_landmarks import plan_nature_landmark_blocks


class OverworldVisualTests(unittest.TestCase):
    def test_sky_generator_writes_six_valid_png_faces(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "sky"
            files = generate(output, size=64)

            self.assertEqual(len(files), 6)
            self.assertEqual(
                {path.name for path in files},
                {f"cubemap_{index}.png" for index in range(6)},
            )
            for path in files:
                data = path.read_bytes()
                self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual(int.from_bytes(data[16:20], "big"), 64)
                self.assertEqual(int.from_bytes(data[20:24], "big"), 64)

    def test_sky_generator_is_deterministic(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = generate(root / "first", size=64)
            second = generate(root / "second", size=64)
            self.assertEqual(
                [path.read_bytes() for path in first],
                [path.read_bytes() for path in second],
            )

    def test_forest_receives_denser_deterministic_groves(self):
        surface = np.full((16, 16), 82, dtype=np.int16)
        biomes = np.full((16, 16), 3, dtype=np.uint8)
        first = plan_forest_trees(surface, biomes, 0, 0, [], 63)
        second = plan_forest_trees(surface, biomes, 0, 0, [], 63)

        self.assertEqual(first, second)
        self.assertGreaterEqual(len(first), 6)
        self.assertTrue(all(tree[3] >= 5 for tree in first))

    def test_plains_and_forests_receive_more_ground_details(self):
        surface = np.full((16, 16), 82, dtype=np.int16)
        plains = np.full((16, 16), 2, dtype=np.uint8)
        forest = np.full((16, 16), 3, dtype=np.uint8)

        plains_details = plan_ground_details(surface, plains, 0, 0, [], 63)
        forest_details = plan_ground_details(surface, forest, 0, 0, [], 63)

        self.assertGreaterEqual(len(plains_details), 15)
        self.assertGreaterEqual(len(forest_details), 10)

    def test_selected_nature_landmarks_are_generated_deterministically(self):
        width = length = 2048
        heights = np.full((length, width), 63, dtype=np.int16)
        biomes = np.zeros((length, width), dtype=np.uint8)

        def patch(cx, cz, radius, biome, height):
            ix, iz = cx + width // 2, cz + length // 2
            heights[iz-radius:iz+radius+1, ix-radius:ix+radius+1] = height
            biomes[iz-radius:iz+radius+1, ix-radius:ix+radius+1] = biome

        # Forest clearing, mountain cascade, flower meadow and elevated lookout.
        patch(0, 0, 48, 3, 78)
        patch(520, -820, 48, 5, 125)
        patch(650, 360, 48, 2, 76)
        patch(-700, -180, 48, 5, 118)
        # A descending shoulder gives the waterfall a real vertical drop.
        heights[-820 + length // 2 - 48:-820 + length // 2 + 49,
                520 + width // 2 + 8:520 + width // 2 + 25] = 92
        # A narrow inland water channel with solid banks.
        iz = -80 + length // 2
        ix = 100 + width // 2
        biomes[iz, ix:ix+16] = 6
        heights[iz, ix:ix+16] = 60
        heights[iz, ix-1] = 68
        heights[iz, ix+16] = 68

        first, locations = plan_nature_landmark_blocks(
            heights, biomes, 0, 0, [], 63
        )
        second, second_locations = plan_nature_landmark_blocks(
            heights, biomes, 0, 0, [], 63
        )

        self.assertEqual(locations, second_locations)
        self.assertEqual(first, second)
        self.assertIn("bosque_das_lanternas", locations)
        self.assertIn("cachoeira_do_veu", locations)
        self.assertIn("jardim_das_brisas", locations)
        self.assertIn("mirante", locations)
        self.assertIn("ponte_natural", locations)

        placements = [item for chunk in first.values() for item in chunk]
        blocks = {block for _, _, _, block in placements}
        self.assertIn("lantern", blocks)
        self.assertIn("water", blocks)
        self.assertIn("dandelion", blocks)
        self.assertIn("stone_bricks", blocks)
        self.assertTrue(all(len(chunk_key) == 2 for chunk_key in first))


if __name__ == "__main__":
    unittest.main()
