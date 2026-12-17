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

for (const path of [
  "BP/scripts/main.js",
  "BP/scripts/island/generator.js",
  "BP/scripts/island/terrain.js",
  "BP/scripts/dimensions/inverted-world.js",
  "BP/scripts/villages/village-layout.js",
  "BP/scripts/villages/village-builder.js",
  "BP/dimensions/mundo_invertido.json",
  "RP/fogs/inverted_world.json"
]) {
  try {
    await access(path);
  } catch {
    errors.push("Arquivo obrigatório ausente: " + path);
  }
}

try {
  const fog = JSON.parse(await readFile("RP/fogs/inverted_world.json", "utf8"));
  const settings = fog["minecraft:fog_settings"];
  if (settings?.description?.identifier !== "ilha:nevoa_invertida") {
    errors.push("Identificador da névoa do Mundo Invertido inválido.");
  }
  for (const mode of ["air", "weather", "water"]) {
    const values = settings?.distance?.[mode];
    if (!values || typeof values.fog_color !== "string" || values.fog_start > values.fog_end) {
      errors.push("Configuração de névoa inválida para: " + mode);
    }
  }
} catch (error) {
  errors.push("JSON da névoa inválido: " + String(error));
}

if (errors.length) {
  console.error(errors.join("\n"));
  process.exit(1);
}

console.log("Validação concluída: manifestos, UUIDs, dependências, scripts, dimensão, névoa e vilas estão consistentes.");
