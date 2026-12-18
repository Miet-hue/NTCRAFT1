import struct,tempfile,unittest
from pathlib import Path
from tools.generate_pack_icons import generate
class PackIconTests(unittest.TestCase):
    def test_behavior_and_resource_packs_receive_valid_128px_icons(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);self.assertEqual(generate(root),2)
            for pack in ("BP","RP"):
                data=(root/pack/"pack_icon.png").read_bytes()
                self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertEqual(struct.unpack(">II",data[16:24]),(128,128))
if __name__=="__main__":unittest.main()
