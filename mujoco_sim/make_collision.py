#!/usr/bin/env python3
"""Build convex collision hulls for MuJoCo from the REV01 CAD link meshes.

The REV01 export stores one binary STL per link (millimetres, link frame), so
each non-primitive link becomes one convex hull:
  * wheels use rim + grouser primitives in rover_model.py (so the grousers can
    key onto step edges; the URDF collision cylinders are smooth),
  * base_link uses two boxes (chassis hull and front hinge/fold-gearmotor area),
  * auger meets the soil model, not the ground,
  * rockers, bogies, diff_gear, drill_mast, drill_carriage and transfer_chute
    get one convex hull each from their STL vertices.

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
SKIP_LINKS = {"base_link", "auger"}          # handled by boxes / soil model
SKIP_PREFIXES = ("wheel_",)                  # handled by rim + grouser primitives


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


def main():
    import rover_model as RM
    links, _ = RM.parse_urdf()
    data = {}
    for ln, L in links.items():
        if ln in SKIP_LINKS or ln.startswith(SKIP_PREFIXES) or not L["visuals"]:
            continue
        T = np.concatenate([load_stl(C.MESH_DIR / v["file"]) for v in L["visuals"]])   # mm
        ntri = len(T)
        hv = hull_vertices(T.reshape(-1, 3))
        if hv is None:
            print(f"{ln:20s} {ntri:7d} triangles -> skipped (degenerate mesh)")
            continue
        data[ln] = [(hv / 1000.0).round(6).tolist()]
        print(f"{ln:20s} {ntri:7d} triangles -> 1 convex hull ({len(hv)} vertices)")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data))
    print(f"wrote {OUT} ({OUT.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
