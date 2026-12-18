import { system, world } from "@minecraft/server";
import { REFLECTION_DIALOGUE } from "./reflection-audio-map.js";

const BOSS_TYPE = "ilha:o_reflexo";
const PHASE_THRESHOLDS = [0.75, 0.5, 0.25];
const PHASE_TRIGGERS = ["phase_2", "phase_3", "final_phase"];
const PHASE_SEQUENCE_TRIGGERS = ["phase_2_sequence", "phase_3_sequence", "final_phase_sequence"];
const COMBAT_LINE_IDS = ["fala_17", "fala_19", "fala_20"];
const states = new Map();
let started = false;

function stateFor(entity) {
  let state = states.get(entity.id);
  if (!state) {
    state = {
      entity,
      queue: [],
      played: new Set(),
      playing: false,
      generation: 0,
      phase: 0,
      combatCooldown: 0,
      combatLineIndex: 0,
      lastLocation: { x: entity.location.x, y: entity.location.y, z: entity.location.z },
      teleportCooldown: 0
    };
    states.set(entity.id, state);
  }
  return state;
}

function linesForTrigger(trigger) {
  return REFLECTION_DIALOGUE.filter((line) => line.trigger === trigger);
}

function enqueue(entity, lines, replace = false) {
  if (!entity || entity.typeId !== BOSS_TYPE || !lines.length) return;
  const state = stateFor(entity);
  if (replace) {
    state.queue.length = 0;
    state.generation++;
    state.playing = false;
  }
  for (const line of lines) {
    const repeatable = ["taunt", "teleport", "dragon_breath"].includes(line.trigger);
    if (state.played.has(line.id) && !repeatable) continue;
    state.queue.push(line);
    state.played.add(line.id);
  }
  playNext(state);
}

function playNext(state) {
  if (state.playing || state.queue.length === 0) return;
  const line = state.queue.shift();
  const generation = state.generation;
  state.playing = true;
  try {
    const entity = state.entity;
    entity.dimension.playSound(line.soundId, entity.location, { volume: 1, pitch: 1 });
  } catch (error) {
    console.warn("[Ilha Viva] Não foi possível reproduzir " + line.id + ": " + String(error));
  }
  const durationTicks = Math.max(1, Math.ceil((line.end - line.start) * 20) + 4);
  system.runTimeout(() => {
    if (state.generation !== generation) return;
    state.playing = false;
    playNext(state);
  }, durationTicks);
}

function getHealthRatio(entity) {
  try {
    const health = entity.getComponent("minecraft:health");
    if (!health) return 1;
    const maximum = health.defaultValue || 180;
    return maximum > 0 ? health.currentValue / maximum : 1;
  } catch {
    return 1;
  }
}

function updatePhase(entity) {
  const state = stateFor(entity);
  const ratio = getHealthRatio(entity);
  while (state.phase < PHASE_THRESHOLDS.length && ratio <= PHASE_THRESHOLDS[state.phase]) {
    const index = state.phase;
    state.phase++;
    enqueue(entity, [
      ...linesForTrigger(PHASE_TRIGGERS[index]),
      ...linesForTrigger(PHASE_SEQUENCE_TRIGGERS[index])
    ]);
  }
}

function playCombatHit(event) {
  const attacker = event.damageSource?.damagingEntity;
  if (attacker?.typeId !== BOSS_TYPE) return;
  const victim = event.hurtEntity;
  if (!victim || victim.typeId !== "minecraft:player") return;
  enqueue(attacker, linesForTrigger("melee_hit"));
}

export function playReflectionVoice(entity, trigger) {
  enqueue(entity, linesForTrigger(trigger));
}

export function playReflectionTeleportVoice(entity) {
  playReflectionVoice(entity, "teleport");
}

export function playReflectionBreathVoice(entity) {
  playReflectionVoice(entity, "dragon_breath");
}

export function startReflectionAudio() {
  if (started) return;
  started = true;

  world.afterEvents.entitySpawn.subscribe(({ entity }) => {
    if (entity.typeId === "minecraft:dragon_fireball") {
      // O projétil e a nuvem de bafo são nativos do Ender Dragon.
      system.runTimeout(() => {
        try {
          const owner = entity.getComponent("minecraft:projectile")?.owner;
          if (owner?.typeId === BOSS_TYPE) playReflectionBreathVoice(owner);
        } catch {
          // O projétil pode ter sido removido antes da leitura.
        }
      }, 1);
      return;
    }
    if (entity.typeId !== BOSS_TYPE) return;
    const state = stateFor(entity);
    state.phase = 0;
    state.lastLocation = { x: entity.location.x, y: entity.location.y, z: entity.location.z };
    enqueue(entity, linesForTrigger("spawn"));
    enqueue(entity, linesForTrigger("spawn_sequence"));
  });

  world.afterEvents.entityHurt.subscribe((event) => {
    if (event.hurtEntity?.typeId === BOSS_TYPE) updatePhase(event.hurtEntity);
    playCombatHit(event);
  });

  world.afterEvents.entityDie.subscribe(({ deadEntity }) => {
    if (deadEntity.typeId !== BOSS_TYPE) return;
    const state = stateFor(deadEntity);
    enqueue(deadEntity, [
      ...linesForTrigger("death"),
      ...linesForTrigger("death_sequence")
    ], true);
  });

  // Provocações espaçadas durante a perseguição; não altera a IA nem os ataques.
  system.runInterval(() => {
    for (const state of states.values()) {
      const boss = state.entity;
      try {
        const current = boss.location;
        const dx = current.x - state.lastLocation.x;
        const dy = current.y - state.lastLocation.y;
        const dz = current.z - state.lastLocation.z;
        if (state.teleportCooldown > 0) {
          state.teleportCooldown = Math.max(0, state.teleportCooldown - 20);
        } else if (dx * dx + dy * dy + dz * dz >= 64) {
          // Detecta saltos de pelo menos 8 blocos; caminhada normal não aciona a fala.
          playReflectionTeleportVoice(boss);
          state.teleportCooldown = 200;
        }
        state.lastLocation = { x: current.x, y: current.y, z: current.z };
      } catch {
        states.delete(boss.id);
        continue;
      }
      if (state.combatCooldown > 0) {
        state.combatCooldown = Math.max(0, state.combatCooldown - 20);
        continue;
      }
      try {
        const nearbyPlayer = world.getAllPlayers().find((player) => {
          if (player.dimension.id !== boss.dimension.id) return false;
          const dx = player.location.x - boss.location.x;
          const dy = player.location.y - boss.location.y;
          const dz = player.location.z - boss.location.z;
          return dx * dx + dy * dy + dz * dz <= 256;
        });
        if (!nearbyPlayer) continue;
        const lineId = COMBAT_LINE_IDS[state.combatLineIndex % COMBAT_LINE_IDS.length];
        state.combatLineIndex++;
        const line = REFLECTION_DIALOGUE.find((entry) => entry.id === lineId);
        enqueue(boss, line ? [line] : []);
        state.combatCooldown = 600;
      } catch {
        states.delete(boss.id);
      }
    }
  }, 20);
}
