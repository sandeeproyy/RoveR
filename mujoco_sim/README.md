# Lunar test campaign (MuJoCo)

Tests the real rover, built from the Fusion CAD export in [`../cad_model`](../cad_model), in a simulated lunar environment, and writes a report with plots and pass/fail checks against the mission requirements.

| Campaign | What happens | What you get |
|---|---|---|
| **Obstacle** | Drives into a full-width step and a block under the left wheels only (tests the differential), 20–120 mm (plus loose-regolith and high-grip-rock sensitivity runs) | cleared / stuck, peak motor torque (% of stall), body pitch, rocker and bogie angles, wheel loads |
| **Slope** | Parks on 0–35° regolith (brake hold), then drives up, down and across | speed, slip, motor torque vs rated and stall, lowest wheel load (tip margin), parked creep |
| **Traverse** | 24 × 24 m crater and rock fields ("mare" and "highland", 3 seeds each), A* path, pure-pursuit driving | reached goal / stuck / tipped, path maps, pitch and roll, slip, energy per metre |
| **Drill** | Parked on 0–30°, auger thrust ramped 0 → 74 N with 1 N·m reaction torque | thrust at which a wheel lifts, the rover slides or tips; checked against the feed-thrust limit |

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
(Until pull request #1 is merged, add `-b cad-model-and-mujoco-sim` to `git clone`.)

`selfcheck.py` confirms the model builds and weighs what the CAD says (16.61 kg + 2.0 kg battery and electronics = 18.61 kg), that the rover settles on all six wheels with the hand-calculated wheel loads, that the differential works, and that the crater terrain loads correctly. If anything fails, send its output.

## Launcher window (no typing)

```bash
python launcher.py        # Windows
python3 launcher.py       # Linux (once: sudo apt install python3-tk)
```
Pick the design (as built / improved) and the scene, then press **Drive**, **Test controller**, **Self-check**, **Run test campaign**, **Design study** or **Open report**. The scripts' output appears in the window; **Stop** ends a run.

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

## Drive it yourself (Xbox controller or keyboard)

Plug in or pair the Xbox controller before starting. On Windows it is read directly through XInput (nothing extra to install); on Linux `pygame` (in requirements.txt) reads it. Same button layout on both. Check it first:

```bash
python drive.py --test-gamepad     # prints throttle / steer / buttons live, buzzes on each button press
```

```bash
python drive.py                                  # test track: 50 mm block, 80 mm step, 100 mm block, 20/25 deg ramps, rocks
python drive.py --design improved                # same with the 206 mm wheels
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

The drill works as designed, including the interlocks: the auger goes down only with the chute swung away and the mast deployed; the chute and the mast move only with the auger at the top; the rover stays parked while the auger is in the ground. A simple regolith model resists the auger (more with depth, six times more if the auger isn't turning), and its reaction goes back through the lead screw, so pushing too hard lifts the front wheels, as in the drilling-stability test. The panel shows depth, thrust (and its limit), auger speed and torque.

Keyboard: arrow keys drive, Space stops, B parks, R resets. Live telemetry (mode, speed, pitch, roll, rocker and bogie angles, slip, power, highest wheel torque as % of stall, lowest wheel load) is shown in the viewer and printed in the terminal; the controller rumbles when pitch or roll passes 25° or a wheel leaves the ground.

Linux: if the controller is not found, check that `ls /dev/input/js*` shows it (Xbox One/Series over Bluetooth needs the `xpadneo` driver). Windows: wired or Xbox Wireless Adapter/Bluetooth all work through XInput.

## Two designs

`--design as_built` (default) is the Fusion master exactly. `--design improved` applies the design-study changes listed in `config.DESIGN_CHANGES` (206 mm wheels, 10 N drill thrust limit, 0.32 m/s speed cap). The same option works for `run_tests.py`, which then writes to `results_improved/`. `design_study.py` reruns the failing tests for each candidate change (speed, ballast, wheel size, soil traction).

## How the model is built

- [`rover_model.py`](rover_model.py) reads `cad_model/lunar_rover.urdf` at run time, so a new Fusion export is picked up automatically.
- **Differential:** exact equality constraints, left rocker = −right rocker and gear = ½ × right rocker.
- **Rocker limits** ±8° (dome-nut clearance); bogie limits −24° / +31°.
- **Geometry and masses:** every visible solid of the Fusion master `ROVER_MASTER_REV00`, grouped by the part it moves with; masses and inertias from Fusion with the CAD materials. The drill sampler (3.41 kg) is split into its moving parts by `cad_model/split_drill.py`: mast (2.27 kg, folds about the fold gearmotors), carriage (0.90 kg, slides on the Tr8×2 lead screw, 525 mm travel), auger (0.23 kg, spins) and sample chute (servo, 0 to −50°); the joint axes and limits match the CAD joints `mast-fold`, `drill-feed-slider`, `auger-spin` and `chute-tilt`.
- **Wheels:** wheel-lunar-v2 from the CAD: 103 mm over the grousers, 70 mm tread, 24 grousers 7 mm tall.
- **Collisions:** convex pieces cut from the CAD meshes (`make_collision.py` → `collision/hulls.json`): one per bar, bracket, motor and plate, one per grouser, and the wheel rim in 48 sectors. Re-run `make_collision.py` after a CAD re-export.
- **Motors:** 60 rpm 37 mm gearmotors. Speed loop with the DC torque–speed limit (stall 3.9 N·m, no-load 60 rpm); current and power from a linear current–torque model. Parking holds each wheel with a position servo (non-back-drivable gearbox).
- **Added masses (not in the CAD yet):** battery 1.5 kg (x −150 mm) and electronics/wiring 0.5 kg. Total 18.61 kg, centre of gravity (54.1, −1.6, 254.8) mm.

## Limits to state in the report

MuJoCo treats the ground as rigid: wheel sinkage and soil shear (terramechanics) are represented only through the friction coefficient, so slip on loose regolith is underestimated. Not modelled: temperature, dust, the auger cutting the soil, and battery voltage sag. Assumed values are marked `ASSUMPTION` in `config.py`.
