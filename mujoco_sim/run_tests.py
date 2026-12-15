#!/usr/bin/env python3
"""Run the lunar test campaign on the REV01 rover and build the report.

    python3 run_tests.py                         # everything (roughly 15-40 min, CPU)
    python3 run_tests.py --quick                 # reduced sweep, a few minutes
    python3 run_tests.py obstacle slope          # only some campaigns
    python3 run_tests.py --speed 0.30            # campaign speed (m/s)
    python3 run_tests.py --no-images             # skip PNG snapshots (no OpenGL needed)
    python3 run_tests.py --report-only           # rebuild the report from saved results

Every campaign setting can also be passed explicitly, e.g.
    python3 run_tests.py --quick --speed 0.30 \
        --obstacle-heights 30,50,80,100 --slope-angles 0,15,30 \
        --headings up,down,cross --traverse-seeds 1 --drill-angles 0,15,30
"""
import argparse
import datetime as dt
import json
import time

import config as C
import rover_model as RM
import tests
import report


def _floats(s):
    return tuple(float(x) for x in s.replace(";", ",").split(",") if x.strip())


def _ints(s):
    return tuple(int(x) for x in s.replace(";", ",").split(",") if x.strip())


def _names(s):
    return tuple(x.strip() for x in s.replace(";", ",").split(",") if x.strip())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("campaigns", nargs="*", metavar="campaign",
                    help="obstacle | slope | traverse | drill (default: all)")
    ap.add_argument("--quick", action="store_true", help="fewer heights/angles/seeds")
    ap.add_argument("--no-images", action="store_true", help="skip rendered snapshots")
    ap.add_argument("--no-sensitivity", action="store_true", help="skip the loose-regolith reruns")
    ap.add_argument("--report-only", action="store_true", help="rebuild the report from saved results")
    ap.add_argument("--speed", type=float, default=C.DRIVE_SPEED,
                    help=f"drive speed for every campaign in m/s (default {C.DRIVE_SPEED})")
    ap.add_argument("--friction", type=float, default=C.FRICTION_REGOLITH,
                    help=f"regolith friction coefficient (default {C.FRICTION_REGOLITH})")
    ap.add_argument("--rock-friction", type=float, default=C.FRICTION_ROCK,
                    help=f"obstacle-face / rock friction (default {C.FRICTION_ROCK})")
    ap.add_argument("--obstacle-heights", type=_floats, default=None,
                    help="comma-separated obstacle heights in mm")
    ap.add_argument("--obstacle-kinds", type=_names, default=None,
                    help="comma-separated: step,block")
    ap.add_argument("--slope-angles", type=_floats, default=None,
                    help="comma-separated slope angles in degrees")
    ap.add_argument("--headings", type=_names, default=None,
                    help="comma-separated: up,down,cross")
    ap.add_argument("--traverse-kinds", type=_names, default=None,
                    help="comma-separated: mare,highland")
    ap.add_argument("--traverse-seeds", type=_ints, default=None,
                    help="comma-separated terrain seeds")
    ap.add_argument("--drill-angles", type=_floats, default=None,
                    help="comma-separated drill slope angles in degrees")
    ap.add_argument("--drill-headings", type=_names, default=None,
                    help="comma-separated drill headings: up,down,cross")
    ap.add_argument("--thrust-max", type=float, default=C.DRILL_THRUST_MAX,
                    help=f"maximum auger thrust in N (default {C.DRILL_THRUST_MAX})")
    ap.add_argument("--title", default="REV01 detailed simulation report",
                    help="report title")
    a = ap.parse_args()
    allc = ["obstacle", "slope", "traverse", "drill"]
    bad = [c for c in a.campaigns if c not in allc]
    if bad:
        ap.error(f"unknown campaign(s) {bad}; choose from {allc}")
    a.campaigns = a.campaigns or allc
    if not 0 < a.speed <= C.MAX_DRIVE_SPEED + 1e-9:
        ap.error(f"--speed must be between 0 and {C.MAX_DRIVE_SPEED:.2f} m/s (MR-07 cap)")
    if not 0 < a.friction <= 2:
        ap.error("--friction must be between 0 and 2")
    snap = not a.no_images
    t0 = time.time()

    hs_mm = a.obstacle_heights if a.obstacle_heights is not None else ((30, 50, 80, 100) if a.quick else (20, 30, 40, 50, 60, 80, 100, 120))
    ob_kinds = a.obstacle_kinds or ("step", "block")
    sl_angs = a.slope_angles if a.slope_angles is not None else ((0, 15, 30) if a.quick else (0, 5, 10, 15, 20, 25, 30, 35))
    headings = a.headings or ("up", "down", "cross")
    tr_kinds = a.traverse_kinds or ("mare", "highland")
    tr_seeds = a.traverse_seeds if a.traverse_seeds is not None else ((1,) if a.quick else (1, 2, 3))
    d_angs = a.drill_angles if a.drill_angles is not None else ((0, 15, 30) if a.quick else (0, 5, 10, 15, 20, 25, 30))
    d_headings = a.drill_headings or ("up", "down", "cross")

    M, cog, _ = RM.total_mass_and_cog()
    meta = dict(
        title=a.title,
        generated=dt.datetime.now().isoformat(timespec="seconds"),
        speed_mps=a.speed,
        max_drive_speed_mps=C.MAX_DRIVE_SPEED,
        friction_regolith=a.friction,
        friction_loose=C.FRICTION_LOOSE,
        friction_rock=a.rock_friction,
        gravity_m_s2=C.G_MOON,
        timestep_s=C.TIMESTEP,
        control_dt_s=C.CONTROL_DT,
        quick=a.quick,
        images=snap,
        sensitivity=not a.no_sensitivity,
        campaigns=a.campaigns,
        obstacle_heights_mm=list(hs_mm),
        obstacle_kinds=list(ob_kinds),
        slope_angles_deg=list(sl_angs),
        slope_headings=list(headings),
        traverse_kinds=list(tr_kinds),
        traverse_seeds=list(tr_seeds),
        drill_angles_deg=list(d_angs),
        drill_headings=list(d_headings),
        thrust_max_N=a.thrust_max,
        model_mass_kg=M,
        model_cog_ground_mm=[1000 * v for v in cog],
        model_links=16,
        model_joints=15,
    )
    C.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (C.RESULTS_DIR / "run_config.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")

    if not a.report_only:
        if "obstacle" in a.campaigns:
            print("== Obstacle climbing")
            hs = tuple(h / 1000.0 for h in hs_mm)
            rows = tests.run_obstacles(hs, kinds=ob_kinds, friction=a.friction, speed=a.speed, snapshots=snap)
            if not a.no_sensitivity:
                print("   loose regolith (sensitivity)")
                rows += tests.run_obstacles((0.04, 0.10), kinds=ob_kinds, friction=C.FRICTION_LOOSE,
                                            speed=a.speed, snapshots=False, tag="_loose")
                print("   high-grip rock face, mu = 1.2 (sensitivity)")
                rock = C.FRICTION_ROCK
                C.FRICTION_ROCK = max(1.2, a.rock_friction)
                rows += tests.run_obstacles((0.06, 0.10), kinds=ob_kinds, speed=a.speed,
                                            snapshots=False, tag="_rock12")
                C.FRICTION_ROCK = rock
            tests.save("obstacle", rows, meta=meta)
        if "slope" in a.campaigns:
            print("== Slopes")
            rows = tests.run_slopes(sl_angs, headings=headings, friction=a.friction,
                                    speed=a.speed, snapshots=snap)
            if not a.no_sensitivity:
                print("   loose regolith (sensitivity)")
                rows += tests.run_slopes((30,), headings=("up",), friction=C.FRICTION_LOOSE,
                                         speed=a.speed, snapshots=False, tag="_loose")
            tests.save("slope", rows, meta=meta)
        if "traverse" in a.campaigns:
            print("== Crater-field traverse")
            tests.save("traverse", tests.run_traverse(kinds=tr_kinds, seeds=tr_seeds, speed=a.speed,
                                                     snapshots=snap), meta=meta)
        if "drill" in a.campaigns:
            print("== Drilling stability")
            tests.save("drill", tests.run_drill(d_angs, headings=d_headings, thrust_max=a.thrust_max,
                                               snapshots=snap), meta=meta)

    report.write()
    print(f"done in {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
