import { system } from "@minecraft/server";
import { CAVE, floorHeight } from "./inverted-cave-layout.js";

const DIMENSION_ID = "ilha:mundo_invertido";
const BOSS_ID = "ilha:o_reflexo";
const SAFE_BOSS_RADIUS = 42;
const SAFE_BOSS_RADIUS_SQ = SAFE_BOSS_RADIUS * SAFE_BOSS_RADIUS;

// Áreas hostis deliberadas. O centro, o lago e a arena permanecem zonas vazias.
const ZONES = [
  { id: "ilha:porco_vertice", points: [{ x: -30, z: -10 }, { x: -30, z: -18 }] },
  { id: "ilha:lobo_vertice", points: [{ x: -40, z: 20 }, { x: -38, z: 12 }] },
  { id: "ilha:esqueleto_vertice", points: [{ x: -25, z: -35 }, { x: -15, z: -35 }] }
];
const HOSTILE_IDS = new Set(ZONES.map(zone => zone.id));
let cleanupStarted = false;

function distanceSquared(a, b) {
  const dx = a.x - b.x;
  const dy = a.y - b.y;
  const dz = a.z - b.z;
  return dx * dx + dy * dy + dz * dz;
}

function isSafeSurface(dimension, x, z) {
  const y = floorHeight(x, z);
  const floor = dimension.getBlock({ x, y, z });
  const feet = dimension.getBlock({ x, y: y + 1, z });
  const head = dimension.getBlock({ x, y: y + 2, z });
  return !!floor && !!feet && !!head &&
    floor.typeId !== "minecraft:water" &&
    feet.typeId === "minecraft:air" &&
    head.typeId === "minecraft:air";
}

function removeArenaIntruders(dimension, boss) {
  for (const entity of dimension.getEntities()) {
    if (!HOSTILE_IDS.has(entity.typeId)) continue;
    // Lobos domesticados não são removidos; eles não recebem IA de ataque após a domesticação.
    if (entity.typeId === "ilha:lobo_vertice" && entity.getComponent("minecraft:is_tamed")) continue;
    if (distanceSquared(entity.location, boss.location) <= SAFE_BOSS_RADIUS_SQ) {
      try { entity.remove(); } catch {}
    }
  }
}

function populateZone(dimension, zone) {
  const existing = dimension.getEntities({ type: zone.id });
  for (const point of zone.points) {
    if (existing.some(entity => distanceSquared(entity.location, { x: point.x, y: floorHeight(point.x, point.z) + 1, z: point.z }) < 12 * 12)) continue;
    if (!isSafeSurface(dimension, point.x, point.z)) continue;
    const spawn = { x: point.x + 0.5, y: floorHeight(point.x, point.z) + 1, z: point.z + 0.5 };
    if (distanceSquared(spawn, CAVE.bossArena) <= SAFE_BOSS_RADIUS_SQ) continue;
    try { dimension.spawnEntity(zone.id, spawn); } catch {}
  }
}

export function populateVertexCreatures(dimension) {
  const bosses = dimension.getEntities({ type: BOSS_ID });
  const boss = bosses[0];
  if (!boss) return false;
  removeArenaIntruders(dimension, boss);
  for (const zone of ZONES) populateZone(dimension, zone);
  if (!cleanupStarted) {
    cleanupStarted = true;
    system.runInterval(() => {
      try {
        const currentBoss = dimension.getEntities({ type: BOSS_ID })[0];
        if (currentBoss) removeArenaIntruders(dimension, currentBoss);
      } catch {
        cleanupStarted = false;
      }
    }, 20);
  }
  return true;
}
