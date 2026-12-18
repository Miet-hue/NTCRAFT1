import { system, world } from "@minecraft/server";
import { VILLAGES, VILLAGE_BUILD_BATCH, villageBounds, isVillageRoad } from "./village-layout.js";

const MARKER_BLOCK = "minecraft:lodestone";
const activeBuilds = new Set();
const activeVillages = new Set();

function* buildPlatform(village) {
  const { x: cx, z: cz } = village.center;
  const y = village.anchorY;
  for (let z = cz - village.radius; z <= cz + village.radius; z++) {
    for (let x = cx - village.radius; x <= cx + village.radius; x++) {
      const road = isVillageRoad(village, x, z);
      for (let depth = 1; depth <= 3; depth++) {
        yield { x, y: y - depth, z, type: depth === 3 ? village.foundation : "minecraft:stone" };
      }
      yield { x, y, z, type: road ? village.path : village.ground };
    }
  }
  for (let offset = -3; offset <= 0; offset++) {
    for (let side = -village.radius; side <= village.radius; side++) {
      yield { x: cx - village.radius, y: y + offset, z: cz + side, type: village.foundation };
      yield { x: cx + village.radius, y: y + offset, z: cz + side, type: village.foundation };
      yield { x: cx + side, y: y + offset, z: cz - village.radius, type: village.foundation };
      yield { x: cx + side, y: y + offset, z: cz + village.radius, type: village.foundation };
    }
  }
}

function* buildHouse(village, building) {
  const cx = village.center.x + building.dx;
  const cz = village.center.z + building.dz;
  const y = village.anchorY;
  const halfW = Math.floor(building.width / 2);
  const halfD = Math.floor(building.depth / 2);
  for (let z = -halfD; z <= halfD; z++) {
    for (let x = -halfW; x <= halfW; x++) {
      yield { x: cx + x, y, z: cz + z, type: village.foundation };
      for (let h = 1; h <= 3; h++) {
        const edge = Math.abs(x) === halfW || Math.abs(z) === halfD;
        if (!edge) continue;
        const door = z === halfD && x === 0 && h <= 2;
        const window = h === 2 && ((Math.abs(x) === halfW && z === 0) || (Math.abs(z) === halfD && Math.abs(x) === halfW - 1));
        yield { x: cx + x, y: y + h, z: cz + z, type: door ? "minecraft:air" : window ? "minecraft:glass" : village.wall };
      }
    }
  }
  for (let z = -halfD - 1; z <= halfD + 1; z++) {
    for (let x = -halfW - 1; x <= halfW + 1; x++) {
      yield { x: cx + x, y: y + 4, z: cz + z, type: village.roof };
    }
  }
  for (let x = -halfW; x <= halfW; x++) yield { x: cx + x, y: y + 5, z: cz, type: village.accent };
  yield { x: cx, y: y + 2, z: cz, type: "minecraft:lantern" };

  if (building.kind === "market") {
    for (let x = -halfW; x <= halfW; x++) yield { x: cx + x, y: y + 3, z: cz - halfD - 2, type: village.accent };
    yield { x: cx - 2, y: y + 1, z: cz, type: "minecraft:barrel" };
    yield { x: cx + 2, y: y + 1, z: cz, type: "minecraft:barrel" };
    yield { x: cx, y: y + 1, z: cz - 1, type: "minecraft:smoker" };
  } else if (building.kind === "depot") {
    for (const dx of [-2, 0, 2]) {
      yield { x: cx + dx, y: y + 1, z: cz - 1, type: "minecraft:barrel" };
      yield { x: cx + dx, y: y + 1, z: cz + 1, type: "minecraft:chest" };
    }
  } else if (building.kind === "smeltery") {
    for (const dx of [-2, 0, 2]) yield { x: cx + dx, y: y + 1, z: cz - 1, type: "minecraft:blast_furnace" };
    for (let h = 5; h <= 8; h++) yield { x: cx + halfW - 1, y: y + h, z: cz - halfD + 1, type: "minecraft:bricks" };
  } else if (building.kind === "mine") {
    for (let dx = -2; dx <= 2; dx++) {
      yield { x: cx + dx, y: y + 1, z: cz - halfD, type: village.accent };
      yield { x: cx + dx, y: y + 4, z: cz - halfD, type: village.accent };
    }
    for (let h = 1; h <= 3; h++) {
      yield { x: cx - 2, y: y + h, z: cz - halfD, type: village.foundation };
      yield { x: cx + 2, y: y + h, z: cz - halfD, type: village.foundation };
    }
    yield { x: cx, y: y + 1, z: cz, type: "minecraft:rail" };
  } else if (building.kind === "lookout") {
    for (let h = 1; h <= 8; h++) {
      for (const dx of [-2, 2]) {
        yield { x: cx + dx, y: y + h, z: cz - 2, type: village.wall };
        yield { x: cx + dx, y: y + h, z: cz + 2, type: village.wall };
      }
      for (const dz of [-2, 2]) {
        yield { x: cx - 2, y: y + h, z: cz + dz, type: village.wall };
        yield { x: cx + 2, y: y + h, z: cz + dz, type: village.wall };
      }
    }
    for (let z = -3; z <= 3; z++) for (let x = -3; x <= 3; x++) yield { x: cx + x, y: y + 9, z: cz + z, type: village.foundation };
    yield { x: cx, y: y + 10, z: cz, type: "minecraft:lantern" };
  } else if (building.kind === "gate") {
    for (let h = 1; h <= 6; h++) for (const dx of [-3, 3]) yield { x: cx + dx, y: y + h, z: cz - halfD, type: village.accent };
    for (let dx = -3; dx <= 3; dx++) yield { x: cx + dx, y: y + 6, z: cz - halfD, type: village.accent };
    for (let h = 1; h <= 5; h++) for (let dx = -2; dx <= 2; dx++) yield { x: cx + dx, y: y + h, z: cz - halfD, type: "minecraft:air" };
    yield { x: cx, y: y + 1, z: cz + 1, type: "minecraft:lodestone" };
  }
}

function* buildLighthouse(village, building) {
  const cx = village.center.x + building.dx;
  const cz = village.center.z + building.dz;
  const y = village.anchorY;
  for (let h = 0; h <= 9; h++) {
    for (let x = -2; x <= 2; x++) for (let z = -2; z <= 2; z++) {
      const edge = Math.abs(x) === 2 || Math.abs(z) === 2;
      if (h === 0) yield { x: cx + x, y, z: cz + z, type: village.foundation };
      else if (h === 9) yield { x: cx + x, y: y + h, z: cz + z, type: village.accent };
      else if (edge) yield { x: cx + x, y: y + h, z: cz + z, type: h % 2 ? village.wall : "minecraft:glass" };
    }
  }
  yield { x: cx, y: y + 8, z: cz, type: "minecraft:sea_lantern" };
}

function* buildPortal(village, building) {
  const cx=village.center.x+building.dx, cz=village.center.z+building.dz, y=village.anchorY;
  for(let dx=-2;dx<=2;dx++) yield {x:cx+dx,y,z:cz,type:"minecraft:polished_blackstone"};
  for(let h=1;h<=5;h++){yield {x:cx-2,y:y+h,z:cz,type:"minecraft:crying_obsidian"};yield {x:cx+2,y:y+h,z:cz,type:"minecraft:crying_obsidian"};}
  for(let dx=-2;dx<=2;dx++) yield {x:cx+dx,y:y+6,z:cz,type:"minecraft:crying_obsidian"};
  for(let dx=-1;dx<=1;dx++) for(let h=1;h<=4;h++) yield {x:cx+dx,y:y+h,z:cz,type:"minecraft:purple_stained_glass"};
  yield {x:cx,y:y+1,z:cz,type:"ilha:cristal_portal"};
  for(const dx of [-3,3]){yield {x:cx+dx,y:y+1,z:cz,type:"minecraft:amethyst_block"};yield {x:cx+dx,y:y+2,z:cz,type:"minecraft:glowstone"};}
  yield {x:cx,y:y+7,z:cz,type:"minecraft:amethyst_block"};
}

function* buildDock(village) {
  const { x: cx, z: cz } = village.center;
  const y = village.anchorY - 1;
  for (let z = 0; z <= 28; z++) {
    for (let x = -3; x <= 3; x++) yield { x: cx + x, y, z: cz + village.radius + z, type: "minecraft:oak_planks" };
    if (z % 4 === 0) for (const x of [-3, 3]) {
      for (let h = 1; h <= 3; h++) yield { x: cx + x, y: y + h, z: cz + village.radius + z, type: "minecraft:oak_fence" };
    }
  }
}

function* villageOperations(village) {
  yield* buildPlatform(village);
  for (const building of village.buildings) {
    if (building.kind === "lighthouse") yield* buildLighthouse(village, building);
    else if (building.kind === "portal") yield* buildPortal(village, building);
    else yield* buildHouse(village, building);
  }
  if (village.dock) yield* buildDock(village);
}

function setBlock(dimension, operation) {
  const block = dimension.getBlock({ x: operation.x, y: operation.y, z: operation.z });
  if (!block) throw new Error("Chunk/bloco indisponível em " + operation.x + "," + operation.y + "," + operation.z);
  block.setType(operation.type);
}

async function buildVillage(player, village) {
  if (activeVillages.has(village.id)) throw new Error(village.name + " já está sendo construída por outro jogador.");
  activeVillages.add(village.id);
  const dimension = world.getDimension("minecraft:overworld");
  const bounds = villageBounds(village);
  const areaId = "ilha_vila_" + village.id;
  try {
    if (!world.tickingAreaManager.hasCapacity({ dimension, ...bounds })) {
      throw new Error("Sem capacidade de ticking area para " + village.name + ".");
    }
    await world.tickingAreaManager.createTickingArea(areaId, { dimension, ...bounds });
    const marker = dimension.getBlock({ x: village.center.x, y: village.anchorY - 5, z: village.center.z });
    if (marker?.typeId === MARKER_BLOCK) {
      player.sendMessage("§7[Ilha Viva]§r " + village.name + " já foi construída; pulando.");
      return;
    }
    player.sendMessage("§e[Ilha Viva]§r Construindo " + village.name + "...");
    const operations = villageOperations(village);
    let task;
    await new Promise((resolve, reject) => {
      task = system.runInterval(() => {
        try {
          let count = 0;
          while (count < VILLAGE_BUILD_BATCH) {
            const next = operations.next();
            if (next.done) {
              system.clearRun(task);
              const markerBlock = dimension.getBlock({ x: village.center.x, y: village.anchorY - 5, z: village.center.z });
              if (!markerBlock) throw new Error("Não foi possível gravar o marcador de conclusão.");
              markerBlock.setType(MARKER_BLOCK);
              resolve();
              return;
            }
            setBlock(dimension, next.value);
            count++;
          }
        } catch (error) {
          system.clearRun(task);
          reject(error);
        }
      }, 1);
    });
    player.sendMessage("§a[Ilha Viva]§r " + village.name + " concluída.");
  } finally {
    if (world.tickingAreaManager.hasTickingArea(areaId)) world.tickingAreaManager.removeTickingArea(areaId);
    activeVillages.delete(village.id);
  }
}

export async function buildVillages(player, villageIds = VILLAGES.map((village) => village.id)) {
  if (activeBuilds.has(player.id)) {
    player.sendMessage("§e[Ilha Viva]§r Uma construção de vila já está em andamento para você.");
    return;
  }
  if (player.dimension.id !== "minecraft:overworld") {
    player.sendMessage("§e[Ilha Viva]§r Volte ao mundo principal para construir as vilas.");
    return;
  }
  activeBuilds.add(player.id);
  try {
    for (const id of villageIds) {
      const village = VILLAGES.find((entry) => entry.id === id);
      if (!village) throw new Error("Vila desconhecida: " + id);
      await buildVillage(player, village);
    }
    player.sendMessage("§a[Ilha Viva]§r Construção das vilas solicitadas finalizada.");
  } catch (error) {
    player.sendMessage("§c[Ilha Viva]§r Falha na construção: " + String(error));
  } finally {
    activeBuilds.delete(player.id);
  }
}
