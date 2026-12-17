import { world } from "@minecraft/server";
import { startIslandPrototype } from "./island/generator.js";
import { enterInvertedWorld, returnFromInvertedWorld } from "./dimensions/inverted-world.js";
import { buildVillages } from "./villages/village-builder.js";
import { VILLAGES } from "./villages/village-layout.js";

world.afterEvents.playerSpawn.subscribe(({ player, initialSpawn }) => {
  if (!initialSpawn) return;
  player.sendMessage("§a[Ilha Viva]§r Protótipo carregado.");
  if (player.dimension.id === "ilha:mundo_invertido") {
    player.sendMessage("§e[Ilha Viva]§r Você está no Mundo Invertido. Use §e/scriptevent ilha:retornar§r para voltar.");
  } else {
    player.sendMessage("§7Comandos: §e/scriptevent ilha:gerar§7, §e/scriptevent ilha:vilas§7, §e/scriptevent ilha:invertido§7 e §e/scriptevent ilha:retornar§r.");
    player.sendMessage("§7Construção individual: §e/scriptevent ilha:vila_pesqueira§7, §e/scriptevent ilha:vila_mineiradora§7, §e/scriptevent ilha:vila_montanhosa§r.");
  }
});

world.afterEvents.scriptEventReceive.subscribe((event) => {
  const player = event.sourceEntity;
  if (!player || player.typeId !== "minecraft:player") {
    world.sendMessage("§c[Ilha Viva]§r Execute o evento dentro do jogo por um jogador.");
    return;
  }

  if (event.id === "ilha:gerar") {
    startIslandPrototype(player);
  } else if (event.id === "ilha:vilas") {
    buildVillages(player);
  } else if (VILLAGES.some((village) => village.eventId === event.id)) {
    const village = VILLAGES.find((entry) => entry.eventId === event.id);
    buildVillages(player, [village.id]);
  } else if (event.id === "ilha:invertido") {
    enterInvertedWorld(player);
  } else if (event.id === "ilha:retornar") {
    returnFromInvertedWorld(player);
  }
});
