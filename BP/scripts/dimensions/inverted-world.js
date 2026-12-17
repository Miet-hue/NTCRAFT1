import { world } from "@minecraft/server";
import { ensureInvertedCave } from "./inverted-cave-builder.js";
import { CAVE } from "./inverted-cave-layout.js";

const DIMENSION_ID = "ilha:mundo_invertido";
const SPAWN = CAVE.spawn;
const RETURN_FALLBACK = { x: -250, y: 90, z: -620 };
const FOG_ID = "ilha:nevoa_invertida";
const FOG_TAG = "ilha_invertido";
const returnPoints = new Map();
const pendingEntries = new Set();

function applyInvertedFog(player) {
  try {
    player.runCommand(`fog @s push ${FOG_ID} ${FOG_TAG}`);
    return true;
  } catch (error) {
    player.sendMessage("§e[Ilha Viva]§r A névoa especial não foi ativada. Confira se os comandos/cheats estão habilitados e se o Resource Pack está ativo.");
    return false;
  }
}

function removeInvertedFog(player) {
  try {
    player.runCommand(`fog @s remove ${FOG_TAG}`);
    return true;
  } catch (error) {
    player.sendMessage("§e[Ilha Viva]§r Não foi possível remover a névoa automaticamente. Execute /fog @s remove " + FOG_TAG + " se ela permanecer.");
    return false;
  }
}

export async function enterInvertedWorld(player) {
  if (player.dimension.id === DIMENSION_ID || pendingEntries.has(player.id)) {
    player.sendMessage("§e[Ilha Viva]§r Você já está entrando ou está no Mundo Invertido.");
    return;
  }

  let destination;
  try {
    destination = world.getDimension(DIMENSION_ID);
  } catch (error) {
    player.sendMessage("§c[Ilha Viva]§r Dimensão indisponível. Verifique o Behavior Pack.");
    return;
  }

  const areaId = "ilha_invertido_" + player.id.replace(/[^a-zA-Z0-9_]/g, "_");
  const areaOptions = {
    dimension: destination,
    from: { x: CAVE.min - 2, y: 47, z: CAVE.min - 2 },
    to: { x: CAVE.max + 2, y: CAVE.ceilingY + 2, z: CAVE.max + 2 }
  };

  pendingEntries.add(player.id);
  returnPoints.set(player.id, {
    dimensionId: player.dimension.id,
    location: { x: player.location.x, y: player.location.y, z: player.location.z }
  });
  player.sendMessage("§5[Ilha Viva]§r Preparando a caverna do Mundo Invertido...");

  try {
    if (!world.tickingAreaManager.hasCapacity(areaOptions)) {
      throw new Error("Limite de chunks temporários atingido.");
    }
    await world.tickingAreaManager.createTickingArea(areaId, areaOptions);
    await ensureInvertedCave(destination);
    player.teleport(SPAWN, { dimension: destination });
    applyInvertedFog(player);
    player.sendMessage("§5[Ilha Viva]§r Você entrou. Explore o lago e os cristais; use §e/scriptevent ilha:retornar§5 para voltar.");
  } catch (error) {
    returnPoints.delete(player.id);
    player.sendMessage("§c[Ilha Viva]§r Falha ao preparar a caverna: " + String(error));
  } finally {
    if (world.tickingAreaManager.hasTickingArea(areaId)) {
      world.tickingAreaManager.removeTickingArea(areaId);
    }
    pendingEntries.delete(player.id);
  }
}

export function returnFromInvertedWorld(player) {
  if (player.dimension.id !== DIMENSION_ID) {
    player.sendMessage("§e[Ilha Viva]§r Você não está no Mundo Invertido.");
    return;
  }

  const saved = returnPoints.get(player.id);
  try {
    removeInvertedFog(player);
    const dimension = world.getDimension(saved?.dimensionId ?? "minecraft:overworld");
    player.teleport(saved?.location ?? RETURN_FALLBACK, { dimension });
    returnPoints.delete(player.id);
    player.sendMessage("§a[Ilha Viva]§r Você voltou ao mundo principal.");
  } catch (error) {
    player.sendMessage("§c[Ilha Viva]§r Não foi possível retornar: " + String(error));
  }
}
