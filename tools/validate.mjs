import { readFile, access } from "node:fs/promises";

const bp = JSON.parse(await readFile("BP/manifest.json", "utf8"));
const rp = JSON.parse(await readFile("RP/manifest.json", "utf8"));

const errors = [];
const uuids = [
  bp.header.uuid,
  ...bp.modules.map((module) => module.uuid),
  rp.header.uuid,
  ...rp.modules.map((module) => module.uuid)
];

if (new Set(uuids).size !== uuids.length) errors.push("UUID duplicado entre os pacotes.");
if (bp.format_version !== 2 || rp.format_version !== 2) errors.push("Manifesto deve usar format_version 2.");
if (!bp.modules.some((module) => module.type === "script" && module.entry === "scripts/main.js")) {
  errors.push("Behavior Pack sem módulo script ou entrypoint esperado.");
}
if (!bp.dependencies.some((dependency) => dependency.module_name === "@minecraft/server")) {
  errors.push("Dependência @minecraft/server ausente.");
}
if (!bp.dependencies.some((dependency) => dependency.uuid === rp.header.uuid)) {
  errors.push("Behavior Pack não declara dependência do Resource Pack.");
}

for (const path of ["BP/scripts/main.js", "BP/scripts/island/generator.js", "BP/scripts/island/terrain.js"]) {
  try {
    await access(path);
  } catch {
    errors.push("Arquivo obrigatório ausente: " + path);
  }
}

if (errors.length) {
  console.error(errors.join("\n"));
  process.exit(1);
}

console.log("Validação concluída: manifestos, UUIDs, dependências e arquivos essenciais estão consistentes.");
