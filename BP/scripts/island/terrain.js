export const PROTOTYPE_SIZE = 128;
export const PROTOTYPE_RADIUS = 58;
export const SEA_LEVEL = 63;
export const MIN_Y = 55;
export const MAX_Y = 90;

function smoothstep(value) {
  const t = Math.max(0, Math.min(1, value));
  return t * t * (3 - 2 * t);
}

function hash2D(x, z) {
  const value = Math.sin(x * 127.1 + z * 311.7 + 19.19) * 43758.5453123;
  return (value - Math.floor(value)) * 2 - 1;
}

function valueNoise(x, z, scale) {
  const sx = x / scale;
  const sz = z / scale;
  const x0 = Math.floor(sx);
  const z0 = Math.floor(sz);
  const tx = smoothstep(sx - x0);
  const tz = smoothstep(sz - z0);

  const a = hash2D(x0, z0);
  const b = hash2D(x0 + 1, z0);
  const c = hash2D(x0, z0 + 1);
  const d = hash2D(x0 + 1, z0 + 1);

  const top = a + (b - a) * tx;
  const bottom = c + (d - c) * tx;
  return top + (bottom - top) * tz;
}

export function getTerrainColumn(dx, dz) {
  const distance = Math.hypot(dx, dz);
  const broad = valueNoise(dx, dz, 22) * 0.055;
  const detail = valueNoise(dx, dz, 8) * 0.025;
  const radial = distance / PROTOTYPE_RADIUS + broad + detail;

  if (radial >= 1.02) {
    return {
      kind: "ocean",
      surfaceY: MIN_Y,
      topBlock: "minecraft:sand",
      biomeRegion: "ocean"
    };
  }

  const landFactor = smoothstep((1.02 - radial) / 0.30);
  const hills = valueNoise(dx, dz, 18) * 4 + valueNoise(dx, dz, 7) * 1.5;
  const mountainRidge = Math.max(0, valueNoise(dx + 120, dz - 80, 30)) * 8;
  const northMountain = Math.max(0, -dz / PROTOTYPE_RADIUS) * mountainRidge;
  const elevation = Math.round(SEA_LEVEL + 2 + landFactor * (8 + hills + northMountain));
  const isBeach = radial > 0.78 || elevation <= SEA_LEVEL + 2;

  return {
    kind: isBeach ? "beach" : "land",
    surfaceY: Math.max(SEA_LEVEL + 1, Math.min(MAX_Y - 2, elevation)),
    topBlock: isBeach ? "minecraft:sand" : "minecraft:grass_block",
    biomeRegion: northMountain > 2 ? "mountain" : (isBeach ? "coast" : "forest_hills")
  };
}

export function getIslandRegion(dx, dz) {
  if (Math.hypot(dx, dz) > PROTOTYPE_RADIUS) return "ocean";
  if (dz < -18 && Math.abs(dx) < 30) return "mountain_village_region";
  if (dx > 18 && dz > -12 && dz < 24) return "mining_village_region";
  if (dz > 20) return "fishing_coast_region";
  return "central_wilderness";
}
