import tempfile
import unittest
from pathlib import Path

import numpy as np

from tools.build_world import plan_forest_trees, plan_ground_details
from tools.generate_overworld_sky import generate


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


if __name__ == "__main__":
    unittest.main()
