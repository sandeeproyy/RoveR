#!/usr/bin/env python3
"""Diagnostic: drive at a 60 mm block under the left wheels and print what
the front-left wheel and the rockers do every 0.5 s."""
import sys

import config as C
from sim import RoverSim

h = float(sys.argv[1]) if len(sys.argv) > 1 else 0.06
sim = RoverSim("block", height=h, x0=0.6)
sim.settle(1.0)
sim.drive(C.DRIVE_SPEED)
print(f"block {h * 1000:.0f} mm at x = 0.60-0.90 m, left side")
print("   t    base_x  FL_x   FL_z   rockerL rockerR  pitch  roll   tau_FL  N_FL   v_fwd")
for k in range(24):
    sim.step(0.5)
    r = sim.log[-1]
    print(f"{r['t']:5.1f}  {r['x']:6.3f} {r['x_front_left']:6.3f} {r['z_front_left']:6.3f}  "
          f"{r['rocker_L']:+6.2f}  {r['rocker_R']:+6.2f}  {r['pitch']:+5.1f} {r['roll']:+5.1f}  "
          f"{r['tau_front_left']:+5.2f}  {r['N_front_left']:5.2f}  {r['v_fwd']:+.3f}")
