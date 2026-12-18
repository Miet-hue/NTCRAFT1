#!/usr/bin/env python3
import tempfile
import unittest
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from tools.build_world import (
    build_block_section,
    prepare_source_world,
    register_universal_block_palette,
    required_village_block_names,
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

    def test_inland_lake_sample_is_below_sea_level(self):
        from tools.generate_terrain import sample_column
        layout = __import__("json").loads(
            (Path(__file__).resolve().parents[1] / "world" / "ilha-viva-world.json").read_text()
        )
        height, biome = sample_column(120, -80, 2048, 2048, 63, layout["regions"])
        self.assertEqual(biome, 6)
        self.assertLess(height, 63)

    def test_lake_chunks_materialize_water_through_sea_level(self):
        import numpy as np
        from tools.build_world import required_chunk_max
        deep_lake = np.full((16, 16), 45, dtype=np.int16)
        self.assertEqual(required_chunk_max(deep_lake, [], [], sea_level=63), 63)

    def test_village_centers_are_flattened_to_their_declared_anchors(self):
        import json
        from tools.generate_terrain import sample_column
        layout = json.loads((Path(__file__).resolve().parents[1] / "world" / "ilha-viva-world.json").read_text())
        for region in layout["regions"]:
            height, _ = sample_column(
                region["center"]["x"], region["center"]["z"],
                2048, 2048, 63, layout["regions"]
            )
            self.assertEqual(height, region["anchor_y"], region["id"])

    def test_ocean_floor_has_a_gradual_shelf_instead_of_a_vertical_wall(self):
        from tools.generate_terrain import ocean_floor_height
        shoreline = ocean_floor_height(1.0, 63)
        middle = ocean_floor_height(1.11, 63)
        deep = ocean_floor_height(1.22, 63)
        self.assertEqual(shoreline, 62)
        self.assertGreater(shoreline, middle)
        self.assertGreater(middle, deep)
        self.assertEqual(deep, 45)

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



    def test_forest_tree_plan_is_deterministic_and_respects_village_clearance(self):
        import numpy as np
        from tools.build_world import plan_forest_trees

        surface = np.full((16, 16), 75, dtype=np.int16)
        codes = np.full((16, 16), 3, dtype=np.uint8)
        first = plan_forest_trees(surface, codes, 0, 0, [], 63)
        second = plan_forest_trees(surface, codes, 0, 0, [], 63)
        self.assertEqual(first, second)
        self.assertGreater(len(first), 0)
        protected = [{"center": {"x": 9, "z": 6}, "radius_blocks": 10}]
        cleared = plan_forest_trees(surface, codes, 0, 0, protected, 63)
        self.assertEqual(cleared, [])

    def test_forest_tree_stamping_adds_trunk_and_leaves(self):
        import numpy as np
        from tools.build_world import apply_forest_trees

        ids = {"air": 0, "oak_log": 8, "oak_leaves": 9}
        section = np.zeros((16, 16, 16), dtype=np.uint32)
        result = apply_forest_trees(section, 4, [(8, 8, 65, 5)], ids)
        self.assertTrue(np.any(result == ids["oak_log"]))
        self.assertTrue(np.any(result == ids["oak_leaves"]))
        self.assertEqual(result[8, 2, 8], ids["oak_log"])



    def test_ground_details_are_deterministic_and_keep_villages_clear(self):
        import numpy as np
        from tools.build_world import plan_ground_details

        surface = np.full((16, 16), 75, dtype=np.int16)
        codes = np.full((16, 16), 2, dtype=np.uint8)
        first = plan_ground_details(surface, codes, 0, 0, [], 63)
        second = plan_ground_details(surface, codes, 0, 0, [], 63)
        self.assertEqual(first, second)
        self.assertGreater(len(first), 0)
        protected = [{"center": {"x": 8, "z": 8}, "radius_blocks": 20}]
        self.assertEqual(plan_ground_details(surface, codes, 0, 0, protected, 63), [])

    def test_rock_generation_is_sparse_even_in_mountain_biome(self):
        import numpy as np
        from tools.build_world import plan_ground_details
        surface = np.full((16, 16), 80, dtype=np.int16)
        codes = np.full((16, 16), 5, dtype=np.uint8)
        details = plan_ground_details(surface, codes, 0, 0, [], 63)
        self.assertLess(len(details), 5)

    def test_tree_canopy_height_is_included_in_chunk_range(self):
        import numpy as np
        from tools.build_world import required_chunk_max
        surface = np.full((16, 16), 95, dtype=np.int16)
        self.assertEqual(required_chunk_max(surface, [(8, 8, 95, 6)], []), 102)

    def test_ground_details_restrict_rocks_to_hills_and_mountains(self):
        import numpy as np
        from tools.build_world import plan_ground_details

        surface = np.full((16, 16), 80, dtype=np.int16)
        codes = np.full((16, 16), 5, dtype=np.uint8)
        details = plan_ground_details(surface, codes, 0, 0, [], 63)
        self.assertTrue(details)
        self.assertTrue(all(kind in ("boulder", "mossy_boulder")
                            for _, _, _, kind in details))

    def test_ground_detail_stamping_places_plants_and_rocks(self):
        import numpy as np
        from tools.build_world import apply_ground_details

        ids = {"air": 0, "short_grass": 1, "fern": 2, "dandelion": 3,
               "poppy": 4, "cornflower": 5, "oxeye_daisy": 6,
               "andesite": 7, "mossy_cobblestone": 8}
        section = np.zeros((16, 16, 16), dtype=np.uint32)
        details = [(4, 4, 65, "short_grass"), (8, 8, 65, "boulder")]
        result = apply_ground_details(section, 4, details, ids)
        self.assertEqual(result[4, 2, 4], ids["short_grass"])
        self.assertEqual(result[8, 2, 8], ids["andesite"])


class FakeBlock:
    def __init__(self, namespace, base_name):
        self.namespace = namespace
        self.base_name = base_name

    def __repr__(self):
        return f"{self.namespace}:{self.base_name}"


class FakeBlockTranslator:
    def to_universal(self, block):
        return FakeBlock("universal_minecraft", block.base_name), None, False

    def from_universal(self, block, block_entity=None):
        return FakeBlock("minecraft", block.base_name), None, False


class FakeTranslationManager:
    def get_version(self, platform, version):
        if platform != "bedrock" or version != (26, 50, 0):
            raise AssertionError((platform, version))
        return type("VersionTranslator", (), {"block": FakeBlockTranslator()})()


class FakeBlockPalette:
    def __init__(self):
        self.blocks = []

    def get_add_block(self, block):
        self.blocks.append(block)
        return len(self.blocks) - 1


class FakeBedrockLevel:
    def __init__(self):
        self.level_wrapper = type(
            "Wrapper", (), {"platform": "bedrock", "version": (26, 50, 0)}
        )()
        self.translation_manager = FakeTranslationManager()
        self.block_palette = FakeBlockPalette()


class UniversalPaletteTests(unittest.TestCase):
    def test_registers_only_translated_universal_blocks(self):
        level = FakeBedrockLevel()
        names = (
            "air", "bedrock", "stone", "dirt", "grass_block",
            "sand", "water", "snow_block",
        )

        block_ids = register_universal_block_palette(level, names, block_class=FakeBlock)

        self.assertEqual(set(block_ids), set(names))
        self.assertEqual(len(level.block_palette.blocks), len(names))
        self.assertTrue(
            all(block.namespace == "universal_minecraft"
                for block in level.block_palette.blocks)
        )
        # The logical terrain key stays snow_block, but Bedrock's actual ID is snow.
        self.assertEqual(level.block_palette.blocks[-1].base_name, "snow")

    def test_rejects_non_bedrock_world_before_palette_mutation(self):
        level = FakeBedrockLevel()
        level.level_wrapper.platform = "java"

        with self.assertRaisesRegex(RuntimeError, "exige mundo-base Bedrock"):
            register_universal_block_palette(
                level, ("stone",), block_class=FakeBlock
            )

        self.assertEqual(level.block_palette.blocks, [])

    def test_registers_every_block_used_by_generated_villages(self):
        import json
        layout_path = Path(__file__).resolve().parents[1] / "world" / "ilha-viva-world.json"
        layout = json.loads(layout_path.read_text())
        names = required_village_block_names(layout["regions"])

        for expected in ("polished_blackstone", "crying_obsidian",
                         "purple_stained_glass", "amethyst_block", "glowstone"):
            self.assertIn(expected, names)

        level = FakeBedrockLevel()
        block_ids = register_universal_block_palette(level, names, block_class=FakeBlock)
        self.assertEqual(set(block_ids), set(names))
        self.assertEqual(len(level.block_palette.blocks), len(names))


if __name__ == "__main__":
    unittest.main()


class VillageStructureTests(unittest.TestCase):
    def test_three_villages_generate_real_block_placements_at_configured_centers(self):
        import json
        from tools.village_structures import plan_village_blocks
        layout = json.loads((Path(__file__).resolve().parents[1] / "world" / "ilha-viva-world.json").read_text())
        chunks = plan_village_blocks(layout["regions"])
        placements = [p for values in chunks.values() for p in values]
        self.assertGreater(len(placements), 1000)
        self.assertTrue(any(x < -650 and z > 350 for x, y, z, b in placements))
        self.assertTrue(any(x > 500 and z > 250 for x, y, z, b in placements))
        self.assertTrue(any(x < -250 and z < -620 for x, y, z, b in placements))

    def test_required_landmarks_exist_for_each_village(self):
        import json
        from tools.village_structures import plan_village_blocks
        layout = json.loads((Path(__file__).resolve().parents[1] / "world" / "ilha-viva-world.json").read_text())
        chunks = plan_village_blocks(layout["regions"])
        blocks = [p[3] for values in chunks.values() for p in values]
        self.assertIn("lantern", blocks)
        self.assertIn("barrel", blocks)
        self.assertIn("campfire", blocks)
        self.assertIn("glass", blocks)
