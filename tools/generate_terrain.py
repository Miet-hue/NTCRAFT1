#!/usr/bin/env python3
"""Gera o heightfield determinístico intermediário IVTRN001; não é um save Bedrock."""
from __future__ import annotations
import argparse, json, math, struct
from pathlib import Path
from typing import Callable
ROOT=Path(__file__).resolve().parents[1]; LAYOUT=ROOT/"world"/"ilha-viva-world.json"
MAGIC=b"IVTRN001"; HEADER=struct.Struct("<8sHHhhB"); SAMPLE=struct.Struct("<hB")
BIOMES={"ocean":0,"beach":1,"plains":2,"forest":3,"hills":4,"mountain":5,"lake":6}
def smooth(t):
 t=max(0.0,min(1.0,t)); return t*t*(3.0-2.0*t)
def lattice(ix,iz,seed):
 n=(ix*374761393+iz*668265263+seed*1442695041)&0xFFFFFFFF
 n=((n^(n>>13))*1274126177)&0xFFFFFFFF; n^=n>>16
 return n/2147483647.5-1.0
def noise(x,z,scale,seed):
 gx,gz=x/scale,z/scale; ix,iz=math.floor(gx),math.floor(gz); tx,tz=smooth(gx-ix),smooth(gz-iz)
 a,b=lattice(ix,iz,seed),lattice(ix+1,iz,seed); c,d=lattice(ix,iz+1,seed),lattice(ix+1,iz+1,seed)
 top=a+(b-a)*tx; bottom=c+(d-c)*tx; return top+(bottom-top)*tz
def village_influence(x,z,regions):
 best_score,chosen,best_distance_sq=1.0,None,0.0
 for r in regions:
  cx,cz=r["center"]["x"],r["center"]["z"]; dx,dz=x-cx,z-cz
  distance_sq=dx*dx+dz*dz; radius=r["radius_blocks"]*1.55
  score=distance_sq/(radius*radius)
  if score<best_score: best_score,chosen,best_distance_sq=score,r["id"],distance_sq
 if chosen is None:return 0.0,None,float("inf")
 distance=math.sqrt(best_distance_sq)
 return 1.0-smooth(distance/(next(r["radius_blocks"]*1.55 for r in regions if r["id"]==chosen))),chosen,distance
def ocean_floor_height(coast, sea_level):
 # Shelf transitions continuously from the shoreline into the deep ocean.
 depth = 1.0 + 17.0 * smooth((coast - 1.0) / 0.22)
 return int(round(sea_level - depth))
def sample_column(x,z,width,length,sea,regions):
 nx,nz=x/(width*.47),z/(length*.46); radial=math.sqrt(nx*nx+nz*nz)
 coast=radial+noise(x,z,115.0,11)*.035+noise(x,z,37.0,23)*.012
 # Only test village pads on ocean-side samples; ordinary columns avoid extra square roots.
 if coast>1.0:
  inside_village_pad=any((x-r["center"]["x"])**2+(z-r["center"]["z"])**2<=48.0**2 for r in regions)
  # Ocean columns outside a village pad use a gradual underwater shelf.
  if not inside_village_pad:
   return ocean_floor_height(coast, sea),BIOMES["ocean"]
 inland=smooth((1.0-coast)/.30); broad=noise(x,z,180.0,31)*5.5; detail=noise(x,z,52.0,47)*2.0
 ridge=max(0.0,noise(x+430,z-270,125.0,59)); north=max(0.0,-z/(length*.5))
 mountain=ridge*north*34.0; hill=max(0.0,noise(x-210,z+90,210.0,71))*13.0
 elevation=sea+2+inland*(5+broad+detail+hill+mountain); influence,region_id,distance=village_influence(x,z,regions)
 region=next((r for r in regions if r["id"]==region_id),None)
 if region:
  anchor=float(region["anchor_y"])
  if distance<=48.0:
   elevation=anchor
  elif distance<104.0:
   blend=smooth((distance-48.0)/56.0)
   elevation=anchor*(1.0-blend)+elevation*blend
 height=max(sea+1,min(190,round(elevation)))
 if coast>.94 or height<=sea+3 or (region_id=="fishing_coast" and influence>.15):biome=BIOMES["beach"]
 elif region_id=="mountain_village" or height>=sea+34:biome=BIOMES["mountain"]
 elif region_id=="mining_village" or height>=sea+18:biome=BIOMES["hills"]
 elif noise(x,z,95.0,83)>.05:biome=BIOMES["forest"]
 else:biome=BIOMES["plains"]
 # Inland lake: a real basin below sea level, away from the villages.
 lake_distance=math.sqrt(((x-120)/42.0)**2+((z+80)/34.0)**2)
 if lake_distance<1.0 and coast<.78 and influence<.10:
  depth=5.0+3.0*(1.0-smooth(lake_distance))
  return int(round(sea-depth)),BIOMES["lake"]
 return height,biome
def generate(layout,output,preview=None,sample_fn:Callable=sample_column):
 target=layout["target"]; width,length=int(target["width_blocks"]),int(target["length_blocks"])
 if width!=2048 or length!=2048:raise ValueError("A primeira versão do gerador exige layout 2048x2048.")
 origin=target["origin"]; ox,oz=int(origin["x"]),int(origin["z"]); sea=int(target["sea_level"])
 regions=[r for r in layout["regions"] if r["id"] in {"fishing_coast","mining_village","mountain_village"}]
 output.parent.mkdir(parents=True,exist_ok=True); counts=[0]*len(BIOMES); min_y,max_y=32767,-32768; pixels=bytearray()
 with output.open("wb") as stream:
  stream.write(HEADER.pack(MAGIC,width,length,ox,oz,sea))
  for zi in range(length):
   z=oz-length//2+zi; row=bytearray()
   for xi in range(width):
    x=ox-width//2+xi; height,biome=sample_fn(x,z,width,length,sea,regions)
    row.extend(SAMPLE.pack(height,biome)); counts[biome]+=1; min_y=min(min_y,height); max_y=max(max_y,height)
    if zi%4==0 and xi%4==0:pixels.append(20 if biome==0 else 95 if biome==1 else min(245,105+max(0,height-sea)*3))
   stream.write(row)
 if preview:
  preview.parent.mkdir(parents=True,exist_ok=True); preview.write_bytes(f"P5\n512 512\n255\n".encode("ascii")+pixels)
 return {"width":width,"length":length,"sea_level":sea,"height_min":min_y,"height_max":max_y,"biome_counts":{name:counts[i] for name,i in BIOMES.items()},"binary_bytes":output.stat().st_size,"preview":str(preview) if preview else None}
def main():
 parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--layout",type=Path,default=LAYOUT)
 parser.add_argument("--output",type=Path,default=ROOT/"dist"/"ilha-viva.ivterrain"); parser.add_argument("--preview",type=Path,default=ROOT/"dist"/"ilha-viva-heightmap.pgm")
 args=parser.parse_args(); result=generate(json.loads(args.layout.read_text(encoding="utf-8")),args.output,args.preview)
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
