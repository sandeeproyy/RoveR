"""Procedural lunar terrain: craters, surface roughness, rocks, and a path planner.

Crater shapes follow fresh-to-degraded simple lunar craters (depth/diameter
0.08-0.20, raised rim that decays as (R/r)^3). Crater diameters follow a
power-law size-frequency distribution, N(>D) ~ D^-2. Rocks follow an
exponential size distribution (Golombek & Rapp style) with a site-dependent
abundance. Two presets: "mare" (smooth plains) and "highland" (rough).
"""
import heapq
import math
from dataclasses import dataclass, field

import numpy as np

PRESETS = {
    #            craters/100m2  rough rms  rocks/m2  mean rock D  undulation
    "mare":     dict(crater_density=3.0, rough=0.008, rock_density=0.12, rock_mean_d=0.09, undul=0.10),
    "highland": dict(crater_density=6.0, rough=0.018, rock_density=0.35, rock_mean_d=0.12, undul=0.25),
}


@dataclass
class Terrain:
    kind: str
    seed: int
    half: float                 # half side length, m
    res: float                  # grid spacing, m
    h: np.ndarray               # heights [ny, nx], row i is y = -half + i*res
    rocks: list = field(default_factory=list)   # (x, y, z_centre, ax, ay, az, yaw)
    craters: list = field(default_factory=list) # (x, y, D, depth)
    start: tuple = (0.0, 0.0)
    goal: tuple = (0.0, 0.0)

    @property
    def n(self):
        return self.h.shape[0]

    def height_at(self, x, y):
        """Bilinear interpolation of the ground (no rocks)."""
        fx = (x + self.half) / self.res
        fy = (y + self.half) / self.res
        i0 = int(np.clip(math.floor(fy), 0, self.n - 2))
        j0 = int(np.clip(math.floor(fx), 0, self.n - 2))
        ty, tx = fy - i0, fx - j0
        h = self.h
        return float((1 - ty) * ((1 - tx) * h[i0, j0] + tx * h[i0, j0 + 1]) +
                     ty * ((1 - tx) * h[i0 + 1, j0] + tx * h[i0 + 1, j0 + 1]))

    def slope_deg(self, smooth_m=0.5):
        """Slope map (deg) over a rover-sized baseline."""
        k = max(1, int(round(smooth_m / self.res / 2)))
        h = self.h
        gx = np.zeros_like(h)
        gy = np.zeros_like(h)
        gx[:, k:-k] = (h[:, 2 * k:] - h[:, :-2 * k]) / (2 * k * self.res)
        gy[k:-k, :] = (h[2 * k:, :] - h[:-2 * k, :]) / (2 * k * self.res)
        return np.degrees(np.arctan(np.hypot(gx, gy)))


# ------------------------------------------------------------------ generation
def _fractal_noise(n, res, rms, beta, rng, smooth=0.0):
    """Gaussian random surface with power spectrum ~ f^-beta, scaled to rms.
    smooth (m): Gaussian low-pass, removes features shorter than ~3x smooth."""
    kx = np.fft.fftfreq(n, d=res)
    k = np.hypot(*np.meshgrid(kx, kx))
    k[0, 0] = np.inf
    amp = k ** (-beta / 2)
    if smooth > 0:
        kk = np.where(np.isinf(k), 0.0, k)
        amp = amp * np.exp(-0.5 * (2 * np.pi * kk * smooth) ** 2)
    phase = np.exp(2j * np.pi * rng.random((n, n)))
    z = np.real(np.fft.ifft2(amp * phase))
    z -= z.mean()
    return z * (rms / (z.std() + 1e-12))


def make_terrain(kind="mare", seed=1, half=12.0, res=0.05):
    P = PRESETS[kind]
    rng = np.random.default_rng(seed)
    n = int(round(2 * half / res)) + 1
    xs = np.linspace(-half, half, n)
    X, Y = np.meshgrid(xs, xs)

    h = _fractal_noise(n, res, P["undul"], 3.6, rng)          # long-wave undulation
    h += _fractal_noise(n, res, P["rough"], 3.0, rng, smooth=0.08)   # roughness, nothing sharper than ~25 cm

    # craters: power-law diameters between 0.6 and 7 m
    area = (2 * half) ** 2
    n_cr = rng.poisson(P["crater_density"] * area / 100.0)
    Dmin, Dmax = 0.6, 7.0
    u = rng.random(n_cr)
    D = 1.0 / np.sqrt(1 / Dmin ** 2 - u * (1 / Dmin ** 2 - 1 / Dmax ** 2))   # N(>D) ~ D^-2
    craters = []
    for d_i in D:
        cx, cy = rng.uniform(-half, half, 2)
        R = d_i / 2
        depth = d_i * rng.uniform(0.08, 0.20)
        rim = 0.25 * depth
        r = np.hypot(X - cx, Y - cy)
        inside = r <= R
        bowl = -depth + (depth + rim) * (r / R) ** 2
        outer = rim * (R / np.maximum(r, 1e-6)) ** 3
        prof = np.where(inside, bowl, outer)
        h += prof
        craters.append((float(cx), float(cy), float(d_i), float(depth)))

    terr = Terrain(kind, seed, half, res, h, craters=craters)

    # start / goal: opposite corners-ish, on flattened pads
    terr.start = (-half + 2.0, -half * 0.35)
    terr.goal = (half - 2.0, half * 0.35)
    for (px, py) in (terr.start, terr.goal):
        r = np.hypot(X - px, Y - py)
        w = np.clip((1.6 - r) / 0.6, 0, 1)              # 1 inside 1.0 m, fades out by 1.6 m
        h_pad = float(np.mean(h[r < 1.0]))
        h[:] = (1 - w) * h + w * h_pad

    # rocks: exponential size distribution, keep them off the pads
    n_rk = rng.poisson(P["rock_density"] * area)
    n_rk = min(n_rk, 900)
    for _ in range(n_rk):
        d = min(0.03 + rng.exponential(P["rock_mean_d"]), 0.45)
        x, y = rng.uniform(-half + 0.5, half - 0.5, 2)
        if min(math.hypot(x - terr.start[0], y - terr.start[1]),
               math.hypot(x - terr.goal[0], y - terr.goal[1])) < 1.4:
            continue
        ax = d / 2
        ay = d / 2 * rng.uniform(0.6, 1.0)
        az = d / 2 * rng.uniform(0.45, 0.8)
        zc = terr.height_at(x, y) + az * 0.35      # about a third buried
        terr.rocks.append((x, y, zc, ax, ay, az, rng.uniform(0, math.pi)))
    return terr


# ------------------------------------------------------------------ planning
def plan_path(terr, max_slope=22.0, max_rock_h=0.07, grid=0.2, inflate=0.40):
    """A* on a coarse grid. Blocks slopes above max_slope (over a rover-sized
    baseline) and rocks taller than max_rock_h (inflated by the rover half
    width). Returns a list of (x, y) waypoints, or None."""
    slope = terr.slope_deg()
    step = max(1, int(round(grid / terr.res)))
    sl = slope[::step, ::step]
    ng = sl.shape[0]
    gx = np.linspace(-terr.half, terr.half, ng)
    blocked = sl > max_slope
    cost = 1.0 + (sl / max_slope) ** 2 * 3.0
    GX, GY = np.meshgrid(gx, gx)
    for (x, y, zc, ax, ay, az, _) in terr.rocks:
        exposed = zc + az - terr.height_at(x, y)
        if exposed > max_rock_h:
            blocked |= np.hypot(GX - x, GY - y) < max(ax, ay) + inflate
        elif exposed > 0.04:
            cost += 2.0 * (np.hypot(GX - x, GY - y) < max(ax, ay) + 0.25)
    border = 4
    blocked[:border, :] = blocked[-border:, :] = True
    blocked[:, :border] = blocked[:, -border:] = True

    def idx(p):
        return (int(round((p[1] + terr.half) / (2 * terr.half) * (ng - 1))),
                int(round((p[0] + terr.half) / (2 * terr.half) * (ng - 1))))

    s, g = idx(terr.start), idx(terr.goal)
    blocked[s] = blocked[g] = False
    nb = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    dist = {s: 0.0}
    prev = {}
    pq = [(0.0, s)]
    while pq:
        _, u = heapq.heappop(pq)
        if u == g:
            break
        for di, dj in nb:
            v = (u[0] + di, u[1] + dj)
            if not (0 <= v[0] < ng and 0 <= v[1] < ng) or blocked[v]:
                continue
            nd = dist[u] + math.hypot(di, dj) * cost[v]
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                prev[v] = u
                hh = math.hypot(v[0] - g[0], v[1] - g[1])
                heapq.heappush(pq, (nd + hh, v))
    if g not in prev and g != s:
        return None
    cells = [g]
    while cells[-1] != s:
        cells.append(prev[cells[-1]])
    cells.reverse()
    pts = [(gx[j], gx[i]) for i, j in cells]
    # thin to ~0.6 m spacing
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= 0.6:
            out.append(p)
    if out[-1] != pts[-1]:
        out.append(pts[-1])
    return out


# ------------------------------------------------------------------ MJCF
def mjcf(terr, friction_ground, friction_rock, solref, solimp):
    """Assets + worldbody snippets. Heights are loaded after compiling
    (see worlds.load_heightfield)."""
    hmin, hmax = float(terr.h.min()), float(terr.h.max())
    elev = max(hmax - hmin, 1e-3)
    sr = " ".join(str(v) for v in solref)
    si = " ".join(str(v) for v in solimp)
    assets = (f'<hfield name="terrain" nrow="{terr.n}" ncol="{terr.n}" '
              f'size="{terr.half} {terr.half} {elev:.4f} 0.5"/>')
    body = [f'<geom name="ground" type="hfield" hfield="terrain" pos="0 0 {hmin:.4f}" '
            f'material="regolith" contype="2" conaffinity="1" condim="6" '
            f'friction="{friction_ground} 0.005 0.0001" solref="{sr}" solimp="{si}"/>']
    for k, (x, y, zc, ax, ay, az, yaw) in enumerate(terr.rocks):
        body.append(f'<geom name="rock{k}" type="ellipsoid" size="{ax:.3f} {ay:.3f} {az:.3f}" '
                    f'pos="{x:.3f} {y:.3f} {zc:.3f}" euler="0 0 {yaw:.3f}" material="rock" '
                    f'contype="2" conaffinity="1" condim="6" friction="{friction_rock} 0.005 0.0001"/>')
    return assets, "\n    ".join(body), hmin, elev
