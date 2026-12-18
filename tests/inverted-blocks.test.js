import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
test("geradores definem os blocos base e os elementos exclusivos da dimensão",async()=>{
 const base=await readFile(resolve("tools/generate_inverted_pack.py"),"utf8");
 const flora=await readFile(resolve("tools/generate_dimension_flora.py"),"utf8");
 const ids=["cinza_pedra","cinza_terra","cinza_grama","cinza_areia","cinza_madeira","cinza_deepslate","cinza_tuff","cinza_basalt","cinza_cascalho","cinza_tijolos_deepslate","cinza_tronco","cinza_pedregulho","cinza_tijolos_pedra","cinza_pedra_musgosa","cinza_folhas","cinza_argila","cinza_neve"];
 for(const id of ids)assert.ok(base.includes('"'+id+'"'),"bloco base ausente: "+id);
 for(const id of ["cinza_raizes","cinza_fungo","cinza_biolume","cinza_cristal","cristal_luminoso","cristal_portal"])assert.ok(flora.includes(id),"bloco de flora/cristal ausente: "+id);
});
test("caverna usa água, flora própria, cristais e marcador versionado",async()=>{
 const builder=await readFile(resolve("BP/scripts/dimensions/inverted-cave-builder.js"),"utf8");
 assert.ok(builder.includes('"minecraft:water"'));
 assert.ok(builder.includes('"ilha:cinza_fungo"'));
 assert.ok(builder.includes('"ilha:cinza_biolume"'));
 assert.ok(builder.includes('"ilha:cristal_luminoso"'));
 assert.match(builder,/PREVIOUS_MARKER=\{x:4,y:47,z:0\}/);
 assert.match(builder,/MARKER=\{x:5,y:47,z:0\}/);
 assert.match(builder,/BLOCKS_PER_TICK\s*=\s*96/);
});
