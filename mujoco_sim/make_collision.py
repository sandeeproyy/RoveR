#!/usr/bin/env python3
"""Build contact shapes for MuJoCo directly from the CAD meshes.

MuJoCo collides convex shapes, so each CAD link mesh is broken into convex pieces:
  * wheels: one box per grouser, and the rim, web and boss cut into thin
    annular sectors (round parts are not convex), and
  * every other link: one convex hull per separate solid in the STL (each bar,
    bracket, plate, housing, motor ...). Tiny parts (screws, nuts) are skipped.

Output: collision/hulls.json (vertex lists in metres, link frame). rover_model.py
uses it automatically. Re-run after every CAD re-export:
    pip install scipy && python3 make_collision.py
"""
import json
import struct
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

import config as C

OUT = C.ROOT / "collision" / "hulls.json"
MIN_PART_MM = 8.0          # skip parts whose bounding box diagonal is smaller


def load_stl(path):
    b = Path(path).read_bytes()
    if b[:5] == b"solid" and b"facet" in b[:400]:
        raise ValueError(f"{path}: ASCII STL not supported, export binary")
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(float)        # mm


def hull_vertices(P):
    P = np.unique(np.round(P, 4), axis=0)
    if len(P) < 4:
        return None
    try:
        h = ConvexHull(P)
    except Exception:  # noqa: BLE001  (flat or degenerate)
        return None
    return P[h.vertices]


def components(T):
    """Split triangles into connected solids (shared vertices)."""
    V = np.round(T.reshape(-1, 3), 3)
    _, inv = np.unique(V, axis=0, return_inverse=True)
    inv = inv.reshape(-1, 3)
    parent = np.arange(inv.max() + 1)

    def find(x):
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    for a, b, c in inv:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[find(rc)] = ra
    roots = np.array([find(v) for v in inv[:, 0]])
    return [T[roots == r] for r in np.unique(roots)]


def _ring_wedges(P, n):
    """Split a ring-shaped solid (axis = local Y) into n convex annular sectors."""
    ang = np.arctan2(P[:, 0], P[:, 2]) % (2 * np.pi)
    step = 2 * np.pi / n
    out = []
    for k in range(n):
        a0 = k * step
        d = (ang - a0) % (2 * np.pi)
        sel = (d <= step * 1.02) | (d >= 2 * np.pi - step * 0.02)
        hv = hull_vertices(P[sel])
        if hv is not None:
            out.append(hv)
    return out


def wheel_pieces(T):
    """Grousers -> one hull each; round solids (rim, web, boss) -> annular
    sectors, so the gaps between the grousers stay open.  The CAD wheel is one
    solid (rim + web + grousers), so the grousers are first cut off at the rim
    radius (triangles whose centre lies outside the rim)."""
    out = []
    r_cut = C.RIM_RADIUS * 1000 + 0.2                                # mm
    for comp in components(T):
        rc = np.hypot(comp[:, :, 0].mean(1), comp[:, :, 2].mean(1))
        outer = comp[rc > r_cut]
        inner = comp[rc <= r_cut] if len(outer) else comp
        for g in (components(outer) if len(outer) else []):
            hv = hull_vertices(g.reshape(-1, 3))
            if hv is not None:
                out.append(hv)
        if not len(inner):
            continue
        P = np.unique(np.round(inner.reshape(-1, 3), 4), axis=0)
        ang = np.degrees(np.arctan2(P[:, 0], P[:, 2])) % 360
        coverage = len(np.unique(np.floor(ang / 5))) / 72.0          # share of 5 deg bins touched
        if coverage > 0.8:
            r = np.hypot(P[:, 0], P[:, 2]).max()
            out += _ring_wedges(P, 48 if r > 40 else 12)   # rim fine, hub coarse
        else:
            hv = hull_vertices(P)
            if hv is not None:
                out.append(hv)
    return out


def main():
    import rover_model as RM
    links, _ = RM.parse_urdf()
    data = {}
    for ln, L in links.items():
        if not L["mesh"]:
            continue
        T = load_stl(C.MESH_DIR / L["mesh"])
        off = np.array(L["mesh_origin"]) * 1000.0          # visual origin (mm), normally 0
        T = T + off
        if ln.startswith("wheel"):
            hulls = wheel_pieces(T)
        else:
            hulls = []
            for comp in components(T):
                P = comp.reshape(-1, 3)
                if np.linalg.norm(P.max(0) - P.min(0)) < MIN_PART_MM:
                    continue
                hv = hull_vertices(P)
                if hv is not None:
                    hulls.append(hv)
        data[ln] = [(h / 1000.0).round(6).tolist() for h in hulls]
        nv = sum(len(h) for h in hulls)
        print(f"{ln:20s} {len(T):7d} triangles -> {len(hulls):3d} convex pieces ({nv} vertices)")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data))
    print(f"wrote {OUT} ({OUT.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
