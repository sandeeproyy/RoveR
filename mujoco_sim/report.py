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
    ax.axhline(C.DRILL_THRUST_MAX, color="k", ls="--", label=f"design thrust {C.DRILL_THRUST_MAX:.0f} N (Earth)")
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
            req.append(("Cross a 30° slope", "PASS" if cr30["result"] != "tipped" and cr30.get("min_wheel_normal_N", 0) > 0.05 else "FAIL",
                        f"{cr30['result']}, lowest wheel load {cr30.get('min_wheel_normal_N', 0):.2f} N, "
                        f"drifted {cr30['lateral_drift_m']:.2f} m sideways"))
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
                      "then drives the path at 0.2 m/s with a pure-pursuit controller, backing up if it stops making progress."],
                     tbl, imgs))

    if dr:
        figs = fig_drill(dr)
        f0 = _first(dr, lambda r: r["heading"] == "up" and r["angle_deg"] == 0)
        worst30 = min([r["safe_thrust_N"] for r in dr if r["angle_deg"] == 30], default=None)
        if f0:
            le15 = [r for r in dr if r["angle_deg"] <= 15]
            worst15 = min(r["safe_thrust_N"] for r in le15) if le15 else f0["safe_thrust_N"]
            req.append((f"Drill with the {C.DRILL_THRUST_LIMIT:.0f} N feed-thrust limit on slopes up to 15°",
                        "PASS" if worst15 >= C.DRILL_THRUST_LIMIT - 1e-6 else "FAIL",
                        f"lowest safe thrust on 0-15° {worst15:.1f} N; level ground {f0['safe_thrust_N']:.1f} N "
                        f"(first wheel off at {f0['first_wheel_lift_N'] or 0:.1f} N, {f0['lifting_wheel']}); "
                        f"rover weighs {f0['rover_lunar_weight_N']:.1f} N on the Moon"))
            findings.append(f"Drilling: on level ground the rover can push the auger with about {f0['safe_thrust_N']:.0f} N "
                            f"before a wheel leaves the ground; the 74 N design thrust assumed Earth gravity.")
        if worst30 is not None:
            findings.append(f"Drilling on a 30° slope (worst heading): about {worst30:.0f} N.")
        tbl = [["heading", "slope (°)", "first wheel lift (N)", "which wheel", "slides 5 mm (N)", "tips (N)", "safe thrust (N)"]]
        for r in dr:
            f1 = lambda v: f"{v:.1f}" if v is not None else "—"   # noqa: E731
            tbl.append([r["heading"], r["angle_deg"], f1(r["first_wheel_lift_N"]), r["lifting_wheel"] or "—",
                        f1(r["slide_5mm_N"]), f1(r["tip_N"]), f1(r["safe_thrust_N"])])
        imgs = figs + [r["image"] for r in dr if r.get("image")]
        secs.append(("4. Drilling stability",
                     ["Rover parked (wheels braked) on 0–30°. The auger thrust is ramped from 0 to "
                      f"{C.DRILL_THRUST_MAX:.0f} N over 12 s with the 1 N·m auger reaction torque. The soil pushes the "
                      "auger, and so the rover, upwards along the chassis Z axis at the drill axis (x = 320 mm). "
                      "The safe thrust is the lowest of: first wheel unloaded, 5 mm of sliding, or tipping."],
                     tbl, imgs))

    ds = C.ROOT / "results" / "design_study" / "summary.csv"
    if ds.exists():
        with open(ds) as f:
            rows = list(csv.DictReader(f))
        cols = [("variant", "variant"), ("change", "change"), ("mass_kg", "mass (kg)"),
                ("step_60", "step 60"), ("step_80", "step 80"), ("step_100", "step 100"),
                ("block_60", "block 60"), ("block_80", "block 80"), ("block_100", "block 100"),
                ("slope30_up", "30° up"), ("slope30_down", "30° down")]
        tbl = [[c[1] for c in cols]] + [[r.get(c[0], "") for c in cols] for r in rows]
        secs.append(("5. Design study: what fixes the failed requirements",
                     ["Each variant changes the as-built design and repeats the tests it failed (obstacles 60-100 mm, "
                      "driving up and down 30°). Rows S1/S2 are not design changes: they show how much soil traction "
                      "the 30° slope needs. Run with design_study.py."], tbl, []))
    return secs, req, findings


ASSUMPTIONS = [
    f"Gravity {C.G_MOON} m/s². Rigid ground: MuJoCo does not model wheel sinkage or soil shear (terramechanics); "
    f"regolith is represented by a friction coefficient of {C.FRICTION_REGOLITH} (loose case {C.FRICTION_LOOSE}), rock/step {C.FRICTION_ROCK}.",
    "Rover geometry, link masses and inertias from the Fusion export (cad_model/lunar_rover.urdf). The bevel "
    "differential is an exact constraint (left rocker = −right rocker).",
    "The model is the Fusion assembly ROVER_MASTER_REV00 as built: every visible solid is exported in the link "
    "frame of the part it moves with (rigid groups), with Fusion's mass properties for the assigned materials "
    "(wheels wheel-lunar-v2, drill sampler stowed). Battery (1.5 kg) and electronics/wiring (0.5 kg), not yet in "
    "the CAD, are lumped masses on the chassis: total {:.2f} kg.".format(RM.total_mass_and_cog()[0]),
    f"Drive motors: 60 rpm 37 mm gearmotors, stall {C.MOTOR_STALL_TORQUE} N·m, linear torque–speed curve, "
    f"current model with {C.MOTOR_STALL_CURRENT} A stall (assumed). Contact shapes are convex pieces of the CAD meshes.",
    "Not simulated: thermal environment, dust, soil cutting by the auger, communication delay, battery voltage sag.",
]


def _md_table(t):
    head = "| " + " | ".join(str(c) for c in t[0]) + " |"
    sep = "|" + "---|" * len(t[0])
    body = ["| " + " | ".join(str(c) for c in r) + " |" for r in t[1:]]
    return "\n".join([head, sep] + body)


def write():
    secs, req, findings = build()
    today = dt.date.today().isoformat()
    changes = C.DESIGN_CHANGES.get(C.DESIGN, [])
    md = [f"# Lunar rover simulation report: {C.DESIGN.replace('_', ' ')} design\n\nGenerated {today} by `mujoco_sim/report.py` (MuJoCo, lunar gravity).\n",
          ("## Design changes from the CAD\n\n" + "\n".join(f"- {c}" for c in changes) + "\n") if changes
          else "Design: exactly as modelled in Fusion `ROVER_MASTER_REV00`.\n",
          "## Requirements check\n", _md_table([["requirement", "result", "details"]] + [list(r) for r in req]) if req else "_no runs yet_",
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
    H = [f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Lunar rover simulation report</title><style>{css}</style></head><body>",
         f"<h1>Lunar rover simulation report: {html.escape(C.DESIGN.replace('_', ' '))} design</h1><p>Generated {today} with MuJoCo, lunar gravity {C.G_MOON} m/s².</p>",
         ("<h2>Design changes from the CAD</h2><ul>" + "".join(f"<li>{html.escape(c)}</li>" for c in C.DESIGN_CHANGES.get(C.DESIGN, [])) + "</ul>")
         if C.DESIGN_CHANGES.get(C.DESIGN) else "<p>Design: exactly as modelled in Fusion ROVER_MASTER_REV00.</p>",
         "<h2>Requirements check</h2>", tbl_html([["requirement", "result", "details"]] + [list(r) for r in req]) if req else "<p>No runs yet.</p>",
         "<h2>Key findings</h2><ul>" + "".join(f"<li>{html.escape(f)}</li>" for f in findings) + "</ul>"]
    for title, paras, tbl, imgs in secs:
        H.append(f"<h2>{html.escape(title)}</h2>")
        H += [f"<p>{html.escape(p)}</p>" for p in paras]
        H += [img_tag(im) for im in imgs]
        H.append(tbl_html(tbl))
    H.append("<h2>Assumptions and limits</h2><ul>" + "".join(f"<li>{html.escape(a)}</li>" for a in ASSUMPTIONS) + "</ul></body></html>")
    (R / "report.html").write_text("\n".join(H), encoding="utf-8")
    print(f"report written: {R / 'report.md'} and {R / 'report.html'}")


if __name__ == "__main__":
    write()
