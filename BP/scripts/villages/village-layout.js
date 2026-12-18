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
      { id: "farol", kind: "lighthouse", dx: 0, dz: -19, width: 5, depth: 5 }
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
