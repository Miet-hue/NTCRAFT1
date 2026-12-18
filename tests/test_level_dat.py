import unittest
import struct
import tempfile
from pathlib import Path

from tools.build_world import normalize_bedrock_level_dat


def _string_tag(name: str, value: str) -> bytes:
    name_bytes = name.encode()
    value_bytes = value.encode()
    return b"\x08" + struct.pack("<H", len(name_bytes)) + name_bytes + struct.pack("<H", len(value_bytes)) + value_bytes


def _int_tag(name: str, value: int) -> bytes:
    name_bytes = name.encode()
    return b"\x03" + struct.pack("<H", len(name_bytes)) + name_bytes + struct.pack("<i", value)


def _fixture_level_dat() -> bytes:
    payload = (
        b"\x0a\x00\x00"
        + _string_tag("LevelName", "Water only world")
        + _int_tag("SpawnX", 0)
        + _int_tag("SpawnY", 32767)
        + _int_tag("SpawnZ", 0)
        + b"\x00"
    )
    return struct.pack("<II", 10, len(payload)) + payload


class BedrockLevelDatTests(unittest.TestCase):
    def test_normalizes_world_name_and_safe_spawn_without_corrupting_nbt(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "level.dat"
            path.write_bytes(_fixture_level_dat())
            normalize_bedrock_level_dat(Path(temp))
            data = path.read_bytes()
            version, length = struct.unpack_from("<II", data)
            self.assertEqual(version, 10)
            self.assertEqual(length, len(data) - 8)
            self.assertIn(b"Ilha Viva", data)
            self.assertNotIn(b"Water only world", data)
            self.assertIn(struct.pack("<i", -650), data)
            self.assertIn(struct.pack("<i", 69), data)
            self.assertIn(struct.pack("<i", 350), data)

    def test_rejects_non_nbt_level_dat(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "level.dat"
            path.write_bytes(b"fixture-not-a-real-level-dat")
            with self.assertRaises(SystemExit):
                normalize_bedrock_level_dat(Path(temp))


if __name__ == "__main__":
    unittest.main()
