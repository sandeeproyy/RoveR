#!/usr/bin/env python3
"""Diagnostic: drive at a block under the left wheels and show whether the
front-left wheel climbs it. Runs four variants so we can see which contact
setting is responsible if it does not.

    python3 diag_block.py            # 60 mm block
    python3 diag_block.py 0.04       # other height (m)
"""
import math
import sys

import numpy as np
import mujoco

import config as C
import worlds as W
from sim import RoverSim, _contact_geom_pairs

h = float(sys.argv[1]) if len(sys.argv) > 1 else 0.06


def contacts_of_front_left(sim):
    m, d = sim.m, sim.d
    wb = sim.wheel_body[0]                     # wheel_front_left
    out = []
    pairs = _contact_geom_pairs(d)
    f6 = np.zeros(6)
    for i in range(len(pairs)):
        g1, g2 = int(pairs[i, 0]), int(pairs[i, 1])
        if wb not in (m.geom_bodyid[g1], m.geom_bodyid[g2]):
            continue
        other = g2 if m.geom_bodyid[g1] == wb else g1
        name = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, other) or f"geom{other}"
        mujoco.mj_contactForce(m, d, i, f6)
        fr = np.asarray(d.contact.frame[i]).reshape(3, 3)
        F = fr.T @ f6[:3]                       # world frame force on geom1
        out.append((name, fr[0], F))
    return out


def run(label, noslip, grousers):
    C.NOSLIP_ITERATIONS = noslip
    C.USE_GROUSERS = grousers
    sim = RoverSim("block", height=h, x0=0.6)
    sim.settle(1.0)
    sim.drive(C.DRIVE_SPEED)
    zmax, ymax, printed = 0.0, 0.0, False
    for k in range(30):                                 # 15 s
        sim.step(0.5)
        r = sim.log[-1]
        zmax = max(zmax, r["z_front_left"])
        ymax = max(ymax, abs(r["yaw"]))
        if not printed and r["x_front_left"] > 0.53 and sim.d.time > 3.5:
            printed = True
            print(f"   at t={r['t']:.1f}s  w_FL={r['w_front_left']:.2f} rad/s  tau_FL={r['tau_front_left']:.2f} N.m")
            for name, n, F in contacts_of_front_left(sim):
                print(f"     contact with {name:10s} normal ({n[0]:+.2f},{n[1]:+.2f},{n[2]:+.2f})  "
                      f"force on wheel ({F[0]:+6.1f},{F[1]:+6.1f},{F[2]:+6.1f}) N")
    climbed = zmax > C.WHEEL_RADIUS + 0.5 * h
    print(f"{label:34s} front-left wheel max height {zmax * 1000:5.1f} mm (needs > {1000 * (C.WHEEL_RADIUS + 0.5 * h):.0f}), "
          f"max yaw {ymax:4.1f} deg -> {'CLIMBED' if climbed else 'did NOT climb'}")


print(f"block {h * 1000:.0f} mm under the left wheels, x = 0.60-0.90 m")
run("1 current (no-slip on, grousers)", 5, True)
run("2 no-slip off, grousers", 0, True)
run("3 no-slip on, smooth wheels", 5, False)
run("4 no-slip off, smooth wheels", 0, False)
