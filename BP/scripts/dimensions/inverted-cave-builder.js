import { system } from "@minecraft/server";
import { CAVE, CRYSTALS, floorHeight, isPoolCell } from "./inverted-cave-layout.js";
const BLOCKS_PER_TICK = 96;
const PREVIOUS_MARKER = {x:3,y:47,z:0};
const MARKER = {x:4,y:47,z:0};
let built = false;
let activeBuild = null;
function* operations() {
  for(let x=CAVE.min;x<=CAVE.max;x++) for(let z=CAVE.min;z<=CAVE.max;z++){
    const pool=isPoolCell(x,z), top=pool?CAVE.pool.floorY:floorHeight(x,z);
    for(let y=48;y<=top;y++){
      const surface=y===top;
      let type=surface?"ilha:cinza_tuff":"ilha:cinza_deepslate";
      if(surface&&!pool&&(x*7+z*11)%13===0) type="ilha:cinza_basalt";
      if(surface&&!pool&&(x*5-z*3)%17===0) type="ilha:cinza_cascalho";
      if(surface&&!pool&&(x*11+z*7)%23===0) type="ilha:cinza_pedregulho";
      if(surface&&!pool&&(x*13-z*7)%19===0) type="ilha:cinza_pedra";
      yield [{x,y,z},type];
    }
    if(pool) for(let y=top+1;y<=53;y++) yield [{x,y,z},"minecraft:water"];
  }

  // Manchas de solo com aparência de cinzas e vegetação desbotada.
  const patches = [
    {x:-5,z:5,rx:2,rz:2,type:"ilha:cinza_grama"},
    {x:4,z:-4,rx:2,rz:1,type:"ilha:cinza_terra"},
    {x:11,z:3,rx:2,rz:2,type:"ilha:cinza_argila"},
    {x:10,z:7,rx:3,rz:1,type:"ilha:cinza_areia"},
    {x:-12,z:2,rx:2,rz:2,type:"ilha:cinza_neve"}
  ];
  for(const patch of patches){
    for(let x=patch.x-patch.rx;x<=patch.x+patch.rx;x++){
      for(let z=patch.z-patch.rz;z<=patch.z+patch.rz;z++){
        if(isPoolCell(x,z)) continue;
        const edge=Math.abs(x-patch.x)/patch.rx+Math.abs(z-patch.z)/patch.rz;
        if(edge>1.55 || (x*7+z*13)%5===0) continue;
        yield [{x,y:floorHeight(x,z),z},patch.type];
      }
    }
  }

  // Restos de uma passarela de madeira cinzenta junto à parede sul.
  for(let x=-14;x<=-9;x++) for(let z=3;z<=5;z++){
    if((x*3+z*5)%7===0) continue;
    yield [{x,y:floorHeight(x,z)+1,z},"ilha:cinza_madeira"];
  }

  for(let i=CAVE.min;i<=CAVE.max;i++) for(let y=54;y<=73;y++){
    for(const p of [{x:CAVE.min,z:i},{x:CAVE.min+1,z:i},{x:CAVE.max,z:i},{x:CAVE.max-1,z:i},{x:i,z:CAVE.min},{x:i,z:CAVE.min+1},{x:i,z:CAVE.max},{x:i,z:CAVE.max-1}]){
      const pattern=(p.x*3+p.z*5+y)%11;
      const type=pattern===0?"ilha:cinza_tijolos_deepslate":pattern===1?"ilha:cinza_pedra_musgosa":"ilha:cinza_tijolos_pedra";
      yield [{x:p.x,y,z:p.z},type];
    }
  }
  for(let x=CAVE.min+2;x<=CAVE.max-2;x++) for(let z=CAVE.min+2;z<=CAVE.max-2;z++) if((x*17+z*31)%11!==0) yield [{x,y:CAVE.ceilingY,z},"ilha:cinza_basalt"];
  for(let x=-12;x<=12;x+=6) for(let z=-12;z<=12;z+=6){
    if(Math.abs(x)<5&&Math.abs(z)<5) continue;
    const length=2+(Math.abs(x*3+z*5)%4);
    for(let n=0;n<length;n++) yield [{x,y:CAVE.ceilingY-1-n,z},"minecraft:pointed_dripstone"];
  }
  for(const p of [{x:-14,z:-11},{x:14,z:10},{x:-11,z:14}]){
    const base=floorHeight(p.x,p.z);
    const height=4+(Math.abs(p.x+p.z)%2);
    for(let n=1;n<=height;n++) yield [{x:p.x,y:base+n,z:p.z},"ilha:cinza_tronco"];
    for(let dx=-2;dx<=2;dx++) for(let dz=-2;dz<=2;dz++) for(let dy=-1;dy<=1;dy++){
      if(Math.abs(dx)+Math.abs(dz)+Math.abs(dy)>4) continue;
      if(dx===0&&dz===0&&dy<0) continue;
      yield [{x:p.x+dx,y:base+height+dy,z:p.z+dz},"ilha:cinza_folhas"];
    }
  }
  for(const c of CRYSTALS){
    const base=isPoolCell(c.x,c.z)?CAVE.pool.floorY:floorHeight(c.x,c.z);
    for(let n=1;n<=c.h;n++) yield [{x:c.x,y:base+n,z:c.z},n===c.h?"minecraft:sea_lantern":"minecraft:amethyst_block"];
    yield [{x:c.x+1,y:base+2,z:c.z},"minecraft:amethyst_block"];
    yield [{x:c.x-1,y:base+2,z:c.z},"minecraft:amethyst_block"];
  }
  for(const p of [{x:-13,z:-3},{x:-9,z:7},{x:4,z:-13},{x:13,z:-4},{x:-4,z:13},{x:13,z:13}]){
    const y=floorHeight(p.x,p.z)+1;
    yield [{x:p.x,y,z:p.z},"minecraft:warped_roots"];
    yield [{x:p.x,y:y+1,z:p.z},"minecraft:shroomlight"];
    yield [{x:p.x+1,y,z:p.z},"minecraft:nether_sprouts"];
  }
  for(let x=-8;x<=8;x++) for(let z=-8;z<=8;z++) yield [{x,y:63,z},"minecraft:air"];
  yield [PREVIOUS_MARKER,"minecraft:air"];
  yield [MARKER,"minecraft:lodestone"];
}
function execute(dimension){
  const iterator=operations();
  return new Promise((resolve,reject)=>{
    const task=system.runInterval(()=>{
      try{
        for(let n=0;n<BLOCKS_PER_TICK;n++){
          const step=iterator.next();
          if(step.done){system.clearRun(task);resolve();return;}
          dimension.getBlock(step.value[0]).setType(step.value[1]);
        }
      }catch(error){system.clearRun(task);reject(error);}
    },1);
  });
}
export async function ensureInvertedCave(dimension){
  if(built) return;
  if(activeBuild) return activeBuild;
  activeBuild=(async()=>{
    if(dimension.getBlock(MARKER)?.typeId==="minecraft:lodestone"){built=true;return;}
    await execute(dimension);
    built=true;
  })();
  try{await activeBuild;}finally{activeBuild=null;}
}
