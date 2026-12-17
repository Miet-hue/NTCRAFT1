import { system } from "@minecraft/server";
import {
  PROTOTYPE_SIZE,
  SEA_LEVEL,
  MIN_Y,
  MAX_Y,
  getTerrainColumn
} from "./terrain.js";

const COLUMNS_PER_TICK = 12;
const WATER = "minecraft:water";
const AIR = "minecraft:air";
const STONE = "minecraft:stone";
const DIRT = "minecraft:dirt";
const SAND = "minecraft:sand";

export function startIslandPrototype(player) {
  const dimension = player.dimension;
  const centerX = Math.floor(player.location.x);
  const centerZ = Math.floor(player.location.z);
  const startX = centerX - Math.floor(PROTOTYPE_SIZE / 2);
  const startZ = centerZ - Math.floor(PROTOTYPE_SIZE / 2);
  const totalColumns = PROTOTYPE_SIZE * PROTOTYPE_SIZE;
  let cursor = 0;
  let placedColumns = 0;

  player.sendMessage("§e[Ilha Viva]§r Gerando protótipo 128×128 em lotes pequenos. Evite sair da área durante a geração.");

  const task = system.runInterval(() => {
    let processed = 0;

    try {
      while (processed < COLUMNS_PER_TICK && cursor < totalColumns) {
        const localX = cursor % PROTOTYPE_SIZE;
        const localZ = Math.floor(cursor / PROTOTYPE_SIZE);
        const worldX = startX + localX;
        const worldZ = startZ + localZ;
        const dx = localX - PROTOTYPE_SIZE / 2;
        const dz = localZ - PROTOTYPE_SIZE / 2;
        const column = getTerrainColumn(dx, dz);

        for (let y = MIN_Y; y <= MAX_Y; y++) {
          let blockType = AIR;

          if (y === MIN_Y) {
            blockType = column.kind === "ocean" ? SAND : STONE;
          } else if (column.kind === "ocean") {
            blockType = y <= SEA_LEVEL ? WATER : AIR;
          } else if (y <= column.surfaceY - 3) {
            blockType = STONE;
          } else if (y < column.surfaceY) {
            blockType = column.kind === "beach" ? SAND : DIRT;
          } else if (y === column.surfaceY) {
            blockType = column.topBlock;
          } else if (y <= SEA_LEVEL && column.surfaceY < SEA_LEVEL) {
            blockType = WATER;
          }

          const block = dimension.getBlock({ x: worldX, y, z: worldZ });
          if (block) block.setType(blockType);
        }

        cursor++;
        processed++;
        placedColumns++;
      }

      if (cursor >= totalColumns) {
        system.clearRun(task);
        player.sendMessage("§a[Ilha Viva]§r Protótipo concluído: 128×128 colunas. Esta é uma prova de terreno, ainda não é a ilha final de 2.048×2.048.");
      }
    } catch (error) {
      system.clearRun(task);
      player.sendMessage("§c[Ilha Viva] Erro durante a geração: " + String(error));
    }
  }, 1);

  return { totalColumns, placedColumns };
}
