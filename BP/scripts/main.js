import { world } from "@minecraft/server";
import { startIslandPrototype } from "./island/generator.js";

world.afterEvents.playerSpawn.subscribe(({ player, initialSpawn }) => {
  if (!initialSpawn) return;
  player.sendMessage("§a[Ilha Viva]§r Protótipo carregado. Em um mundo de teste, use §e/scriptevent ilha:gerar§r para construir a ilha demonstrativa 128×128.");
});

world.afterEvents.scriptEventReceive.subscribe((event) => {
  if (event.id !== "ilha:gerar") return;

  const player = event.sourceEntity;
  if (!player || player.typeId !== "minecraft:player") {
    world.sendMessage("§c[Ilha Viva]§r Execute o evento dentro do jogo por um jogador.");
    return;
  }

  startIslandPrototype(player);
});
