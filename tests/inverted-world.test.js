import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { CAVE, CRYSTALS, floorHeight, isPoolCell, isInsideCave } from "../BP/scripts/dimensions/inverted-cave-layout.js";

test("Mundo Invertido declara dimensão void", async () => {
  const dimension = JSON.parse(await readFile(resolve("BP/dimensions/mundo_invertido.json"), "utf8"));
  assert.equal(dimension.format_version, "1.26.50");
  assert.equal(dimension["minecraft:dimension"].description.identifier, "ilha:mundo_invertido");
  const components = dimension["minecraft:dimension"].components;
  assert.equal(components["minecraft:generation"].generator_type, "void");
  assert.equal(components["minecraft:dimension_height"].min_y, -64);
  assert.equal(components["minecraft:dimension_height"].height_range, 384);
});

test("layout da caverna tem spawn seguro, lago e cristais", () => {
  assert.equal(floorHeight(0, 0), 55);
  assert.equal(CAVE.spawn.y, 57);
  assert.ok(CAVE.spawn.y > floorHeight(0, 0));
  assert.ok(isPoolCell(CAVE.pool.x, CAVE.pool.z));
  assert.ok(!isPoolCell(0, 0));
  assert.ok(isInsideCave(CAVE.spawn.x, CAVE.spawn.z));
  assert.equal(CRYSTALS.length, 6);
  for (const crystal of CRYSTALS) assert.ok(isInsideCave(crystal.x, crystal.z));
});

test("construção é limitada por lotes e mantém chunks carregados", async () => {
  const builder = await readFile(resolve("BP/scripts/dimensions/inverted-cave-builder.js"), "utf8");
  const worldScript = await readFile(resolve("BP/scripts/dimensions/inverted-world.js"), "utf8");
  assert.match(builder, /BLOCKS_PER_TICK = 96/);
  assert.match(builder, /system\.runInterval/);
  assert.match(worldScript, /await world\.tickingAreaManager\.createTickingArea/);
  assert.match(worldScript, /await ensureInvertedCave\(destination\)/);
});

test("Resource Pack define névoa escura para ar, clima e água", async () => {
  const fog = JSON.parse(await readFile(resolve("RP/fogs/inverted_world.json"), "utf8"));
  assert.equal(fog.format_version, "1.16.100");
  assert.equal(fog["minecraft:fog_settings"].description.identifier, "ilha:nevoa_invertida");
  const distance = fog["minecraft:fog_settings"].distance;
  assert.equal(distance.air.fog_color, "#21172F");
  assert.equal(distance.weather.fog_color, "#171020");
  assert.equal(distance.water.fog_color, "#281832");
  for (const mode of ["air", "weather", "water"]) {
    assert.ok(distance[mode].fog_start <= distance[mode].fog_end);
  }
});

test("entrada e saída aplicam e removem a névoa pelo identificador próprio", async () => {
  const source = await readFile(resolve("BP/scripts/dimensions/inverted-world.js"), "utf8");
  assert.match(source, /const FOG_ID = "ilha:nevoa_invertida"/);
  assert.match(source, /const FOG_TAG = "ilha_invertido"/);
  assert.match(source, /fog @s push \\u0024\\{FOG_ID\\} \\u0024\\{FOG_TAG\\}/);
  assert.match(source, /fog @s remove \\u0024\\{FOG_TAG\\}/);
});
