# Lunar test campaign (MuJoCo) — REV01

Tests the REV01 rover, built from the final Fusion CAD export in [`../cad_model`](../cad_model) (`Rover_Final.f3z` / `ROVER_final.step`, 16 links, 15 joints, 21.356 kg), in a simulated lunar environment, and writes a report with plots and pass/fail checks against the mission requirements.

| Campaign | What happens | What you get |
|---|---|---|
| **Obstacle** | Drives into a full-width step and a block under the left wheels only (tests the differential), 20–120 mm (plus loose-regolith and high-grip-rock sensitivity runs) | cleared / stuck, peak motor torque (% of cap), body pitch, rocker and bogie angles, wheel loads |
| **Slope** | Parks on 0–35° regolith (brake hold), then drives up, down and across | speed, slip, motor torque vs rated cap, lowest wheel load (tip margin), parked creep |
| **Traverse** | 24 × 24 m crater and rock field ("mare" and "highland", 3 seeds each), A* path, pure-pursuit driving | reached goal / stuck / tipped, path maps, pitch and roll, slip, energy per metre |
| **Drill** | Parked on 0–30°, auger thrust ramped 0 → 10 N (REV01 feed-thrust limit) with 0.981 N·m reaction torque | thrust at which a wheel lifts, the rover slides or tips; checked against the 10 N feed limit |

The lunar environment: gravity 1.62 m/s², black sky, low sun with hard shadows, regolith friction μ = 0.6 (loose case 0.45), rocks μ = 0.8, procedural craters (power-law sizes, raised rims) and rocks (exponential sizes). All numbers are in [`config.py`](config.py).

## Set up

**Windows (Anaconda Prompt)**
```bat
git clone https://github.com/sandeeproyy/RoveR.git
cd RoveR\mujoco_sim
pip install -r requirements.txt
python selfcheck.py
```

**Ubuntu 22.04**
```bash
sudo apt install -y python3-venv python3-pip
git clone https://github.com/sandeeproyy/RoveR.git && cd RoveR/mujoco_sim
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 selfcheck.py             # must end with "ALL CHECKS PASSED"
```

`selfcheck.py` confirms the model builds and weighs what the CAD says (21.356 kg, with the 1.500 kg battery, 0.500 kg electronics box and covers already in `base_link`), that `base_link` is a free-floating body with all 16 link masses preserved from the URDF, that mimic constraints and visual/collider separation are in place with no rover self-collisions, that the rover settles on all six wheels with the hand-calculated wheel loads, that the differential works, and that the crater terrain loads correctly. If anything fails, send its output.

## Launcher window (no typing)

```bat
Launch Lunar Rover.bat        ::  Windows: double-click, or from this folder
python launcher.py            ::  Windows
python3 launcher.py           ::  Linux (once: sudo apt install python3-tk)
```

Everything is in the window, so a demo needs no terminal:

- **Drive the rover** tab — choose the scene, terrain type/seed, obstacle height, slope angle and direction, ground friction, and auto-drive; then **Drive**, **Test the controller** or **Self-check the model**.
- **Test campaign & report** tab — tick which campaigns to run and set the drive speed, regolith and rock friction, every sweep (obstacle heights, slope angles, headings, traverse seeds, drill angles, thrust limit), the report title, quick/full mode, rendered snapshots and sensitivity reruns. Presets: **quick demo (0.30 m/s)**, **full campaign** and **near-limit (0.32 m/s)**.
- **Report & notes** tab — open `report.html` or `report.md`, open the results folder, rebuild the report from saved results, or re-run the self-check.

The scripts' output appears live in the console at the bottom; **Stop** ends a run. `python launcher.py --smoke` builds and closes the window once, for testing.

## Run the tests

```bash
python3 run_tests.py --quick                # reduced sweep, a few minutes: try this first
python3 run_tests.py                        # full campaign (roughly 15–40 min on CPU), 0.30 m/s
python3 run_tests.py --speed 0.30           # nominal demo speed (cap 0.32 m/s)
python3 run_tests.py --speed 0.32           # just below the limit
python3 run_tests.py drill                  # one campaign only (obstacle | slope | traverse | drill)
python3 run_tests.py --report-only          # rebuild the report from saved results
```

Every campaign setting can be overridden, e.g.
`python3 run_tests.py --quick --speed 0.30 --obstacle-heights 30,50,80,100 --slope-angles 0,15,30 --headings up,down,cross --traverse-seeds 1 --drill-angles 0,15,30`.
The chosen settings are saved to `results/run_config.json`, and the report is rebuilt from that file plus the saved rows, so its text always matches the run that produced it.

Results go to `results/`:
- `report.html`: one self-contained file with all plots and tables (open in a browser, or print it to PDF for the report);
- `report.md` and `figures/*.png`;
- `run_config.json`: the exact settings used for the run, so the report can be rebuilt and always matches;
- `<campaign>/*.csv`: full time series at 50 Hz (body pose, speed, slip, every wheel's speed, torque and normal load, rocker and bogie angles, power, energy, drill depth/feed/thrust);
- `<campaign>/summary.json`: one row of results per run.

The full 0.30 m/s campaign of 16 Dec 2026 is archived in [`../docs/simulation/rev01_0p30/`](../docs/simulation/rev01_0p30/) (`report.html`, `report.md`, figures and summary rows).

Rendered snapshots need OpenGL. On a desktop session this works as is; over SSH or without a display use `MUJOCO_GL=egl python3 run_tests.py` (NVIDIA driver), or add `--no-images`.

## Drive it yourself (Xbox controller or keyboard)

Plug in or pair the Xbox controller before starting. On Windows it is read directly through XInput (nothing extra to install); on Linux `pygame` (in requirements.txt) reads it. Same button layout on both. Check it first:

```bash
python drive.py --test-gamepad     # prints throttle / steer / buttons live, buzzes on each button press
```

```bash
python drive.py                                  # test track: 50 mm block, 80 mm step, 100 mm block, 20/25 deg ramps, rocks
python drive.py --scene terrain --kind highland --seed 2
python drive.py --scene terrain --auto           # watch it follow the A* path (Start toggles it)
python drive.py --scene step --height 0.10
python drive.py --scene slope --angle 30 --heading cross
```

| Xbox control | Action |
|---|---|
| Right trigger / Left trigger | forward / reverse (analog) |
| Left stick | up/down also drives, left/right steers (skid steer) |
| A | park brake on / off |
| B | stop |
| X | reset to the start |
| Y | camera: chase → side → free mouse |
| LB / RB | lower / raise the speed limit (top 0.32 m/s) |
| Start | auto-drive along the planned path (terrain scenes) |
| **Right stick up / down** | **drill: raise / lower the auger (lead-screw feed)** |
| **Right-stick click or D-pad right** | **auger on / off (300 rpm)** |
| **D-pad left** | **sample chute: under the auger ↔ tilted away (−50°, CAD limit)** |
| **D-pad down / up** | **fold the mast back / deploy it** |

Keyboard drill keys: J lower, U raise (press again to stop), K auger, C chute, M mast.

The drill works as designed, including the interlocks: the auger goes down only with the chute swung away and the mast deployed; the chute and the mast move only with the auger at the top; the rover stays parked while the auger is in the ground. A simple regolith model resists the auger (more with depth, six times more if the auger isn't turning), and its reaction goes back through the lead screw, so pushing too hard lifts the front wheels, as in the drilling-stability test. The panel shows depth, thrust (and its 10 N limit), auger speed and torque.

Keyboard: arrow keys drive, Space stops, B parks, R resets. Live telemetry (mode, speed, pitch, roll, rocker and bogie angles, slip, power, highest wheel torque as % of cap, lowest wheel load) is shown in the viewer and printed in the terminal; the controller rumbles when pitch or roll passes 25° or a wheel leaves the ground.

Linux: if the controller is not found, check that `ls /dev/input/js*` shows it (Xbox One/Series over Bluetooth needs the `xpadneo` driver). Windows: wired or Xbox Wireless Adapter/Bluetooth all work through XInput.

## Current model: REV01

`config.DESIGN = "rev01"`. REV01 is the single current design; the earlier REV00 as-built/improved switch, design study and archived campaign results remain in `docs/simulation/` for history. `design_study.py` is kept as a legacy REV00 script only.

## How the model is built

- [`rover_model.py`](rover_model.py) reads `cad_model/lunar_rover_rev01.urdf` at run time, so a new Fusion export is picked up automatically. `base_link` is a real free-floating body (`<freejoint>`), all 16 link bodies carry the URDF masses/inertias, and visuals are non-colliding mesh geoms.
- **Differential:** exact equality constraints from the URDF `<mimic>` tags: left rocker = −right rocker and gear = ½ × right rocker.
- **Rocker limits** ±8° (dome-nut clearance); bogie limits −24° / +31°.
- **Geometry and masses:** every visible solid of the final Fusion export `Rover_Final.f3z` / `ROVER_final.step` (179 solids, 82 top-level components; hidden Fusion-only `pipe` + `626-ZZ` excluded), with masses and inertias computed from the STEP solids × assigned material densities. The parts-list leaf roll-up is 21.355633 kg. The articulated drill sampler is four links: mast (2.279 kg, folds about the fold gearmotors; +Y, −90°…0), carriage (0.861 kg, slides on the lead screw −0.526…0 m), auger (0.259 kg, spins about +Z, 300 rpm) and transfer chute (0.0129 kg, 0…−50°); joints `mast_fold_joint`, `drill_feed_joint`, `auger_spin_joint` and `chute_tilt_joint` match the CAD.
- **Wheels:** 206.3 mm PETG wheels over 24 grousers (103.15 mm contact radius), 70 mm tread, 0.626564 kg each (0.617962 kg tire + 0.008602 kg hub), track 0.473 m. The URDF collision is a smooth cylinder; the MuJoCo campaign uses a rim cylinder + 24 grouser boxes (14 mm tall) as primitives so the rover can key onto step edges.
- **Collisions:** `make_collision.py` writes `collision/hulls.json` from the final STLs: one convex hull each for rockers, bogies, `diff_gear`, `drill_mast`, `drill_carriage` and `transfer_chute`; `base_link` uses two boxes (chassis hull and front hinge/fold-gearmotor cluster); `auger` has no ground collider (it meets the soil model). Re-run `make_collision.py` after a CAD re-export (`pip install scipy`). Rover colliders use `contype=1, conaffinity=2` and world geoms `contype=2, conaffinity=1`, so rover–rover self-collision is disabled while ground/obstacle contact is kept.
- **Motors:** final 177 g gearmotors (six drive + auger). The speed loop uses the DC torque–speed limit capped at the selected IG32-class rated effort 6.865 N·m and rated speed 3.141593 rad/s (30 rpm; 0.324 m/s at 103.15 mm); current and power come from a linear current–torque model. Parking holds each wheel with a position servo (non-back-drivable gearbox). The drill uses the URDF limits: fold 7 N·m at 0.5 rad/s, feed 10 N at 10 mm/s, auger 0.981 N·m at 300 rpm, chute 0.2 N·m at 6 rad/s.
- **No added payloads:** the final CAD includes the battery (1.500 kg) and electronics box (0.500 kg) in `base_link`. Total 21.355633 kg, centre of gravity (46.33, −0.09, 280.07) mm in the ground frame.

## Limits to state in the report

MuJoCo treats the ground as rigid: wheel sinkage and soil shear (terramechanics) are represented only through the friction coefficient, so slip on loose regolith is underestimated. Not modelled: temperature, dust, the auger cutting the soil, and battery voltage sag. Assumed values are marked `ASSUMPTION` in `config.py`.
