import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
test("acesso à dimensão não depende de comandos",async()=>{
 const main=await readFile("BP/scripts/main.js","utf8");
 const dimension=await readFile("BP/scripts/dimensions/inverted-world.js","utf8");
 assert.doesNotMatch(main,/scriptEventReceive|scriptevent/);\n assert.match(main,/buildVillages/);
 assert.match(main,/startAutomaticInvertedWorldAccess/);
 assert.match(dimension,/system\.runInterval/);
 assert.match(dimension,/MINING_GATE/);
 assert.match(dimension,/CAVE\.entrance/);
 assert.doesNotMatch(dimension,/runCommand|scriptevent/);
});
test("O Reflexo e domesticação são incluídos no pipeline de geração",async()=>{
 const wf=await readFile(".github/workflows/validate-package.yml","utf8");
 assert.match(wf,/generate_reflection\.py/);
 assert.match(wf,/enhance_fauna\.py/);
 assert.match(wf,/generate_dimension_flora\.py/);
 const boss=await readFile("tools/generate_reflection.py","utf8");
 assert.match(boss,/ilha:o_reflexo/);
 const tame=await readFile("tools/enhance_fauna.py","utf8");
 assert.match(tame,/minecraft:tameable/);
});
