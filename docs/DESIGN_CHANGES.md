> **Historical REV00 change log (14 Dec 2026).** The current design is REV01; what changed from REV00 is in `cad_model/CHANGES_REV00_to_REV01.md` and `cad_model/README.md`. The simulation code in `mujoco_sim/` now targets REV01, while the REV00 campaign results linked below remain archived under `docs/simulation/`.

# Change log: CAD export, Fusion appearance, simulation and design study (2026-12-14)

## 1. What was changed in the Fusion design (ROVER_MASTER_REV00)
- **Wheels 206 mm (improved design).** Each of the six wheel components has a new timeline feature, `wheel-206mm-scale`. It scales the wheel 2× radially about the axle; the width and the 70 mm tread are unchanged. Each wheel also has a hidden sketch, `wheel-scale-centre`, holding the scale point. A straight 2× scale makes each wheel 535 g in PA12-CF. To go back to the 103 mm wheels, suppress or delete those features.
- **User parameter** `drill_feed_thrust_limit_N = 10` (Modify → Change Parameters).
- **STEP exports** of both versions: `cad/step/ROVER_MASTER_REV00_as_built.step` (scale features suppressed) and `cad/step/ROVER_MASTER_REV00_improved_206mm_wheels.step`.
- **Appearances.** Every visible body has an appearance named `RoveR material - <material>`, one colour per material:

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
- No joints or materials were changed. **The document was left unsaved:** check it and save it yourself.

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
| Crater traverse (mare + highland, 6 runs) | 5 of 6 reached the goal (highland seed 3 got stuck) |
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
3. Drive speed capped at 0.32 m/s in software. The 60 rpm motors with 206 mm wheels could reach 0.65 m/s; MR-07 asks for ≤ 0.35 m/s.
4. Kept: 60 rpm motors (peak 1.53 N·m, 39 % of stall, at the 100 mm step), track, test speed 0.15 m/s. No ballast.

| Requirement | As built | Improved |
|---|---|---|
| 100 mm step / one-side block | FAIL (50 mm) | **PASS** (100 mm, also on loose regolith μ 0.45) |
| Drilling stable | FAIL (74 N) | **PASS** (10 N limit; safe ≥ 11.6 N on 0–15°) |
| Crater traverse | 5/6 | **6/6**, 60–69 mWh/m vs 49–66 |
| 30° slope up / down / parked | FAIL | FAIL on μ 0.6; PASS if the soil gives μ ≥ 0.7 |
| Steepest slope driven up and down (μ 0.6) | 25° | 25° |

Side effect: the CoG is 27 mm higher (254.8 → 281.7 mm), so the sideways static tip angle drops from 42.9° to 40.0°. That is exactly the MR-05 limit. Widen the track by about 40 mm for margin.

Requirement-by-requirement status: `docs/requirements/requirements_vs_simulation.md`.

## 6. To do in Fusion if you adopt the improved design
- Scale `wheel-lunar-v2` to Ø206 mm and redesign the spokes to keep each wheel at about 300–400 g.
- Set the feed current limit on the NEMA17 driver for about 10 N of thrust.
- Fix `bearing-61805:2` and the *Generic* bolts. Decide the wheel material (PA12-CF in the CAD vs PETG in the FEA).
- Add the battery and electronics as bodies, so the model doesn't need lumped masses.

## 7. Driving it yourself
`mujoco_sim/drive.py` drives the rover with an Xbox controller (pygame; Windows and Linux) or the keyboard. It runs on a test track with a 50 mm block, an 80 mm step, a 100 mm block, 20°/25° ramps and a rock garden, as well as the other scenes. Run `python drive.py --design improved` for the 206 mm wheels. Live telemetry shows in the viewer, and the controller rumbles when the pitch or roll passes 25° or a wheel leaves the ground.

## 8. Drill mechanism in the simulation
`cad_model/split_drill.py` splits the drill sampler into its moving parts, using the CAD bodies and the Fusion masses:
- **Mast:** 2.27 kg, hinge on the fold-gearmotor axis at x 266.7, z 320 mm; folds back 90° onto the mast rest.
- **Carriage:** 0.90 kg, slides 525 mm on the lead screw; at the bottom the auger tip is 149 mm below the ground.
- **Auger:** 0.23 kg, 300 rpm, 1 N·m.
- **Sample chute:** MG90S servo; under the auger (0°) or tilted away (−50°), as the CAD joint `chute-tilt` defines it. The feed slide (526 mm) and mast fold (0 to −90°) also match the CAD joints `drill-feed-slider` and `mast-fold`.

Each part has its own actuator, with the design's interlocks (MR-25). A regolith model resists the auger:
- 1 N plus 30 N per metre of depth, six times more when the auger isn't turning;
- plus 400 N·s/m rate resistance;
- torque 0.05 N·m plus 2 N·m per metre of depth.

These soil values are assumptions to be tuned in simulant tests. The reaction goes back through the lead screw into the rover. A headless check drilled to 149 mm: soil force 6.3 N, auger torque 0.7 N·m, and the wheels stay down. With the auger stopped and the as-built 74 N limit, the feed lifts a front wheel. The campaign results in `docs/simulation/` were produced with the drill as one fixed part; the mast is now held by a stiff servo, so they still apply.

## 9. CAD fixes and Fusion project layout (14 Dec 2026, ROVER_MASTER_REV00 v34)
Saved in Fusion as version 34; the version note lists these changes.

**Fixed in the master:**
- **Missing bearing:** the right-front axle bracket now has its second 61805 bearing (`bearing-61805:13`, y = −213 mm, mirroring the left side). The bracket's broken rigid group is rebuilt with both bearings.
- **Left wheels:** the visible v2 left wheels have their own revolute joints to the motors (`left-*-wheel-v2`). Before, they only turned through the hidden old mirror wheels.
- **Bolt material:** the two mirrored L-bolts were "Generic" and are now stainless steel.
- **Battery pack:** 3S, 140 × 100 × 60 mm, 1.50 kg, on the base plate at x −134 mm.
- **Electronics box:** 110 × 80 × 30 mm, 0.50 kg, above the battery.
- Both boxes are rigid to the chassis, and an interference check against all nearby parts is clean. The simulation's lumped masses now use these positions (`config.PAYLOADS`).
- **Earlier the same day:** material colour appearances, 206 mm wheels (`wheel-206mm-scale`) and the user parameter `drill_feed_thrust_limit_N = 10`.

**Left as they were, on purpose:**
- **Hidden leftover parts:** the old mirror wheels, 6 motor brackets and the empty "Motor". Deleting them breaks history features: `MirrorComponent1` uses them as its source, and `Plane5`, `CutPasteBodies12` and two rigid groups reference them. Both deletion attempts were undone.
- **`Sketch8` warning:** a projected edge it references is lost. It already existed before these changes.
- **Out-of-date differential:** the master uses version 4 of the differential "Assembly", while version 9 exists. Updating could change the differential geometry, so that decision is left to the team.

**Fusion project "Default Project", new layout:**

| Folder | Files |
|---|---|
| `00_Master_Assembly` | ROVER_MASTER_REV00 |
| `01_Chassis` | chassis, bearing-housing, housing cover, L-clamp, diff-chassis-fixture, body |
| `02_Suspension` | right-/lef-suspension, revolute link, pipe, CONNECTOR-SHAFT, clamps, motor-bracket, Motor |
| `03_Wheels` | wheel (early design) |
| `04_Differential` | Assembly (bevel gears), Differential Pivot Assembly, diff, diff pipe, diff-housing, NUT-diff, screw-diff-pivot, differential-bar, df-bar-clamp |
| `05_Drill_Sampler` | final drill assembly (×2), drill to rover mount, collection chamber (+ clamp) |
| `06_Purchased_Parts` | bearings (626ZZ, R12ZZ, 6005), HSS6-50, L-bolt, M5 dome nut, M5×12, shoulder screws |
| `07_Drawings` | chassis Drawing, chassis Drawing (old, suspension study), right-suspension Drawing, wheel Drawing |
| `08_FEA_Studies` | FEA_bearing_housing, FEA_chassis_study, FEA_pinion, FEA_rocker, FEA_wheel |
| `99_Archive_unused` | unused duplicates (626-ZZ, Differential Pivot Assembly v1), Science_Module_for_2018_Mars_Rover (reference) |

Files were only moved, not deleted or renamed, except the older duplicate chassis drawing, which was relabelled. Fusion links files by ID, so every assembly reference still resolves.
