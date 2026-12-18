import { system, world } from "@minecraft/server";
import { buildVillages } from "./villages/village-builder.js";
import { startAutomaticInvertedWorldAccess } from "./dimensions/inverted-world.js";
import {
  VILLAGES, SPAWN_PROTECTION_TICKS, getSpawnPoint, spawnPadBounds, spawnPadOperations
} from "./villages/village-layout.js";
const OVERWORLD = "minecraft:overworld";
const STARTER_VILLAGE = VILLAGES[0];
const SAFE_SPAWN = getSpawnPoint(STARTER_VILLAGE);
const SPAWN_AREA_ID = "ilha_spawn_pad";
// Dentro da plataforma de nascimento (raio 4), para que nenhum cavalo caia antes do chão da vila existir.
const HORSE_SPAWNS = [
  { id: "ilha:cavalo_verdejante", location: { x: SAFE_SPAWN.x + 3, y: SAFE_SPAWN.y, z: SAFE_SPAWN.z + 3 } },
  { id: "ilha:cavalo_violeta", location: { x: SAFE_SPAWN.x, y: SAFE_SPAWN.y, z: SAFE_SPAWN.z + 3 } },
  { id: "ilha:cavalo_rosado", location: { x: SAFE_SPAWN.x - 3, y: SAFE_SPAWN.y, z: SAFE_SPAWN.z + 3 } },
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
// Rede de segurança: sem dano de queda e queda lenta logo ao nascer/renascer.
function protectFromFall(player) {
  try {
    player.addEffect("slow_falling", SPAWN_PROTECTION_TICKS, { amplifier: 0, showParticles: false });
    player.addEffect("resistance", SPAWN_PROTECTION_TICKS, { amplifier: 4, showParticles: false });
  } catch (error) { /* efeito indisponível não deve impedir o jogo */ }
}

// Coloca uma plataforma pequena em um único tick ANTES do teleporte; o chão completo da vila
// continua sendo construído depois, por cima dos mesmos blocos.
async function prepareSpawnPad(dimension) {
  const bounds = spawnPadBounds(STARTER_VILLAGE);
  let created = false;
  try {
    if (world.tickingAreaManager.hasCapacity({ dimension, ...bounds })) {
      await world.tickingAreaManager.createTickingArea(SPAWN_AREA_ID, { dimension, ...bounds });
      created = true;
    }
    for (const operation of spawnPadOperations(STARTER_VILLAGE)) {
      dimension.getBlock({ x: operation.x, y: operation.y, z: operation.z })?.setType(operation.type);
    }
  } finally {
    if (created && world.tickingAreaManager.hasTickingArea(SPAWN_AREA_ID)) world.tickingAreaManager.removeTickingArea(SPAWN_AREA_ID);
  }
}

system.run(() => {
  try { world.setDefaultSpawnLocation(SAFE_SPAWN); }
  catch (error) { world.sendMessage("§c[Ilha Viva]§r Falha ao definir o ponto inicial: " + String(error)); }
});
world.afterEvents.playerSpawn.subscribe(({ player, initialSpawn }) => {
  protectFromFall(player);
  system.runTimeout(async () => {
    if (!player.isValid()) return;
    const overworld = world.getDimension(OVERWORLD);
    try {
      await prepareSpawnPad(overworld);
    } catch (error) {
      player.sendMessage("§c[Ilha Viva]§r Não foi possível preparar o chão inicial: " + String(error));
    }
    if (!player.isValid()) return;
    try { player.teleport(SAFE_SPAWN, { dimension: overworld }); }
    catch (error) { player.sendMessage("§c[Ilha Viva]§r Não foi possível posicionar você na vila inicial: " + String(error)); }
    protectFromFall(player);
    if (!initialSpawn || villageBootstrapStarted) return;
    villageBootstrapStarted = true;
    player.sendMessage("§d[Ilha Viva]§r O portal para o Vértice fica na Vila Pesqueira, a oeste do ponto inicial. Aproxime-se dele para atravessar.");
    void buildVillages(player);
    system.runTimeout(() => { if (player.isValid()) ensureStarterHorses(overworld); }, 40);
  }, 1);
});
startAutomaticInvertedWorldAccess();
