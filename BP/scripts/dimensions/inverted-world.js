import { world } from "@minecraft/server";
import { ensureInvertedCave } from "./inverted-cave-builder.js";
import { CAVE } from "./inverted-cave-layout.js";
const DIMENSION_ID="ilha:mundo_invertido";
const SPAWN=CAVE.spawn;
const RETURN_FALLBACK={x:-250,y:90,z:-620};
const returnPoints=new Map();
const pendingEntries=new Set();
export async function enterInvertedWorld(player){
  if(player.dimension.id===DIMENSION_ID||pendingEntries.has(player.id)){player.sendMessage("§e[Ilha Viva]§r Você já está entrando ou está no Mundo Invertido.");return;}
  let destination;
  try{destination=world.getDimension(DIMENSION_ID);}catch(error){player.sendMessage("§c[Ilha Viva]§r Dimensão indisponível. Verifique o Behavior Pack.");return;}
  const areaId="ilha_invertido_"+player.id.replace(/[^a-zA-Z0-9_]/g,"_");
  const areaOptions={dimension:destination,from:{x:CAVE.min-2,y:47,z:CAVE.min-2},to:{x:CAVE.max+2,y:CAVE.ceilingY+2,z:CAVE.max+2}};
  pendingEntries.add(player.id);
  returnPoints.set(player.id,{dimensionId:player.dimension.id,location:{x:player.location.x,y:player.location.y,z:player.location.z}});
  player.sendMessage("§5[Ilha Viva]§r Preparando a caverna do Mundo Invertido...");
  try{
    if(!world.tickingAreaManager.hasCapacity(areaOptions)) throw new Error("Limite de chunks temporários atingido.");
    await world.tickingAreaManager.createTickingArea(areaId,areaOptions);
    await ensureInvertedCave(destination);
    player.teleport(SPAWN,{dimension:destination});
    player.sendMessage("§5[Ilha Viva]§r Você entrou. Explore o lago e os cristais; use §e/scriptevent ilha:retornar§5 para voltar.");
  }catch(error){returnPoints.delete(player.id);player.sendMessage("§c[Ilha Viva]§r Falha ao preparar a caverna: "+String(error));}
  finally{
    if(world.tickingAreaManager.hasTickingArea(areaId)) world.tickingAreaManager.removeTickingArea(areaId);
    pendingEntries.delete(player.id);
  }
}
export function returnFromInvertedWorld(player){
  if(player.dimension.id!==DIMENSION_ID){player.sendMessage("§e[Ilha Viva]§r Você não está no Mundo Invertido.");return;}
  const saved=returnPoints.get(player.id);
  try{
    const dim=world.getDimension(saved?.dimensionId??"minecraft:overworld");
    player.teleport(saved?.location??RETURN_FALLBACK,{dimension:dim});
    returnPoints.delete(player.id);
    player.sendMessage("§a[Ilha Viva]§r Você voltou ao mundo principal.");
  }catch(error){player.sendMessage("§c[Ilha Viva]§r Não foi possível retornar: "+String(error));}
}
