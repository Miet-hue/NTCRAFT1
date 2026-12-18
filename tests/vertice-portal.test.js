import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { VILLAGES, PORTAL_GATES, getSpawnPoint, villageBounds, portalGate } from "../BP/scripts/villages/village-layout.js";

const fishing = VILLAGES.find((v) => v.id === "fishing_coast");
const mining = VILLAGES.find((v) => v.id === "mining_village");

test("a vila inicial tem um portal para o Vértice", () => {
  assert.ok(fishing.buildings.some((b) => b.kind === "portal"));
  assert.ok(PORTAL_GATES.some((g) => g.villageId === "fishing_coast"));
});

test("o portal da vila inicial fica perto do spawn, mas fora do raio de ativação ao nascer", () => {
  const gate = PORTAL_GATES.find((g) => g.villageId === "fishing_coast").gate;
  const s = getSpawnPoint(fishing);
  const d = Math.hypot(gate.x - s.x, gate.y - s.y, gate.z - s.z);
  assert.ok(d > 5 && d < 40, `distância ${d.toFixed(1)}`);
});

test("o portal fica dentro da plataforma, da área carregada e não colide com construções", () => {
  const b = fishing.buildings.find((x) => x.kind === "portal");
  const half = 3; // moldura (±2) + ametistas (±3)
  assert.ok(Math.abs(b.dx) + half <= fishing.radius && Math.abs(b.dz) <= fishing.radius);
  const { from, to } = villageBounds(fishing);
  const g = portalGate(fishing, b);
  assert.ok(g.x - half >= from.x && g.x + half <= to.x && g.z >= from.z && g.z <= to.z);
  assert.ok(g.y + 6 <= to.y);
  // caixas exatas: casas incluem o beiral do telhado (+1); o portal ocupa x±3 em um único z
  for (const o of fishing.buildings.filter((x) => x !== b && x.kind !== "lighthouse")) {
    const hw = Math.floor(o.width / 2) + 1, hd = Math.floor(o.depth / 2) + 1;
    const overlapX = b.dx - half <= o.dx + hw && b.dx + half >= o.dx - hw;
    const overlapZ = b.dz <= o.dz + hd && b.dz >= o.dz - hd;
    assert.ok(!(overlapX && overlapZ), `colide com ${o.id}`);
  }
  // não bloqueia as estradas (|dx| <= 2 ou |dz| <= 2)
  assert.ok(Math.abs(b.dz) - 1 > 2);
});

test("a fórmula do portão reproduz o gatilho original da Mineiradora", async () => {
  const b = mining.buildings.find((x) => x.kind === "portal");
  assert.deepEqual(portalGate(mining, b), { x: 460, y: 80, z: 258 });
  const src = await readFile(new URL("../BP/scripts/dimensions/inverted-world.js", import.meta.url), "utf8");
  assert.match(src, /MINING_GATE=\{x:460,y:80,z:258\}/);
  assert.match(src, /GATES\.some\(/);
});
