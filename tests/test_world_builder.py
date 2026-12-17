#!/usr/bin/env python3
import tempfile
import unittest
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from tools.build_world import (
    build_block_section,
    prepare_source_world,
    validate_world_dir,
)


class WorldBuilderInputTests(unittest.TestCase):
    def test_rejects_missing_level_dat(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "db").mkdir()
            (root / "db" / "CURRENT").write_text("MANIFEST-000001\n")
            with self.assertRaises(SystemExit):
                validate_world_dir(root)

    def test_rejects_missing_leveldb_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "level.dat").write_bytes(b"fixture")
            with self.assertRaises(SystemExit):
                validate_world_dir(root)

    def test_rejects_missing_leveldb_current(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "level.dat").write_bytes(b"fixture")
            (root / "db").mkdir()
            with self.assertRaises(SystemExit):
                validate_world_dir(root)

    def test_extracts_mcworld_with_real_required_paths(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "base.mcworld"
            destination = root / "extracted"
            with ZipFile(source, "w", ZIP_DEFLATED) as archive:
                archive.writestr("level.dat", b"fixture-level")
                archive.writestr("db/CURRENT", b"MANIFEST-000001\n")
            world = prepare_source_world(source, destination)
            self.assertTrue((world / "level.dat").is_file())
            self.assertTrue((world / "db" / "CURRENT").is_file())

    def test_rejects_zip_path_traversal(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "unsafe.mcworld"
            destination = root / "extracted"
            with ZipFile(source, "w", ZIP_DEFLATED) as archive:
                archive.writestr("../escape.txt", "unsafe")
            with self.assertRaises(SystemExit):
                prepare_source_world(source, destination)


class VectorizedSectionTests(unittest.TestCase):
    def test_builds_surface_subsoil_stone_and_water(self):
        import numpy as np

        surface = np.full((16, 16), 65, dtype=np.int16)
        codes = np.full((16, 16), 2, dtype=np.uint8)
        ids = {
            "air": 0, "bedrock": 1, "stone": 2, "dirt": 3,
            "grass_block": 4, "sand": 5, "water": 6, "snow_block": 7,
        }

        section = build_block_section(surface, codes, 4, 63, ids)
        self.assertEqual(section.shape, (16, 16, 16))
        self.assertTrue(np.all(section[:, 1, :] == ids["grass_block"]))
        self.assertTrue(np.all(section[:, 0, :] == ids["dirt"]))

        lower = build_block_section(surface, codes, 3, 63, ids)
        self.assertTrue(np.all(lower[:, 15, :] == ids["dirt"]))

    def test_water_is_written_only_above_underwater_columns(self):
        import numpy as np

        surface = np.full((16, 16), 60, dtype=np.int16)
        codes = np.zeros((16, 16), dtype=np.uint8)
        ids = {
            "air": 0, "bedrock": 1, "stone": 2, "dirt": 3,
            "grass_block": 4, "sand": 5, "water": 6, "snow_block": 7,
        }

        section = build_block_section(surface, codes, 3, 63, ids)
        self.assertTrue(np.all(section[:, 13:16, :] == ids["water"]))
        self.assertTrue(np.all(section[:, 0:10, :] == ids["stone"]))
        self.assertTrue(np.all(section[:, 10:13, :] == ids["sand"]))


if __name__ == "__main__":
    unittest.main()
