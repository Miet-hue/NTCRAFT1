export const CAVE = Object.freeze({
  min: -48, max: 48, floorBase: 54,
  spawn: { x: 0, y: 57, z: 0 },
  ceilingY: 78,
  pool: { x: 20, z: 18, radius: 7, floorY: 49 },
  entrance: { x: 0, z: -42, y: 56 },
  bossArena: { x: 25, z: 5, y: 56 }
});
export const CRYSTALS = Object.freeze([
  {x:-35,z:-28,h:7},{x:34,z:-30,h:8},{x:-36,z:30,h:6},{x:36,z:32,h:7},
  {x:0,z:-34,h:6},{x:-2,z:35,h:8},{x:22,z:-18,h:5},{x:-24,z:17,h:6},
  {x:40,z:0,h:5},{x:-41,z:2,h:7},{x:8,z:42,h:6},{x:-10,z:-42,h:5}
]);
export function floorHeight(x,z) {
  return CAVE.floorBase + Math.round(
    Math.sin(x*.11)*1.8 + Math.cos(z*.13)*1.5 +
    Math.sin((x+z)*.07)*1.2 + Math.cos((x-z)*.17)*.7
  );
}
export function isPoolCell(x,z) {
  const dx=x-CAVE.pool.x, dz=z-CAVE.pool.z;
  return dx*dx+dz*dz<=CAVE.pool.radius*CAVE.pool.radius;
}
export function isInsideCave(x,z) {
  return x>=CAVE.min && x<=CAVE.max && z>=CAVE.min && z<=CAVE.max;
}
