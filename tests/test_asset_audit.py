"""Regressão: o pacote COMMITADO deve ser completo, sem depender de geradores para ter ovos e ícones."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import audit_assets  # noqa: E402

# Categorias toleradas temporariamente (nenhuma).
ALLOWED_CATEGORIES = {"vanilla-override"}


class AssetAuditTests(unittest.TestCase):
    def test_committed_tree_has_no_broken_references(self):
        problems = [p for p in audit_assets.audit(ROOT)
                    if not any(p.startswith(f"[{c}]") for c in ALLOWED_CATEGORIES)]
        self.assertEqual(problems, [], "\n" + "\n".join(problems))

    def test_every_spawnable_creature_has_textured_egg(self):
        for name in ("lumilu", "bolhote", "pedrino", "cavalo_violeta", "cavalo_verdejante", "cavalo_rosado"):
            self.assertTrue((ROOT / "BP/items" / f"ovo_{name}.json").is_file(), name)
            self.assertTrue((ROOT / "RP/textures/items" / f"ovo_{name}.png").is_file(), name)

    def test_pack_icons_exist(self):
        for pack in ("BP", "RP"):
            self.assertTrue((ROOT / pack / "pack_icon.png").is_file(), pack)


if __name__ == "__main__":
    unittest.main()
