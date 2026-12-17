import { system, world } from "@minecraft/server";

const DIMENSION_ID = "ilha:mundo_invertido";
const SPAWN = { x: 0, y: 65, z: 0 };
const RETURN_FALLBACK = { x: -250, y: 90, z: -620 };
const PLATFORM_RADIUS = 8;
const MAX_LOAD_ATTEMPTS = 80;
const returnPoints = new Map();

function prepareLandingPlatform(dimension) {
  const center = dimension.getBlock(SPAWN);
  if (!center) return false;

  for (let x = -PLATFORM_RADIUS; x <= PLATFORM_RADIUS; x++) {
    for (let z = -PLATFORM_RADIUS; z <= PLATFORM_RADIUS; z++) {
      if (!dimension.getBlock({ x, y: 63, z })) return false;
    }
  }

  for (let x = -PLATFORM_RADIUS; x <= PLATFORM_RADIUS; x++) {
    for (let z = -PLATFORM_RADIUS; z <= PLATFORM_RADIUS; z++) {
      const edge = Math.abs(x) === PLATFORM_RADIUS || Math.abs(z) === PLATFORM_RADIUS;
      dimension.getBlock({ x, y: 63, z }).setType(edge ? "minecraft:polished_blackstone_bricks" : "minecraft:deepslate_tiles");
    }
  }

  for (const x of [-6, 6]) {
    for (const z of [-6, 6]) {
      dimension.getBlock({ x, y: 64, z }).setType("minecraft:amethyst_block");
      dimension.getBlock({ x, y: 65, z }).setType("minecraft:sea_lantern");
    }
  }
  return true;
}

export function enterInvertedWorld(player) {
  if (player.dimension.id === DIMENSION_ID) {
    player.sendMessage("§e[Ilha Viva]§r Você já está no Mundo Invertido.");
    return;
  }

  let destination;
  try {
    destination = world.getDimension(DIMENSION_ID);
  } catch (error) {
    player.sendMessage("§c[Ilha Viva]§r A dimensão não foi carregada. Verifique se o Behavior Pack está ativo.");
    return;
  }

  returnPoints.set(player.id, {
    dimensionId: player.dimension.id,
    location: { x: player.location.x, y: player.location.y, z: player.location.z }
  });

  player.sendMessage("§5[Ilha Viva]§r Abrindo passagem para o Mundo Invertido...");
  let attempts = 0;
  const task = system.runInterval(() => {
    attempts++;
    try {
      if (!prepareLandingPlatform(destination)) {
        if (attempts < MAX_LOAD_ATTEMPTS) return;
        system.clearRun(task);
        player.sendMessage("§c[Ilha Viva]§r Não foi possível carregar a área de chegada. Você permaneceu no mundo original.");
        return;
      }

      system.clearRun(task);
      player.teleport(SPAWN, { dimension: destination });
      player.sendMessage("§5[Ilha Viva]§r Você entrou no Mundo Invertido. Use §e/scriptevent ilha:retornar§5 para voltar.");
    } catch (error) {
      if (attempts >= MAX_LOAD_ATTEMPTS) {
        system.clearRun(task);
        player.sendMessage("§c[Ilha Viva]§r Falha ao preparar a chegada: " + String(error));
      }
    }
  }, 1);
}

export function returnFromInvertedWorld(player) {
  if (player.dimension.id !== DIMENSION_ID) {
    player.sendMessage("§e[Ilha Viva]§r Você não está no Mundo Invertido.");
    return;
  }

  const saved = returnPoints.get(player.id);
  const targetDimensionId = saved?.dimensionId ?? "minecraft:overworld";
  const targetLocation = saved?.location ?? RETURN_FALLBACK;
  try {
    const targetDimension = world.getDimension(targetDimensionId);
    player.teleport(targetLocation, { dimension: targetDimension });
    returnPoints.delete(player.id);
    player.sendMessage("§a[Ilha Viva]§r Você voltou ao mundo principal.");
  } catch (error) {
    player.sendMessage("§c[Ilha Viva]§r Não foi possível retornar: " + String(error));
  }
}
