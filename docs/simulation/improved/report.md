# Lunar rover simulation report: improved design

Generated 2026-12-14 by `mujoco_sim/report.py` (MuJoCo, lunar gravity).

## Design changes from the CAD

- Wheels 206 mm diameter (was 103 mm), same 70 mm tread, 24 grousers scaled to 14 mm; wheel mass scaled with area (4 x 142 g = 570 g each). Climbing a step needs a wheel radius larger than the step: 103 mm wheels stop at 50 mm, 155 mm wheels at 80 mm, 206 mm wheels clear 100 mm (design_study.py).
- Drill feed thrust limited to 10 N by the feed motor current limit (was 74 N, an Earth value). The rover weighs about 30-35 N on the Moon; above about 14 N of thrust a wheel lifts off.
- Drive speed capped at 0.32 m/s in software (MAX_DRIVE_SPEED; requirement MR-07 <= 0.35 m/s): with 206 mm wheels the 60 rpm motors could reach 0.65 m/s.
- Kept: 60 rpm gearmotors (peak torque stays below 40 % of stall with the bigger wheels), mass, drive speed. Slower driving (0.08 m/s) and 5 kg of ballast were tested and changed nothing: climbing and slope holding are limited by traction (friction), which scales with weight.

## Requirements check

| requirement | result | details |
|---|---|---|
| Climb 100 mm obstacles | PASS | highest cleared: step 100 mm, one-side block 100 mm |
| Climb a 30° slope | FAIL | slid back, -0.173 m/s, slip 223 %, peak torque 37 % stall |
| Cross a 30° slope | FAIL | ok, lowest wheel load 0.00 N, drifted 0.35 m sideways |
| Hold position parked on 30° | FAIL | creep 196.8 mm in 2 s with the wheels braked |
| Drill with the 10 N feed-thrust limit on slopes up to 15° | PASS | lowest safe thrust on 0-15° 11.6 N; level ground 15.7 N (first wheel off at 15.7 N, front_left); rover weighs 34.3 N on the Moon |

## Key findings

- 100 mm step: cleared, peak wheel torque 1.53 N·m (39 % of stall), body pitch up to 12.4°.
- Wheel loads on level ground (lunar): front 7.8 N, mid 4.4 N, rear 5.0 N per wheel: the front wheels carry 45 % of the weight (drill mast at the front). A step taller than the wheel radius (103 mm) meets the front wheel above its axle, so the wheel has to be lifted by friction on the vertical face alone: face friction × push from the other wheels must exceed the front-wheel load. That is why the cleared height stops near the wheel radius.
- Steepest slope climbed: 25°.
- Crater traverse, mare: 3/3 runs reached the goal.
- Crater traverse, highland: 3/3 runs reached the goal.
- Drilling: on level ground the rover can push the auger with about 16 N before a wheel leaves the ground; the 74 N design thrust assumed Earth gravity.
- Drilling on a 30° slope (worst heading): about 0 N.

## 1. Obstacle climbing

The rover drives at 0.15 m/s into a full-width step, and into a 300 mm long block under the left wheels only (tests the differential). It passes when the rear wheels are over the obstacle; it fails if no progress is made for 8 s. Rows with ground μ = 0.45 are the loose-regolith sensitivity case; rows with face μ = 1.2 stand for a rough rock that the grousers can key into.

![obstacle_summary.png](figures/obstacle_summary.png)

![obstacle_step100_timeseries.png](figures/obstacle_step100_timeseries.png)

![step_50mm.png](obstacle/step_50mm.png)

![step_100mm.png](obstacle/step_100mm.png)

![block_50mm.png](obstacle/block_50mm.png)

![block_100mm.png](obstacle/block_100mm.png)

| obstacle | height (mm) | μ ground / face | result | peak torque (N·m) | % stall | max pitch (°) | max bogie (°) | energy (Wh) |
|---|---|---|---|---|---|---|---|---|
| step | 20 | 0.6 / 0.8 | cleared | 0.64 | 16 | 2.5 | 2.6 | 0.085 |
| step | 30 | 0.6 / 0.8 | cleared | 0.81 | 21 | 3.8 | 3.9 | 0.089 |
| step | 40 | 0.6 / 0.8 | cleared | 1.10 | 28 | 5.0 | 5.2 | 0.093 |
| step | 50 | 0.6 / 0.8 | cleared | 1.05 | 27 | 6.3 | 6.4 | 0.098 |
| step | 60 | 0.6 / 0.8 | cleared | 1.24 | 32 | 7.5 | 7.7 | 0.100 |
| step | 80 | 0.6 / 0.8 | cleared | 1.43 | 37 | 10.0 | 10.2 | 0.118 |
| step | 100 | 0.6 / 0.8 | cleared | 1.53 | 39 | 12.4 | 12.7 | 0.143 |
| step | 120 | 0.6 / 0.8 | stuck | 1.43 | 37 | 0.7 | 2.6 | 0.166 |
| block | 20 | 0.6 / 0.8 | cleared | 1.11 | 28 | 1.3 | 5.1 | 0.114 |
| block | 30 | 0.6 / 0.8 | cleared | 1.05 | 27 | 2.0 | 7.7 | 0.117 |
| block | 40 | 0.6 / 0.8 | cleared | 1.18 | 30 | 2.7 | 10.2 | 0.122 |
| block | 50 | 0.6 / 0.8 | cleared | 1.24 | 32 | 3.5 | 12.8 | 0.124 |
| block | 60 | 0.6 / 0.8 | cleared | 1.33 | 34 | 4.2 | 15.3 | 0.126 |
| block | 80 | 0.6 / 0.8 | cleared | 1.42 | 36 | 5.8 | 20.3 | 0.135 |
| block | 100 | 0.6 / 0.8 | cleared | 1.41 | 36 | 7.3 | 24.6 | 0.155 |
| block | 120 | 0.6 / 0.8 | stuck | 1.65 | 42 | 0.4 | 2.4 | 0.196 |
| step | 40 | 0.45 / 0.8 | cleared | 1.27 | 33 | 5.0 | 5.1 | 0.096 |
| step | 100 | 0.45 / 0.8 | cleared | 1.49 | 38 | 12.4 | 12.7 | 0.147 |
| block | 40 | 0.45 / 0.8 | cleared | 1.23 | 32 | 2.7 | 10.2 | 0.115 |
| block | 100 | 0.45 / 0.8 | cleared | 1.47 | 38 | 7.3 | 24.4 | 0.140 |
| step | 60 | 0.6 / 1.2 | cleared | 1.19 | 30 | 7.5 | 7.7 | 0.101 |
| step | 100 | 0.6 / 1.2 | cleared | 1.36 | 35 | 12.4 | 12.8 | 0.119 |
| block | 60 | 0.6 / 1.2 | cleared | 1.55 | 40 | 4.3 | 15.3 | 0.130 |
| block | 100 | 0.6 / 1.2 | cleared | 1.63 | 42 | 7.3 | 24.6 | 0.141 |

## 2. Slopes

Inclined regolith plane, 0–35°. The rover is first parked for 2 s (brake hold), then drives 2.5 m straight up, straight down, or across the slope (left side downhill).

![slope_summary.png](figures/slope_summary.png)

![up_30deg.png](slope/up_30deg.png)

![down_30deg.png](slope/down_30deg.png)

![cross_30deg.png](slope/cross_30deg.png)

| heading | slope (°) | result | speed (m/s) | slip (%) | peak torque (% stall) | mean torque (N·m) | min wheel load (N) | parked creep (mm) | energy (Wh) |
|---|---|---|---|---|---|---|---|---|---|
| up | 0 | ok | 0.147 | -0 | 5 | 0.05 | 2.25 | 0.0 | 0.148 |
| up | 5 | ok | 0.144 | 1 | 7 | 0.09 | 1.63 | 1.2 | 0.168 |
| up | 10 | ok | 0.141 | 3 | 9 | 0.14 | 1.32 | 2.5 | 0.186 |
| up | 15 | ok | 0.139 | 4 | 11 | 0.19 | 1.17 | 4.5 | 0.208 |
| up | 20 | ok | 0.133 | 7 | 14 | 0.24 | 0.54 | 9.8 | 0.235 |
| up | 25 | ok | 0.116 | 18 | 19 | 0.29 | 0.00 | 34.1 | 0.296 |
| up | 30 | slid back | -0.173 | 223 | 37 | 0.30 | 0.00 | 234.1 | 0.211 |
| up | 35 | slid back | -0.724 | 711 | 33 | 0.27 | 0.00 | 502.6 | 0.047 |
| down | 0 | ok | 0.147 | -0 | 5 | 0.05 | 2.25 | 0.0 | 0.148 |
| down | 5 | ok | 0.148 | -0 | 4 | 0.05 | 2.31 | 1.3 | 0.147 |
| down | 10 | ok | 0.150 | -1 | 6 | 0.08 | 1.52 | 2.8 | 0.158 |
| down | 15 | ok | 0.153 | -3 | 9 | 0.12 | 0.96 | 5.3 | 0.165 |
| down | 20 | ok | 0.158 | -6 | 13 | 0.16 | 0.77 | 9.8 | 0.175 |
| down | 25 | ok | 0.170 | -13 | 22 | 0.21 | 0.10 | 26.2 | 0.181 |
| down | 30 | slid down | 0.351 | -146 | 35 | 0.24 | 0.00 | 196.8 | 0.097 |
| down | 35 | slid down | 0.733 | -427 | 39 | 0.20 | 0.00 | 475.8 | 0.045 |
| cross | 0 | ok | 0.147 | -0 | 5 | 0.05 | 2.25 | 0.0 | 0.148 |
| cross | 5 | ok | 0.147 | -0 | 5 | 0.05 | 1.93 | 1.1 | 0.148 |
| cross | 10 | ok | 0.147 | -0 | 5 | 0.05 | 1.40 | 2.2 | 0.147 |
| cross | 15 | ok | 0.147 | 0 | 5 | 0.05 | 0.80 | 3.4 | 0.147 |
| cross | 20 | ok | 0.146 | 0 | 6 | 0.05 | 0.15 | 4.7 | 0.147 |
| cross | 25 | ok | 0.146 | 0 | 5 | 0.05 | 0.00 | 6.2 | 0.142 |
| cross | 30 | ok | 0.146 | 0 | 6 | 0.04 | 0.00 | 10.9 | 0.135 |
| cross | 35 | slid back | -0.101 | 384 | 23 | 0.07 | 0.00 | 277.2 | 0.211 |
| up | 30 | slid back | -0.744 | 704 | 24 | 0.23 | 0.00 | 470.5 | 0.043 |

## 3. Crater-field traverse

24 × 24 m procedurally generated lunar terrain: craters with a power-law size distribution (0.6–7 m, depth/diameter 0.08–0.20, raised rims), fractal surface roughness and an exponential rock population. An A* planner avoids slopes above 22° and rocks taller than 70 mm; the rover then drives the path at 0.2 m/s with a pure-pursuit controller, backing up if it stops making progress.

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
| mare | 1 | reached goal | 22.5 | 21.61 | 116 | 6.5 | 3.5 | 4 | 61.3 | 0 | 13 | 78 |
| mare | 2 | reached goal | 22.65 | 21.98 | 118 | 21.3 | 4.2 | 4 | 61.1 | 0 | 20 | 61 |
| mare | 3 | reached goal | 22.86 | 22.14 | 118 | 6.4 | 5.8 | 3 | 60.2 | 0 | 24 | 64 |
| highland | 1 | reached goal | 22.98 | 22.19 | 125 | 12.7 | 8.8 | 9 | 66.4 | 0 | 28 | 179 |
| highland | 2 | reached goal | 24.17 | 23.45 | 133 | 23.3 | 10.1 | 8 | 69.1 | 0 | 38 | 171 |
| highland | 3 | reached goal | 22.95 | 22.23 | 125 | 13.8 | 9.6 | 8 | 66.4 | 0 | 44 | 179 |

## 4. Drilling stability

Rover parked (wheels braked) on 0–30°. The auger thrust is ramped from 0 to 74 N over 12 s with the 1 N·m auger reaction torque. The soil pushes the auger, and so the rover, upwards along the chassis Z axis at the drill axis (x = 320 mm). The safe thrust is the lowest of: first wheel unloaded, 5 mm of sliding, or tipping.

![drill_capacity.png](figures/drill_capacity.png)

![drill_wheel_loads.png](figures/drill_wheel_loads.png)

![up_00deg.png](drill/up_00deg.png)

| heading | slope (°) | first wheel lift (N) | which wheel | slides 5 mm (N) | tips (N) | safe thrust (N) |
|---|---|---|---|---|---|---|
| up | 0 | 15.7 | front_left | 18.3 | 23.4 | 15.7 |
| up | 5 | 15.0 | front_right | 17.7 | 22.6 | 15.0 |
| up | 10 | 14.1 | front_left | 16.9 | 21.8 | 14.1 |
| up | 15 | 13.3 | front_left | 16.1 | 20.9 | 13.3 |
| up | 20 | 12.4 | front_right | 15.2 | 19.9 | 12.4 |
| up | 25 | 11.4 | front_right | 8.6 | 19.3 | 8.6 |
| up | 30 | 3.2 | front_left | 0.2 | 18.4 | 0.2 |
| down | 0 | 15.7 | front_left | 18.3 | 23.4 | 15.7 |
| down | 5 | 16.2 | front_left | 18.9 | 23.9 | 16.2 |
| down | 10 | 16.7 | front_left | 19.2 | 24.4 | 16.7 |
| down | 15 | 16.8 | front_left | 19.4 | 24.7 | 16.8 |
| down | 20 | 15.5 | front_left | 13.9 | 24.2 | 13.9 |
| down | 25 | 14.1 | rear_right | 7.8 | 23.7 | 7.8 |
| down | 30 | 2.2 | rear_right | 0.3 | 22.8 | 0.2 |
| cross | 0 | 15.7 | front_left | 18.3 | 23.4 | 15.7 |
| cross | 5 | 14.4 | front_right | 18.3 | 23.2 | 14.4 |
| cross | 10 | 13.0 | front_right | 17.7 | 23.0 | 13.0 |
| cross | 15 | 11.6 | front_right | 16.2 | 22.5 | 11.6 |
| cross | 20 | 11.0 | front_right | 12.1 | 22.1 | 11.0 |
| cross | 25 | 8.5 | front_right | 8.4 | 22.4 | 8.4 |
| cross | 30 | 5.1 | front_right | 4.4 | 22.9 | 4.4 |

## 5. Design study: what fixes the failed requirements

Each variant changes the as-built design and repeats the tests it failed (obstacles 60-100 mm, driving up and down 30°). Rows S1/S2 are not design changes: they show how much soil traction the 30° slope needs. Run with design_study.py.

| variant | change | mass (kg) | step 60 | step 80 | step 100 | block 60 | block 80 | block 100 | 30° up | 30° down |
|---|---|---|---|---|---|---|---|---|---|---|
| V0 | As built (CAD) | 18.61 | stuck | stuck | stuck | stuck | stuck | stuck | slid back | slid down |
| V1 | Slower drive, 0.08 m/s | 18.61 | stuck | stuck | stuck | stuck | stuck | stuck | slid back | slid down |
| V2 | +5 kg ballast, low and central | 23.61 | stuck | stuck | stuck | stuck | stuck | stuck | slid back | slid down |
| V3 | Wheels 155 mm (x1.5) | 19.68 | cleared | cleared | stuck | cleared | cleared | stuck | slid back | slid down |
| V4 | Wheels 206 mm (x2.0) | 21.17 | cleared | cleared | cleared | cleared | cleared | cleared | slid back | slid down |
| V5 | Wheels 258 mm (x2.5) | 23.1 | cleared | cleared | cleared | cleared | cleared | cleared | slid back | slid down |
| V6 | Wheels 258 mm + 0.08 m/s | 23.1 | cleared | cleared | cleared | cleared | cleared | cleared | slid back | slid down |
| S1 | Soil check: wheels 206 mm on firm regolith, mu 0.65 | 21.17 | cleared | cleared | cleared | cleared | cleared | cleared | slow | slid down |
| S2 | Soil check: wheels 206 mm on firm regolith, mu 0.70 | 21.17 | cleared | cleared | cleared | cleared | cleared | cleared | ok | ok |

## Assumptions and limits

- Gravity 1.62 m/s². Rigid ground: MuJoCo does not model wheel sinkage or soil shear (terramechanics); regolith is represented by a friction coefficient of 0.6 (loose case 0.45), rock/step 0.8.
- Rover geometry, link masses and inertias from the Fusion export (cad_model/lunar_rover.urdf). The bevel differential is an exact constraint (left rocker = −right rocker).
- The model is the Fusion assembly ROVER_MASTER_REV00 as built: every visible solid is exported in the link frame of the part it moves with (rigid groups), with Fusion's mass properties for the assigned materials (wheels wheel-lunar-v2, drill sampler stowed). Battery (1.5 kg) and electronics/wiring (0.5 kg), not yet in the CAD, are lumped masses on the chassis: total 21.17 kg.
- Drive motors: 60 rpm 37 mm gearmotors, stall 3.9 N·m, linear torque–speed curve, current model with 5.5 A stall (assumed). Contact shapes are convex pieces of the CAD meshes.
- Not simulated: thermal environment, dust, soil cutting by the auger, communication delay, battery voltage sag.