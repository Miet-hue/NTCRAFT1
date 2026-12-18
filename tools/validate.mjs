import { readFile, access, readdir } from "node:fs/promises";

const bp = JSON.parse(await readFile("BP/manifest.json", "utf8"));
const rp = JSON.parse(await readFile("RP/manifest.json", "utf8"));
const errors = [];
const uuids = [bp.header.uuid, ...bp.modules.map(m => m.uuid), rp.header.uuid, ...rp.modules.map(m => m.uuid)];
if (new Set(uuids).size !== uuids.length) errors.push("UUID duplicado entre os pacotes.");
if (bp.format_version !== 2 || rp.format_version !== 2) errors.push("Manifesto deve usar format_version 2.");
if (!bp.modules.some(m => m.type === "script" && m.entry === "scripts/main.js")) errors.push("Behavior Pack sem entrypoint esperado.");
if (!bp.dependencies.some(d => d.module_name === "@minecraft/server")) errors.push("Dependência @minecraft/server ausente.");
if (!bp.dependencies.some(d => d.uuid === rp.header.uuid)) errors.push("Behavior Pack não declara dependência do Resource Pack.");

for (const path of [
  "BP/scripts/main.js","BP/scripts/island/generator.js","BP/scripts/island/terrain.js",
  "BP/scripts/dimensions/inverted-world.js","BP/scripts/villages/village-layout.js",
  "BP/scripts/villages/village-builder.js","BP/dimensions/mundo_invertido.json",
  "RP/fogs/inverted_world.json","RP/textures/terrain_texture.json","RP/textures/item_texture.json",
  "RP/texts/languages.json","RP/texts/pt_BR.lang","RP/texts/en_US.lang"
]) {
  try { await access(path); } catch { errors.push("Arquivo obrigatório ausente: " + path); }
}

try {
  const fog = JSON.parse(await readFile("RP/fogs/inverted_world.json", "utf8"));
  const settings = fog["minecraft:fog_settings"];
  if (settings?.description?.identifier !== "ilha:nevoa_invertida") errors.push("Identificador da névoa inválido.");
  for (const mode of ["air","weather","water"]) {
    const values = settings?.distance?.[mode];
    if (!values || typeof values.fog_color !== "string" || values.fog_start > values.fog_end) errors.push("Configuração de névoa inválida: " + mode);
  }
} catch (error) { errors.push("JSON da névoa inválido: " + String(error)); }

const ids = ["cinza_pedra","cinza_terra","cinza_grama","cinza_areia","cinza_madeira","cinza_deepslate","cinza_tuff","cinza_basalt","cinza_cascalho","cinza_tijolos_deepslate","cinza_tronco","cinza_pedregulho","cinza_tijolos_pedra","cinza_pedra_musgosa","cinza_folhas","cinza_argila","cinza_neve","cinza_raizes","cinza_fungo","cinza_biolume","cinza_cristal","cristal_luminoso","cristal_portal"];
try {
  const atlas = JSON.parse(await readFile("RP/textures/terrain_texture.json", "utf8"));
  const blockFiles = new Set(await readdir("BP/blocks"));
  for (const id of ids) {
    if (!blockFiles.has(id + ".json")) errors.push("Definição de bloco ausente: " + id);
    const block = JSON.parse(await readFile("BP/blocks/" + id + ".json", "utf8"));
    if (block["minecraft:block"]?.description?.identifier !== "ilha:" + id) errors.push("Identificador de bloco inválido: " + id);
    if (!block["minecraft:block"]?.components?.["minecraft:material_instances"]) errors.push("Material ausente: " + id);
  }
  for (const [id, entry] of Object.entries(atlas.texture_data)) {
    const texture = typeof entry.textures === "string" ? entry.textures : entry.textures?.path;
    if (texture) try { await access("RP/" + texture + ".png"); } catch { errors.push("Textura PNG ausente: " + id); }
  }
} catch (error) { errors.push("Configuração dos blocos cinzentos inválida: " + String(error)); }

const fauna = ["lumilu","bolhote","pedrino"];
for (const id of fauna) {
  try {
    const behavior = JSON.parse(await readFile("BP/entities/" + id + ".json","utf8"))["minecraft:entity"];
    const spawn = JSON.parse(await readFile("BP/spawn_rules/" + id + ".json","utf8"))["minecraft:spawn_rules"];
    const client = JSON.parse(await readFile("RP/entity/" + id + ".entity.json","utf8"))["minecraft:client_entity"];
    const geometry = JSON.parse(await readFile("RP/models/entity/" + id + ".geo.json","utf8"))["minecraft:geometry"];
    if (behavior?.description?.identifier !== "ilha:" + id) errors.push("Behavior entity inválida: " + id);
    if (!behavior?.components?.["minecraft:tameable"]) errors.push("Domesticação ausente: " + id);
    if (spawn?.description?.identifier !== "ilha:" + id) errors.push("Spawn rule inválida: " + id);
    if (client?.description?.identifier !== "ilha:" + id) errors.push("Client entity inválida: " + id);
    if (client?.description?.geometry?.default !== "geometry.ilha." + id) errors.push("Referência de geometria inválida: " + id);
    if (geometry?.[0]?.description?.identifier !== "geometry.ilha." + id) errors.push("Geometria ausente: " + id);
    await access("RP/textures/entity/" + id + ".png");
    const animations = JSON.parse(await readFile("RP/animations/" + id + ".animation.json","utf8")).animations;
    if (!animations?.["animation.ilha."+id+".idle"] || !animations?.["animation.ilha."+id+".walk"]) errors.push("Animações idle/walk ausentes: " + id);
    if (client?.description?.animations?.movement !== "controller.animation.ilha_fauna.movement") errors.push("Controlador de animação não associado: " + id);
    if (!client?.description?.scripts?.animate?.includes("movement")) errors.push("Script de animação ausente: " + id);
  } catch (error) { errors.push("Fauna incompleta (" + id + "): " + String(error)); }
}
try { await access("RP/render_controllers/fauna.render_controllers.json"); }
catch { errors.push("Render controller da fauna ausente."); }
try {
 const boss=JSON.parse(await readFile("BP/entities/o_reflexo.json","utf8"))["minecraft:entity"];
 const client=JSON.parse(await readFile("RP/entity/o_reflexo.entity.json","utf8"))["minecraft:client_entity"];
 const geometry=JSON.parse(await readFile("RP/models/entity/o_reflexo.geo.json","utf8"))["minecraft:geometry"];
 if(boss?.description?.identifier!=="ilha:o_reflexo")errors.push("Entidade O Reflexo inválida.");
 if(!boss?.components?.["minecraft:behavior.melee_attack"])errors.push("Combate corpo a corpo de O Reflexo ausente.");
 if(client?.description?.geometry?.default!=="geometry.ilha.o_reflexo")errors.push("Geometria do chefe inválida.");
 if(geometry?.[0]?.description?.identifier!=="geometry.ilha.o_reflexo")errors.push("Modelo do chefe ausente.");
 await access("RP/textures/entity/o_reflexo.png");
} catch(error){errors.push("Assets de O Reflexo incompletos: "+String(error));}
try {
  const controller = JSON.parse(await readFile("RP/animation_controllers/fauna.animation_controllers.json","utf8"))["animation_controllers"]?.["controller.animation.ilha_fauna.movement"];
  if (!controller?.states?.default?.animations?.includes("idle") || !controller?.states?.moving?.animations?.includes("walk")) errors.push("Estados idle/walk do controlador de animação inválidos.");
} catch (error) { errors.push("Controlador de animação da fauna ausente ou inválido: " + String(error)); }


const dimensionItems = ["fibra_raiz_sombria","esporo_bioluminescente","fragmento_cristal_sombrio","fragmento_cristal_luminoso","cristal_de_portal","lanterna_biolume"];
for (const id of dimensionItems) {
  try {
    const item = JSON.parse(await readFile("BP/items/" + id + ".json","utf8"))["minecraft:item"];
    const attachable = JSON.parse(await readFile("RP/attachables/" + id + ".attachable.json","utf8"))["minecraft:attachable"];
    const geometry = JSON.parse(await readFile("RP/models/entity/" + id + ".geo.json","utf8"))["minecraft:geometry"];
    if (item?.description?.identifier !== "ilha:" + id) errors.push("Item inválido: " + id);
    if (attachable?.description?.identifier !== "ilha:" + id) errors.push("Attachable inválido: " + id);
    if (geometry?.[0]?.description?.identifier !== "geometry.ilha." + id) errors.push("Modelo de mão ausente: " + id);
    if (!geometry?.[0]?.bones?.some(bone => bone.binding === "q.item_slot_to_bone_name(context.item_slot)")) errors.push("Vínculo do modelo à mão ausente: " + id);
    await access("RP/textures/items/" + id + ".png");
  } catch (error) { errors.push("Item/asset de mão incompleto (" + id + "): " + String(error)); }
}
for (const recipe of ["cristal_de_portal","lanterna_biolume"]) {
  try {
    const data=JSON.parse(await readFile("BP/recipes/" + recipe + ".json","utf8"));
    if (!data["minecraft:recipe_shaped"]?.result?.item) errors.push("Receita sem resultado: " + recipe);
  } catch (error) { errors.push("Receita ausente ou inválida (" + recipe + "): " + String(error)); }
}
for (const block of ["cinza_raizes","cinza_fungo","cinza_biolume","cinza_cristal","cristal_luminoso","cristal_portal"]) {
  try {
    const data=JSON.parse(await readFile("BP/blocks/" + block + ".json","utf8"))["minecraft:block"];
    if (!data?.components?.["minecraft:loot"]) errors.push("Drop ausente no bloco: " + block);
    await access("BP/loot_tables/blocks/" + block + ".json");
  } catch (error) { errors.push("Loot table inválida (" + block + "): " + String(error)); }
}
try {
  const villages=await readFile("tools/village_structures.py","utf8");
  if (!villages.includes('"crying_obsidian"') || !villages.includes('"purple_stained_glass"')) errors.push("Portal físico da Vila Mineiradora ausente.");
  if (!villages.includes("portal_x, portal_z = cx - 40, cz + 8") || !villages.includes("Mina convencional permanece na vila")) errors.push("Portal não está separado da mina normal.");
  const access=await readFile("BP/scripts/dimensions/inverted-world.js","utf8");
  if (!access.includes("MINING_GATE={x:460,y:80,z:258}")) errors.push("Gatilho de acesso não coincide com o portal físico.");
  if (villages.includes("Reinforced mine mouth with a short supported tunnel")) errors.push("Entrada antiga de túnel ainda está no mundo normal.");
  const dimension=JSON.parse(await readFile("BP/dimensions/mundo_invertido.json","utf8"))["minecraft:dimension"];
  if (dimension?.description?.identifier !== "ilha:mundo_invertido" || dimension?.components?.["minecraft:generation"]?.generator_type !== "void") errors.push("Dimensão separada do Mundo Invertido inválida.");
} catch (error) { errors.push("Portal/dimensão não validados: " + String(error)); }


// Auditoria abrangente de ícones de inventário, atlas e ovos de spawn.
function resolveAtlasTexture(entry) {
  if (typeof entry === "string") return entry;
  if (typeof entry?.textures === "string") return entry.textures;
  if (typeof entry?.textures?.path === "string") return entry.textures.path;
  if (typeof entry?.path === "string") return entry.path;
  return null;
}

try {
  const atlas = JSON.parse(await readFile("RP/textures/item_texture.json", "utf8"));
  const itemFiles = (await readdir("BP/items")).filter(name => name.endsWith(".json"));
  const atlasEntries = atlas.texture_data ?? {};
  for (const file of itemFiles) {
    try {
      const item = JSON.parse(await readFile("BP/items/" + file, "utf8"))["minecraft:item"];
      const identifier = item?.description?.identifier;
      const iconKey = item?.components?.["minecraft:icon"]?.texture;
      if (!identifier) errors.push("Item sem identifier: BP/items/" + file);
      if (!iconKey) {
        errors.push("Item sem minecraft:icon.texture: BP/items/" + file);
        continue;
      }
      const entry = atlasEntries[iconKey];
      if (!entry) {
        errors.push("Ícone não cadastrado no item_texture.json: " + identifier + " -> " + iconKey);
        continue;
      }
      const texture = resolveAtlasTexture(entry);
      if (!texture) {
        errors.push("Entrada de atlas sem caminho de textura válido: " + iconKey);
        continue;
      }
      const texturePath = texture.endsWith(".png") ? "RP/" + texture : "RP/" + texture + ".png";
      try { await access(texturePath); }
      catch { errors.push("PNG de ícone ausente para " + identifier + ": " + texturePath); }
    } catch (error) {
      errors.push("Definição de item inválida (" + file + "): " + String(error));
    }
  }
  for (const [key, entry] of Object.entries(atlasEntries)) {
    const texture = resolveAtlasTexture(entry);
    if (!texture) {
      errors.push("Entrada inválida no atlas de itens: " + key);
      continue;
    }
    const texturePath = texture.endsWith(".png") ? "RP/" + texture : "RP/" + texture + ".png";
    try { await access(texturePath); }
    catch { errors.push("Textura referenciada pelo atlas não existe: " + key + " -> " + texturePath); }
  }
} catch (error) {
  errors.push("Atlas de itens ausente ou inválido: " + String(error));
}

// Entidades spawnáveis precisam declarar as cores do ovo no Resource Pack.
// O Bedrock gera o ovo a partir dessas cores; não usa PNG individual no atlas.
try {
  const entityFiles = (await readdir("BP/entities")).filter(name => name.endsWith(".json"));
  for (const file of entityFiles) {
    try {
      const behavior = JSON.parse(await readFile("BP/entities/" + file, "utf8"))["minecraft:entity"];
      if (behavior?.description?.is_spawnable !== true) continue;
      const identifier = behavior.description.identifier;
      const clientPath = "RP/entity/" + file.replace(/\.json$/, ".entity.json");
      const client = JSON.parse(await readFile(clientPath, "utf8"))["minecraft:client_entity"];
      if (client?.description?.identifier !== identifier) {
        errors.push("Client entity não corresponde à entidade spawnável: " + identifier);
      }
      const egg = client?.description?.spawn_egg;
      if (!egg) {
        errors.push("Ovo de spawn sem configuração visual: " + identifier);
        continue;
      }
      for (const colorName of ["base_color", "overlay_color"]) {
        if (typeof egg[colorName] !== "string" || !/^#[0-9A-Fa-f]{6}$/.test(egg[colorName])) {
          errors.push("Cor " + colorName + " inválida no ovo de spawn: " + identifier);
        }
      }
    } catch (error) {
      errors.push("Ovo/client entity inválido (" + file + "): " + String(error));
    }
  }
} catch (error) {
  errors.push("Não foi possível auditar os ovos de spawn: " + String(error));
}

// Auditoria das criaturas hostis e da separação física da arena do chefe.
for (const id of ["porco_vertice","lobo_vertice","esqueleto_vertice"]) {
  try {
    const entity = JSON.parse(await readFile("BP/entities/" + id + ".json","utf8"))["minecraft:entity"];
    const client = JSON.parse(await readFile("RP/entity/" + id + ".entity.json","utf8"))["minecraft:client_entity"];
    const geometry = JSON.parse(await readFile("RP/models/entity/" + id + ".geo.json","utf8"))["minecraft:geometry"];
    if (entity?.description?.identifier !== "ilha:" + id) errors.push("Criatura Vértice inválida: " + id);
    if (!entity?.components?.["minecraft:type_family"]?.family?.includes("ilha_vertice_hostile")) errors.push("Família hostil ausente: " + id);
    if (client?.description?.identifier !== "ilha:" + id) errors.push("Client entity ausente: " + id);
    if (!client?.description?.sound_effects?.ambient || !client?.description?.sound_effects?.hurt) errors.push("Sons vanilla ausentes: " + id);
    if (geometry?.[0]?.description?.identifier !== "geometry.ilha." + id) errors.push("Modelo da criatura ausente: " + id);
    await access("RP/textures/entity/" + id + ".png");
  } catch (error) { errors.push("Assets da criatura incompletos (" + id + "): " + String(error)); }
}
try {
  const wolf = JSON.parse(await readFile("BP/entities/lobo_vertice.json","utf8"))["minecraft:entity"];
  if (!wolf?.components?.["minecraft:tameable"]?.tame_items?.includes("ilha:osso_vertice")) errors.push("Lobo Vértice não aceita o osso especial.");
  if (!wolf?.events?.["ilha:on_tame"]?.remove?.component_groups?.includes("ilha:hostile")) errors.push("Domesticação não remove a IA hostil do lobo.");
  const skeleton = JSON.parse(await readFile("BP/entities/esqueleto_vertice.json","utf8"))["minecraft:entity"];
  if (skeleton?.components?.["minecraft:loot"] !== "loot_tables/entities/esqueleto_vertice.json") errors.push("Drop do Esqueleto Vértice ausente.");
  const loot = JSON.parse(await readFile("BP/loot_tables/entities/esqueleto_vertice.json","utf8"));
  if (loot?.pools?.[0]?.entries?.[0]?.name !== "ilha:osso_vertice") errors.push("Loot do osso especial inválido.");
  const bone = JSON.parse(await readFile("BP/items/osso_vertice.json","utf8"))["minecraft:item"];
  if (bone?.description?.identifier !== "ilha:osso_vertice") errors.push("Item osso_vertice inválido.");
  const atlas = JSON.parse(await readFile("RP/textures/item_texture.json","utf8"));
  if (!atlas.texture_data?.osso_vertice) errors.push("Textura do osso especial não cadastrada.");
  await access("RP/textures/items/osso_vertice.png");
  const spawner = await readFile("BP/scripts/dimensions/vertex-creature-spawner.js","utf8");
  if (!spawner.includes("SAFE_BOSS_RADIUS = 42") || !spawner.includes("removeArenaIntruders")) errors.push("Proteção da arena de O Reflexo ausente.");
  if (!spawner.includes("O centro, o lago e a arena permanecem zonas vazias")) errors.push("Zonas vazias da dimensão não documentadas.");
  const accessScript = await readFile("BP/scripts/dimensions/inverted-world.js","utf8");
  if (!accessScript.includes("populateVertexCreatures(destination)")) errors.push("Spawner da Dimensão Vértice não está conectado.");
} catch (error) { errors.push("Validação das criaturas hostis falhou: " + String(error)); }

if (errors.length) { console.error(errors.join("\n")); process.exit(1); }
console.log("Validação concluída: manifestos, UUIDs, dependências, scripts, dimensão, névoa, vilas, 23 blocos da dimensão, 3 espécies domesticáveis, O Reflexo, portal da vila, dimensão separada, 6 itens de mão, 2 receitas e 6 drops estão consistentes.");
