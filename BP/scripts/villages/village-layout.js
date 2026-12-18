export const VILLAGE_BUILD_BATCH = 96;

export const VILLAGES = [
  {
    id: "fishing_coast",
    eventId: "ilha:vila_pesqueira",
    name: "Vila Pesqueira",
    center: { x: -650, z: 350 },
    anchorY: 68,
    radius: 24,
    ground: "minecraft:sand",
    path: "minecraft:oak_planks",
    wall: "minecraft:oak_planks",
    roof: "minecraft:blue_wool",
    foundation: "minecraft:cobblestone",
    accent: "minecraft:light_blue_wool",
    buildings: [
      { id: "casa_pescador_1", kind: "house", dx: -13, dz: -10, width: 7, depth: 7 },
      { id: "casa_pescador_2", kind: "house", dx: 12, dz: -10, width: 7, depth: 7 },
      { id: "casa_pescador_3", kind: "house", dx: -13, dz: 10, width: 7, depth: 7 },
      { id: "mercado_peixes", kind: "market", dx: 12, dz: 10, width: 9, depth: 7 },
      { id: "farol", kind: "lighthouse", dx: 0, dz: -19, width: 5, depth: 5 },
      { id: "portal_vertice", kind: "portal", dx: -18, dz: -5, width: 5, depth: 1 }
    ],
    dock: true
  },
  {
    id: "mining_village",
    eventId: "ilha:vila_mineiradora",
    name: "Vila Mineiradora",
    center: { x: 500, z: 250 },
    anchorY: 78,
    radius: 24,
    ground: "minecraft:grass_block",
    path: "minecraft:dirt_path",
    wall: "minecraft:spruce_planks",
    roof: "minecraft:orange_terracotta",
    foundation: "minecraft:stone_bricks",
    accent: "minecraft:cut_copper",
    buildings: [
      { id: "casa_mineiro_1", kind: "house", dx: -13, dz: -10, width: 7, depth: 7 },
      { id: "casa_mineiro_2", kind: "house", dx: 12, dz: -10, width: 7, depth: 7 },
      { id: "casa_mineiro_3", kind: "house", dx: -13, dz: 10, width: 7, depth: 7 },
      { id: "deposito_minerios", kind: "depot", dx: 12, dz: 10, width: 9, depth: 7 },
      { id: "fundicao", kind: "smeltery", dx: 0, dz: -19, width: 9, depth: 7 },
      { id: "entrada_mina", kind: "mine", dx: 0, dz: 19, width: 9, depth: 5 },
      { id: "portal_vertice", kind: "portal", dx: -40, dz: 8, width: 5, depth: 1 }
    ],
    dock: false
  },
  {
    id: "mountain_village",
    eventId: "ilha:vila_montanhosa",
    name: "Vila Montanhosa",
    center: { x: -250, z: -620 },
    anchorY: 94,
    radius: 24,
    ground: "minecraft:stone",
    path: "minecraft:stone_bricks",
    wall: "minecraft:stripped_spruce_log",
    roof: "minecraft:deepslate_tiles",
    foundation: "minecraft:stone_bricks",
    accent: "minecraft:polished_andesite",
    buildings: [
      { id: "casa_montanha_1", kind: "house", dx: -13, dz: -10, width: 7, depth: 7 },
      { id: "casa_montanha_2", kind: "house", dx: 12, dz: -10, width: 7, depth: 7 },
      { id: "casa_montanha_3", kind: "house", dx: -13, dz: 10, width: 7, depth: 7 },
      { id: "posto_guarda", kind: "depot", dx: 12, dz: 10, width: 7, depth: 7 },
      { id: "observatorio", kind: "lookout", dx: 0, dz: -19, width: 7, depth: 7 },
    ],
    dock: false
  }
];

export function getVillage(id) {
  return VILLAGES.find((village) => village.id === id) ?? null;
}

export function villageBounds(village) {
  const portalReach = village.id === "mining_village" ? 48 : 0;
  return {
    from: { x: village.center.x - village.radius - 3 - portalReach, y: village.anchorY - 6, z: village.center.z - village.radius - 3 },
    to: { x: village.center.x + village.radius + 3, y: village.anchorY + 15, z: village.center.z + village.radius + 32 }
  };
}

export function isVillageRoad(village, x, z) {
  const dx = x - village.center.x;
  const dz = z - village.center.z;
  return Math.abs(dx) <= 2 || Math.abs(dz) <= 2;
}

// ---- Ponto de nascimento seguro -------------------------------------------------
// O chão completo da vila é construído aos poucos (lotes por tick) DEPOIS que o jogador entra.
// Para ninguém nascer no ar sobre o oceano, uma plataforma pequena é colocada primeiro, em um
// único tick, e só então o jogador é teleportado para cima dela.
export const SPAWN_PAD_RADIUS = 4;
export const SPAWN_HEADROOM = 3;
export const SPAWN_PROTECTION_TICKS = 600;

export function getSpawnPoint(village = VILLAGES[0]) {
  return { x: village.center.x + 0.5, y: village.anchorY + 1, z: village.center.z + 0.5 };
}

export function spawnPadBounds(village = VILLAGES[0]) {
  const r = SPAWN_PAD_RADIUS + 2;
  return {
    from: { x: village.center.x - r, y: village.anchorY - 4, z: village.center.z - r },
    to: { x: village.center.x + r, y: village.anchorY + SPAWN_HEADROOM + 1, z: village.center.z + r }
  };
}

// Mesmos blocos que o chão da vila usará (idempotente com buildPlatform), mais ar livre acima.
export function* spawnPadOperations(village = VILLAGES[0]) {
  const { x: cx, z: cz } = village.center;
  const y = village.anchorY;
  for (let z = cz - SPAWN_PAD_RADIUS; z <= cz + SPAWN_PAD_RADIUS; z++) {
    for (let x = cx - SPAWN_PAD_RADIUS; x <= cx + SPAWN_PAD_RADIUS; x++) {
      for (let depth = 3; depth >= 1; depth--) {
        yield { x, y: y - depth, z, type: depth === 3 ? village.foundation : "minecraft:stone" };
      }
      yield { x, y, z, type: isVillageRoad(village, x, z) ? village.path : village.ground };
      for (let h = 1; h <= SPAWN_HEADROOM; h++) yield { x, y: y + h, z, type: "minecraft:air" };
    }
  }
}

// ---- Portais para a dimensão Vértice --------------------------------------------
// O ponto de ativação fica 2 blocos acima do chão, no centro da moldura (ver buildPortal).
export function portalGate(village, building) {
  return { x: village.center.x + building.dx, y: village.anchorY + 2, z: village.center.z + building.dz };
}

export const PORTAL_GATES = VILLAGES.flatMap((village) =>
  village.buildings.filter((b) => b.kind === "portal").map((b) => ({ villageId: village.id, gate: portalGate(village, b) })));
