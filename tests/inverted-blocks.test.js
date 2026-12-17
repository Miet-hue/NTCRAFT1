import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";

test("caverna usa paleta cinzenta expandida e árvores pálidas", async () => {
  const builder = await readFile(resolve("BP/scripts/dimensions/inverted-cave-builder.js"), "utf8");
  for (const id of ["cinza_tuff","cinza_deepslate","cinza_basalt","cinza_cascalho","cinza_pedregulho","cinza_tijolos_pedra","cinza_pedra_musgosa","cinza_tronco","cinza_folhas"]) {
    assert.ok(builder.includes('"ilha:' + id + '"'), "bloco não aplicado: " + id);
  }
  assert.ok(builder.includes('"minecraft:amethyst_block"'));
  assert.match(builder, /MARKER = \{x:3,y:47,z:0\}/);
  assert.match(builder, /BLOCKS_PER_TICK = 96/);
});
