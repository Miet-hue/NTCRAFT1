import { system, world } from "@minecraft/server";

const SPRINT_SPEED_EFFECT = "speed";
const SPRINT_SPEED_AMPLIFIER = 0;
const EFFECT_REFRESH_TICKS = 3;
const boostedPlayers = new Set();

/**
 * Aplica um reforço moderado somente enquanto o jogador está correndo.
 * Se o jogador já possui efeito de velocidade, não o substitui.
 */
function updatePlayerSprint(player) {
  const id = player.id;
  const isBoosted = boostedPlayers.has(id);

  if (!player.isSprinting) {
    if (isBoosted) {
      try {
        const activeEffect = player.getEffect(SPRINT_SPEED_EFFECT);
        // Só remove o efeito curto que este módulo mantém. Uma poção recebida
        // durante a corrida tem duração/amplificador diferentes e deve continuar.
        if (
          activeEffect &&
          activeEffect.amplifier === SPRINT_SPEED_AMPLIFIER &&
          activeEffect.duration <= EFFECT_REFRESH_TICKS
        ) {
          player.removeEffect(SPRINT_SPEED_EFFECT);
        }
      } catch {
        // O jogador pode ter sido descarregado entre as verificações.
      }
      boostedPlayers.delete(id);
    }
    return;
  }

  if (isBoosted) {
    try {
      const activeEffect = player.getEffect(SPRINT_SPEED_EFFECT);
      if (
        activeEffect &&
        (activeEffect.amplifier !== SPRINT_SPEED_AMPLIFIER ||
          activeEffect.duration > EFFECT_REFRESH_TICKS)
      ) {
        // Um efeito externo foi aplicado durante a corrida: deixa de gerenciá-lo.
        boostedPlayers.delete(id);
        return;
      }

      player.addEffect(SPRINT_SPEED_EFFECT, EFFECT_REFRESH_TICKS, {
        amplifier: SPRINT_SPEED_AMPLIFIER,
        showParticles: false
      });
    } catch {
      boostedPlayers.delete(id);
    }
    return;
  }

  // Não interfere em poções de velocidade que o jogador já tenha recebido.
  try {
    if (player.getEffect(SPRINT_SPEED_EFFECT)) return;

    player.addEffect(SPRINT_SPEED_EFFECT, EFFECT_REFRESH_TICKS, {
      amplifier: SPRINT_SPEED_AMPLIFIER,
      showParticles: false
    });
    boostedPlayers.add(id);
  } catch {
    // Mantém o loop seguro se o jogador estiver em transição de dimensão.
  }
}

export function startSprintEnhancement() {
  system.runInterval(() => {
    for (const player of world.getAllPlayers()) {
      try {
        updatePlayerSprint(player);
      } catch {
        // Uma entidade inválida não deve interromper o processamento dos demais.
        boostedPlayers.delete(player.id);
      }
    }
  }, 1);

  world.afterEvents.playerLeave.subscribe((event) => {
    boostedPlayers.delete(event.playerId);
  });
}
