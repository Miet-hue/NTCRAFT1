import { readFile, access, readdir } from "node:fs/promises";

const bp = JSON.parse(await readFile("BP/manifest.json", "utf8"));
const rp = JSON.parse(await readFile("RP/manifest.json", "utf8"));
const errors = [];
const uuids = [bp.header.uuid, ...bp.modules.map(m => m.uuid), rp.header.uuid, ...rp.modules.map(m => m.uuid)];
if (new Set(uuids).size !== uuids.length) errors.push("UUID duplicado entre os pacotes.");
if (bp.format_version !== 2 || rp.format_version !== 2) errors.push("Manifesto deve usar format_version 2.");
if (!bp.modules.some(m => m.type === "data")) errors.push("Behavior Pack sem módulo data para entidades, blocos e itens.");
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

const ids = ["cinza_pedra","cinza_terra","cinza_grama","cinza_areia","cinza_madeira","cinza_deepslate","cinza_tuff","cinza_basalt","cinza_cascalho","cinza_tijolos_deepslate","cinza_tronco","cinza_pedregulho","cinza_tijolos_pedra","cinza_pedra_musgosa","cinza_folhas","cinza_argila","cinza_neve","cinza_raizes","cinza_fungo","cinza_biolume","cinza_cristal","cristal_luminoso","cristal_portal","lanterna_biolume"];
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
const alienHorses = ["cavalo_verdejante","cavalo_violeta","cavalo_rosado"];
// Attachables without their render controller load as invisible held items.
try {
  const itemController = JSON.parse(await readFile("RP/render_controllers/item.render_controllers.json", "utf8"))?.render_controllers;
  if (!itemController?.["controller.render.item_default"]) errors.push("Render controller dos itens equipáveis ausente.");
} catch (error) { errors.push("Render controller dos itens equipáveis inválido: " + String(error)); }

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
for (const id of alienHorses) {
  try {
    const behavior = JSON.parse(await readFile("BP/entities/" + id + ".json", "utf8"))["minecraft:entity"];
    const client = JSON.parse(await readFile("RP/entity/" + id + ".entity.json", "utf8"))["minecraft:client_entity"];
    const geometry = JSON.parse(await readFile("RP/models/entity/" + id + ".geo.json", "utf8"))["minecraft:geometry"];
    if (behavior?.description?.identifier !== "ilha:" + id) errors.push("Entidade cavalo inválida: " + id);
    if (client?.description?.identifier !== "ilha:" + id) errors.push("Client entity cavalo inválida: " + id);
    if (client?.description?.render_controllers?.[0] !== "controller.render.ilha_alien_horse") errors.push("Render controller do cavalo ausente: " + id);
    if (geometry?.[0]?.description?.identifier !== "geometry.ilha." + id) errors.push("Geometria do cavalo ausente: " + id);
    await access("RP/textures/entity/" + id + ".png");
    for (const lang of ["pt_BR", "en_US"]) {
      const text = await readFile("RP/texts/" + lang + ".lang", "utf8");
      if (!text.includes("item.spawn_egg.entity.ilha:" + id + ".name=")) errors.push("Nome do ovo de spawn ausente (" + lang + "): " + id);
    }
  } catch (error) { errors.push("Assets do cavalo incompletos (" + id + "): " + String(error)); }
}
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
try {
  const lanternItem = JSON.parse(await readFile("BP/items/lanterna_biolume.json", "utf8"))["minecraft:item"];
  const lanternBlock = JSON.parse(await readFile("BP/blocks/lanterna_biolume.json", "utf8"))["minecraft:block"];
  if (lanternItem?.components?.["minecraft:block_placer"]?.block !== "ilha:lanterna_biolume") errors.push("Lanterna não pode ser colocada como bloco.");
  if (lanternBlock?.components?.["minecraft:light_emission"] !== 15) errors.push("Lanterna não emite luz máxima.");
  if (lanternBlock?.components?.["minecraft:material_instances"]?.["*"]?.texture !== "lanterna_biolume") errors.push("Textura do bloco lanterna ausente.");
  await access("BP/loot_tables/blocks/lanterna_biolume.json");
} catch (error) { errors.push("Bloco lanterna incompleto: " + String(error)); }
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
  if (!access.includes("GATES.some(") || !access.includes("PORTAL_GATES")) errors.push("Ativação do Vértice não cobre os portais da vila inicial.");
  const layoutSrc = await readFile("BP/scripts/villages/village-layout.js", "utf8");
  if (!/id: "portal_vertice", kind: "portal", dx: -18, dz: -5/.test(layoutSrc)) errors.push("Vila inicial sem portal para o Vértice.");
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

// Animações aprimoradas dos alienígenas: olhar, piscar, alegria, osso dos olhos e propriedade de domesticação.
for (const id of fauna) {
  try {
    const animations = JSON.parse(await readFile("RP/animations/" + id + ".animation.json", "utf8")).animations;
    const geometry = JSON.parse(await readFile("RP/models/entity/" + id + ".geo.json", "utf8"))["minecraft:geometry"][0];
    const behavior = JSON.parse(await readFile("BP/entities/" + id + ".json", "utf8"))["minecraft:entity"];
    const spawn = JSON.parse(await readFile("BP/spawn_rules/" + id + ".json", "utf8"))["minecraft:spawn_rules"];
    const client = JSON.parse(await readFile("RP/entity/" + id + ".entity.json", "utf8"))["minecraft:client_entity"];
    const boneNames = new Set(geometry.bones.map(bone => bone.name));
    for (const name of ["look", "blink", "joy"]) {
      const animation = animations?.["animation.ilha." + id + "." + name];
      if (!animation) { errors.push("Animação ausente (" + id + "): " + name); continue; }
      for (const bone of Object.keys(animation.bones ?? {})) {
        if (!boneNames.has(bone)) errors.push("Animação " + id + "." + name + " usa osso inexistente: " + bone);
      }
    }
    if (!boneNames.has("eyes")) errors.push("Osso dos olhos ausente (piscar): " + id);
    if (behavior?.description?.properties?.["ilha:tamed"]?.client_sync !== true) errors.push("Propriedade ilha:tamed ausente/sem client_sync: " + id);
    if (behavior?.events?.["ilha:on_tame"]?.set_property?.["ilha:tamed"] !== true) errors.push("Evento de domesticação não marca ilha:tamed: " + id);
    for (const short of ["look", "blink", "joy"]) {
      if (client?.description?.animations?.[short] !== "animation.ilha." + id + "." + short) errors.push("Animação não associada no cliente (" + id + "): " + short);
    }
  } catch (error) { errors.push("Animações aprimoradas incompletas (" + id + "): " + String(error)); }
}


// Cavalos alienígenas do Overworld: domesticação, montaria sem sela e animações.
for (const id of alienHorses) {
  try {
    const behavior = JSON.parse(await readFile("BP/entities/" + id + ".json", "utf8"))["minecraft:entity"];
    const spawn = JSON.parse(await readFile("BP/spawn_rules/" + id + ".json", "utf8"))["minecraft:spawn_rules"];
    const client = JSON.parse(await readFile("RP/entity/" + id + ".entity.json", "utf8"))["minecraft:client_entity"];
    const geometry = JSON.parse(await readFile("RP/models/entity/" + id + ".geo.json", "utf8"))["minecraft:geometry"];
    const animations = JSON.parse(await readFile("RP/animations/" + id + ".animation.json", "utf8")).animations;
    const mount = behavior?.component_groups?.["ilha:mountable"];
    if (behavior?.description?.identifier !== "ilha:" + id) errors.push("Cavalo alienígena inválido: " + id);
    if (spawn?.description?.identifier !== "ilha:" + id || !spawn?.conditions?.[0]?.["minecraft:biome_filter"]?.any_of?.length) errors.push("Spawn natural do cavalo inválido: " + id);
    if (!behavior?.components?.["minecraft:tameable"]) errors.push("Domesticação ausente: " + id);
    if (behavior?.events?.["ilha:on_tame"]?.add?.component_groups?.includes("ilha:mountable") !== true) errors.push("Evento não habilita montaria: " + id);
    if (!mount?.["minecraft:rideable"] || !mount?.["minecraft:input_ground_controlled"] || !mount?.["minecraft:behavior.controlled_by_player"]) errors.push("Montaria sem sela/controle incompleta: " + id);
    if (mount?.["minecraft:rideable"]?.family_types?.includes("player") !== true) errors.push("Assento não aceita jogador: " + id);
    if (client?.description?.geometry?.default !== "geometry.ilha." + id) errors.push("Geometria do cavalo inválida: " + id);
    if (geometry?.[0]?.description?.identifier !== "geometry.ilha." + id) errors.push("Modelo do cavalo ausente: " + id);
    const bones = new Set((geometry?.[0]?.bones ?? []).map(b => b.name));
    for (const gait of ["idle","walk","run"]) {
      const animation = animations?.["animation.ilha." + id + "." + gait];
      if (!animation) { errors.push("Animação ausente (" + id + "): " + gait); continue; }
      for (const bone of Object.keys(animation.bones ?? {})) if (!bones.has(bone)) errors.push("Animação " + id + "." + gait + " usa osso inexistente: " + bone);
    }
    await access("RP/textures/entity/" + id + ".png");
  } catch (error) { errors.push("Assets do cavalo incompletos (" + id + "): " + String(error)); }
}
try {
  const controller = JSON.parse(await readFile("RP/animation_controllers/alien_horse.animation_controllers.json", "utf8"))["animation_controllers"]?.["controller.animation.ilha_alien_horse.movement"];
  if (!controller?.states?.default?.animations?.includes("idle") || !controller?.states?.moving?.animations?.includes("walk") || !controller?.states?.running?.animations?.includes("run")) errors.push("Controlador de animação dos cavalos inválido.");
  await access("RP/render_controllers/alien_horse.render_controllers.json");
} catch (error) { errors.push("Controladores dos cavalos ausentes ou inválidos: " + String(error)); }

// Sons originais dos mobs alienígenas: definições, arquivos .ogg e mapeamento por evento.
let soundCount = 0;
try {
  const definitions = JSON.parse(await readFile("RP/sounds/sound_definitions.json", "utf8")).sound_definitions ?? {};
  const mapped = JSON.parse(await readFile("RP/sounds.json", "utf8")).entity_sounds?.entities ?? {};
  for (const [name, definition] of Object.entries(definitions)) {
    if (!name.startsWith("ilha.mob.")) continue; // "ilha.o_reflexo.*" pertence à branch do chefe
    if (!definition.sounds?.length) errors.push("Definição de som sem arquivos: " + name);
    for (const sound of definition.sounds ?? []) {
      try { await access("RP/" + sound.name + ".ogg"); soundCount++; }
      catch { errors.push("Arquivo de som ausente: " + sound.name + ".ogg (" + name + ")"); }
    }
  }
  for (const id of fauna) {
    const events = mapped["ilha:" + id]?.events;
    if (!events) { errors.push("Sons não mapeados em RP/sounds.json: " + id); continue; }
    for (const event of ["ambient", "hurt", "death", "step"]) {
      const sound = events[event]?.sound;
      if (!sound || !definitions[sound]) errors.push("Evento de som sem definição (" + id + "/" + event + "): " + sound);
    }
  }
} catch (error) { errors.push("Sons dos alienígenas ausentes ou inválidos: " + String(error)); }


for (const pack of ["BP","RP"]) {
  try { await access(pack + "/pack_icon.png"); }
  catch { errors.push("Ícone do pacote ausente: " + pack + "/pack_icon.png"); }
}
try {
  const main = await readFile("BP/scripts/main.js", "utf8");
  if (!main.includes('import { buildVillages } from "./villages/village-builder.js";')) errors.push("Inicialização das vilas não ligada ao script principal.");
  if (!main.includes("world.setDefaultSpawnLocation(SAFE_SPAWN)") || !main.includes("player.teleport(SAFE_SPAWN")) errors.push("Ponto de nascimento seguro não configurado.");
  if (!main.includes("prepareSpawnPad") || !main.includes("spawnPadOperations") || !main.includes("protectFromFall")) errors.push("Plataforma e proteção de queda do nascimento não ligadas ao script principal.");
  if (/y:\s*69\b/.test(main)) errors.push("main.js não deve usar altura fixa (y: 69); use getSpawnPoint().");
  if (!main.includes("dimension.spawnEntity(horse.id, horse.location)")) errors.push("Spawn inicial de cavalos não configurado.");
} catch (error) { errors.push("Bootstrap do mundo ausente ou inválido: " + String(error)); }
try {
  const atlas = JSON.parse(await readFile("RP/textures/item_texture.json", "utf8")).texture_data ?? {};
  for (const id of [...fauna, ...alienHorses]) {
    const itemId = "ovo_" + id;
    const item = JSON.parse(await readFile("BP/items/" + itemId + ".json", "utf8"))["minecraft:item"];
    if (item?.description?.identifier !== "ilha:" + itemId) errors.push("Ovo de cavalo inválido: " + itemId);
    if (item?.components?.["minecraft:entity_placer"]?.entity !== "ilha:" + id) errors.push("Ovo não invoca a entidade correta: " + itemId);
    const icon = item?.components?.["minecraft:icon"]?.texture;
    if (icon !== itemId || !atlas[icon]) errors.push("Ícone do ovo ausente no atlas: " + itemId);
    await access("RP/textures/items/" + itemId + ".png");
  }
} catch (error) { errors.push("Ovos texturizados dos cavalos ausentes ou inválidos: " + String(error)); }

if (errors.length) { console.error(errors.join("\n")); process.exit(1); }
console.log("Validação concluída: manifestos, UUIDs, dependências, scripts, dimensão, névoa, vilas, 23 blocos da dimensão, 3 espécies domesticáveis, O Reflexo, portal da vila, dimensão separada, 6 itens de mão, 2 receitas, 6 drops e " + soundCount + " arquivos de som dos alienígenas estão consistentes.");
