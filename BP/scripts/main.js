import { system, world } from "@minecraft/server";
import { buildVillages } from "./villages/village-builder.js";
import { startAutomaticInvertedWorldAccess } from "./dimensions/inverted-world.js";
const OVERWORLD = "minecraft:overworld";
const SAFE_SPAWN = { x: -650, y: 69, z: 350 };
const HORSE_SPAWNS = [
  { id: "ilha:cavalo_verdejante", location: { x: -642, y: 69, z: 342 } },
  { id: "ilha:cavalo_violeta", location: { x: -650, y: 69, z: 342 } },
  { id: "ilha:cavalo_rosado", location: { x: -658, y: 69, z: 342 } },
];
let villageBootstrapStarted = false;
function ensureStarterHorses(dimension) {
  for (const horse of HORSE_SPAWNS) {
    try {
      const nearby = dimension.getEntities({ type: horse.id, location: horse.location, maxDistance: 24 });
      if (nearby.length === 0) dimension.spawnEntity(horse.id, horse.location);
    } catch (error) {
      world.sendMessage("§c[Ilha Viva]§r Não foi possível criar " + horse.id + ": " + String(error));
    }
  }
}
system.run(() => {
  try { world.setDefaultSpawnLocation(SAFE_SPAWN); }
  catch (error) { world.sendMessage("§c[Ilha Viva]§r Falha ao definir o ponto inicial: " + String(error)); }
});
world.afterEvents.playerSpawn.subscribe(({ player, initialSpawn }) => {
  system.runTimeout(() => {
    if (!player.isValid()) return;
    const overworld = world.getDimension(OVERWORLD);
    try { player.teleport(SAFE_SPAWN, { dimension: overworld }); }
    catch (error) { player.sendMessage("§c[Ilha Viva]§r Não foi possível posicionar você na vila inicial: " + String(error)); }
    if (!initialSpawn || villageBootstrapStarted) return;
    villageBootstrapStarted = true;
    void buildVillages(player);
    system.runTimeout(() => { if (player.isValid()) ensureStarterHorses(overworld); }, 40);
  }, 20);
});
startAutomaticInvertedWorldAccess();
