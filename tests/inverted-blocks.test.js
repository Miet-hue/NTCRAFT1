import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";

test("caverna aplica os 17 blocos cinzentos e preserva os cristais", async () => {
  const builder = await readFile(resolve("BP/scripts/dimensions/inverted-cave-builder.js"), "utf8");
  const ids = ["cinza_pedra","cinza_terra","cinza_grama","cinza_areia","cinza_madeira",
    "cinza_deepslate","cinza_tuff","cinza_basalt","cinza_cascalho","cinza_tijolos_deepslate",
    "cinza_tronco","cinza_pedregulho","cinza_tijolos_pedra","cinza_pedra_musgosa",
    "cinza_folhas","cinza_argila","cinza_neve"];
  for (const id of ids) {
    assert.ok(builder.includes('"ilha:' + id + '"'), "bloco não aplicado: " + id);
  }
  assert.ok(builder.includes('"minecraft:amethyst_block"'));
  assert.ok(builder.includes('"minecraft:water"'));
  assert.match(builder, /PREVIOUS_MARKER = \{x:3,y:47,z:0\}/);
  assert.match(builder, /MARKER = \{x:4,y:47,z:0\}/);
  assert.match(builder, /BLOCKS_PER_TICK = 96/);
});
