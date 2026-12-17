import test from "node:test";
import assert from "node:assert/strict";
import {
  PROTOTYPE_RADIUS,
  SEA_LEVEL,
  getTerrainColumn,
  getIslandRegion
} from "../BP/scripts/island/terrain.js";

test("o centro da ilha é terra e fica acima do nível do mar", () => {
  const column = getTerrainColumn(0, 0);
  assert.ok(["land", "beach"].includes(column.kind));
  assert.ok(column.surfaceY > SEA_LEVEL);
});

test("área muito distante do centro é oceano", () => {
  const column = getTerrainColumn(PROTOTYPE_RADIUS + 20, 0);
  assert.equal(column.kind, "ocean");
});

test("o perfil do terreno é determinístico", () => {
  assert.deepEqual(getTerrainColumn(13, -27), getTerrainColumn(13, -27));
});

test("regiões reservadas do protótipo são identificadas", () => {
  assert.equal(getIslandRegion(0, -30), "mountain_village_region");
  assert.equal(getIslandRegion(0, 30), "fishing_coast_region");
  assert.equal(getIslandRegion(30, 0), "mining_village_region");
});
