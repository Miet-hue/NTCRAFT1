import { system } from "@minecraft/server";
import { CAVE,CRYSTALS,floorHeight,isPoolCell } from "./inverted-cave-layout.js";
const BLOCKS_PER_TICK=96,PREVIOUS_MARKER={x:4,y:47,z:0},MARKER={x:5,y:47,z:0};
let built=false,activeBuild=null;
function* operations(){
 for(let x=CAVE.min;x<=CAVE.max;x++)for(let z=CAVE.min;z<=CAVE.max;z++){
  const pool=isPoolCell(x,z),top=pool?CAVE.pool.floorY:floorHeight(x,z);
  for(let y=48;y<=top;y++){const surface=y===top;let type=surface?"ilha:cinza_tuff":"ilha:cinza_deepslate";
   if(surface&&!pool&&(x*7+z*11)%17===0)type="ilha:cinza_basalt";
   if(surface&&!pool&&(x*5-z*3)%23===0)type="ilha:cinza_cascalho";
   if(surface&&!pool&&(x*11+z*7)%29===0)type="ilha:cinza_pedregulho";
   yield[{x,y,z},type];
  }
  if(pool)for(let y=top+1;y<=53;y++)yield[{x,y,z},"minecraft:water"];
 }
 for(let z=-43;z<=-8;z++)for(let x=-2;x<=2;x++)for(let h=1;h<=4;h++)yield[{x,y:floorHeight(x,z)+h,z},"minecraft:air"];
 for(const side of [-1,1])for(let x=side===-1?-43:12;x<= (side===-1?-12:43);x++)for(let z=-2;z<=2;z++)for(let h=1;h<=4;h++)yield[{x,y:floorHeight(x,z)+h,z},"minecraft:air"];
 for(let i=CAVE.min;i<=CAVE.max;i++)for(let y=54;y<=CAVE.ceilingY;y++)for(const p of [{x:CAVE.min,z:i},{x:CAVE.min+1,z:i},{x:CAVE.max,z:i},{x:CAVE.max-1,z:i},{x:i,z:CAVE.min},{x:i,z:CAVE.min+1},{x:i,z:CAVE.max},{x:i,z:CAVE.max-1}]){
  const n=(p.x*3+p.z*5+y)%13;yield[{x:p.x,y,z:p.z},n===0?"ilha:cinza_basalt":n===1?"ilha:cinza_pedra_musgosa":"ilha:cinza_tijolos_pedra"];
 }
 for(let x=CAVE.min+2;x<=CAVE.max-2;x++)for(let z=CAVE.min+2;z<=CAVE.max-2;z++)if((x*17+z*31)%19!==0)yield[{x,y:CAVE.ceilingY,z},"ilha:cinza_basalt"];
 for(let x=-43;x<=43;x++)for(let z=-43;z<=43;z++){const n=Math.abs((x*17+z*31)%97);if(isPoolCell(x,z))continue;
  if(n<3)yield[{x,y:floorHeight(x,z)+1,z},"ilha:cinza_raizes"];
  else if(n===7)yield[{x,y:floorHeight(x,z)+1,z},"ilha:cinza_fungo"];
  else if(n===11)yield[{x,y:floorHeight(x,z)+1,z},"ilha:cinza_biolume"];
 }
 for(const p of [{x:-34,z:-28},{x:34,z:-30},{x:-36,z:30},{x:37,z:31},{x:-18,z:39},{x:18,z:-39},{x:42,z:10},{x:-42,z:-8}]){
  const base=floorHeight(p.x,p.z),height=5+Math.abs((p.x+p.z)%4);
  for(let n=1;n<=height;n++)yield[{x:p.x,y:base+n,z:p.z},"ilha:cinza_tronco"];
  for(let dx=-3;dx<=3;dx++)for(let dz=-3;dz<=3;dz++)for(let dy=-2;dy<=2;dy++){if(Math.abs(dx)+Math.abs(dz)+Math.abs(dy)>6||dx===0&&dz===0&&dy<0)continue;yield[{x:p.x+dx,y:base+height+dy,z:p.z+dz},"ilha:cinza_folhas"];}
  for(const dx of [-2,2])yield[{x:p.x+dx,y:base+1,z:p.z},"ilha:cinza_raizes"];
 }
 for(const c of CRYSTALS){const base=isPoolCell(c.x,c.z)?CAVE.pool.floorY:floorHeight(c.x,c.z);
  for(let n=1;n<=c.h;n++)yield[{x:c.x,y:base+n,z:c.z},n===c.h?"ilha:cristal_luminoso":"ilha:cinza_cristal"];
  for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]])yield[{x:c.x+dx,y:base+2,z:c.z+dz},"ilha:cinza_cristal"];
 }
 for(let x=-5;x<=5;x++)for(let z=-5;z<=5;z++)for(let h=1;h<=5;h++)yield[{x,y:floorHeight(x,z)+h,z},"minecraft:air"];
 yield[PREVIOUS_MARKER,"minecraft:air"];yield[MARKER,"minecraft:lodestone"];
}
function execute(dimension){const it=operations();return new Promise((resolve,reject)=>{const task=system.runInterval(()=>{try{for(let n=0;n<BLOCKS_PER_TICK;n++){const s=it.next();if(s.done){system.clearRun(task);resolve();return;}const b=dimension.getBlock(s.value[0]);if(!b)throw new Error("Bloco indisponível "+JSON.stringify(s.value[0]));b.setType(s.value[1]);}}catch(e){system.clearRun(task);reject(e);}},1);});}
export async function ensureInvertedCave(dimension){if(built)return;if(activeBuild)return activeBuild;activeBuild=(async()=>{if(dimension.getBlock(MARKER)?.typeId==="minecraft:lodestone"){built=true;return;}await execute(dimension);dimension.spawnEntity("ilha:o_reflexo",CAVE.bossArena);built=true;})();try{await activeBuild;}finally{activeBuild=null;}}
