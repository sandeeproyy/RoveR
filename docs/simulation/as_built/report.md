# Lunar rover simulation report: as built design

Generated 2026-12-14 by `mujoco_sim/report.py` (MuJoCo, lunar gravity).

Design: exactly as modelled in Fusion `ROVER_MASTER_REV00`.

## Requirements check

| requirement | result | details |
|---|---|---|
| Climb 100 mm obstacles | FAIL | highest cleared: step 50 mm, one-side block 50 mm |
| Climb a 30° slope | FAIL | slid back, -0.160 m/s, slip 213 %, peak torque 39 % stall |
| Cross a 30° slope | FAIL | ok, lowest wheel load 0.00 N, drifted 0.56 m sideways |
| Hold position parked on 30° | FAIL | creep 208.7 mm in 2 s with the wheels braked |
| Drill with the 74 N feed-thrust limit on slopes up to 15° | FAIL | lowest safe thrust on 0-15° 11.5 N; level ground 14.4 N (first wheel off at 14.4 N, front_left); rover weighs 30.1 N on the Moon |

## Key findings

- 100 mm step: stuck, peak wheel torque 1.00 N·m (26 % of stall), body pitch up to 0.5°.
- Wheel loads on level ground (lunar): front 7.1 N, mid 3.7 N, rear 4.3 N per wheel: the front wheels carry 47 % of the weight (drill mast at the front). A step taller than the wheel radius (52 mm) meets the front wheel above its axle, so the wheel has to be lifted by friction on the vertical face alone: face friction × push from the other wheels must exceed the front-wheel load. That is why the cleared height stops near the wheel radius.
- Steepest slope climbed: 25°.
- Crater traverse, mare: 3/3 runs reached the goal.
- Crater traverse, highland: 2/3 runs reached the goal.
- Drilling: on level ground the rover can push the auger with about 14 N before a wheel leaves the ground; the 74 N design thrust assumed Earth gravity.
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
| step | 20 | 0.6 / 0.8 | cleared | 0.45 | 12 | 2.5 | 2.6 | 0.080 |
| step | 30 | 0.6 / 0.8 | cleared | 0.49 | 13 | 3.8 | 3.8 | 0.082 |
| step | 40 | 0.6 / 0.8 | cleared | 0.62 | 16 | 5.0 | 5.1 | 0.087 |
| step | 50 | 0.6 / 0.8 | cleared | 0.73 | 19 | 6.3 | 6.4 | 0.088 |
| step | 60 | 0.6 / 0.8 | stuck | 1.00 | 26 | 0.5 | 2.1 | 0.133 |
| step | 80 | 0.6 / 0.8 | stuck | 1.00 | 26 | 0.5 | 2.1 | 0.134 |
| step | 100 | 0.6 / 0.8 | stuck | 1.00 | 26 | 0.5 | 2.1 | 0.134 |
| step | 120 | 0.6 / 0.8 | stuck | 1.00 | 26 | 0.5 | 2.1 | 0.134 |
| block | 20 | 0.6 / 0.8 | cleared | 0.54 | 14 | 1.3 | 5.1 | 0.098 |
| block | 30 | 0.6 / 0.8 | cleared | 0.46 | 12 | 1.9 | 7.7 | 0.100 |
| block | 40 | 0.6 / 0.8 | cleared | 0.76 | 19 | 2.6 | 10.2 | 0.104 |
| block | 50 | 0.6 / 0.8 | cleared | 0.65 | 17 | 3.2 | 12.7 | 0.105 |
| block | 60 | 0.6 / 0.8 | stuck | 0.83 | 21 | 0.5 | 2.0 | 0.168 |
| block | 80 | 0.6 / 0.8 | stuck | 1.01 | 26 | 0.5 | 2.0 | 0.170 |
| block | 100 | 0.6 / 0.8 | stuck | 0.83 | 21 | 0.5 | 2.0 | 0.169 |
| block | 120 | 0.6 / 0.8 | stuck | 0.83 | 21 | 0.5 | 2.0 | 0.169 |
| step | 40 | 0.45 / 0.8 | cleared | 0.58 | 15 | 5.0 | 5.1 | 0.091 |
| step | 100 | 0.45 / 0.8 | stuck | 0.64 | 16 | 0.4 | 2.1 | 0.125 |
| block | 40 | 0.45 / 0.8 | cleared | 0.62 | 16 | 2.6 | 10.2 | 0.106 |
| block | 100 | 0.45 / 0.8 | stuck | 0.78 | 20 | 0.3 | 2.1 | 0.167 |
| step | 60 | 0.6 / 1.2 | stuck | 0.70 | 18 | 1.3 | 2.2 | 0.131 |
| step | 100 | 0.6 / 1.2 | stuck | 0.81 | 21 | 1.1 | 2.2 | 0.133 |
| block | 60 | 0.6 / 1.2 | timeout | 1.03 | 26 | 1.1 | 2.5 | 0.380 |
| block | 100 | 0.6 / 1.2 | timeout | 0.84 | 22 | 1.1 | 2.3 | 0.375 |

## 2. Slopes

Inclined regolith plane, 0–35°. The rover is first parked for 2 s (brake hold), then drives 2.5 m straight up, straight down, or across the slope (left side downhill).

![slope_summary.png](figures/slope_summary.png)

![up_30deg.png](slope/up_30deg.png)

![down_30deg.png](slope/down_30deg.png)

![cross_30deg.png](slope/cross_30deg.png)

| heading | slope (°) | result | speed (m/s) | slip (%) | peak torque (% stall) | mean torque (N·m) | min wheel load (N) | parked creep (mm) | energy (Wh) |
|---|---|---|---|---|---|---|---|---|---|
| up | 0 | ok | 0.147 | 0 | 5 | 0.07 | 1.52 | 0.0 | 0.141 |
| up | 5 | ok | 0.145 | 2 | 5 | 0.09 | 1.38 | 1.1 | 0.149 |
| up | 10 | ok | 0.142 | 3 | 6 | 0.11 | 1.15 | 2.4 | 0.159 |
| up | 15 | ok | 0.137 | 6 | 7 | 0.13 | 1.17 | 3.8 | 0.175 |
| up | 20 | ok | 0.130 | 11 | 8 | 0.15 | 0.50 | 7.9 | 0.196 |
| up | 25 | ok | 0.112 | 22 | 11 | 0.17 | 0.00 | 30.7 | 0.238 |
| up | 30 | slid back | -0.160 | 213 | 39 | 0.22 | 0.00 | 180.0 | 0.221 |
| up | 35 | slid back | -0.681 | 693 | 29 | 0.21 | 0.00 | 436.8 | 0.051 |
| down | 0 | ok | 0.147 | 0 | 5 | 0.07 | 1.52 | 0.0 | 0.141 |
| down | 5 | ok | 0.148 | -1 | 5 | 0.05 | 1.24 | 1.2 | 0.137 |
| down | 10 | ok | 0.150 | -2 | 4 | 0.04 | 1.34 | 2.7 | 0.135 |
| down | 15 | ok | 0.153 | -4 | 4 | 0.05 | 1.29 | 5.0 | 0.134 |
| down | 20 | ok | 0.157 | -7 | 5 | 0.05 | 0.61 | 8.2 | 0.133 |
| down | 25 | ok | 0.170 | -16 | 8 | 0.06 | 0.00 | 29.2 | 0.133 |
| down | 30 | slid down | 0.340 | -143 | 19 | 0.12 | 0.00 | 208.7 | 0.076 |
| down | 35 | slid down | 0.731 | -448 | 38 | 0.18 | 0.00 | 470.7 | 0.041 |
| cross | 0 | ok | 0.147 | 0 | 5 | 0.07 | 1.52 | 0.0 | 0.141 |
| cross | 5 | ok | 0.147 | 0 | 5 | 0.07 | 1.76 | 1.1 | 0.140 |
| cross | 10 | ok | 0.147 | 0 | 5 | 0.07 | 0.68 | 2.3 | 0.140 |
| cross | 15 | ok | 0.147 | 0 | 5 | 0.07 | 0.87 | 3.5 | 0.139 |
| cross | 20 | ok | 0.147 | 0 | 4 | 0.06 | 0.47 | 4.7 | 0.138 |
| cross | 25 | ok | 0.146 | 0 | 4 | 0.06 | 0.26 | 6.5 | 0.136 |
| cross | 30 | ok | 0.145 | 0 | 4 | 0.06 | 0.00 | 14.0 | 0.135 |
| cross | 35 | slid back | -0.207 | 616 | 37 | 0.13 | 0.00 | 289.9 | 0.129 |
| up | 30 | slid back | -0.730 | 673 | 32 | 0.23 | 0.00 | 446.4 | 0.048 |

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
| mare | 1 | reached goal | 22.5 | 21.6 | 115 | 6.4 | 3.4 | 3 | 49.6 | 0 | 13 | 78 |
| mare | 2 | reached goal | 22.65 | 21.98 | 116 | 21.3 | 4.4 | 3 | 49.0 | 0 | 20 | 61 |
| mare | 3 | reached goal | 22.86 | 22.12 | 119 | 6.2 | 9.0 | 4 | 49.8 | 0 | 24 | 64 |
| highland | 1 | reached goal | 22.98 | 22.18 | 124 | 13.7 | 8.6 | 8 | 53.8 | 0 | 28 | 179 |
| highland | 2 | reached goal | 24.17 | 23.43 | 133 | 22.7 | 10.0 | 7 | 56.3 | 0 | 38 | 171 |
| highland | 3 | stuck | 22.95 | 12.24 | 143 | 16.0 | 7.9 | 35 | 66.2 | 4 | 44 | 179 |

## 4. Drilling stability

Rover parked (wheels braked) on 0–30°. The auger thrust is ramped from 0 to 74 N over 12 s with the 1 N·m auger reaction torque. The soil pushes the auger, and so the rover, upwards along the chassis Z axis at the drill axis (x = 320 mm). The safe thrust is the lowest of: first wheel unloaded, 5 mm of sliding, or tipping.

![drill_capacity.png](figures/drill_capacity.png)

![drill_wheel_loads.png](figures/drill_wheel_loads.png)

![up_00deg.png](drill/up_00deg.png)

| heading | slope (°) | first wheel lift (N) | which wheel | slides 5 mm (N) | tips (N) | safe thrust (N) |
|---|---|---|---|---|---|---|
| up | 0 | 14.4 | front_left | 16.9 | 21.8 | 14.4 |
| up | 5 | 13.6 | front_left | 16.2 | 21.1 | 13.6 |
| up | 10 | 12.8 | front_left | 15.5 | 20.3 | 12.8 |
| up | 15 | 12.0 | front_right | 14.6 | 19.4 | 12.0 |
| up | 20 | 11.0 | front_right | 13.7 | 18.4 | 11.0 |
| up | 25 | 9.9 | front_left | 2.8 | 17.8 | 2.8 |
| up | 30 | 2.8 | front_left | 0.3 | 16.8 | 0.3 |
| down | 0 | 14.4 | front_left | 16.9 | 21.8 | 14.4 |
| down | 5 | 14.9 | front_left | 17.5 | 22.4 | 14.9 |
| down | 10 | 15.4 | front_left | 17.9 | 22.9 | 15.4 |
| down | 15 | 15.6 | front_left | 17.7 | 23.1 | 15.6 |
| down | 20 | 14.4 | front_right | 13.1 | 22.7 | 13.1 |
| down | 25 | 13.2 | front_right | 8.0 | 22.0 | 8.0 |
| down | 30 | 2.7 | rear_right | 0.3 | 21.4 | 0.2 |
| cross | 0 | 14.4 | front_left | 16.9 | 21.8 | 14.4 |
| cross | 5 | 13.2 | front_right | 16.8 | 21.7 | 13.2 |
| cross | 10 | 12.1 | front_right | 16.7 | 21.5 | 12.1 |
| cross | 15 | 11.5 | front_right | 14.9 | 21.1 | 11.5 |
| cross | 20 | 10.2 | front_right | 11.2 | 20.9 | 10.2 |
| cross | 25 | 8.1 | front_right | 7.9 | 21.3 | 7.9 |
| cross | 30 | 6.2 | mid_right | 4.1 | 21.6 | 4.1 |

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
- The model is the Fusion assembly ROVER_MASTER_REV00 as built: every visible solid is exported in the link frame of the part it moves with (rigid groups), with Fusion's mass properties for the assigned materials (wheels wheel-lunar-v2, drill sampler stowed). Battery (1.5 kg) and electronics/wiring (0.5 kg), not yet in the CAD, are lumped masses on the chassis: total 18.61 kg.
- Drive motors: 60 rpm 37 mm gearmotors, stall 3.9 N·m, linear torque–speed curve, current model with 5.5 A stall (assumed). Contact shapes are convex pieces of the CAD meshes.
- Not simulated: thermal environment, dust, soil cutting by the auger, communication delay, battery voltage sag.