#!/usr/bin/env python3
"""LEGACY REV00 design study (kept for the archived results in docs/simulation/design_study).

REV01 already incorporates the study outcome: 206 mm wheels, a 10 N drill
feed-thrust limit and a 0.32 m/s software speed cap. This script's variants
belong to the REV00 as-built model and are not part of the REV01 setup.

Each variant changes one or more parameters of the as-built model and reruns
the failing tests: full-width step and one-side block (60, 80, 100 mm), and
driving up and down a 30 deg slope. Results: results/design_study/summary.csv
and a printed table.

    python3 design_study.py            # all variants
    python3 design_study.py V3 V4      # some variants
"""
import copy
import csv
import importlib
import sys
import time

import config as C

BASE = {k: copy.deepcopy(getattr(C, k)) for k in
        ("WHEEL_SCALE", "WHEEL_RADIUS", "RIM_RADIUS", "PAYLOADS", "DRIVE_SPEED", "FRICTION_REGOLITH",
         "FRICTION_ROCK", "RESULTS_DIR")}
BALLAST = ("ballast", 5.0, (0.0, 0.0, 0.195), (0.10, 0.08, 0.01))      # 5 kg plate on the base plate


def wheels(k):
    return dict(WHEEL_SCALE=k, WHEEL_RADIUS=C.WHEEL_RADIUS_CAD * k, RIM_RADIUS=0.0445 * k)


VARIANTS = {
    "V0": ("As built (CAD)", {}),
    "V1": ("Slower drive, 0.08 m/s", dict(DRIVE_SPEED=0.08)),
    "V2": ("+5 kg ballast, low and central", dict(PAYLOADS=BASE["PAYLOADS"] + [BALLAST])),
    "V3": ("Wheels 155 mm (x1.5)", wheels(1.5)),
    "V4": ("Wheels 206 mm (x2.0)", wheels(2.0)),
    "V5": ("Wheels 258 mm (x2.5)", wheels(2.5)),
    "V6": ("Wheels 258 mm + 0.08 m/s", {**wheels(2.5), "DRIVE_SPEED": 0.08}),
    # not a design change: how much soil traction the 30 deg slope needs
    "S1": ("Soil check: wheels 206 mm on firm regolith, mu 0.65", {**wheels(2.0), "FRICTION_REGOLITH": 0.65}),
    "S2": ("Soil check: wheels 206 mm on firm regolith, mu 0.70", {**wheels(2.0), "FRICTION_REGOLITH": 0.70}),
}


def run_variant(key):
    label, over = VARIANTS[key]
    for k, v in BASE.items():
        setattr(C, k, copy.deepcopy(v))
    for k, v in over.items():
        setattr(C, k, v)
    C.RESULTS_DIR = BASE["RESULTS_DIR"] / "design_study" / key
    import rover_model, worlds, sim, tests
    for mod in (rover_model, worlds, sim, tests):
        importlib.reload(mod)
    t0 = time.time()
    row = dict(variant=key, change=label, wheel_dia_mm=round(2000 * C.WHEEL_RADIUS),
               speed_mps=C.DRIVE_SPEED, regolith_mu=C.FRICTION_REGOLITH)
    s = sim.RoverSim("flat")
    row["mass_kg"] = round(s.total_mass, 2)
    ob = tests.run_obstacles((0.06, 0.08, 0.10), friction=C.FRICTION_REGOLITH, speed=C.DRIVE_SPEED, snapshots=False)
    for r in ob:
        row[f"{r['kind']}_{r['height_mm']}"] = r["result"]
        row[f"{r['kind']}_{r['height_mm']}_torque_pct"] = r["max_torque_pct_stall"]
    sl = tests.run_slopes((30,), headings=("up", "down"), friction=C.FRICTION_REGOLITH, speed=C.DRIVE_SPEED,
                          snapshots=False)
    for r in sl:
        row[f"slope30_{r['heading']}"] = r["result"]
        row[f"slope30_{r['heading']}_creep_mm"] = r["parked_creep_mm"]
        row[f"slope30_{r['heading']}_torque_pct"] = r["max_torque_pct_stall"]
    row["minutes"] = round((time.time() - t0) / 60, 1)
    return row


def main():
    keys = sys.argv[1:] or list(VARIANTS)
    out = BASE["RESULTS_DIR"] / "design_study"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for k in keys:
        print(f"== {k}: {VARIANTS[k][0]}", flush=True)
        rows.append(run_variant(k))
        r = rows[-1]
        print("   " + ", ".join(f"{c}: {r.get(c)}" for c in ("step_100", "block_100", "slope30_up", "slope30_down")), flush=True)
    old = {}
    if (out / "summary.csv").exists():                       # keep rows of variants not rerun
        with open(out / "summary.csv") as f:
            old = {r["variant"]: r for r in csv.DictReader(f)}
    new = {r["variant"]: r for r in rows}
    rows = [new.get(k) or old[k] for k in VARIANTS if k in new or k in old]
    cols = list(dict.fromkeys(c for r in rows for c in r))
    with open(out / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out / 'summary.csv'}")


if __name__ == "__main__":
    main()
