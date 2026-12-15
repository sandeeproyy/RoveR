#!/usr/bin/env python3
"""Run this first on a new machine. Checks that the REV01 model builds, that
base_link is a real free-floating body with all 16 link masses preserved from
the URDF, that visuals are separate from colliders and rover self-collision is
off, that mass/CoG match the CAD, that the rover settles on all six wheels
with the hand-calculated wheel loads, that the differential works, and that
the crater heightfield is the right way round. Prints PASS/FAIL."""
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
    links, joints = RM.parse_urdf()
    m_cad = sum(L["mass"] for L in links.values())
    check("CAD mass (URDF = Fusion REV01 export)", abs(m_cad - 22.883) < 0.05,
          f"{m_cad:.3f} kg + payloads {M - m_cad:.2f} kg = {M:.3f} kg")
    print(f"       CoG = ({1000 * cog[0]:.1f}, {1000 * cog[1]:.1f}, {1000 * cog[2]:.1f}) mm")

    from sim import RoverSim
    t0 = time.time()
    sim = RoverSim("flat")
    meshes = "with CAD meshes" if "mesh=" in sim.info["xml"] else "simple shapes (mesh load failed)"
    check("model compiles", True,
          f"{time.time() - t0:.1f} s, {meshes}, {sim.m.ngeom} geoms, {sim.m.nv} dof")
    check("MuJoCo total mass = hand sum", abs(sim.total_mass - M) < 0.02, f"{sim.total_mass:.3f} kg")

    # REV01 model structure: free-floating base_link, 16 link masses, 2 mimic constraints,
    # visual-only geoms separated from colliders.
    body_ids = [mujoco.mj_name2id(sim.m, mujoco.mjtObj.mjOBJ_BODY, ln) for ln in links]
    mass_err = max(abs(sim.m.body_mass[b] - links[ln]["mass"]) for ln, b in zip(links, body_ids))
    inertia_err = 0.0
    for ln, b in zip(links, body_ids):
        ixx, iyy, izz, ixy, ixz, iyz = links[ln]["inertia"]
        Iu = np.array([[ixx, ixy, ixz], [ixy, iyy, iyz], [ixz, iyz, izz]])
        R = np.zeros(9)
        mujoco.mju_quat2Mat(R, sim.m.body_iquat[b])
        R = R.reshape(3, 3)
        Im = R @ np.diag(sim.m.body_inertia[b]) @ R.T
        inertia_err = max(inertia_err, float(np.max(np.abs(Im - Iu))))
    free_base = (sim.m.body_dofnum[sim.base] == 6 and sim.base == body_ids[0]
                 and all(b > 0 for b in body_ids))
    check("16 link bodies, free base_link, URDF masses and inertias preserved",
          free_base and all(b > 0 for b in body_ids) and mass_err < 1e-4 and inertia_err < 1e-4
          and sim.m.neq == 2,
          f"freejoint dof {sim.m.body_dofnum[sim.base]}, max mass error {mass_err:.2g} kg, "
          f"max inertia error {inertia_err:.2g} kg m^2, mimic equalities {sim.m.neq}")
    vis = sim.m.geom_group == 1
    col = (sim.m.geom_contype != 0) | (sim.m.geom_conaffinity != 0)
    check("visuals separated from colliders (visual geoms non-colliding)",
          bool(np.all(sim.m.geom_contype[vis] == 0) and np.all(sim.m.geom_conaffinity[vis] == 0)
               and not np.any(vis & col)),
          f"{int(vis.sum())} visual geoms, {int(col.sum())} colliders")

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
    # world-only contacts = no rover self-collision noise
    n_self = 0
    for k in range(sim.d.ncon):
        c = sim.d.contact[k]
        g1, g2 = int(c.geom1), int(c.geom2)
        if sim.m.geom_bodyid[g1] != 0 and sim.m.geom_bodyid[g2] != 0:
            n_self += 1
    check("no rover self-collisions", n_self == 0, f"{n_self} rover-rover contacts")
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

    # differential: lift the front-left wheel with a vertical force (12 N, more than its 8.2 N load)
    # and check the rockers mirror
    sim = RoverSim("flat")
    sim.settle(1.0)
    i = RM.WHEELS.index("wheel_front_left")
    sim.d.xfrc_applied[sim.wheel_body[i]] = [0, 0, 12.0, 0, 0, 0]   # > its 8.2 N lunar load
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

    print("\nALL CHECKS PASSED" if ok_all else "\nSOME CHECKS FAILED - see above")
    sys.exit(0 if ok_all else 2)


if __name__ == "__main__":
    main()
