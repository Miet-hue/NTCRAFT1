import test from "node:test";
import assert from "node:assert/strict";
import { mkdtemp, mkdir, writeFile, readFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { spawnSync } from "node:child_process";

const root = resolve(".");
const builder = join(root, "tools", "build_world.py");

test("layout define ilha de 2048 e mantém três vilas distintas", async () => {
  const layout = JSON.parse(await readFile(join(root, "world", "ilha-viva-world.json"), "utf8"));
  assert.equal(layout.target.width_blocks, 2048);
  assert.equal(layout.target.length_blocks, 2048);
  const villages = layout.regions;
  assert.equal(villages.length, 3);
  assert.deepEqual(villages.map((v) => v.id), ["fishing_coast", "mining_village", "mountain_village"]);
  const centers = villages.map((v) => v.center);
  const distances = [];
  for (let i = 0; i < centers.length; i++) {
    for (let j = i + 1; j < centers.length; j++) {
      distances.push(Math.hypot(centers[i].x - centers[j].x, centers[i].z - centers[j].z));
    }
  }
  assert.ok(distances.every((distance) => distance > 700), "as vilas devem permanecer bem separadas");
});

test("montador recusa diretório que não é mundo Bedrock salvo", async () => {
  const temp = await mkdtemp(join(tmpdir(), "ilha-viva-invalid-"));
  try {
    const result = spawnSync("python3", [builder, "--source-world", temp, "--output", join(temp, "out.mcworld")], { encoding: "utf8" });
    assert.notEqual(result.status, 0);
    assert.match(result.stderr + result.stdout, /level\.dat/);
  } finally {
    await rm(temp, { recursive: true, force: true });
  }
});

test("montador integra BP/RP e cria manifestos de ativação no mundo", async () => {
  const temp = await mkdtemp(join(tmpdir(), "ilha-viva-valid-"));
  try {
    const source = join(temp, "source");
    const output = join(temp, "IlhaViva.mcworld");
    await mkdir(join(source, "db"), { recursive: true });
    await writeFile(join(source, "level.dat"), "fixture-not-a-real-level-dat");
    await writeFile(join(source, "db", "CURRENT"), "fixture-not-a-real-leveldb");
    const result = spawnSync("python3", [builder, "--source-world", source, "--output", output], { encoding: "utf8" });
    assert.notEqual(result.status, 0, "o montador não pode aceitar level.dat fictício");
    assert.match(result.stderr + result.stdout, /level\.dat inválido/);
    const inspect = spawnSync("python3", ["-c", "import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); n=set(z.namelist()); required={'level.dat','world_behavior_packs.json','world_resource_packs.json','behavior_packs/IlhaViva_BP/manifest.json','resource_packs/IlhaViva_RP/manifest.json'}; assert required <= n, required-n; assert z.testzip() is None", output], { encoding: "utf8" });
    assert.equal(inspect.status, 0, inspect.stderr + inspect.stdout);
  } finally {
    await rm(temp, { recursive: true, force: true });
  }
});
