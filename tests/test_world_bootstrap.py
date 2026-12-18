import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class WorldBootstrapTests(unittest.TestCase):
    def test_main_bootstraps_villages_spawn_and_starter_horses(self):
        s=(ROOT/"BP/scripts/main.js").read_text()
        self.assertIn('import { buildVillages } from "./villages/village-builder.js";',s)
        self.assertIn("world.setDefaultSpawnLocation(SAFE_SPAWN)",s)
        self.assertIn("world.afterEvents.playerSpawn.subscribe",s)
        self.assertIn("void buildVillages(player)",s)
        self.assertIn("dimension.spawnEntity(horse.id, horse.location)",s)
    def test_mining_village_has_portal_and_ticking_bounds_cover_it(self):
        l=(ROOT/"BP/scripts/villages/village-layout.js").read_text()
        b=(ROOT/"BP/scripts/villages/village-builder.js").read_text()
        self.assertIn('kind: "portal", dx: -40, dz: 8',l)
        self.assertIn("function* buildPortal",b)
        self.assertIn('type: "ilha:cristal_portal"',b)
        self.assertIn("portalReach",l)
if __name__=="__main__":unittest.main()
