#!/usr/bin/env python3
"""Build the wheel-lunar-v2 mesh (right and left) and its mass properties from
the dimensions measured in Fusion (ROVER_MASTER_REV00, front-wheel:1, 2026-12-13):

  axle at x 299.1, z 51.5 (world, mm); right wheel spans y -189.0 .. -271.5
  tread (rim) y -201.5 .. -271.5, 70 mm; rim 3 mm: r 41.5 .. 44.5
  24 grousers, 3 mm thick, 7 mm tall: r 44.5 .. 51.5, full tread width
  drive web y -218 .. -222 (4 mm), r 3.5 .. 41.5, with
      6 lightening holes r 7.5 on a 30 mm radius, 3 screw holes r 1.4 on 8.3 mm
  hub boss y -189 .. -218: r 18.5 .. 21.4, shoulder r 17.5 for y -196.5 .. -209.5
Check: PETG (1.27 g/cm3) mass from these sizes = 154 g; Fusion reported 154.5 g.

Writes meshes/wheel_v2_right.stl, meshes/wheel_v2_left.stl (mm, wheel link frame:
origin on the axle at world y = -/+224) and prints the mass properties.
Replace with a direct Fusion export when available.
"""
import math
import struct
from pathlib import Path

import numpy as np
import matplotlib.tri as mtri

HERE = Path(__file__).resolve().parent
LINK_Y = -224.0                     # right wheel link frame origin (world y, mm)
DENSITY = 1.27e-6                   # kg/mm^3, PETG
HUB_CLAMP_KG = 0.0084               # 6061 clamping hub (in the old wheel link too)

RIM_IN, RIM_OUT, TIP = 41.5, 44.5, 51.5
N_GROUSER, G_THICK = 24, 3.0
Y = lambda yw: yw - LINK_Y          # world y (mm) -> link y
TREAD = (Y(-201.5), Y(-271.5))      # 22.5 .. -47.5
WEB = (Y(-218.0), Y(-222.0))        # 6 .. 2
BOSS = (Y(-189.0), Y(-218.0))       # 35 .. 6
SHOULDER = (Y(-196.5), Y(-209.5))
BOSS_OUT, BORE, SHOULDER_R = 21.4, 18.5, 17.5
LIGHT = [(30.0, math.radians(a), 7.5) for a in (30, 90, 150, 210, 270, 330)]
SCREW = [(8.3, math.radians(a), 1.4) for a in (90, 210, 330)]
CENTRE_R = 3.5
NSEG = 96

tris = []


def tri(a, b, c):
    tris.append((a, b, c))


def P(r, a, y):
    """Point at radius r, angle a (from +Z towards +X), link y."""
    return (r * math.sin(a), y, r * math.cos(a))


def tube(r_in, r_out, y0, y1, n=NSEG):
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        for r, sgn in ((r_out, 1), (r_in, -1)):
            p00, p01, p10, p11 = P(r, a0, y0), P(r, a1, y0), P(r, a0, y1), P(r, a1, y1)
            if sgn > 0:
                tri(p00, p10, p11); tri(p00, p11, p01)
            else:
                tri(p00, p11, p10); tri(p00, p01, p11)
        for y in (y0, y1):
            q0, q1, q2, q3 = P(r_in, a0, y), P(r_out, a0, y), P(r_out, a1, y), P(r_in, a1, y)
            tri(q0, q1, q2); tri(q0, q2, q3)


def box(center, ax_t, ax_r, ax_y, half):
    c = np.array(center); u = np.array(ax_t) * half[0]; v = np.array(ax_r) * half[1]; w = np.array(ax_y) * half[2]
    corners = [c + sx * u + sy * v + sz * w for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    for a, b, cc, d in F:
        tri(tuple(corners[a]), tuple(corners[b]), tuple(corners[cc])); tri(tuple(corners[a]), tuple(corners[cc]), tuple(corners[d]))


def web_plate():
    holes = [(0.0, 0.0, CENTRE_R)] + [(R * math.sin(a), R * math.cos(a), r) for R, a, r in LIGHT + SCREW]
    pts = []
    for k in range(NSEG):
        a = 2 * math.pi * k / NSEG
        pts.append((RIM_IN * math.sin(a), RIM_IN * math.cos(a)))
    for cx, cz, r in holes:
        n = 48 if r > 3 else 20
        for k in range(n):
            a = 2 * math.pi * k / n
            pts.append((cx + r * math.sin(a), cz + r * math.cos(a)))
    for rr in np.arange(6.0, RIM_IN, 3.0):                       # interior fill points
        n = int(2 * math.pi * rr / 3.0)
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            x, z = rr * math.sin(a), rr * math.cos(a)
            if all(math.hypot(x - cx, z - cz) > r + 1.0 for cx, cz, r in holes):
                pts.append((x, z))
    pts = np.array(pts)
    T = mtri.Triangulation(pts[:, 0], pts[:, 1])
    cx_, cz_ = pts[T.triangles].mean(axis=1).T
    keep = np.hypot(cx_, cz_) < RIM_IN
    for hx, hz, r in holes:
        keep &= np.hypot(cx_ - hx, cz_ - hz) > r
    for t in T.triangles[keep]:
        (x0, z0), (x1, z1), (x2, z2) = pts[t]
        for y, flip in ((WEB[0], False), (WEB[1], True)):
            a, b, c = (x0, y, z0), (x1, y, z1), (x2, y, z2)
            tri(a, c, b) if flip else tri(a, b, c)
    for cx, cz, r in holes:                                       # hole walls
        n = 48 if r > 3 else 20
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            p = [(cx + r * math.sin(a), y, cz + r * math.cos(a)) for a in (a0, a1) for y in WEB]
            tri(p[0], p[2], p[3]); tri(p[0], p[3], p[1])


def build():
    tris.clear()
    tube(RIM_IN, RIM_OUT, TREAD[1], TREAD[0])
    for k in range(N_GROUSER):
        a = 2 * math.pi * k / N_GROUSER
        rc = (RIM_OUT - 0.5 + TIP) / 2
        box(P(rc, a, (TREAD[0] + TREAD[1]) / 2), (math.cos(a), 0, -math.sin(a)), (math.sin(a), 0, math.cos(a)),
            (0, 1, 0), (G_THICK / 2, (TIP - RIM_OUT + 0.5) / 2, (TREAD[0] - TREAD[1]) / 2))
    web_plate()
    tube(BORE, BOSS_OUT, BOSS[1], BOSS[0])
    tube(SHOULDER_R, BORE, SHOULDER[1], SHOULDER[0])
    return np.array(tris)


def write_stl(path, T, name):
    with open(path, "wb") as fh:
        fh.write(name.encode().ljust(80, b" "))
        fh.write(struct.pack("<I", len(T)))
        for t in T:
            n = np.cross(t[1] - t[0], t[2] - t[0])
            n = n / (np.linalg.norm(n) + 1e-12)
            fh.write(struct.pack("<12fH", *n, *t[0], *t[1], *t[2], 0))


def mass_props():
    """Analytic: list of (mass, Iyy_own, Ixx_own, x, y, z) parts."""
    parts = []

    def shell(r1, r2, y0, y1, sign=1):
        L = abs(y1 - y0); m = sign * DENSITY * math.pi * (r2 ** 2 - r1 ** 2) * L
        parts.append((m, m * (r1 ** 2 + r2 ** 2) / 2, m * (3 * (r1 ** 2 + r2 ** 2) + L ** 2) / 12, 0.0, (y0 + y1) / 2, 0.0))

    shell(RIM_IN, RIM_OUT, *TREAD)
    shell(0, RIM_IN, *WEB); shell(0, CENTRE_R, *WEB, sign=-1)
    for R, a, r in LIGHT + SCREW:
        L = abs(WEB[0] - WEB[1]); m = -DENSITY * math.pi * r * r * L
        parts.append((m, m * r * r / 2, m * (3 * r * r + L * L) / 12, R * math.sin(a), (WEB[0] + WEB[1]) / 2, R * math.cos(a)))
    shell(BORE, BOSS_OUT, *BOSS); shell(SHOULDER_R, BORE, *SHOULDER)
    t, hgt, L = G_THICK, TIP - RIM_OUT, abs(TREAD[0] - TREAD[1])
    rc = (RIM_OUT + TIP) / 2
    for k in range(N_GROUSER):
        a = 2 * math.pi * k / N_GROUSER
        m = DENSITY * t * hgt * L
        parts.append((m, m * (t * t + hgt * hgt) / 12, m * (L * L + (t * t + hgt * hgt) / 2) / 12, rc * math.sin(a), (TREAD[0] + TREAD[1]) / 2, rc * math.cos(a)))
    parts.append((HUB_CLAMP_KG, HUB_CLAMP_KG * 8.0 ** 2 / 2, HUB_CLAMP_KG * (3 * 64 + 100) / 12, 0.0, 28.0, 0.0))  # clamp hub on the boss
    M = sum(p[0] for p in parts)
    cy = sum(p[0] * p[4] for p in parts) / M
    Iyy = sum(p[1] + p[0] * (p[3] ** 2 + p[5] ** 2) for p in parts)
    Ixx = sum(p[2] + p[0] * ((p[4] - cy) ** 2 + p[5] ** 2) for p in parts)
    Izz = sum(p[2] + p[0] * ((p[4] - cy) ** 2 + p[3] ** 2) for p in parts)
    petg = M - HUB_CLAMP_KG
    return M, petg, cy, Ixx * 1e-6, Iyy * 1e-6, Izz * 1e-6     # kg, kg, mm, kg m^2


if __name__ == "__main__":
    T = build()
    write_stl(HERE / "meshes" / "wheel_v2_right.stl", T, "wheel-lunar-v2 right (mm, link frame)")
    TL = T.copy(); TL[:, :, 1] *= -1; TL = TL[:, [0, 2, 1], :]           # mirror y, keep outward normals
    write_stl(HERE / "meshes" / "wheel_v2_left.stl", TL, "wheel-lunar-v2 left (mm, link frame)")
    M, petg, cy, Ixx, Iyy, Izz = mass_props()
    print(f"triangles {len(T)}; PETG wheel {1000 * petg:.1f} g (Fusion 154.5 g), link with hub {1000 * M:.1f} g")
    print(f"COM y = {cy:+.2f} mm (right; left = {-cy:+.2f}), Ixx {Ixx:.4e}  Iyy {Iyy:.4e}  Izz {Izz:.4e} kg m^2")
