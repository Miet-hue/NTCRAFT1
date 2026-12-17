import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";

test("Mundo Invertido declara dimensão void com identificador estável", async () => {
  const dimension = JSON.parse(await readFile(resolve("BP/dimensions/mundo_invertido.json"), "utf8"));
  assert.equal(dimension.format_version, "1.26.50");
  assert.equal(dimension["minecraft:dimension"].description.identifier, "ilha:mundo_invertido");
  const components = dimension["minecraft:dimension"].components;
  assert.equal(components["minecraft:generation"].generator_type, "void");
  assert.equal(components["minecraft:dimension_height"].min_y, -64);
  assert.equal(components["minecraft:dimension_height"].height_range, 384);
});

test("entrada carrega chunks antes de construir a plataforma e teleportar", async () => {
  const script = await readFile(resolve("BP/scripts/dimensions/inverted-world.js"), "utf8");
  assert.match(script, /await world\.tickingAreaManager\.createTickingArea/);
  assert.match(script, /buildLandingPlatform\(destination\)/);
  assert.match(script, /player\.teleport\(SPAWN, \{ dimension: destination \}\)/);
  assert.match(script, /world\.tickingAreaManager\.removeTickingArea\(areaId\)/);
  assert.match(script, /returnFromInvertedWorld/);
});
