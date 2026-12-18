import test from "node:test";
import assert from "node:assert/strict";
import {
  VILLAGES, getSpawnPoint, spawnPadBounds, spawnPadOperations, SPAWN_PAD_RADIUS, SPAWN_HEADROOM
} from "../BP/scripts/villages/village-layout.js";

const village = VILLAGES[0];
const ops = [...spawnPadOperations(village)];
const at = (x, y, z) => ops.find((o) => o.x === x && o.y === y && o.z === z);

test("o ponto de nascimento fica no centro da primeira vila, um bloco acima do chão", () => {
  const p = getSpawnPoint(village);
  assert.equal(village.id, "fishing_coast");
  assert.equal(p.x, village.center.x + 0.5);
  assert.equal(p.z, village.center.z + 0.5);
  assert.equal(p.y, village.anchorY + 1);
});

test("existe bloco sólido exatamente sob os pés e ar livre na altura do jogador", () => {
  const p = getSpawnPoint(village);
  const under = at(Math.floor(p.x), p.y - 1, Math.floor(p.z));
  assert.ok(under, "sem chão sob o jogador");
  assert.notEqual(under.type, "minecraft:air");
  for (let h = 0; h < 2; h++) assert.equal(at(Math.floor(p.x), p.y + h, Math.floor(p.z)).type, "minecraft:air");
});

test("a plataforma cobre toda a área quadrada e tem fundação de 3 camadas", () => {
  const side = SPAWN_PAD_RADIUS * 2 + 1;
  const ground = ops.filter((o) => o.y === village.anchorY);
  assert.equal(ground.length, side * side);
  assert.ok(ground.every((o) => o.type !== "minecraft:air"));
  const stack = ops.filter((o) => o.x === village.center.x + 1 && o.z === village.center.z + 1 && o.y < village.anchorY);
  assert.equal(stack.length, 3);
  assert.equal(ops.filter((o) => o.y > village.anchorY).length, side * side * SPAWN_HEADROOM);
});

test("toda operação fica dentro dos limites da área carregada", () => {
  const { from, to } = spawnPadBounds(village);
  for (const o of ops) {
    assert.ok(o.x >= from.x && o.x <= to.x && o.y >= from.y && o.y <= to.y && o.z >= from.z && o.z <= to.z, JSON.stringify(o));
  }
});

test("é pequena o bastante para ser colocada em um único tick", () => {
  assert.ok(ops.length <= 1000, `${ops.length} blocos`);
});

test("a plataforma usa os mesmos blocos do chão da vila (sem conflito visual)", () => {
  const road = at(village.center.x, village.anchorY, village.center.z);
  assert.equal(road.type, village.path);
  const grass = at(village.center.x + 3, village.anchorY, village.center.z + 3);
  assert.equal(grass.type, village.ground);
});
