# Change log: CAD export, Fusion appearance, simulation and design study (2026-12-14)

## 1. What was changed in the Fusion design (ROVER_MASTER_REV00)
- **Appearances only.** Every visible body has an appearance named `RoveR material - <material>`, one colour per material:

  | Material | Colour |
  |---|---|
  | 6063-T5 extrusions and tubes | silver |
  | 6061 brackets and plates | light blue |
  | 5052-H32 base plate and covers | sage grey |
  | steel (bearings, bevel gear, fasteners) | dark grey |
  | stainless steel (bolts, lead screw, auger) | warm grey |
  | brass (lead nut) | gold |
  | ABS printed parts | orange |
  | PA12-CF wheels | black |
  | gearmotors, stepper, servo | red |

- Removed: the old `Aluminum - Cast` appearance overrides on `bogie-link:1` and `bogie-link(Mirror):1`, and 42 face overrides on steel parts. The viewport is set to *Shaded* without edges (with edges on, the T-slot extrusions look black).
- No geometry, joints or materials were changed. **The document was left unsaved:** check it and save it yourself.

Found in the CAD (not fixed):
- `bearing-61805:2` sits 580 mm in front of the rover (x 580, y −410 mm).
- The two mirrored L bolts have the *Generic* material.
- The wheels' material is PA12-CF (133.8 g), but the wheel FEA used PETG.

## 2. Simulation model = the Fusion master
- Read-only export script (`cad_model/fusion_export.py`). Every visible solid is assigned to the link it moves with (the rigid groups), using Fusion mass properties for the assigned materials. Total 16.61 kg, CoG (74.2, −1.8, 259.1) mm.
- The drill sampler (3.41 kg, stowed) is now the real CAD geometry, as a fixed link. The lumped 3.71 kg drill mass was removed.
- The real wheel-lunar-v2 meshes are used: 103 mm diameter, 70 mm tread, 24 grousers.
- Each link's visual mesh is split by material and coloured like Fusion.
- Contact shapes are cut from the CAD meshes: one convex piece per bar, bracket, motor or plate; one per grouser; the rim in 48 sectors.
- Only battery (1.5 kg) and electronics/wiring (0.5 kg) are added, because they are not in the CAD yet. Total 18.61 kg, CoG x 54.1 mm.
- Self-check: all pass. Static wheel loads match the hand calculation to 0.1 %, and the differential mirrors the rockers to 0.003°.

## 3. Results of the design as built (`mujoco_sim/results/report.html`)
| Requirement | Result |
|---|---|
| 100 mm obstacles | **FAIL**: highest step and one-side block cleared is 50 mm |
| 30° slope up / down | **FAIL**: slides back / slides down (25° is fine) |
| 30° cross slope | drives across, but a wheel unloads |
| Parked on 30° | **FAIL**: creeps about 0.2 m in 2 s |
| Crater traverse (mare + highland, 6 runs) | PASS, all reached the goal |
| Drilling with 74 N thrust | **FAIL**: a wheel lifts at 14.4 N (rover weighs 30 N on the Moon) |

## 4. Design study (`mujoco_sim/design_study.py`)
Each variant reruns the failed tests: steps and blocks of 60/80/100 mm, and driving 30° up and down.

| Variant | Change | Mass | Step 60/80/100 | Block 60/80/100 | 30° up / down |
|---|---|---|---|---|---|
| V0 | as built | 18.6 kg | ✗ ✗ ✗ | ✗ ✗ ✗ | ✗ / ✗ |
| V1 | slower drive 0.08 m/s (lower motor speed) | 18.6 | ✗ ✗ ✗ | ✗ ✗ ✗ | ✗ / ✗ |
| V2 | +5 kg ballast, low and central (heavier) | 23.6 | ✗ ✗ ✗ | ✗ ✗ ✗ | ✗ / ✗ |
| V3 | wheels 155 mm | 19.7 | ✓ ✓ ✗ | ✓ ✓ ✗ | ✗ / ✗ |
| **V4** | **wheels 206 mm** | 21.2 | ✓ ✓ ✓ | ✓ ✓ ✓ | ✗ / ✗ |
| V5 | wheels 258 mm | 23.1 | ✓ ✓ ✓ | ✓ ✓ ✓ | ✗ / ✗ |
| V6 | wheels 258 mm + 0.08 m/s | 23.1 | ✓ ✓ ✓ | ✓ ✓ ✓ | ✗ / ✗ |
| S1 | soil check: V4 on regolith μ 0.65 | 21.2 | ✓ ✓ ✓ | ✓ ✓ ✓ | slow / ✗ |
| S2 | soil check: V4 on regolith μ 0.70 | 21.2 | ✓ ✓ ✓ | ✓ ✓ ✓ | ✓ / ✓ |

What this shows:
- **Obstacles are limited by wheel size.** A step higher than the wheel radius meets the wheel above its axle, so only friction on the vertical face can lift it. Lower speed or more mass changes nothing, because friction grows with weight just as the load does.
- **The 30° slope is limited by soil traction, not by the rover.** It needs a wheel–soil traction coefficient of about 0.7; the assumed regolith is 0.6, because tan 30° = 0.58 and the wheels bounce over the grousers. Motor torque is never the limit: peak torque stays below 40 % of stall. A rigid-ground simulation cannot show grousers shearing the soil. That needs a soil-bin test or a terramechanics model.
- **Drilling is limited by the rover's lunar weight.** About 30–35 N, so no realistic ballast reaches 74 N. Moving the drill axis inboard to x = 150 mm would raise the safe thrust from 15.7 N to 23.8 N.

## 5. Improved design (`python3 run_tests.py --design improved`, results in `mujoco_sim/results_improved/report.html`)
Changes:
1. **Wheels 206 mm diameter** (2× the current 103 mm), same 70 mm tread, 24 grousers 14 mm tall. Mass assumed 570 g per wheel, scaled with area: a printed spoked wheel can be lighter. The CAD check found no clash with the rockers, bogies or chassis. Ground clearance increases by 52 mm.
2. **Drill feed thrust limited to 10 N** with the feed motor's current limit (it was 74 N, an Earth value). Drill only on slopes ≤ 15°.
3. Kept: 60 rpm motors (peak 1.53 N·m, 39 % of stall, at the 100 mm step), track, drive speed. No ballast.

| Requirement | As built | Improved |
|---|---|---|
| 100 mm step / one-side block | FAIL (50 mm) | **PASS** (100 mm, also on loose regolith μ 0.45) |
| Drilling stable | FAIL (74 N) | **PASS** (10 N limit; safe ≥ 11.6 N on 0–15°) |
| Crater traverse | PASS | PASS (6/6), about 61 mWh/m vs 50 |
| 30° slope up / down / parked | FAIL | FAIL on μ 0.6; PASS if the soil gives μ ≥ 0.7 |
| Steepest slope driven up and down (μ 0.6) | 25° | 25° |

Side effect: the CoG is 52 mm higher, so the cross-slope tip angle drops from about 43° to 38° (still above 30°).

## 6. To do in Fusion if you adopt the improved design
- Scale `wheel-lunar-v2` to Ø206 mm and redesign the spokes to keep each wheel at about 300–400 g.
- Set the feed current limit on the NEMA17 driver for about 10 N of thrust.
- Fix `bearing-61805:2` and the *Generic* bolts. Decide the wheel material (PA12-CF in the CAD vs PETG in the FEA).
- Add the battery and electronics as bodies, so the model doesn't need lumped masses.
