#!/usr/bin/env python3
"""Generate a seamless, fantasy-styled Bedrock Overworld cubemap without external dependencies."""
from __future__ import annotations

import argparse
import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "RP" / "textures" / "environment" / "overworld_cubemap"
FACE_SIZE = 128


def _hash3(x: int, y: int, z: int) -> float:
    value = (x * 374761393 + y * 668265263 + z * 1442695041 + 0x51A7) & 0xFFFFFFFF
    value = ((value ^ (value >> 13)) * 1274126177) & 0xFFFFFFFF
    value ^= value >> 16
    return value / 4294967295.0


def _smooth(value: float) -> float:
    return value * value * (3.0 - 2.0 * value)


def _noise3(x: float, y: float, z: float) -> float:
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    tx, ty, tz = _smooth(x - ix), _smooth(y - iy), _smooth(z - iz)

    def lerp(a: float, b: float, t: float) -> float:
        return a + (b - a) * t

    c000 = _hash3(ix, iy, iz)
    c100 = _hash3(ix + 1, iy, iz)
    c010 = _hash3(ix, iy + 1, iz)
    c110 = _hash3(ix + 1, iy + 1, iz)
    c001 = _hash3(ix, iy, iz + 1)
    c101 = _hash3(ix + 1, iy, iz + 1)
    c011 = _hash3(ix, iy + 1, iz + 1)
    c111 = _hash3(ix + 1, iy + 1, iz + 1)
    x00, x10 = lerp(c000, c100, tx), lerp(c010, c110, tx)
    x01, x11 = lerp(c001, c101, tx), lerp(c011, c111, tx)
    return lerp(lerp(x00, x10, ty), lerp(x01, x11, ty), tz)


def _cloud_noise(x: float, y: float, z: float) -> float:
    return (
        _noise3(x * 3.0 + 4.0, y * 3.0 - 2.0, z * 3.0 + 7.0) * 0.55
        + _noise3(x * 7.0 - 8.0, y * 7.0 + 3.0, z * 7.0 - 5.0) * 0.30
        + _noise3(x * 15.0 + 2.0, y * 15.0 + 9.0, z * 15.0 + 1.0) * 0.15
    )


def _smoothstep(low: float, high: float, value: float) -> float:
    if high <= low:
        return 1.0 if value >= high else 0.0
    return _smooth(max(0.0, min(1.0, (value - low) / (high - low))))


def _mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _pixel(direction: tuple[float, float, float]) -> tuple[int, int, int]:
    x, y, z = direction
    length = math.sqrt(x * x + y * y + z * z)
    x, y, z = x / length, y / length, z / length

    horizon = (88, 194, 225)
    zenith = (23, 91, 190)
    upper = _smoothstep(-0.12, 0.92, y)
    sky = _mix(horizon, zenith, upper)

    # Warm atmospheric glow near the horizon; the actual sun and moon remain game-controlled.
    sun_x, sun_y, sun_z = -0.42, 0.16, 0.89
    sun_length = math.sqrt(sun_x * sun_x + sun_y * sun_y + sun_z * sun_z)
    sun_dot = max(0.0, (x * sun_x + y * sun_y + z * sun_z) / sun_length)
    glow = _smoothstep(0.82, 0.97, sun_dot) * (1.0 - _smoothstep(0.10, 0.55, y)) * 0.32
    warm = _mix(sky, (255, 205, 151), glow)

    clouds = _cloud_noise(x, y, z)
    cloud_band = _smoothstep(-0.38, 0.08, y) * (1.0 - _smoothstep(0.66, 0.92, y))
    cloud_coverage = _smoothstep(0.47, 0.70, clouds) * cloud_band
    cloud_light = _smoothstep(0.50, 0.83, clouds)
    cloud_color = _mix((188, 220, 246), (255, 249, 230), cloud_light)
    return _mix(warm, cloud_color, cloud_coverage)


def _png_chunk(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)


def _write_png(path: Path, pixels: list[list[tuple[int, int, int]]]) -> None:
    height, width = len(pixels), len(pixels[0])
    raw = bytearray()
    for row in pixels:
        raw.append(0)
        for red, green, blue in row:
            raw.extend((red, green, blue))
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", header)
    data += _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + _png_chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def generate(output: Path = DEFAULT_OUTPUT, size: int = FACE_SIZE) -> list[Path]:
    if size < 32 or size > 1024:
        raise ValueError("O tamanho das faces deve ficar entre 32 e 1024 pixels.")

    # Bedrock order: +X, -X, +Y, -Y, +Z, -Z.
    faces = (
        ("cubemap_0.png", lambda u, v: (1.0, -v, -u)),
        ("cubemap_1.png", lambda u, v: (-1.0, -v, u)),
        ("cubemap_2.png", lambda u, v: (u, 1.0, v)),
        ("cubemap_3.png", lambda u, v: (u, -1.0, -v)),
        ("cubemap_4.png", lambda u, v: (u, -v, 1.0)),
        ("cubemap_5.png", lambda u, v: (-u, -v, -1.0)),
    )
    written = []
    for filename, direction in faces:
        rows = []
        for py in range(size):
            v = 2.0 * (py + 0.5) / size - 1.0
            row = []
            for px in range(size):
                u = 2.0 * (px + 0.5) / size - 1.0
                row.append(_pixel(direction(u, v)))
            rows.append(row)
        path = output / filename
        _write_png(path, rows)
        written.append(path)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--size", type=int, default=FACE_SIZE)
    args = parser.parse_args()
    files = generate(args.output, args.size)
    print(f"Céu Ilha Viva gerado: {len(files)} faces de {args.size}x{args.size} em {args.output}")


if __name__ == "__main__":
    main()
