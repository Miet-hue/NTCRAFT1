import tempfile
import unittest
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from tools.build_world import prepare_source_world, validate_world_dir


class WorldBuilderInputTests(unittest.TestCase):
    def test_rejects_missing_level_dat(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "db").mkdir()
            with self.assertRaises(SystemExit):
                validate_world_dir(root)

    def test_rejects_missing_leveldb_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "level.dat").write_bytes(b"fixture")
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


if __name__ == "__main__":
    unittest.main()
