#!/usr/bin/env python3
"""Run this first on a new machine. Checks that the model builds, that its
mass and CoG match the design numbers, that the rover settles on all six
wheels with the hand-calculated wheel loads, that the differential works,
and that the crater heightfield is the right way round. Prints PASS/FAIL."""
import sys
import time

import numpy as np

import config as C
import rover_model as RM

ok_all = True


def check(name, ok, detail=""):
    global ok_all
    ok_all &= bool(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}  {detail}")


def main():
    try:
        import mujoco
    except ImportError:
        print("MuJoCo is not installed:  pip install -r requirements.txt")
        sys.exit(1)
    print(f"MuJoCo {mujoco.__version__}, meshes in {C.MESH_DIR}")
    check("mesh folder found", C.MESH_DIR.exists(), str(C.MESH_DIR))

    M, cog, _ = RM.total_mass_and_cog()
    links, _ = RM.parse_urdf()
    m_cad = sum(L["mass"] for L in links.values())
    check("CAD mass (URDF = Fusion export)", abs(m_cad - 16.61) < 0.05, f"{m_cad:.2f} kg + payloads {M - m_cad:.2f} kg = {M:.2f} kg")
    print(f"       CoG = ({1000 * cog[0]:.1f}, {1000 * cog[1]:.1f}, {1000 * cog[2]:.1f}) mm")

    from sim import RoverSim
    t0 = time.time()
    sim = RoverSim("flat")
    meshes = "with CAD meshes" if "mesh=" in sim.info["xml"] else "simple shapes (mesh load failed)"
    check("model compiles", True, f"{time.time() - t0:.1f} s, {meshes}, {sim.m.ngeom} geoms, {sim.m.nv} dof")
    check("MuJoCo total mass = hand sum", abs(sim.total_mass - M) < 0.02, f"{sim.total_mass:.2f} kg")

    sim.settle(3.0)
    fn, _ = sim.wheel_contact_forces()
    W = sim.total_mass * C.G_MOON
    check("all six wheels on the ground", np.all(fn > 0.3), np.array2string(fn, precision=2))
    check("wheel loads add up to lunar weight", abs(fn.sum() - W) / W < 0.03, f"{fn.sum():.2f} N vs {W:.2f} N")
    hand = RM.hand_wheel_loads()                                       # front, mid, rear per wheel
    sim_side = (fn[:3] + fn[3:]) / 2
    err = np.max(np.abs(sim_side - hand) / hand)
    check("wheel loads vs hand calculation (+/-25 %)", err < 0.25,
          f"sim F/M/R {np.array2string(sim_side, precision=2)} N, hand {np.array2string(hand, precision=2)} N")
    _, roll, pitch, _ = sim.frame()
    check("settles level", abs(roll) < 1.5 and abs(pitch) < 2.0, f"roll {roll:.2f} deg, pitch {pitch:.2f} deg")

    t0 = time.time()
    sim.drive(C.DRIVE_SPEED)
    sim.log.clear()
    sim.step(4.0)
    rate = 4.0 / C.TIMESTEP / (time.time() - t0)
    v = np.mean([r["v_fwd"] for r in sim.log[-50:]])
    check("drives straight at the commanded speed", abs(v - C.DRIVE_SPEED) < 0.03 and abs(sim.log[-1]["y"]) < 0.05,
          f"{v:.3f} m/s, drift {sim.log[-1]['y']:.3f} m")
    print(f"       speed: {rate:.0f} steps/s ({rate * C.TIMESTEP:.1f}x real time)")

    # differential: lift the front-left wheel with a vertical force (10 N, more than its 7 N load) and check the rockers mirror
    sim = RoverSim("flat")
    sim.settle(1.0)
    i = RM.WHEELS.index("wheel_front_left")
    sim.d.xfrc_applied[sim.wheel_body[i]] = [0, 0, 10.0, 0, 0, 0]   # > its 7 N lunar load
    sim.log.clear()
    sim.step(2.0)
    sim.d.xfrc_applied[:] = 0
    rl = np.array([r["rocker_L"] for r in sim.log])
    rr = np.array([r["rocker_R"] for r in sim.log])
    check("differential: left rocker = -right rocker", np.max(np.abs(rl + rr)) < 0.3 and np.max(np.abs(rl)) > 1.0,
          f"front-left wheel lifted {1000 * (sim.wheel_pos_ground('wheel_front_left')[2] - C.WHEEL_RADIUS):.0f} mm, "
          f"rocker {np.max(np.abs(rl)):.2f} deg, mismatch {np.max(np.abs(rl + rr)):.3f} deg")

    sim = RoverSim("terrain", kind="mare", seed=1)
    e = sim.info.get("hfield_check_err", 1)
    check("crater heightfield matches generator", e < 0.01,
          f"error {1000 * e:.1f} mm" + (" (rows flipped automatically)" if sim.info.get("hfield_flipped") else ""))
    sim.settle(2.0)
    fn, _ = sim.wheel_contact_forces()
    check("spawns on the terrain without falling through", np.sum(fn > 0.2) >= 5 and sim.d.xpos[sim.base][2] > sim.info["spawn"][2] - 0.05,
          f"{np.sum(fn > 0.2)} wheels in contact")

    print("\nALL CHECKS PASSED" if ok_all else "\nSOME CHECKS FAILED - see above (send the output to Claude)")
    sys.exit(0 if ok_all else 2)


if __name__ == "__main__":
    main()
