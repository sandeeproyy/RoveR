#!/usr/bin/env python3
"""Drive the rover yourself in the MuJoCo viewer.

    python3 drive.py                          # crater field (mare)
    python3 drive.py --scene terrain --kind highland --seed 3
    python3 drive.py --scene step --height 0.10
    python3 drive.py --scene slope --angle 30 --heading cross
    python3 drive.py --scene terrain --auto   # follow the A* path by itself

Keys (click the 3D view first):
    Up / Down      faster / slower (forward and reverse)
    Left / Right   turn
    Space          stop          B  park (brakes on)      R  reset
MuJoCo's own keys still work (Tab: panels, F1: help, double-click: select,
Ctrl+right-drag: push the rover).  Telemetry prints in the terminal.
"""
import argparse
import math
import time

import numpy as np
import mujoco
import mujoco.viewer

import config as C
import terrain as T
from sim import RoverSim, WaypointFollower

KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_SPACE = 265, 264, 263, 262, 32


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scene", default="terrain", choices=["flat", "step", "block", "slope", "terrain"])
    ap.add_argument("--kind", default="mare", choices=list(T.PRESETS))
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--height", type=float, default=0.10)
    ap.add_argument("--angle", type=float, default=20)
    ap.add_argument("--heading", default="up", choices=["up", "down", "cross"])
    ap.add_argument("--friction", type=float, default=C.FRICTION_REGOLITH)
    ap.add_argument("--auto", action="store_true", help="terrain: follow the planned path")
    a = ap.parse_args()

    kw = dict(friction=a.friction)
    fol = None
    if a.scene == "terrain":
        terr = T.make_terrain(a.kind, a.seed)
        kw["terr"] = terr
        if a.auto:
            path = T.plan_path(terr)
            fol = WaypointFollower(path, v=0.2) if path else None
            print("planned path:", "none found" if path is None else f"{len(path)} waypoints")
    elif a.scene in ("step", "block"):
        kw["height"] = a.height
    elif a.scene == "slope":
        kw.update(angle_deg=a.angle, heading=a.heading)

    sim = RoverSim(a.scene, **kw)
    if fol and len(fol.wp) > 1:
        sim.reset(yaw=math.atan2(fol.wp[1][1] - fol.wp[0][1], fol.wp[1][0] - fol.wp[0][0]))
    cmd = dict(v=0.0, wz=0.0, park=False, reset=False)

    def on_key(k):
        if k == KEY_UP:
            cmd["v"] = min(cmd["v"] + 0.05, 0.30)
        elif k == KEY_DOWN:
            cmd["v"] = max(cmd["v"] - 0.05, -0.30)
        elif k == KEY_LEFT:
            cmd["wz"] = min(cmd["wz"] + 0.2, 0.8)
        elif k == KEY_RIGHT:
            cmd["wz"] = max(cmd["wz"] - 0.2, -0.8)
        elif k == KEY_SPACE:
            cmd.update(v=0.0, wz=0.0)
        elif k == ord("B"):
            cmd["park"] = True
        elif k == ord("R"):
            cmd["reset"] = True
        cmd["park"] = cmd["park"] if k == ord("B") else False

    with mujoco.viewer.launch_passive(sim.m, sim.d, key_callback=on_key) as v:
        v.cam.type = mujoco.mjtCamera.mjCAMERA_TRACKING
        v.cam.trackbodyid = sim.base
        v.cam.distance, v.cam.elevation, v.cam.azimuth = 2.2, -20, 135
        last_print = 0.0
        while v.is_running():
            t0 = time.time()
            if cmd["reset"]:
                sim.reset()
                cmd.update(v=0.0, wz=0.0, reset=False)
            if fol is not None and not fol.done:
                vv, wz = fol.command(sim)
                sim.drive(vv, wz)
            elif cmd["park"]:
                if not sim.parked:
                    sim.park()
            else:
                sim.drive(cmd["v"], cmd["wz"])
            sim.step(1 / 60)
            v.sync()
            if sim.d.time - last_print > 0.5 and sim.log:
                r = sim.log[-1]
                fn = [r[k] for k in r if k.startswith("N_")]
                print(f"t={r['t']:6.1f}s v={r['v_fwd']:+.2f} m/s pitch={r['pitch']:+5.1f} roll={r['roll']:+5.1f} "
                      f"rocker={r['rocker_R']:+5.1f} slip={r['slip']:+.2f} P={r['power_W']:5.1f} W "
                      f"min wheel load={min(fn):.1f} N", end="\r")
                last_print = sim.d.time
            dt = 1 / 60 - (time.time() - t0)
            if dt > 0:
                time.sleep(dt)
            sim.log[:] = sim.log[-200:]
            sim.qpos_hist[:] = sim.qpos_hist[-2:]


if __name__ == "__main__":
    main()
