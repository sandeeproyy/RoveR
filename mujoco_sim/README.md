# Lunar test campaign (MuJoCo)

Tests the real rover, built from the Fusion CAD export in [`../cad_model`](../cad_model), in a simulated lunar environment, and writes a report with plots and pass/fail checks against the mission requirements.

| Campaign | What happens | What you get |
|---|---|---|
| **Obstacle** | Drives into a full-width step and a block under the left wheels only (tests the differential), 40–160 mm | cleared / stuck, peak motor torque (% of stall), body pitch, rocker and bogie angles, wheel loads |
| **Slope** | Parks on 0–35° regolith (brake hold), then drives up, down and across | speed, slip, motor torque vs rated and stall, lowest wheel load (tip margin), parked creep |
| **Traverse** | 24 × 24 m crater and rock fields ("mare" and "highland", 3 seeds each), A* path, pure-pursuit driving | reached goal / stuck / tipped, path maps, pitch and roll, slip, energy per metre |
| **Drill** | Parked on 0–30°, auger thrust ramped 0 → 74 N with 1 N·m reaction torque | thrust at which a wheel lifts, the rover slides or tips |

The lunar environment: gravity 1.62 m/s², black sky, low sun with hard shadows, regolith friction μ = 0.6 (loose case 0.45), rocks μ = 0.8, procedural craters (power-law sizes, raised rims) and rocks (exponential sizes). All numbers are in [`config.py`](config.py).

## Set up (Ubuntu 22.04)

```bash
sudo apt install -y python3-venv python3-pip
cd RoveR/mujoco_sim
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 selfcheck.py            # must end with "ALL CHECKS PASSED"
```

`selfcheck.py` confirms the model builds and weighs 18.14 kg, that the rover settles on all six wheels with the hand-calculated wheel loads, that the differential works, and that the crater terrain loads correctly. If anything fails, send its output.

## Run the tests

```bash
python3 run_tests.py --quick     # reduced sweep, a few minutes: try this first
python3 run_tests.py             # full campaign (roughly 15–40 min on CPU)
python3 run_tests.py drill       # one campaign only (obstacle | slope | traverse | drill)
python3 run_tests.py --report-only
```

Results go to `results/`:
- `report.html`: one self-contained file with all plots and tables (open in a browser, or print it to PDF for the report);
- `report.md` and `figures/*.png`;
- `<campaign>/*.csv`: full time series at 50 Hz (body pose, speed, slip, every wheel's speed, torque and normal load, rocker and bogie angles, power, energy);
- `<campaign>/summary.json`: one row of results per run.

Rendered snapshots need OpenGL. On a desktop session this works as is; over SSH or without a display use `MUJOCO_GL=egl python3 run_tests.py` (NVIDIA driver), or add `--no-images`.

## Drive it yourself

```bash
python3 drive.py                                        # mare crater field
python3 drive.py --scene terrain --kind highland --seed 2
python3 drive.py --scene terrain --auto                 # watch it follow the A* path
python3 drive.py --scene step --height 0.12
python3 drive.py --scene slope --angle 30 --heading cross
```
Arrow keys drive, Space stops, B parks (brakes), R resets. Telemetry (speed, pitch, roll, rocker angle, slip, power, lowest wheel load) prints in the terminal.

## How the model is built

- [`rover_model.py`](rover_model.py) reads `cad_model/lunar_rover.urdf` at run time, so a new Fusion export is picked up automatically.
- **Differential:** exact equality constraints, left rocker = −right rocker and gear = ½ × right rocker.
- **Rocker limits** ±8° (dome-nut clearance); bogie limits −24° / +31°.
- **Wheels:** rim plus 24 grousers, radius 51.75 mm to the tips (set `USE_GROUSERS = False` for smooth wheels).
- **Collisions:** capsules for the rocker and bogie arms and a box for the chassis belly (180 mm clearance). The CAD meshes are used for drawing only.
- **Motors:** 60 rpm 37 mm gearmotors. Speed loop with the DC torque–speed limit (stall 3.9 N·m, no-load 60 rpm); current and power from a linear current–torque model. Parking holds each wheel with a position servo (non-back-drivable gearbox).
- **Added masses:** drill sampler 3.71 kg (stowed, centre of gravity at x 287 mm, z 498 mm), battery 1.5 kg (x −150 mm) and 1.11 kg of electronics. Total 18.14 kg, centre of gravity x 56.6 mm, as in `docs/analysis/design_calcs_output.txt`.

## Limits to state in the report

MuJoCo treats the ground as rigid: wheel sinkage and soil shear (terramechanics) are represented only through the friction coefficient, so slip on loose regolith is underestimated. Not modelled: temperature, dust, the auger cutting the soil, and battery voltage sag. Assumed values are marked `ASSUMPTION` in `config.py`.
