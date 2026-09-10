#!/usr/bin/env python3
"""
make_heightmap.py - generate a lunar terrain heightmap + textures for Gazebo.

Outputs (default: ../worlds/media/ relative to this script):
    lunar_heightmap.png    513x513 8-bit grayscale  (Gazebo needs 2^n+1 square)
    lunar_regolith.png     512x512 RGB diffuse texture
    lunar_flat_normal.png  128x128 flat normal map

The terrain has rolling hills, several impact craters (bowl + raised rim), and
a flattened low pad at the centre so the rover spawns on level ground.

Requires:  numpy, pillow      ->   pip install numpy pillow
Usage:     python3 scripts/make_heightmap.py [--size 513] [--out DIR] [--seed 42]

After generating, rebuild so the PNGs get installed, then launch the terrain:
    colcon build --packages-select lunar_rover && source install/setup.bash
    ros2 launch lunar_rover gazebo_terrain.launch.py
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageFilter


def _upsampled_noise(n, cells, rng):
    """Low-res random grid smoothly upsampled to n x n in [0,1]."""
    base = (rng.random((cells, cells)) * 255).astype(np.uint8)
    img = Image.fromarray(base).resize((n, n), Image.BICUBIC)
    return np.asarray(img, dtype=np.float32) / 255.0


def make_heightmap(n=513, seed=42):
    rng = np.random.default_rng(seed)

    # Rolling terrain = a couple of noise octaves
    h = _upsampled_noise(n, 17, rng)
    h += 0.30 * _upsampled_noise(n, 49, rng)
    h += 0.12 * _upsampled_noise(n, 129, rng)

    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32)

    # Impact craters: depressed bowl with a raised rim
    for _ in range(7):
        cx, cy = rng.uniform(0.15, 0.85, 2) * n
        r = rng.uniform(0.05, 0.13) * n
        d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
        bowl = np.where(d < r, (d / r) ** 2 - 1.0, 0.0)     # in [-1, 0]
        rim = np.exp(-(((d - r) / (0.18 * r)) ** 2))        # ring at the edge
        h += 0.40 * bowl + 0.20 * rim

    # Normalise to [0,1]
    h -= h.min()
    h /= (h.max() + 1e-6)

    # Flatten a central spawn pad to a low value, blended into the terrain
    cx = cy = n / 2.0
    d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
    pad_r = 0.09 * n
    blend = np.clip((d - pad_r) / (0.06 * n), 0.0, 1.0)     # 0 in pad -> 1 outside
    h = h * blend + 0.06 * (1.0 - blend)

    h -= h.min()
    h /= (h.max() + 1e-6)

    img = Image.fromarray((h * 255).astype(np.uint8), mode="L")
    return img.filter(ImageFilter.GaussianBlur(1.0))


def make_regolith(n=512, seed=7):
    rng = np.random.default_rng(seed)
    g = (rng.normal(0.5, 0.06, (n, n)).clip(0, 1) * 255).astype(np.uint8)
    g = np.asarray(Image.fromarray(g).filter(ImageFilter.GaussianBlur(1.2)),
                   dtype=np.float32) / 255.0
    r = (g * 0.55 + 0.20)
    gg = (g * 0.52 + 0.18)
    b = (g * 0.48 + 0.16)
    rgb = (np.stack([r, gg, b], axis=-1).clip(0, 1) * 255).astype(np.uint8)
    return Image.fromarray(rgb, "RGB")


def make_flat_normal(n=128):
    arr = np.zeros((n, n, 3), np.uint8)
    arr[..., 0] = 128
    arr[..., 1] = 128
    arr[..., 2] = 255
    return Image.fromarray(arr, "RGB")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default_out = os.path.normpath(os.path.join(here, "..", "worlds", "media"))

    ap = argparse.ArgumentParser(description="Generate lunar heightmap + textures.")
    ap.add_argument("--size", type=int, default=513, help="heightmap side (2^n+1)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default=default_out, help="output directory")
    args = ap.parse_args()

    # Gazebo requires a square heightmap of side 2^n + 1
    valid = {129, 257, 513, 1025, 2049}
    if args.size not in valid:
        raise SystemExit(f"--size must be one of {sorted(valid)} (2^n+1), got {args.size}")

    os.makedirs(args.out, exist_ok=True)

    make_heightmap(args.size, args.seed).save(os.path.join(args.out, "lunar_heightmap.png"))
    make_regolith().save(os.path.join(args.out, "lunar_regolith.png"))
    make_flat_normal().save(os.path.join(args.out, "lunar_flat_normal.png"))

    print(f"Wrote heightmap + textures to: {args.out}")
    print("  lunar_heightmap.png, lunar_regolith.png, lunar_flat_normal.png")


if __name__ == "__main__":
    main()
