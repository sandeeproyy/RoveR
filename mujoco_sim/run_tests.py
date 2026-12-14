#!/usr/bin/env python3
"""Run the lunar test campaign and build the report.

    python3 run_tests.py                 # everything (about 15-40 min, CPU)
    python3 run_tests.py --quick         # reduced sweep, a few minutes
    python3 run_tests.py obstacle slope  # only some campaigns
    python3 run_tests.py --no-images     # skip PNG snapshots (no OpenGL needed)
    python3 run_tests.py --report-only   # rebuild the report from saved results
    python3 run_tests.py --design improved   # the design with the design-study changes -> results_improved/
"""
import argparse
import os
import sys
import time

if "--design" in sys.argv:                      # must be set before config is imported
    os.environ["ROVER_DESIGN"] = sys.argv[sys.argv.index("--design") + 1]

import config as C
import tests
import report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("campaigns", nargs="*", metavar="campaign",
                    help="obstacle | slope | traverse | drill (default: all)")
    ap.add_argument("--quick", action="store_true", help="fewer heights/angles/seeds")
    ap.add_argument("--no-images", action="store_true", help="skip rendered snapshots")
    ap.add_argument("--no-sensitivity", action="store_true", help="skip the loose-regolith reruns")
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--design", default="as_built", choices=["as_built", "improved"],
                    help="as_built = the Fusion master; improved = with the design-study changes (config.DESIGN_CHANGES)")
    a = ap.parse_args()
    allc = ["obstacle", "slope", "traverse", "drill"]
    bad = [c for c in a.campaigns if c not in allc]
    if bad:
        ap.error(f"unknown campaign(s) {bad}; choose from {allc}")
    a.campaigns = a.campaigns or allc
    snap = not a.no_images
    t0 = time.time()

    if not a.report_only:
        C.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        if "obstacle" in a.campaigns:
            print("== Obstacle climbing")
            hs = (0.03, 0.05, 0.08, 0.10) if a.quick else (0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10, 0.12)
            rows = tests.run_obstacles(hs, snapshots=snap)
            if not a.no_sensitivity:
                print("   loose regolith (sensitivity)")
                rows += tests.run_obstacles((0.04, 0.10), friction=C.FRICTION_LOOSE, snapshots=False, tag="_loose")
                print("   high-grip rock face, mu = 1.2 (sensitivity)")
                rock = C.FRICTION_ROCK
                C.FRICTION_ROCK = 1.2
                rows += tests.run_obstacles((0.06, 0.10), snapshots=False, tag="_rock12")
                C.FRICTION_ROCK = rock
            tests.save("obstacle", rows)
        if "slope" in a.campaigns:
            print("== Slopes")
            angs = (0, 15, 30) if a.quick else (0, 5, 10, 15, 20, 25, 30, 35)
            rows = tests.run_slopes(angs, snapshots=snap)
            if not a.no_sensitivity:
                print("   loose regolith (sensitivity)")
                rows += tests.run_slopes((30,), headings=("up",), friction=C.FRICTION_LOOSE, snapshots=False, tag="_loose")
            tests.save("slope", rows)
        if "traverse" in a.campaigns:
            print("== Crater-field traverse")
            seeds = (1,) if a.quick else (1, 2, 3)
            tests.save("traverse", tests.run_traverse(seeds=seeds, snapshots=snap))
        if "drill" in a.campaigns:
            print("== Drilling stability")
            angs = (0, 15, 30) if a.quick else (0, 5, 10, 15, 20, 25, 30)
            tests.save("drill", tests.run_drill(angs, snapshots=snap))

    report.write()
    print(f"done in {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
