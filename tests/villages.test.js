import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { VILLAGES, VILLAGE_BUILD_BATCH, getVillage, villageBounds, isVillageRoad } from "../BP/scripts/villages/village-layout.js";

test("as três vilas têm centros, cotas e identidades independentes", () => {
  assert.equal(VILLAGES.length, 3);
  assert.deepEqual(VILLAGES.map((v) => v.id), ["fishing_coast", "mining_village", "mountain_village"]);
  assert.deepEqual(VILLAGES.map((v) => v.anchorY), [68, 78, 94]);
  assert.equal(new Set(VILLAGES.map((v) => v.center.x + "," + v.center.z)).size, 3);
  assert.notEqual(VILLAGES[0].roof, VILLAGES[1].roof);
  assert.notEqual(VILLAGES[1].wall, VILLAGES[2].wall);
});

test("as especialidades arquitetônicas estão atribuídas à vila correta", () => {
  const fishing = getVillage("fishing_coast");
  const mining = getVillage("mining_village");
  const mountain = getVillage("mountain_village");
  assert.ok(fishing.buildings.some((b) => b.kind === "market"));
  assert.ok(fishing.buildings.some((b) => b.kind === "lighthouse"));
  assert.equal(fishing.dock, true);
  assert.ok(mining.buildings.some((b) => b.kind === "smeltery"));
  assert.ok(mining.buildings.some((b) => b.kind === "mine"));
  assert.ok(mountain.buildings.some((b) => b.kind === "lookout"));
  assert.ok(mountain.buildings.some((b) => b.kind === "gate"));
});

test("construção usa lotes limitados e áreas de chunks temporárias", async () => {
  const builder = await readFile(resolve("BP/scripts/villages/village-builder.js"), "utf8");
  assert.equal(VILLAGE_BUILD_BATCH, 96);
  assert.match(builder, /system\.runInterval/);
  assert.match(builder, /createTickingArea/);
  assert.match(builder, /removeTickingArea/);
  assert.match(builder, /MARKER_BLOCK/);
  assert.match(builder, /activeBuilds/);
});

test("as três regiões têm áreas de construção separadas", () => {
  for (const village of VILLAGES) {
    const bounds = villageBounds(village);
    assert.ok(bounds.from.x < village.center.x);
    assert.ok(bounds.to.x > village.center.x);
    assert.ok(bounds.from.y < village.anchorY);
    assert.ok(bounds.to.y > village.anchorY + 10);
  }
  assert.equal(isVillageRoad(VILLAGES[0], VILLAGES[0].center.x, VILLAGES[0].center.z + 10), true);
});

test("comandos das vilas estão conectados ao script principal", async () => {
  const main = await readFile(resolve("BP/scripts/main.js"), "utf8");
  assert.match(main, /event\.id === "ilha:vilas"/);
  assert.match(main, /village\.eventId === event\.id/);
  assert.match(main, /buildVillages\(player, \[village\.id\]\)/);
});
