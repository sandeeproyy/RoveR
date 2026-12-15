# REV01 detailed simulation report (0.30 m/s)

Generated 2026-12-16 by `mujoco_sim/report.py` (MuJoCo, lunar gravity).

Model: Fusion `Rover_Final.f3z` / `ROVER_final.step`, exported to `cad_model/lunar_rover_rev01.urdf` (16 links, 15 joints, 21.355633 kg visible mass).

## Run configuration

| setting | value |
|---|---|
| Report | REV01 detailed simulation report (0.30 m/s) |
| Generated | 2026-12-16T00:12:47 |
| Model | 16 links, 15 joints, REV01 final; 21.355633 kg visible mass |
| Model CoG (ground) | 46.33, −0.09, 280.07 mm |
| Drive speed | 0.30 m/s (software cap 0.32 m/s) |
| Regolith friction μ | 0.60 (loose sensitivity 0.45) |
| Rock / obstacle-face μ | 0.80 (high-grip sensitivity 1.20) |
| Gravity / timestep | 1.62 m/s² / 0.001 s |
| Campaigns | obstacle, slope, traverse, drill |
| Obstacle heights | 20, 30, 40, 50, 60, 80, 100, 120 mm |
| Slope angles / headings | 0, 5, 10, 15, 20, 25, 30, 35° / up, down, cross |
| Traverse | mare, highland; seeds 1, 2, 3 |
| Drill angles / headings | 0, 5, 10, 15, 20, 25, 30° / up, down, cross |
| Drill thrust limit | 10.0 N |
| Rendered snapshots | yes |
| Sensitivity reruns | yes |
| Run mode | full |

## Behaviour summary

This section describes what the rover actually did in every campaign: obstacles, slopes, crater traverses and drilling. It is generated from the saved run rows, so it always matches the tables and plots below.

- **step obstacle:** tested 20–120 mm; cleared 20, 30, 40, 50, 60, 80, 100 mm. Peak wheel torque 2.04 N·m, maximum body pitch 12.5°.
- **block obstacle:** tested 20–120 mm; cleared 20, 30, 40, 50, 60, 80, 100 mm. Peak wheel torque 1.69 N·m, maximum body pitch 7.5°.
- **Obstacle sensitivity:** the loose-regolith (μ = 0.45) and rough-rock-face (μ = 1.2) reruns show how traction, not motor torque, sets the climb limit.
- **Slope up:** highest successful angle 25°. At 30° the result was **slid back**, average speed -0.110 m/s, slip 141 %, lowest wheel load 0.00 N.
- **Slope down:** highest successful angle 30°. At 30° the result was **ok**, average speed 0.441 m/s, slip -66 %, lowest wheel load 0.00 N.
- **Slope cross:** highest successful angle 35°. At 30° the result was **ok**, average speed 0.266 m/s, slip 3 %, lowest wheel load 0.00 N.
- **Parked hold:** maximum creep in the 2 s brake-hold at 30° was 141.7 mm (the wheels are braked, but the gearbox cannot hold on that slope).
- **Traverse mare seed 1:** reached goal; drove 21.6 m of a 22.5 m planned path in 89 s; max pitch 6.1°, max roll 4.5°, mean slip 7 %, energy 40.9 mWh/m, 0 recovery/recoveries.
- **Traverse mare seed 2:** reached goal; drove 22.0 m of a 22.6 m planned path in 85 s; max pitch 21.1°, max roll 4.4°, mean slip 5 %, energy 38.5 mWh/m, 0 recovery/recoveries.
- **Traverse mare seed 3:** reached goal; drove 22.5 m of a 22.9 m planned path in 93 s; max pitch 6.3°, max roll 4.3°, mean slip 7 %, energy 42.1 mWh/m, 0 recovery/recoveries.
- **Traverse highland seed 1:** reached goal; drove 22.4 m of a 23.0 m planned path in 98 s; max pitch 13.3°, max roll 12.1°, mean slip 12 %, energy 44.7 mWh/m, 0 recovery/recoveries.
- **Traverse highland seed 2:** reached goal; drove 23.6 m of a 24.2 m planned path in 114 s; max pitch 24.6°, max roll 11.0°, mean slip 15 %, energy 50.3 mWh/m, 0 recovery/recoveries.
- **Traverse highland seed 3:** reached goal; drove 22.4 m of a 22.9 m planned path in 100 s; max pitch 13.7°, max roll 8.7°, mean slip 12 %, energy 45.8 mWh/m, 0 recovery/recoveries.
- **Drilling up:** safe thrust 0° 10.0 N, 5° 10.0 N, 10° 10.0 N, 15° 10.0 N, 20° 10.0 N, 25° 6.7 N, 30° 0.1 N.
- **Drilling down:** safe thrust 0° 10.0 N, 5° 10.0 N, 10° 10.0 N, 15° 10.0 N, 20° 10.0 N, 25° 6.7 N, 30° 0.0 N.
- **Drilling cross:** safe thrust 0° 10.0 N, 5° 10.0 N, 10° 10.0 N, 15° 10.0 N, 20° 8.3 N, 25° 5.3 N, 30° 1.8 N.
- **Drill limit:** safe thrust first drops below 10 N at cross 20° (8.3 N), and falls to 0.0 N at down 30°. The 10 N feed limit is therefore valid on slopes up to 15° in every direction, and up to 20° facing up or down the slope.

## Requirements check

**3 of 5 requirement checks pass.**

| requirement | result | details |
|---|---|---|
| Climb 100 mm obstacles | PASS | highest cleared: step 100 mm, one-side block 100 mm |
| Climb a 30° slope | FAIL | slid back, -0.110 m/s, slip 141 %, peak torque 20 % stall |
| Cross a 30° slope | PASS | ok, drifted 0.59 m sideways; lowest wheel load 0.00 N (an uphill wheel briefly unloads, but the rover does not tip) |
| Hold position parked on 30° | FAIL | creep 141.7 mm in 2 s with the wheels braked |
| Drill with the 10 N feed-thrust limit on slopes up to 15° | PASS | lowest safe thrust on 0-15° 10.0 N; level ground 10.0 N (no wheel off up to 10.0 N); rover weighs 34.6 N on the Moon |

## Key findings

- 100 mm step: cleared, peak wheel torque 2.04 N·m (30 % of stall), body pitch up to 12.5°.
- Wheel loads on level ground (lunar): front 7.8 N, mid 4.4 N, rear 5.1 N per wheel: the front wheels carry 45 % of the weight (drill mast at the front). A step taller than the wheel radius (103 mm) meets the front wheel above its axle, so the wheel has to be lifted by friction on the vertical face alone: face friction × push from the other wheels must exceed the front-wheel load. That is why the cleared height stops near the wheel radius.
- Steepest slope climbed: 25°.
- Crater traverse, mare: 3/3 runs reached the goal.
- Crater traverse, highland: 3/3 runs reached the goal.
- Drilling: on level ground no wheel leaves the ground up to the 10 N REV01 feed-thrust limit.
- Drilling on a 30° slope (worst heading): about 0.03 N.

## 1. Obstacle climbing

The rover drives at 0.3 m/s into a full-width step, and into a 300 mm long block under the left wheels only (tests the differential). It passes when the rear wheels are over the obstacle; it fails if no progress is made for 8 s. Rows with ground μ = 0.45 are the loose-regolith sensitivity case; rows with face μ = 1.2 stand for a rough rock that the grousers can key into.

![obstacle_summary.png](figures/obstacle_summary.png)

![obstacle_step100_timeseries.png](figures/obstacle_step100_timeseries.png)

![step_50mm.png](obstacle/step_50mm.png)

![step_100mm.png](obstacle/step_100mm.png)

![block_50mm.png](obstacle/block_50mm.png)

![block_100mm.png](obstacle/block_100mm.png)

| obstacle | height (mm) | μ ground / face | result | peak torque (N·m) | % stall | max pitch (°) | max bogie (°) | energy (Wh) |
|---|---|---|---|---|---|---|---|---|
| step | 20 | 0.6 / 0.8 | cleared | 0.74 | 11 | 2.5 | 2.7 | 0.055 |
| step | 30 | 0.6 / 0.8 | cleared | 0.80 | 12 | 3.8 | 4.0 | 0.055 |
| step | 40 | 0.6 / 0.8 | cleared | 0.79 | 11 | 5.1 | 5.2 | 0.058 |
| step | 50 | 0.6 / 0.8 | cleared | 1.11 | 16 | 6.3 | 6.6 | 0.059 |
| step | 60 | 0.6 / 0.8 | cleared | 1.26 | 18 | 7.5 | 7.9 | 0.061 |
| step | 80 | 0.6 / 0.8 | cleared | 1.46 | 21 | 10.0 | 10.2 | 0.067 |
| step | 100 | 0.6 / 0.8 | cleared | 2.04 | 30 | 12.5 | 12.9 | 0.070 |
| step | 120 | 0.6 / 0.8 | stuck | 1.43 | 21 | 1.8 | 7.0 | 0.139 |
| block | 20 | 0.6 / 0.8 | cleared | 1.07 | 16 | 1.5 | 5.2 | 0.067 |
| block | 30 | 0.6 / 0.8 | cleared | 0.90 | 13 | 2.3 | 7.7 | 0.068 |
| block | 40 | 0.6 / 0.8 | cleared | 0.98 | 14 | 3.2 | 10.2 | 0.071 |
| block | 50 | 0.6 / 0.8 | cleared | 1.30 | 19 | 3.8 | 12.8 | 0.072 |
| block | 60 | 0.6 / 0.8 | cleared | 1.60 | 23 | 4.7 | 15.5 | 0.073 |
| block | 80 | 0.6 / 0.8 | cleared | 1.46 | 21 | 6.1 | 20.4 | 0.080 |
| block | 100 | 0.6 / 0.8 | cleared | 1.69 | 25 | 7.5 | 24.7 | 0.081 |
| block | 120 | 0.6 / 0.8 | turned away | 1.42 | 21 | 0.9 | 7.0 | 0.065 |
| step | 40 | 0.45 / 0.8 | cleared | 1.29 | 19 | 5.1 | 5.2 | 0.059 |
| step | 100 | 0.45 / 0.8 | cleared | 1.60 | 23 | 12.5 | 12.9 | 0.071 |
| block | 40 | 0.45 / 0.8 | cleared | 1.22 | 18 | 3.0 | 10.3 | 0.069 |
| block | 100 | 0.45 / 0.8 | cleared | 1.46 | 21 | 7.9 | 24.7 | 0.078 |
| step | 60 | 0.6 / 1.2 | cleared | 1.17 | 17 | 7.5 | 7.8 | 0.061 |
| step | 100 | 0.6 / 1.2 | cleared | 1.83 | 27 | 12.5 | 12.8 | 0.069 |
| block | 60 | 0.6 / 1.2 | cleared | 1.52 | 22 | 4.8 | 15.6 | 0.073 |
| block | 100 | 0.6 / 1.2 | cleared | 1.48 | 22 | 7.5 | 24.6 | 0.079 |

## 2. Slopes

Inclined regolith plane, 0–35°. The rover is first parked for 2 s (brake hold), then drives 2.5 m straight up, straight down, or across the slope (left side downhill).

![slope_summary.png](figures/slope_summary.png)

![up_30deg.png](slope/up_30deg.png)

![down_30deg.png](slope/down_30deg.png)

![cross_30deg.png](slope/cross_30deg.png)

| heading | slope (°) | result | speed (m/s) | slip (%) | peak torque (% stall) | mean torque (N·m) | min wheel load (N) | parked creep (mm) | energy (Wh) |
|---|---|---|---|---|---|---|---|---|---|
| up | 0 | ok | 0.273 | 2 | 6 | 0.17 | 0.97 | 0.0 | 0.087 |
| up | 5 | ok | 0.266 | 4 | 7 | 0.22 | 0.68 | 0.2 | 0.094 |
| up | 10 | ok | 0.259 | 6 | 9 | 0.26 | 0.59 | 0.6 | 0.101 |
| up | 15 | ok | 0.251 | 9 | 9 | 0.31 | 0.48 | 0.9 | 0.110 |
| up | 20 | ok | 0.235 | 14 | 10 | 0.34 | 0.00 | 1.3 | 0.124 |
| up | 25 | ok | 0.187 | 31 | 14 | 0.35 | 0.00 | 4.3 | 0.165 |
| up | 30 | slid back | -0.110 | 141 | 20 | 0.28 | 0.00 | 125.5 | 0.263 |
| up | 35 | slid back | -0.648 | 380 | 27 | 0.30 | 0.00 | 390.1 | 0.046 |
| down | 0 | ok | 0.273 | 2 | 6 | 0.17 | 0.97 | 0.0 | 0.087 |
| down | 5 | ok | 0.278 | 0 | 7 | 0.13 | 1.22 | 0.3 | 0.080 |
| down | 10 | ok | 0.282 | -1 | 6 | 0.12 | 0.98 | 0.7 | 0.080 |
| down | 15 | ok | 0.288 | -4 | 6 | 0.14 | 0.49 | 1.2 | 0.082 |
| down | 20 | ok | 0.297 | -7 | 8 | 0.14 | 0.36 | 2.2 | 0.081 |
| down | 25 | ok | 0.315 | -14 | 11 | 0.15 | 0.00 | 4.9 | 0.080 |
| down | 30 | ok | 0.441 | -66 | 20 | 0.19 | 0.00 | 141.7 | 0.064 |
| down | 35 | slid down | 0.692 | -160 | 18 | 0.28 | 0.00 | 388.8 | 0.042 |
| cross | 0 | ok | 0.273 | 2 | 6 | 0.17 | 0.97 | 0.0 | 0.087 |
| cross | 5 | ok | 0.273 | 2 | 7 | 0.17 | 0.96 | 0.2 | 0.087 |
| cross | 10 | ok | 0.272 | 2 | 7 | 0.17 | 0.75 | 0.4 | 0.087 |
| cross | 15 | ok | 0.272 | 2 | 7 | 0.18 | 0.08 | 0.6 | 0.086 |
| cross | 20 | ok | 0.272 | 2 | 6 | 0.17 | 0.00 | 0.8 | 0.085 |
| cross | 25 | ok | 0.273 | 1 | 6 | 0.16 | 0.00 | 1.1 | 0.083 |
| cross | 30 | ok | 0.266 | 3 | 6 | 0.15 | 0.00 | 1.9 | 0.083 |
| cross | 35 | ok | 0.252 | -53 | 9 | 0.15 | 0.00 | 274.5 | 0.090 |
| up | 30 | slid back | -0.717 | 397 | 19 | 0.25 | 0.00 | 407.2 | 0.039 |

## 3. Crater-field traverse

24 × 24 m procedurally generated lunar terrain: craters with a power-law size distribution (0.6–7 m, depth/diameter 0.08–0.20, raised rims), fractal surface roughness and an exponential rock population. An A* planner avoids slopes above 22° and rocks taller than 70 mm; the rover then drives the path at 0.30 m/s with a pure-pursuit controller, backing up if it stops making progress.

![traverse_maps.png](figures/traverse_maps.png)

![traverse_timeseries.png](figures/traverse_timeseries.png)

![mare_seed1.png](traverse/mare_seed1.png)

![mare_seed2.png](traverse/mare_seed2.png)

![mare_seed3.png](traverse/mare_seed3.png)

![highland_seed1.png](traverse/highland_seed1.png)

![highland_seed2.png](traverse/highland_seed2.png)

![highland_seed3.png](traverse/highland_seed3.png)

| terrain | seed | result | path (m) | driven (m) | time (s) | max pitch (°) | max roll (°) | mean slip (%) | energy (mWh/m) | recoveries | craters | rocks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mare | 1 | reached goal | 22.5 | 21.56 | 89 | 6.1 | 4.5 | 7 | 40.9 | 0 | 13 | 78 |
| mare | 2 | reached goal | 22.65 | 22.0 | 85 | 21.1 | 4.4 | 5 | 38.5 | 0 | 20 | 61 |
| mare | 3 | reached goal | 22.86 | 22.46 | 93 | 6.3 | 4.3 | 7 | 42.1 | 0 | 24 | 64 |
| highland | 1 | reached goal | 22.98 | 22.39 | 98 | 13.3 | 12.1 | 12 | 44.7 | 0 | 28 | 179 |
| highland | 2 | reached goal | 24.17 | 23.6 | 114 | 24.6 | 11.0 | 15 | 50.3 | 0 | 38 | 171 |
| highland | 3 | reached goal | 22.95 | 22.39 | 100 | 13.7 | 8.7 | 12 | 45.8 | 0 | 44 | 179 |

## 4. Drilling stability

Rover parked (wheels braked) on 0–30°. The auger thrust is ramped from 0 to 10 N over 12 s with the 0.98 N·m auger reaction torque. The soil pushes the auger, and so the rover, upwards along the chassis Z axis at the drill axis (x = 320 mm). The safe thrust is the lowest of: first wheel unloaded, 5 mm of sliding, or tipping.

![drill_capacity.png](figures/drill_capacity.png)

![drill_wheel_loads.png](figures/drill_wheel_loads.png)

![up_00deg.png](drill/up_00deg.png)

| heading | slope (°) | first wheel lift (N) | which wheel | slides 5 mm (N) | tips (N) | safe thrust (N) |
|---|---|---|---|---|---|---|
| up | 0 | — | — | — | — | 10.0 |
| up | 5 | — | — | — | — | 10.0 |
| up | 10 | — | — | — | — | 10.0 |
| up | 15 | — | — | — | — | 10.0 |
| up | 20 | — | — | — | — | 10.0 |
| up | 25 | 7.4 | front_right | 6.7 | — | 6.7 |
| up | 30 | 0.4 | mid_right | 0.1 | 10.0 | 0.1 |
| down | 0 | — | — | — | — | 10.0 |
| down | 5 | — | — | — | — | 10.0 |
| down | 10 | — | — | — | — | 10.0 |
| down | 15 | — | — | — | — | 10.0 |
| down | 20 | — | — | — | — | 10.0 |
| down | 25 | 7.6 | rear_left | 6.7 | — | 6.7 |
| down | 30 | 0.2 | rear_left | 0.0 | — | 0.0 |
| cross | 0 | — | — | — | — | 10.0 |
| cross | 5 | — | — | — | — | 10.0 |
| cross | 10 | — | — | — | — | 10.0 |
| cross | 15 | — | — | — | — | 10.0 |
| cross | 20 | 8.5 | front_right | 8.3 | — | 8.3 |
| cross | 25 | 6.1 | front_right | 5.3 | — | 5.3 |
| cross | 30 | 2.6 | front_left | 1.8 | — | 1.8 |

## Assumptions and limits

- Gravity 1.62 m/s². Rigid ground: MuJoCo does not model wheel sinkage or soil shear (terramechanics); regolith is represented by a friction coefficient of 0.6 (loose case 0.45), rock/step 0.8.
- Rover geometry, link masses and inertias from the final Fusion export (cad_model/lunar_rover_rev01.urdf, REV01: 16 links, 15 joints, 179 visible STEP solids). The bevel differential is an exact constraint (left rocker = −right rocker, gear = 0.5 × right rocker).
- The model is the final Fusion assembly Rover_Final.f3z / ROVER_final.step: battery (1.500 kg) and electronics (0.500 kg) are included in base_link in the CAD, so no lumped payloads are added; total 21.356 kg. The drill sampler is articulated (mast fold, 526 mm lead-screw feed, 300 rpm auger, transfer chute).
- Drive motors: final 177 g gearmotors; the simulation caps wheel torque at the selected IG32-class rated 6.865 N·m and wheel speed at 3.141593 rad/s (URDF effort/velocity), with a linear torque–speed curve and a current model using 5.5 A stall current (assumed). Drill feed limit 10 N, auger torque 0.981 N·m.
- Wheels are 206.3 mm PETG wheels over 24 grousers (contact radius 103.15 mm, 70 mm tread). The URDF collision is a smooth cylinder; the MuJoCo campaign uses rim + grouser primitives, two chassis boxes for base_link, and one convex hull per remaining link (collision/hulls.json).
- Not simulated: thermal environment, dust, soil cutting by the auger, communication delay, battery voltage sag.