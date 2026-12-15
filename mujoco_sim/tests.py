"""The four lunar test campaigns. Each writes CSV time series and a
summary.json into results/<campaign>/, which report.py turns into plots
and a report.

    obstacle  steps (full width) and blocks (left wheels only), 40-160 mm
    slope     0-35 deg, driving up, down and across
    traverse  crater + rock fields (mare and highland), A* path, several seeds
    drill     parked on 0-30 deg slopes, auger thrust ramped 0 -> 10 N (REV01 feed limit)
"""
import json
import math
import time

import numpy as np

import config as C
import rover_model as RM
import terrain as T
from sim import RoverSim, WaypointFollower


def _out(name):
    p = C.RESULTS_DIR / name
    p.mkdir(parents=True, exist_ok=True)
    return p


def _smooth(x, n):
    """Moving average along the last axis (n samples)."""
    if n <= 1 or x.shape[-1] < n:
        return x
    k = np.ones(n) / n
    return np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), -1, x)


def _summ(sim, skip=1.0):
    """Common statistics from a run log. The first `skip` seconds (start-up)
    are left out of the peaks, and wheel loads / torques are averaged over
    config.SMOOTH_S so grouser impacts on rigid ground do not count as lift-off."""
    L = sim.log
    if not L:
        return {}
    t_all = np.array([r["t"] for r in L])
    keep = t_all >= t_all[0] + skip
    if keep.sum() < 10:
        keep[:] = True
    L = [r for r, k in zip(L, keep) if k]
    arr = lambda k: np.array([r[k] for r in L])
    n = max(1, int(round(C.SMOOTH_S / C.LOG_DT)))
    taus = _smooth(np.vstack([arr(f"tau_{w.replace('wheel_', '')}") for w in RM.WHEELS]), n)
    Ns = _smooth(np.vstack([arr(f"N_{w.replace('wheel_', '')}") for w in RM.WHEELS]), n)
    moving = np.abs(arr("v_fwd")) > 0.01
    return dict(
        max_abs_pitch_deg=float(np.max(np.abs(arr("pitch")))),
        max_abs_roll_deg=float(np.max(np.abs(arr("roll")))),
        max_motor_torque_Nm=float(np.max(np.abs(taus))),
        max_torque_pct_stall=float(100 * np.max(np.abs(taus)) / C.MOTOR_STALL_TORQUE),
        mean_torque_Nm=float(np.mean(np.abs(taus))),
        max_rocker_deg=float(np.max(np.abs(arr("rocker_R")))),
        max_bogie_deg=float(np.max(np.abs(np.concatenate([arr("bogie_L"), arr("bogie_R")])))),
        min_wheel_normal_N=float(np.min(Ns)),
        mean_slip=float(np.mean(arr("slip")[moving])) if moving.any() else 0.0,
        energy_Wh=float(sim.log[-1]["energy_Wh"]),
        peak_power_W=float(np.max(_smooth(arr("power_W")[None, :], n))),
        duration_s=float(sim.log[-1]["t"]),
    )


def _snapshot(sim, path, key="pitch"):
    """Render the logged state where |key| was largest."""
    if not sim.log or not sim.qpos_hist:
        return None
    vals = np.abs([r[key] for r in sim.log])
    k = min(int(np.argmax(vals)), len(sim.qpos_hist) - 1)
    return str(path) if sim.render_state(sim.qpos_hist[k], str(path)) else None


# ================================================================ obstacles
def run_obstacles(heights=(0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16), kinds=("step", "block"),
                  friction=C.FRICTION_REGOLITH, speed=C.DRIVE_SPEED, snapshots=True, tag=""):
    out = _out("obstacle")
    rows = []
    for kind in kinds:
        for h in heights:
            sim = RoverSim(kind, height=h, x0=0.8, friction=friction)
            sim.settle(1.5)
            sim.drive(speed)
            target_rear = sim.info["clear_rear_x"]
            state = dict(best=-1e9, t_best=sim.d.time, result="timeout")

            state["zfl"] = 0.0
            state["zfr"] = 0.0
            state["yaw"] = 0.0

            def cb(s):
                if s.tipped():
                    state["result"] = "tipped"
                    return True
                _, _, _, yaw = s.frame()
                state["yaw"] = max(state["yaw"], abs(yaw))
                s.drive(speed, -0.05 * yaw)                     # heading hold (yaw in deg -> rad/s)
                if abs(yaw) > 20:
                    state["result"] = "turned away"
                    return True
                state["zfl"] = max(state["zfl"], s.wheel_pos_ground("wheel_front_left")[2])
                state["zfr"] = max(state["zfr"], s.wheel_pos_ground("wheel_front_right")[2])
                climbed_l = state["zfl"] > C.WHEEL_RADIUS + 0.5 * h
                climbed_r = state["zfr"] > C.WHEEL_RADIUS + 0.5 * h
                rear = s.wheel_pos_ground("wheel_rear_left")[0]
                if kind == "step":
                    rr = s.wheel_pos_ground("wheel_rear_right")
                    ok = climbed_l and climbed_r and rear > target_rear and rr[0] > target_rear \
                        and rr[2] > h + 0.6 * C.WHEEL_RADIUS
                else:
                    ok = climbed_l and rear > target_rear
                if ok:
                    state["result"] = "cleared"
                    return True
                x = s.d.xpos[s.base][0]
                if x > state["best"] + 0.02:
                    state["best"], state["t_best"] = x, s.d.time
                elif s.d.time - state["t_best"] > 8.0:
                    state["result"] = "stuck"
                    return True
                return False

            sim.step(40.0, cb)
            name = f"{kind}_{int(round(h * 1000))}mm{tag}"
            sim.save_csv(out / f"{name}.csv")
            row = dict(kind=kind, height_mm=round(h * 1000), friction=friction, rock_friction=C.FRICTION_ROCK, result=state["result"],
                       stuck_at_x=round(state["best"], 3), max_yaw_deg=round(state["yaw"], 1),
                       front_wheel_rise_mm=round(1000 * (max(state["zfl"], state["zfr"]) - C.WHEEL_RADIUS), 1),
                       **_summ(sim, skip=2.5))
            if snapshots and min(abs(h - 0.10), abs(h - 0.05)) < 1e-6:
                # cleared: the moment of largest body pitch; failed: where it got furthest (at the obstacle)
                row["image"] = _snapshot(sim, out / f"{name}.png", "pitch" if state["result"] == "cleared" else "x")
            rows.append(row)
            print(f"  obstacle {kind:5s} {h * 1000:4.0f} mm  mu={friction}/{C.FRICTION_ROCK}: {state['result']:11s} "
                  f"front wheel rose {row['front_wheel_rise_mm']:5.1f} mm, yaw {row['max_yaw_deg']:4.1f} deg, peak torque {row['max_motor_torque_Nm']:.2f} N.m, max pitch {row['max_abs_pitch_deg']:.1f} deg")
    return rows


# ================================================================ slopes
def run_slopes(angles=(0, 5, 10, 15, 20, 25, 30, 35), headings=("up", "down", "cross"),
               friction=C.FRICTION_REGOLITH, distance=2.5, speed=C.DRIVE_SPEED, snapshots=True, tag=""):
    out = _out("slope")
    rows = []
    for hd in headings:
        for a in angles:
            sim = RoverSim("slope", angle_deg=a, heading=hd, friction=friction)
            sim.park()
            sim.step(2.0)                                # parked hold on the slope
            p_park0 = np.array([sim.log[0]["x"], sim.log[0]["y"]]) if sim.log else np.zeros(2)
            p_park1 = np.array([sim.log[-1]["x"], sim.log[-1]["y"]]) if sim.log else np.zeros(2)
            creep = float(np.linalg.norm(p_park1 - p_park0))
            x0 = sim.log[-1]["x"] if sim.log else 0.0
            sim.log.clear()
            sim.drive(speed)
            state = dict(result="ok")

            def cb(s):
                if s.tipped(45):
                    state["result"] = "tipped"
                    return True
                if s.log and abs(s.log[-1]["x"] - x0) > distance:
                    return True
                return False

            stopped = sim.step(distance / speed * 2.5, cb)
            S = _summ(sim)
            dx = (sim.log[-1]["x"] - x0) if sim.log else 0.0
            drift = abs(sim.log[-1]["y"] - (sim.log[0]["y"] if sim.log else 0)) if sim.log else 0.0
            t_drive = S.get("duration_s", 1) - 2.0
            v_avg = dx / max(t_drive, 1e-3)
            if state["result"] == "ok":
                if hd == "down" and v_avg > 1.5 * speed:
                    state["result"] = "slid down"       # the wheels could not hold the commanded speed
                elif dx < 0.2 * distance:
                    state["result"] = "slid back" if dx < 0 else "stalled"
                elif not stopped:
                    state["result"] = "slow"
            name = f"{hd}_{a:02d}deg{tag}"
            sim.save_csv(out / f"{name}.csv")
            row = dict(heading=hd, angle_deg=a, friction=friction, result=state["result"],
                       parked_creep_mm=round(1000 * creep, 1), avg_speed_mps=round(v_avg, 4),
                       lateral_drift_m=round(drift, 3), **S)
            if snapshots and a == 30:
                row["image"] = _snapshot(sim, out / f"{name}.png", key="roll" if hd == "cross" else "pitch")
            rows.append(row)
            print(f"  slope {hd:5s} {a:2d} deg: {state['result']:9s} v={v_avg:.3f} m/s slip={S.get('mean_slip', 0):.2f} "
                  f"peak torque {S.get('max_motor_torque_Nm', 0):.2f} N.m, min wheel load {S.get('min_wheel_normal_N', 0):.2f} N")
    return rows


# ================================================================ traverse
def run_traverse(kinds=("mare", "highland"), seeds=(1, 2, 3), speed=C.DRIVE_SPEED, snapshots=True):
    out = _out("traverse")
    rows = []
    for kind in kinds:
        for seed in seeds:
            terr = T.make_terrain(kind, seed)
            path = T.plan_path(terr)
            if path is None:
                print(f"  traverse {kind} seed {seed}: no safe path found")
                rows.append(dict(kind=kind, seed=seed, result="no path"))
                continue
            sim = RoverSim("terrain", terr=terr)
            if sim.info.get("hfield_check_err", 0) > 0.02:
                print(f"  WARNING heightfield mismatch {sim.info['hfield_check_err']:.3f} m")
            sim.reset(yaw=math.atan2(path[1][1] - path[0][1], path[1][0] - path[0][0]) if len(path) > 1 else None)
            sim.settle(2.0)
            sim.log.clear()
            fol = WaypointFollower(path, v=speed)
            L = sum(math.dist(path[i], path[i + 1]) for i in range(len(path) - 1))
            state = dict(result="timeout", best_d=1e9, t_best=0.0, recoveries=0, reverse_until=-1.0)
            goal = np.array(terr.goal)

            def cb(s):
                if s.tipped(55):
                    state["result"] = "tipped"
                    return True
                t = s.d.time
                if t < state["reverse_until"]:
                    s.drive(-0.12, 0.3)
                    return False
                v, wz = fol.command(s)
                if fol.done:
                    state["result"] = "reached goal"
                    return True
                s.drive(v, wz)
                dg = float(np.linalg.norm(s.d.xpos[s.base][:2] - goal))
                if dg < state["best_d"] - 0.05:
                    state["best_d"], state["t_best"] = dg, t
                elif t - state["t_best"] > 10.0:
                    if state["recoveries"] >= 4:
                        state["result"] = "stuck"
                        return True
                    state["recoveries"] += 1
                    state["reverse_until"] = t + 3.0
                    state["t_best"] = t + 3.0
                return False

            t0 = time.time()
            sim.step(L / speed * 2.2 + 30, cb)
            S = _summ(sim)
            tr = np.array([[r["wx"], r["wy"]] for r in sim.log])
            # cross-track error to the planned path
            P = np.array(path)
            cte = [float(np.min(np.linalg.norm(P - p, axis=1))) for p in tr[::10]] if len(tr) else [0]
            name = f"{kind}_seed{seed}"
            sim.save_csv(out / f"{name}.csv")
            np.savez_compressed(out / f"{name}_terrain.npz", h=terr.h, half=terr.half, res=terr.res,
                                rocks=np.array(terr.rocks) if terr.rocks else np.zeros((0, 7)),
                                path=P, track=tr, start=terr.start, goal=terr.goal)
            row = dict(kind=kind, seed=seed, result=state["result"], path_length_m=round(L, 2),
                       driven_m=round(float(np.sum(np.linalg.norm(np.diff(tr, axis=0), axis=1))) if len(tr) > 1 else 0, 2),
                       final_dist_to_goal_m=round(float(np.linalg.norm(tr[-1] - goal)) if len(tr) else -1, 2),
                       recoveries=state["recoveries"], mean_cross_track_m=round(float(np.mean(cte)), 3),
                       n_craters=len(terr.craters), n_rocks=len(terr.rocks),
                       energy_Wh_per_m=round(S.get("energy_Wh", 0) / max(L, 1e-3), 4),
                       wall_time_s=round(time.time() - t0, 1), **S)
            if snapshots:
                row["image"] = _snapshot(sim, out / f"{name}.png", key="roll")
            rows.append(row)
            print(f"  traverse {kind:8s} seed {seed}: {state['result']:12s} {row['driven_m']} m in {S.get('duration_s', 0):.0f} s, "
                  f"max pitch {S.get('max_abs_pitch_deg', 0):.1f}, max roll {S.get('max_abs_roll_deg', 0):.1f}, "
                  f"{row['energy_Wh_per_m'] * 1000:.1f} mWh/m")
    return rows


# ================================================================ drilling
def run_drill(angles=(0, 5, 10, 15, 20, 25, 30), headings=("up", "down", "cross"),
              thrust_max=C.DRILL_THRUST_MAX, ramp_s=12.0, torque=C.DRILL_TORQUE_STALL, snapshots=True):
    """Parked rover, auger thrust ramped linearly to thrust_max. The soil pushes
    the auger (and the rover) up along the chassis Z axis at the drill axis;
    the auger's reaction torque acts about the same axis."""
    out = _out("drill")
    rows = []
    for hd in headings:
        for a in angles:
            sim = RoverSim("slope", angle_deg=a, heading=hd)
            sim.park()
            sim.step(2.0)
            p0 = sim.d.xpos[sim.base].copy()
            t0 = sim.d.time
            state = dict(F=0.0, lift_F=None, slide_F=None, tip_F=None, lift_wheel=None, hist=[])

            def force(s):
                t = s.d.time - t0
                F = thrust_max * min(1.0, max(0.0, t / ramp_s))
                state["F"] = F
                Rb = s.d.xmat[s.base].reshape(3, 3)
                z = Rb[:, 2]
                return F * z, (torque * min(1.0, F / max(thrust_max, 1e-6))) * z, s.d.site_xpos[s.drill_site]

            sim.ext_force = force

            def cb(s):
                F = state["F"]
                fn, _ = s.wheel_contact_forces()
                state["hist"].append(fn)
                state["hist"][:] = state["hist"][-20:]                 # 0.2 s at 100 Hz
                fn = np.mean(state["hist"], axis=0)
                if state["lift_F"] is None and np.min(fn) < 0.05 and F > 0.1 and len(state["hist"]) == 20:
                    state["lift_F"] = F
                    state["lift_wheel"] = RM.WHEELS[int(np.argmin(fn))].replace("wheel_", "")
                disp = s.d.xpos[s.base] - p0
                horiz = disp - (disp @ s.R_ground[:, 2]) * s.R_ground[:, 2]
                if state["slide_F"] is None and np.linalg.norm(horiz) > 0.005:
                    state["slide_F"] = F
                if state["tip_F"] is None and s.tipped(30):
                    state["tip_F"] = F
                    return True
                return False

            sim.step(ramp_s + 3.0, cb)
            S = _summ(sim, skip=2.0)
            name = f"{hd}_{a:02d}deg"
            sim.save_csv(out / f"{name}.csv")
            lunar_weight = sim.total_mass * C.G_MOON
            row = dict(heading=hd, angle_deg=a, thrust_max_N=thrust_max,
                       first_wheel_lift_N=state["lift_F"], lifting_wheel=state["lift_wheel"],
                       slide_5mm_N=state["slide_F"], tip_N=state["tip_F"],
                       rover_lunar_weight_N=round(lunar_weight, 2),
                       safe_thrust_N=round(min(v for v in (state["lift_F"], state["slide_F"], state["tip_F"], thrust_max)
                                               if v is not None), 2),
                       **S)
            if snapshots and a == 0 and hd == "up":
                row["image"] = _snapshot(sim, out / f"{name}.png", key="pitch")
            rows.append(row)
            print(f"  drill {hd:5s} {a:2d} deg: first wheel lift at {state['lift_F']} N, slide at {state['slide_F']} N "
                  f"-> safe thrust {row['safe_thrust_N']} N (rover weighs {lunar_weight:.1f} N on the Moon)")
    return rows


def save(name, rows, meta=None):
    out = _out(name)
    with open(out / "summary.json", "w") as fh:
        json.dump(dict(meta=meta or {}, rows=rows), fh, indent=1, default=float)
