#!/usr/bin/env python3
"""Diagnostic: wheel bounce on flat ground, and climbing a block under the
left wheels, for several contact settings. One line per variant.

    python3 diag_block.py            # 60 mm block
    python3 diag_block.py 0.08       # other block height (m)
"""
import importlib
import sys
import time

import numpy as np

import config as C

h = float(sys.argv[1]) if len(sys.argv) > 1 else 0.06
BASE = dict(USE_CAD_COLLISION=C.USE_CAD_COLLISION, SOLREF=C.SOLREF, TIMESTEP=C.TIMESTEP,
            SUSP_DAMPING=C.SUSP_DAMPING, NOSLIP_ITERATIONS=C.NOSLIP_ITERATIONS)
VARIANTS = [
    ("A  CAD shapes, contact 10 ms (new default)", {}),
    ("B  CAD shapes, contact 20 ms (softer)", dict(SOLREF=(0.020, 1.0))),
    ("C  CAD shapes, contact 10 ms, dt 0.5 ms", dict(TIMESTEP=0.0005)),
    ("D  CAD shapes, contact 10 ms, no-slip off", dict(NOSLIP_ITERATIONS=0)),
    ("E  primitive shapes, contact 10 ms", dict(USE_CAD_COLLISION=False)),
]


def run(label, over):
    for k, v in {**BASE, **over}.items():
        setattr(C, k, v)
    import sim as S
    importlib.reload(S)
    t0 = time.time()
    # --- bounce on flat ground
    s = S.RoverSim("flat")
    s.settle(1.0)
    s.drive(C.DRIVE_SPEED)
    s.step(1.0)
    s.log.clear()
    s.step(4.0)
    N = np.array([[r[f"N_{w}"] for w in ("front_left", "mid_left", "rear_left", "front_right", "mid_right", "rear_right")]
                  for r in s.log])
    hop = 100 * np.mean(N < 0.3)
    cv = np.mean(np.std(N, axis=0) / np.maximum(np.mean(N, axis=0), 1e-6))
    v = np.mean([r["v_fwd"] for r in s.log])
    # --- block climb with heading hold
    s = S.RoverSim("block", height=h, x0=0.6)
    s.settle(1.0)
    st = dict(z=0.0, yaw=0.0)

    def cb(sim):
        _, _, _, yaw = sim.frame()
        st["yaw"] = max(st["yaw"], abs(yaw))
        sim.drive(C.DRIVE_SPEED, -0.05 * yaw)
        st["z"] = max(st["z"], sim.wheel_pos_ground("wheel_front_left")[2])
        return False

    s.step(15.0, cb)
    rl = np.array([r["rocker_L"] for r in s.log])
    climbed = st["z"] > C.WHEEL_RADIUS + 0.5 * h
    x_end = s.log[-1]["x"]
    print(f"{label:44s} flat: hop {hop:4.1f}% of samples, load scatter {cv:4.2f}, v {v:.3f} m/s | "
          f"block: wheel rose {1000 * (st['z'] - C.WHEEL_RADIUS):5.1f} mm, rocker {np.max(np.abs(rl)):4.1f} deg, "
          f"yaw {st['yaw']:4.1f} deg, x_end {x_end:4.2f} m -> {'CLIMBED' if climbed else 'not climbed'} "
          f"({time.time() - t0:.0f} s)", flush=True)


print(f"Flat drive at {C.DRIVE_SPEED} m/s, then a {h * 1000:.0f} mm block under the left wheels (x = 0.60-0.90 m)")
print("hop = share of samples where a wheel carries < 0.3 N (should be ~0); load scatter = std/mean of wheel loads (lower is calmer)")
for lab, ov in VARIANTS:
    run(lab, ov)
