import { system, world } from "@minecraft/server";
import { ensureInvertedCave } from "./inverted-cave-builder.js";
import { CAVE } from "./inverted-cave-layout.js";
import { PORTAL_GATES } from "../villages/village-layout.js";
// Coordenadas correspondem à boca da mina materializada por village_structures.py.
const DIMENSION_ID="ilha:mundo_invertido";
const MINING_GATE={x:460,y:80,z:258};
// Todos os portais físicos das vilas (Mineiradora e a vila inicial Pesqueira) ativam a travessia.
const GATES=[MINING_GATE,...PORTAL_GATES.filter(g=>g.villageId!=="mining_village").map(g=>g.gate)];
const RETURN_FALLBACK={x:460,y:79,z:266};
const pending=new Set(),returnPoints=new Map();
let monitorStarted=false;
function distanceSq(a,b){const x=a.x-b.x,y=a.y-b.y,z=a.z-b.z;return x*x+y*y+z*z;}
function buildReturnGate(dimension){
 const {x,z,y}=CAVE.entrance;
 for(let h=0;h<=4;h++)for(const dx of [-2,2])dimension.getBlock({x:x+dx,y:y+h,z})?.setType("ilha:cinza_basalt");
 for(let dx=-2;dx<=2;dx++)dimension.getBlock({x:x+dx,y:y+4,z})?.setType("ilha:cinza_basalt");
 for(let h=1;h<=3;h++)for(let dx=-1;dx<=1;dx++)dimension.getBlock({x:x+dx,y:y+h,z})?.setType("minecraft:air");
 dimension.getBlock({x,y:y+1,z})?.setType("ilha:cristal_portal");
}
export async function enterInvertedWorld(player){
 if(player.dimension.id===DIMENSION_ID||pending.has(player.id))return;
 pending.add(player.id);
 const destination=world.getDimension(DIMENSION_ID),areaId="ilha_inv_"+player.id.replace(/[^a-zA-Z0-9_]/g,"_");
 const opts={dimension:destination,from:{x:CAVE.min-2,y:47,z:CAVE.min-2},to:{x:CAVE.max+2,y:CAVE.ceilingY+3,z:CAVE.max+2}};
 returnPoints.set(player.id,{dimensionId:player.dimension.id,location:{x:player.location.x,y:player.location.y,z:player.location.z}});
 try{
  if(!world.tickingAreaManager.hasCapacity(opts))throw new Error("Limite de áreas carregadas atingido.");
  await world.tickingAreaManager.createTickingArea(areaId,opts);
  await ensureInvertedCave(destination);buildReturnGate(destination);
  player.teleport(CAVE.spawn,{dimension:destination});
  player.sendMessage("§5[Ilha Viva]§r Você atravessou a fenda. O portal de retorno está marcado na caverna.");
 }catch(e){returnPoints.delete(player.id);player.sendMessage("§c[Ilha Viva]§r Falha ao abrir a passagem: "+String(e));}
 finally{if(world.tickingAreaManager.hasTickingArea(areaId))world.tickingAreaManager.removeTickingArea(areaId);pending.delete(player.id);}
}
export function returnFromInvertedWorld(player){
 if(player.dimension.id!==DIMENSION_ID)return;
 const saved=returnPoints.get(player.id);
 try{const dim=world.getDimension(saved?.dimensionId??"minecraft:overworld");
 player.teleport(saved?.location??RETURN_FALLBACK,{dimension:dim});returnPoints.delete(player.id);
 player.sendMessage("§a[Ilha Viva]§r Você voltou ao mundo principal, ao lado do portal por onde entrou.");}
 catch(e){player.sendMessage("§c[Ilha Viva]§r Falha no retorno: "+String(e));}
}
export function startAutomaticInvertedWorldAccess(){
 if(monitorStarted)return;monitorStarted=true;
 system.runInterval(()=>{for(const p of world.getAllPlayers()){
  if(pending.has(p.id))continue;
  if(p.dimension.id==="minecraft:overworld"&&GATES.some(g=>distanceSq(p.location,g)<=(4.5*4.5)))void enterInvertedWorld(p);
  else if(p.dimension.id===DIMENSION_ID&&distanceSq(p.location,CAVE.entrance)<=(3*3))returnFromInvertedWorld(p);
 }},10);
}
