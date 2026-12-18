#!/usr/bin/env python3
"""Gera ícones PNG próprios para os pacotes Behavior e Resource da Ilha Viva."""
from __future__ import annotations
import struct,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def _chunk(kind:bytes,data:bytes)->bytes:
    payload=kind+data
    return struct.pack(">I",len(data))+payload+struct.pack(">I",zlib.crc32(payload)&0xffffffff)
def _tri(x,y,a,b,c):
    def sign(p1,p2,p3):return (p1[0]-p3[0])*(p2[1]-p3[1])-(p2[0]-p3[0])*(p1[1]-p3[1])
    p=(x,y);d1,d2,d3=sign(p,a,b),sign(p,b,c),sign(p,c,a)
    return not ((d1<0 or d2<0 or d3<0) and (d1>0 or d2>0 or d3>0))
def _render(path):
    rows=[];size=128
    for y in range(size):
        row=bytearray([0])
        for x in range(size):
            glow=max(0,24-int(((x-64)**2+(y-58)**2)**0.5/2));color=(12+glow//3,36+glow,68+glow*2,255)
            dx,dy=x-64,y-68;d=dx*dx/49**2+dy*dy/35**2
            if d<=1:color=(40,116,91,255)
            if .88<d<=1:color=(213,190,126,255)
            if 38<=x<=52 and 59<=y<=75:color=(222,196,145,255)
            if 35<=x<=55 and 53<=y<=63 and _tri(x,y,(35,63),(45,50),(55,63)):color=(41,76,118,255)
            if 75<=x<=90 and 61<=y<=78:color=(193,173,143,255)
            if 72<=x<=93 and 55<=y<=65 and _tri(x,y,(72,65),(82,52),(93,65)):color=(117,74,155,255)
            if 56<=x<=72 and 51<=y<=79 and (x<=60 or x>=68 or y<=55):color=(169,110,235,255)
            if 60<=x<=68 and 57<=y<=76:color=(29,16,53,255)
            if (x-92)**2+(y-30)**2<=64:color=(255,210,105,255)
            row.extend(color)
        rows.append(bytes(row))
    path.parent.mkdir(parents=True,exist_ok=True);ihdr=struct.pack(">IIBBBBB",size,size,8,6,0,0,0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+_chunk(b"IHDR",ihdr)+_chunk(b"IDAT",zlib.compress(b"".join(rows),9))+_chunk(b"IEND",b""))
def generate(root:Path=ROOT)->int:
    root=Path(root)
    for pack in ("BP","RP"):_render(root/pack/"pack_icon.png")
    return 2
if __name__=="__main__":print(f"{generate()} ícones dos pacotes gerados.")
