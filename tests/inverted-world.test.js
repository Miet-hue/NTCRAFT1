import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { CAVE, CRYSTALS, floorHeight, isPoolCell, isInsideCave } from "../BP/scripts/dimensions/inverted-cave-layout.js";
test("Mundo Invertido declara dimensão void",async()=>{
 const d=JSON.parse(await readFile(resolve("BP/dimensions/mundo_invertido.json"),"utf8"));
 assert.equal(d.format_version,"1.26.50");
 assert.equal(d["minecraft:dimension"].description.identifier,"ilha:mundo_invertido");
 const c=d["minecraft:dimension"].components;
 assert.equal(c["minecraft:generation"].generator_type,"void");
 assert.equal(c["minecraft:dimension_height"].min_y,-64);
 assert.equal(c["minecraft:dimension_height"].height_range,384);
});
test("layout da caverna tem spawn seguro, lago e cristais",()=>{
 assert.equal(floorHeight(0,0),55);
 assert.equal(CAVE.spawn.y,57);
 assert.ok(CAVE.spawn.y>floorHeight(0,0));
 assert.ok(isPoolCell(CAVE.pool.x,CAVE.pool.z));
 assert.ok(!isPoolCell(0,0));
 assert.ok(isInsideCave(CAVE.spawn.x,CAVE.spawn.z));
 assert.equal(CRYSTALS.length,6);
 for(const c of CRYSTALS) assert.ok(isInsideCave(c.x,c.z));
});
test("construção é limitada por lotes e mantém chunks carregados",async()=>{
 const b=await readFile(resolve("BP/scripts/dimensions/inverted-cave-builder.js"),"utf8");
 const t=await readFile(resolve("BP/scripts/dimensions/inverted-world.js"),"utf8");
 assert.match(b,/BLOCKS_PER_TICK = 96/);
 assert.match(b,/system\.runInterval/);
 assert.match(t,/await world\.tickingAreaManager\.createTickingArea/);
 assert.match(t,/await ensureInvertedCave\(destination\)/);
});
