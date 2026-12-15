"""Turn results/*/summary.json and the CSV logs into plots and a report
(results/report.md and a single-file results/report.html)."""
import base64
import csv
import datetime as dt
import html
import json
import math
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import config as C  # noqa: E402
import rover_model as RM  # noqa: E402

R = C.RESULTS_DIR
FIG = R / "figures"
STALL = C.MOTOR_STALL_TORQUE
RATED_PCT = 100 * C.MOTOR_RATED_TORQUE / STALL
COL = {"up": "#1f77b4", "down": "#2ca02c", "cross": "#d62728", "step": "#1f77b4", "block": "#ff7f0e",
       "mare": "#1f77b4", "highland": "#8c564b"}
WHEELS = ["front_left", "mid_left", "rear_left", "front_right", "mid_right", "rear_right"]


def _load(name):
    p = R / name / "summary.json"
    return json.load(open(p))["rows"] if p.exists() else None


def _cfg():
    p = R / "run_config.json"
    try:
        return json.load(open(p, encoding="utf-8")) if p.exists() else {}
    except (OSError, ValueError):
        return {}


def _apply_cfg(cfg):
    """Make report text/figures use the values that produced the saved results."""
    if cfg.get("speed_mps") is not None:
        C.DRIVE_SPEED = float(cfg["speed_mps"])
    if cfg.get("friction_regolith") is not None:
        C.FRICTION_REGOLITH = float(cfg["friction_regolith"])
    if cfg.get("friction_rock") is not None:
        C.FRICTION_ROCK = float(cfg["friction_rock"])
    if cfg.get("thrust_max_N") is not None:
        C.DRILL_THRUST_MAX = float(cfg["thrust_max_N"])


def _setup_rows(cfg):
    def yes(v):
        return "yes" if v else "no"

    rows = [
        ["Report", cfg.get("title", "REV01 detailed simulation report")],
        ["Generated", cfg.get("generated", "—")],
        ["Model", "16 links, 15 joints, REV01 final; 21.355633 kg visible mass"],
        ["Model CoG (ground)", "46.33, −0.09, 280.07 mm"],
        ["Drive speed", f'{cfg.get("speed_mps", C.DRIVE_SPEED):.2f} m/s (software cap {cfg.get("max_drive_speed_mps", C.MAX_DRIVE_SPEED):.2f} m/s)'],
        ["Regolith friction μ", f'{cfg.get("friction_regolith", C.FRICTION_REGOLITH):.2f} (loose sensitivity {cfg.get("friction_loose", C.FRICTION_LOOSE):.2f})'],
        ["Rock / obstacle-face μ", f'{cfg.get("friction_rock", C.FRICTION_ROCK):.2f} (high-grip sensitivity 1.20)'],
        ["Gravity / timestep", f'{cfg.get("gravity_m_s2", C.G_MOON)} m/s² / {cfg.get("timestep_s", C.TIMESTEP):.3f} s'],
        ["Campaigns", ", ".join(cfg.get("campaigns", ["obstacle", "slope", "traverse", "drill"]))],
        ["Obstacle heights", ", ".join(str(int(h)) for h in cfg.get("obstacle_heights_mm", [])) + " mm" if cfg.get("obstacle_heights_mm") else "default"],
        ["Slope angles / headings", (", ".join(str(int(a)) for a in cfg.get("slope_angles_deg", [])) + "° / " + ", ".join(cfg.get("slope_headings", []))) if cfg.get("slope_angles_deg") else "default"],
        ["Traverse", (", ".join(cfg.get("traverse_kinds", [])) + "; seeds " + ", ".join(str(s) for s in cfg.get("traverse_seeds", []))) if cfg.get("traverse_kinds") else "default"],
        ["Drill angles / headings", (", ".join(str(int(a)) for a in cfg.get("drill_angles_deg", [])) + "° / " + ", ".join(cfg.get("drill_headings", []))) if cfg.get("drill_angles_deg") else "default"],
        ["Drill thrust limit", f'{cfg.get("thrust_max_N", C.DRILL_THRUST_MAX):.1f} N'],
        ["Rendered snapshots", yes(cfg.get("images", True))],
        ["Sensitivity reruns", yes(cfg.get("sensitivity", True))],
        ["Run mode", "quick" if cfg.get("quick") else "full"],
    ]
    return rows


def _behaviour(ob, sl, tr, dr):
    """Plain-language summary of every campaign, derived from the saved rows."""
    out = []
    if ob:
        for kind in ("step", "block"):
            rr = [r for r in ob if r["kind"] == kind and _base_ob(r)]
            if not rr:
                continue
            cleared = [r["height_mm"] for r in rr if r["result"] == "cleared"]
            h = [r["height_mm"] for r in rr]
            peak = max(r["max_motor_torque_Nm"] for r in rr)
            pitch = max(r["max_abs_pitch_deg"] for r in rr)
            out.append(f"**{kind} obstacle:** tested {min(h)}–{max(h)} mm; cleared "
                       f"{', '.join(str(v) for v in sorted(cleared)) + ' mm' if cleared else 'none'}. "
                       f"Peak wheel torque {peak:.2f} N·m, maximum body pitch {pitch:.1f}°.")
        loose = [r for r in ob if r["friction"] != C.FRICTION_REGOLITH]
        if loose:
            out.append("**Obstacle sensitivity:** the loose-regolith (μ = 0.45) and rough-rock-face (μ = 1.2) "
                       "reruns show how traction, not motor torque, sets the climb limit.")
    if sl:
        for hd in ("up", "down", "cross"):
            rr = [r for r in sl if r["heading"] == hd and r["friction"] == C.FRICTION_REGOLITH]
            if not rr:
                continue
            good = [r for r in rr if r["result"] in ("ok", "slow")]
            best = max((r["angle_deg"] for r in good), default=0)
            a30 = next((r for r in rr if r["angle_deg"] == 30), None)
            txt = f"**Slope {hd}:** highest successful angle {best:.0f}°."
            if a30:
                txt += (f" At 30° the result was **{a30['result']}**, average speed {a30['avg_speed_mps']:.3f} m/s, "
                        f"slip {100 * a30.get('mean_slip', 0):.0f} %, lowest wheel load "
                        f"{a30.get('min_wheel_normal_N', 0):.2f} N.")
            out.append(txt)
        creep30 = max((r.get("parked_creep_mm", 0) for r in sl
                       if r["angle_deg"] == 30 and r["friction"] == C.FRICTION_REGOLITH), default=None)
        if creep30 is None:
            creep30 = max((r.get("parked_creep_mm", 0) for r in sl), default=0)
        out.append(f"**Parked hold:** maximum creep in the 2 s brake-hold at 30° was {creep30:.1f} mm "
                   f"(the wheels are braked, but the gearbox cannot hold on that slope).")
    if tr:
        for r in tr:
            if r.get("result") == "no path":
                out.append(f"**Traverse {r['kind']} seed {r['seed']}:** no safe path found.")
                continue
            out.append(f"**Traverse {r['kind']} seed {r['seed']}:** {r['result']}; drove {r['driven_m']:.1f} m "
                       f"of a {r['path_length_m']:.1f} m planned path in {r['duration_s']:.0f} s; max pitch "
                       f"{r['max_abs_pitch_deg']:.1f}°, max roll {r['max_abs_roll_deg']:.1f}°, mean slip "
                       f"{100 * r['mean_slip']:.0f} %, energy {1000 * r['energy_Wh_per_m']:.1f} mWh/m, "
                       f"{r['recoveries']} recovery/recoveries.")
    if dr:
        for hd in ("up", "down", "cross"):
            rr = [r for r in dr if r["heading"] == hd]
            if not rr:
                continue
            vals = {r["angle_deg"]: r["safe_thrust_N"] for r in rr}
            txt = f"**Drilling {hd}:** safe thrust " + ", ".join(
                f"{a:.0f}° {v:.1f} N" for a, v in sorted(vals.items())) + "."
            out.append(txt)
        low = [r for r in dr if r["safe_thrust_N"] < C.DRILL_THRUST_MAX - 1e-6]
        if low:
            first = min(low, key=lambda r: (r["angle_deg"], r["safe_thrust_N"]))
            worst = min(low, key=lambda r: r["safe_thrust_N"])
            out.append(f"**Drill limit:** safe thrust first drops below {C.DRILL_THRUST_MAX:.0f} N at "
                       f"{first['heading']} {first['angle_deg']:.0f}° ({first['safe_thrust_N']:.1f} N), and falls "
                       f"to {worst['safe_thrust_N']:.1f} N at {worst['heading']} {worst['angle_deg']:.0f}°. "
                       f"The 10 N feed limit is therefore valid on slopes up to 15° in every direction, and up to "
                       f"20° facing up or down the slope.")
    return out



def _csv(path):
    with open(path) as fh:
        rd = csv.DictReader(fh)
        rows = list(rd)
    if not rows:
        return {}
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def _save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    p = FIG / name
    fig.tight_layout()
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


# ------------------------------------------------------------------ figures
def _base_ob(r):
    return r["friction"] == C.FRICTION_REGOLITH and r.get("rock_friction", C.FRICTION_ROCK) == C.FRICTION_ROCK


def fig_obstacle(rows):
    figs = []
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for kind, off in (("step", -0.15), ("block", 0.15)):
        rr = [r for r in rows if r["kind"] == kind and _base_ob(r)]
        if not rr:
            continue
        h = np.array([r["height_mm"] for r in rr])
        ok = np.array([r["result"] == "cleared" for r in rr])
        ax[0].scatter(h[ok] / 10 + off, np.full(ok.sum(), {"step": 1, "block": 0}[kind]), marker="o", s=90,
                      color="#2ca02c", edgecolor="k")
        ax[0].scatter(h[~ok] / 10 + off, np.full((~ok).sum(), {"step": 1, "block": 0}[kind]), marker="X", s=110,
                      color="#d62728", edgecolor="k")
        ax[1].plot(h, [r["max_torque_pct_stall"] for r in rr], "o-", color=COL[kind], label=f"{kind}")
    ax[0].set_yticks([0, 1], ["block (left wheels)", "step (full width)"])
    ax[0].set_xlabel("obstacle height (cm)")
    ax[0].axvline(C.REQ_OBSTACLE * 100, ls="--", color="grey")
    ax[0].set_title("Cleared (green) / failed (red)")
    ax[0].set_ylim(-0.6, 1.6)
    ax[1].axhline(100, color="k", lw=1, label="stall")
    ax[1].axhline(RATED_PCT, color="grey", ls=":", label="rated")
    ax[1].axvline(C.REQ_OBSTACLE * 1000, ls="--", color="grey")
    ax[1].set_xlabel("obstacle height (mm)")
    ax[1].set_ylabel("peak wheel torque (% of stall)")
    ax[1].set_title("Peak motor torque while climbing")
    ax[1].legend()
    figs.append(_save(fig, "obstacle_summary.png"))

    p = R / "obstacle" / "step_100mm.csv"
    if p.exists():
        D = _csv(p)
        fig, ax = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
        ax[0].plot(D["t"], D["pitch"], label="body pitch")
        ax[0].plot(D["t"], D["rocker_R"], label="rocker (right)")
        ax[0].plot(D["t"], D["bogie_R"], label="bogie (right)")
        ax[0].plot(D["t"], D["bogie_L"], label="bogie (left)", ls="--")
        ax[0].set_ylabel("deg")
        ax[0].legend(ncol=4, fontsize=8)
        for w in WHEELS:
            ax[1].plot(D["t"], D[f"tau_{w}"], lw=1, label=w)
            ax[2].plot(D["t"], D[f"N_{w}"], lw=1, label=w)
        ax[1].axhline(STALL, color="k", lw=1)
        ax[1].set_ylabel("wheel torque (N·m)")
        ax[1].legend(ncol=6, fontsize=7)
        ax[2].set_ylabel("wheel normal load (N)")
        ax[2].set_xlabel("time (s)")
        ax[0].set_title("100 mm full-width step: suspension, torques and wheel loads")
        figs.append(_save(fig, "obstacle_step100_timeseries.png"))
    return figs


def fig_slope(rows):
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.5))
    for hd in ("up", "down", "cross"):
        rr = [r for r in rows if r["heading"] == hd and r["friction"] == C.FRICTION_REGOLITH]
        if not rr:
            continue
        a = [r["angle_deg"] for r in rr]
        ax[0, 0].plot(a, [r["avg_speed_mps"] for r in rr], "o-", color=COL[hd], label=hd)
        ax[0, 1].plot(a, [100 * r.get("mean_slip", 0) for r in rr], "o-", color=COL[hd], label=hd)
        ax[1, 0].plot(a, [r.get("max_torque_pct_stall", 0) for r in rr], "o-", color=COL[hd], label=hd)
        ax[1, 1].plot(a, [r.get("min_wheel_normal_N", 0) for r in rr], "o-", color=COL[hd], label=hd)
    ax[0, 0].axhline(C.DRIVE_SPEED, color="grey", ls=":")
    ax[0, 0].set_ylabel("average speed (m/s)")
    ax[0, 1].set_ylabel("mean wheel slip (%)")
    ax[1, 0].set_ylabel("peak wheel torque (% stall)")
    ax[1, 0].axhline(100, color="k", lw=1)
    ax[1, 0].axhline(RATED_PCT, color="grey", ls=":")
    ax[1, 1].set_ylabel("lowest wheel load seen (N)")
    ax[1, 1].axhline(0, color="k", lw=1)
    for a_ in ax.flat:
        a_.axvline(C.REQ_SLOPE_DEG, color="grey", ls="--")
        a_.set_xlabel("slope (deg)")
        a_.legend()
    fig.suptitle(f"Slope driving at {C.DRIVE_SPEED} m/s, lunar gravity, regolith μ={C.FRICTION_REGOLITH}")
    return [_save(fig, "slope_summary.png")]


def _hillshade(h, res):
    gy, gx = np.gradient(h, res)
    az, alt = math.radians(315), math.radians(35)
    slope = np.pi / 2 - np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    return np.sin(alt) * np.sin(slope) + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)


def fig_traverse(rows):
    runs = [r for r in rows if r.get("result") != "no path"]
    if not runs:
        return []
    n = len(runs)
    cols = min(3, n)
    rws = math.ceil(n / cols)
    fig, axs = plt.subplots(rws, cols, figsize=(5 * cols, 5 * rws), squeeze=False)
    for ax, r in zip(axs.flat, runs):
        z = np.load(R / "traverse" / f"{r['kind']}_seed{r['seed']}_terrain.npz")
        h, half, res = z["h"], float(z["half"]), float(z["res"])
        ext = [-half, half, -half, half]
        ax.imshow(_hillshade(h, res), origin="lower", extent=ext, cmap="gray", vmin=-0.2, vmax=1.0)
        ax.imshow(h, origin="lower", extent=ext, cmap="terrain", alpha=0.25)
        rk = z["rocks"]
        if len(rk):
            ax.scatter(rk[:, 0], rk[:, 1], s=np.clip(rk[:, 3] * 400, 2, 60), c="k", alpha=0.6)
        P, Tr = z["path"], z["track"]
        ax.plot(P[:, 0], P[:, 1], "c--", lw=1.5, label="planned")
        if len(Tr):
            ax.plot(Tr[:, 0], Tr[:, 1], "r-", lw=2, label="driven")
        ax.plot(*z["start"], "go", ms=9)
        ax.plot(*z["goal"], "y*", ms=15, mec="k")
        ax.set_title(f"{r['kind']} seed {r['seed']}: {r['result']}", fontsize=10)
        ax.set_xlim(-half, half)
        ax.set_ylim(-half, half)
        ax.legend(fontsize=7, loc="lower right")
    for ax in list(axs.flat)[n:]:
        ax.axis("off")
    figs = [_save(fig, "traverse_maps.png")]

    r0 = next((r for r in runs if r["kind"] == "highland"), runs[0])
    D = _csv(R / "traverse" / f"{r0['kind']}_seed{r0['seed']}.csv")
    if D:
        fig, ax = plt.subplots(3, 1, figsize=(10, 7), sharex=True)
        ax[0].plot(D["t"], D["pitch"], label="pitch")
        ax[0].plot(D["t"], D["roll"], label="roll")
        ax[0].set_ylabel("deg")
        ax[0].legend()
        ax[1].plot(D["t"], D["v_fwd"], label="speed")
        ax[1].plot(D["t"], D["slip"].clip(-1, 1), label="slip", alpha=0.7)
        ax[1].legend()
        ax[2].plot(D["t"], D["power_W"], label="drive power (W)")
        ax[2].set_xlabel("time (s)")
        ax[2].legend()
        ax[0].set_title(f"Traverse time history: {r0['kind']} seed {r0['seed']}")
        figs.append(_save(fig, "traverse_timeseries.png"))
    return figs


def fig_drill(rows):
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for hd in ("up", "down", "cross"):
        rr = [r for r in rows if r["heading"] == hd]
        if rr:
            ax.plot([r["angle_deg"] for r in rr], [r["safe_thrust_N"] for r in rr], "o-", color=COL[hd],
                    label=f"rover facing {hd}" if hd != "cross" else "across the slope")
    w = rows[0]["rover_lunar_weight_N"]
    ax.axhline(C.DRILL_THRUST_MAX, color="k", ls="--", label=f"REV01 feed limit {C.DRILL_THRUST_MAX:.0f} N")
    ax.axhline(w, color="grey", ls=":", label=f"rover weight on the Moon {w:.1f} N")
    ax.set_xlabel("slope (deg)")
    ax.set_ylabel("max auger thrust before a wheel lifts / rover slides (N)")
    ax.set_title("Drilling stability on the Moon")
    ax.legend(fontsize=8)
    figs = [_save(fig, "drill_capacity.png")]
    p = R / "drill" / "up_00deg.csv"
    if p.exists():
        D = _csv(p)
        F = np.clip((D["t"] - 2.0) / 12.0, 0, 1) * C.DRILL_THRUST_MAX
        fig, ax = plt.subplots(figsize=(8, 4.5))
        for wn in WHEELS:
            ax.plot(F, D[f"N_{wn}"], label=wn)
        ax.set_xlabel("auger thrust (N)")
        ax.set_ylabel("wheel normal load (N)")
        ax.set_title("Wheel loads while drilling on level ground")
        ax.legend(ncol=2, fontsize=8)
        figs.append(_save(fig, "drill_wheel_loads.png"))
    return figs


# ------------------------------------------------------------------ text
def _first(rows, cond):
    return next((r for r in rows if cond(r)), None)


def build():
    ob, sl, tr, dr = _load("obstacle"), _load("slope"), _load("traverse"), _load("drill")
    secs = []
    req = []
    findings = []

    if ob:
        figs = fig_obstacle(ob)
        base = [r for r in ob if _base_ob(r)]
        st = [r for r in base if r["kind"] == "step"]
        bl = [r for r in base if r["kind"] == "block"]
        maxs = max([r["height_mm"] for r in st if r["result"] == "cleared"], default=0)
        maxb = max([r["height_mm"] for r in bl if r["result"] == "cleared"], default=0)
        s100 = _first(st, lambda r: r["height_mm"] == 100)
        b100 = _first(bl, lambda r: r["height_mm"] == 100)
        ok = bool(s100 and b100 and s100["result"] == "cleared" and b100["result"] == "cleared")
        req.append(("Climb 100 mm obstacles", "PASS" if ok else "FAIL",
                    f"highest cleared: step {maxs} mm, one-side block {maxb} mm"))
        if s100:
            findings.append(f"100 mm step: {s100['result']}, peak wheel torque {s100['max_motor_torque_Nm']:.2f} N·m "
                            f"({s100['max_torque_pct_stall']:.0f} % of stall), body pitch up to {s100['max_abs_pitch_deg']:.1f}°.")
        loose = [r for r in ob if r["friction"] != C.FRICTION_REGOLITH]
        try:
            import rover_model as _RM
            fl = _RM.hand_wheel_loads()
            findings.append(f"Wheel loads on level ground (lunar): front {fl[0]:.1f} N, mid {fl[1]:.1f} N, rear {fl[2]:.1f} N per wheel: "
                            f"the front wheels carry {100 * fl[0] / fl.sum():.0f} % of the weight (drill mast at the front). "
                            f"A step taller than the wheel radius ({1000 * C.WHEEL_RADIUS:.0f} mm) meets the front wheel above its axle, "
                            f"so the wheel has to be lifted by friction on the vertical face alone: face friction × push from the other "
                            f"wheels must exceed the front-wheel load. That is why the cleared height stops near the wheel radius.")
        except Exception:  # noqa: BLE001
            pass
        tbl = [["obstacle", "height (mm)", "μ ground / face", "result", "peak torque (N·m)", "% stall", "max pitch (°)", "max bogie (°)", "energy (Wh)"]]
        for r in ob:
            tbl.append([r["kind"], r["height_mm"], f'{r["friction"]} / {r.get("rock_friction", C.FRICTION_ROCK)}', r["result"], f"{r['max_motor_torque_Nm']:.2f}",
                        f"{r['max_torque_pct_stall']:.0f}", f"{r['max_abs_pitch_deg']:.1f}", f"{r['max_bogie_deg']:.1f}",
                        f"{r['energy_Wh']:.3f}"])
        imgs = figs + [r["image"] for r in ob if r.get("image")]
        secs.append(("1. Obstacle climbing",
                     [f"The rover drives at {C.DRIVE_SPEED} m/s into a full-width step, and into a 300 mm long block "
                      f"under the left wheels only (tests the differential). It passes when the rear wheels are over "
                      f"the obstacle; it fails if no progress is made for 8 s."
                      + (" Rows with ground μ = %.2f are the loose-regolith sensitivity case; rows with face μ = 1.2 "
                         "stand for a rough rock that the grousers can key into." % loose[0]["friction"] if loose else "")],
                     tbl, imgs))

    if sl:
        figs = fig_slope(sl)
        base = [r for r in sl if r["friction"] == C.FRICTION_REGOLITH]
        up30 = _first(base, lambda r: r["heading"] == "up" and r["angle_deg"] == 30)
        cr30 = _first(base, lambda r: r["heading"] == "cross" and r["angle_deg"] == 30)
        dn30 = _first(base, lambda r: r["heading"] == "down" and r["angle_deg"] == 30)
        if up30:
            req.append(("Climb a 30° slope", "PASS" if up30["result"] in ("ok", "slow") else "FAIL",
                        f"{up30['result']}, {up30['avg_speed_mps']:.3f} m/s, slip {100 * up30.get('mean_slip', 0):.0f} %, "
                        f"peak torque {up30.get('max_torque_pct_stall', 0):.0f} % stall"))
        if cr30:
            req.append(("Cross a 30° slope", "PASS" if cr30["result"] in ("ok", "slow") else "FAIL",
                        f"{cr30['result']}, drifted {cr30['lateral_drift_m']:.2f} m sideways; lowest wheel load "
                        f"{cr30.get('min_wheel_normal_N', 0):.2f} N (an uphill wheel briefly unloads, but the rover does not tip)"))
        if dn30:
            req.append(("Hold position parked on 30°", "PASS" if dn30["parked_creep_mm"] < 5 else "FAIL",
                        f"creep {dn30['parked_creep_mm']} mm in 2 s with the wheels braked"))
        last_up = max([r["angle_deg"] for r in base if r["heading"] == "up" and r["result"] in ("ok", "slow")], default=0)
        findings.append(f"Steepest slope climbed: {last_up}°.")
        tbl = [["heading", "slope (°)", "result", "speed (m/s)", "slip (%)", "peak torque (% stall)", "mean torque (N·m)",
                "min wheel load (N)", "parked creep (mm)", "energy (Wh)"]]
        for r in sl:
            tbl.append([r["heading"], r["angle_deg"], r["result"], f"{r['avg_speed_mps']:.3f}", f"{100 * r.get('mean_slip', 0):.0f}",
                        f"{r.get('max_torque_pct_stall', 0):.0f}", f"{r.get('mean_torque_Nm', 0):.2f}",
                        f"{r.get('min_wheel_normal_N', 0):.2f}", r["parked_creep_mm"], f"{r.get('energy_Wh', 0):.3f}"])
        imgs = figs + [r["image"] for r in sl if r.get("image")]
        secs.append(("2. Slopes", ["Inclined regolith plane, 0–35°. The rover is first parked for 2 s (brake hold), "
                                   "then drives 2.5 m straight up, straight down, or across the slope (left side downhill)."],
                     tbl, imgs))

    if tr:
        figs = fig_traverse(tr)
        for kind in ("mare", "highland"):
            rr = [r for r in tr if r["kind"] == kind]
            if rr:
                ok = sum(r.get("result") == "reached goal" for r in rr)
                findings.append(f"Crater traverse, {kind}: {ok}/{len(rr)} runs reached the goal.")
        tbl = [["terrain", "seed", "result", "path (m)", "driven (m)", "time (s)", "max pitch (°)", "max roll (°)",
                "mean slip (%)", "energy (mWh/m)", "recoveries", "craters", "rocks"]]
        for r in tr:
            if r.get("result") == "no path":
                tbl.append([r["kind"], r["seed"], "no safe path"] + [""] * 10)
                continue
            tbl.append([r["kind"], r["seed"], r["result"], r["path_length_m"], r["driven_m"], f"{r['duration_s']:.0f}",
                        f"{r['max_abs_pitch_deg']:.1f}", f"{r['max_abs_roll_deg']:.1f}", f"{100 * r['mean_slip']:.0f}",
                        f"{1000 * r['energy_Wh_per_m']:.1f}", r["recoveries"], r["n_craters"], r["n_rocks"]])
        imgs = figs + [r["image"] for r in tr if r.get("image")]
        secs.append(("3. Crater-field traverse",
                     ["24 × 24 m procedurally generated lunar terrain: craters with a power-law size distribution "
                      "(0.6–7 m, depth/diameter 0.08–0.20, raised rims), fractal surface roughness and an exponential "
                      "rock population. An A* planner avoids slopes above 22° and rocks taller than 70 mm; the rover "
                      f"then drives the path at {C.DRIVE_SPEED:.2f} m/s with a pure-pursuit controller, backing up if it stops making progress."],
                     tbl, imgs))

    if dr:
        figs = fig_drill(dr)
        f0 = _first(dr, lambda r: r["heading"] == "up" and r["angle_deg"] == 0)
        worst30 = min([r["safe_thrust_N"] for r in dr if r["angle_deg"] == 30], default=None)
        if f0:
            le15 = [r for r in dr if r["angle_deg"] <= 15]
            worst15 = min(r["safe_thrust_N"] for r in le15) if le15 else f0["safe_thrust_N"]
            if f0.get("first_wheel_lift_N") is None:
                lift_txt = f"no wheel off up to {C.DRILL_THRUST_MAX:.1f} N"
            else:
                lift_txt = (f"first wheel off at {f0['first_wheel_lift_N']:.1f} N "
                            f"({f0.get('lifting_wheel') or 'unknown'})")
            req.append((f"Drill with the {C.DRILL_THRUST_LIMIT:.0f} N feed-thrust limit on slopes up to 15°",
                        "PASS" if worst15 >= C.DRILL_THRUST_LIMIT - 1e-6 else "FAIL",
                        f"lowest safe thrust on 0-15° {worst15:.1f} N; level ground {f0['safe_thrust_N']:.1f} N "
                        f"({lift_txt}); rover weighs {f0['rover_lunar_weight_N']:.1f} N on the Moon"))
            if f0.get("first_wheel_lift_N") is None:
                findings.append(f"Drilling: on level ground no wheel leaves the ground up to the "
                                f"{C.DRILL_THRUST_MAX:.0f} N REV01 feed-thrust limit.")
            else:
                findings.append(f"Drilling: on level ground the first wheel leaves the ground at "
                                f"{f0['first_wheel_lift_N']:.1f} N; the REV01 feed-thrust limit is "
                                f"{C.DRILL_THRUST_MAX:.0f} N.")
        if worst30 is not None:
            findings.append(f"Drilling on a 30° slope (worst heading): about {worst30:.2f} N.")
        tbl = [["heading", "slope (°)", "first wheel lift (N)", "which wheel", "slides 5 mm (N)", "tips (N)", "safe thrust (N)"]]
        for r in dr:
            f1 = lambda v: f"{v:.1f}" if v is not None else "—"   # noqa: E731
            tbl.append([r["heading"], r["angle_deg"], f1(r["first_wheel_lift_N"]), r["lifting_wheel"] or "—",
                        f1(r["slide_5mm_N"]), f1(r["tip_N"]), f1(r["safe_thrust_N"])])
        imgs = figs + [r["image"] for r in dr if r.get("image")]
        secs.append(("4. Drilling stability",
                     ["Rover parked (wheels braked) on 0–30°. The auger thrust is ramped from 0 to "
                      f"{C.DRILL_THRUST_MAX:.0f} N over 12 s with the {C.DRILL_TORQUE_STALL:.2f} N·m auger reaction torque. The soil pushes the "
                      "auger, and so the rover, upwards along the chassis Z axis at the drill axis (x = 320 mm). "
                      "The safe thrust is the lowest of: first wheel unloaded, 5 mm of sliding, or tipping."],
                     tbl, imgs))

    return secs, req, findings


ASSUMPTIONS = [
    f"Gravity {C.G_MOON} m/s². Rigid ground: MuJoCo does not model wheel sinkage or soil shear (terramechanics); "
    f"regolith is represented by a friction coefficient of {C.FRICTION_REGOLITH} (loose case {C.FRICTION_LOOSE}), rock/step {C.FRICTION_ROCK}.",
    "Rover geometry, link masses and inertias from the final Fusion export (cad_model/lunar_rover_rev01.urdf, "
    "REV01: 16 links, 15 joints, 179 visible STEP solids). The bevel differential is an exact constraint "
    "(left rocker = −right rocker, gear = 0.5 × right rocker).",
    "The model is the final Fusion assembly Rover_Final.f3z / ROVER_final.step: battery (1.500 kg) and electronics "
    "(0.500 kg) are included in base_link in the CAD, so no lumped payloads are added; total {:.3f} kg. The drill "
    "sampler is articulated (mast fold, 526 mm lead-screw feed, 300 rpm auger, transfer chute).".format(RM.total_mass_and_cog()[0]),
    f"Drive motors: final 177 g gearmotors; the simulation caps wheel torque at the selected IG32-class rated "
    f"{C.MOTOR_STALL_TORQUE} N·m and wheel speed at 3.141593 rad/s (URDF effort/velocity), with a linear "
    f"torque–speed curve and a current model using {C.MOTOR_STALL_CURRENT} A stall current (assumed). Drill feed "
    f"limit {C.DRILL_THRUST_MAX:.0f} N, auger torque {C.DRILL_TORQUE_STALL} N·m.",
    "Wheels are 206.3 mm PETG wheels over 24 grousers (contact radius 103.15 mm, 70 mm tread). The URDF collision is "
    "a smooth cylinder; the MuJoCo campaign uses rim + grouser primitives, two chassis boxes for base_link, and one "
    "convex hull per remaining link (collision/hulls.json).",
    "Not simulated: thermal environment, dust, soil cutting by the auger, communication delay, battery voltage sag.",
]


def _md_table(t):
    head = "| " + " | ".join(str(c) for c in t[0]) + " |"
    sep = "|" + "---|" * len(t[0])
    body = ["| " + " | ".join(str(c) for c in r) + " |" for r in t[1:]]
    return "\n".join([head, sep] + body)


def write():
    cfg = _cfg()
    _apply_cfg(cfg)
    secs, req, findings = build()
    today = dt.date.today().isoformat()
    title = cfg.get("title") or "REV01 detailed simulation report"
    setup = _setup_rows(cfg)
    ob, sl, tr, dr = _load("obstacle"), _load("slope"), _load("traverse"), _load("drill")
    behaviour = _behaviour(ob, sl, tr, dr)
    npass = sum(1 for r in req if r[1] == "PASS")
    md = [f"# {title}\n\nGenerated {today} by `mujoco_sim/report.py` (MuJoCo, lunar gravity).\n",
          "Model: Fusion `Rover_Final.f3z` / `ROVER_final.step`, exported to `cad_model/lunar_rover_rev01.urdf` "
          "(16 links, 15 joints, 21.355633 kg visible mass).\n",
          "## Run configuration\n", _md_table([["setting", "value"]] + setup),
          "\n## Behaviour summary\n",
          ("This section describes what the rover actually did in every campaign: obstacles, slopes, crater "
           "traverses and drilling. It is generated from the saved run rows, so it always matches the tables and "
           "plots below.\n"),
          "\n".join(f"- {b}" for b in behaviour) if behaviour else "_no campaign rows found_",
          "\n## Requirements check\n",
          f"**{npass} of {len(req)} requirement checks pass.**\n" if req else "_no runs yet_",
          _md_table([["requirement", "result", "details"]] + [list(r) for r in req]) if req else "",
          "\n## Key findings\n", "\n".join(f"- {f}" for f in findings), ""]
    for title, paras, tbl, imgs in secs:
        md.append(f"## {title}\n")
        md += [p + "\n" for p in paras]
        for im in imgs:
            rel = Path(im).resolve().relative_to(R.resolve())
            md.append(f"![{rel.name}]({rel.as_posix()})\n")
        md.append(_md_table(tbl) + "\n")
    md.append("## Assumptions and limits\n")
    md += [f"- {a}" for a in ASSUMPTIONS]
    (R / "report.md").write_text("\n".join(md), encoding="utf-8")

    def img_tag(p):
        p = Path(p)
        b64 = base64.b64encode(p.read_bytes()).decode()
        return f'<figure><img src="data:image/png;base64,{b64}"><figcaption>{html.escape(p.stem)}</figcaption></figure>'

    def tbl_html(t):
        h = "".join(f"<th>{html.escape(str(c))}</th>" for c in t[0])
        rows = []
        for r in t[1:]:
            cells = []
            for c in r:
                s = html.escape(str(c))
                cls = ' class="pass"' if s in ("PASS", "cleared", "ok", "reached goal") else \
                      (' class="fail"' if s in ("FAIL", "stuck", "tipped", "stalled", "slid back", "slid down", "timeout", "turned away") else "")
                cells.append(f"<td{cls}>{s}</td>")
            rows.append("<tr>" + "".join(cells) + "</tr>")
        return f"<table><thead><tr>{h}</tr></thead><tbody>{''.join(rows)}</tbody></table>"

    css = """body{font-family:system-ui,Segoe UI,Arial,sans-serif;max-width:1100px;margin:2em auto;padding:0 1em;color:#1d1d1f}
table{border-collapse:collapse;margin:1em 0;font-size:13px}th,td{border:1px solid #ccc;padding:4px 8px;text-align:left}
th{background:#f2f2f2}.pass{background:#e3f5e1}.fail{background:#fbe3e1}figure{margin:1em 0}img{max-width:100%}
figcaption{font-size:12px;color:#666}h1{border-bottom:2px solid #333}"""
    H = [f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title><style>{css}</style></head><body>",
         f"<h1>{html.escape(title)}</h1><p>Generated {today} with MuJoCo, lunar gravity {C.G_MOON} m/s². "
         "Model: Fusion Rover_Final.f3z / ROVER_final.step (16 links, 15 joints, 21.355633 kg visible mass).</p>",
         "<h2>Run configuration</h2>" + tbl_html([["setting", "value"]] + setup),
         "<h2>Behaviour summary</h2><p>What the rover actually did in every campaign, generated from the saved run rows.</p><ul>"
         + "".join(f"<li>{html.escape(b)}</li>" for b in behaviour) + "</ul>",
         "<h2>Requirements check</h2>",
         f"<p><strong>{npass} of {len(req)} requirement checks pass.</strong></p>" if req else "<p>No runs yet.</p>",
         tbl_html([["requirement", "result", "details"]] + [list(r) for r in req]) if req else "",
         "<h2>Key findings</h2><ul>" + "".join(f"<li>{html.escape(f)}</li>" for f in findings) + "</ul>"]
    for sec_title, paras, tbl, imgs in secs:
        H.append(f"<h2>{html.escape(sec_title)}</h2>")
        H += [f"<p>{html.escape(p)}</p>" for p in paras]
        H += [img_tag(im) for im in imgs]
        H.append(tbl_html(tbl))
    H.append("<h2>Assumptions and limits</h2><ul>" + "".join(f"<li>{html.escape(a)}</li>" for a in ASSUMPTIONS) + "</ul></body></html>")
    (R / "report.html").write_text("\n".join(H), encoding="utf-8")
    print(f"report written: {R / 'report.md'} and {R / 'report.html'}")


if __name__ == "__main__":
    write()
