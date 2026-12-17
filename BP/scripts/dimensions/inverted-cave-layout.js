export const CAVE = Object.freeze({ min: -16, max: 16, floorBase: 54, spawn: { x: 0, y: 57, z: 0 }, ceilingY: 75, pool: { x: 8, z: 7, radius: 4, floorY: 49 } });
export const CRYSTALS = Object.freeze([{x:-11,z:-9,h:5},{x:11,z:-10,h:6},{x:-12,z:10,h:4},{x:12,z:11,h:5},{x:0,z:-13,h:4},{x:-1,z:13,h:6}]);
export function floorHeight(x,z) { return CAVE.floorBase + Math.round(Math.sin(x*.23)*1.2 + Math.cos(z*.19) + Math.sin((x+z)*.13)*.7); }
export function isPoolCell(x,z) { const dx=x-CAVE.pool.x, dz=z-CAVE.pool.z; return dx*dx+dz*dz<=CAVE.pool.radius*CAVE.pool.radius; }
export function isInsideCave(x,z) { return x>=CAVE.min && x<=CAVE.max && z>=CAVE.min && z<=CAVE.max; }
