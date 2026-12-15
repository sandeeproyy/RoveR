# Changes from REV00 (`../simulation/`) to REV01 (`simulation_rev01/`)

The REV00 package in `../simulation/` was exported from Fusion `ROVER_MASTER_REV00` v21 (chassis v38) on 2026-12-13: 12 links, 11 joints, 11.8175 kg, no drill, battery or electronics.

The REV01 package is exported from the final Fusion archive `Rover_Final.f3z` / `ROVER_final.step` on 2026-12-15 (`82` top-level components, `179` visible solids) and reconciled against the authoritative parts list `parts-list-final-report.csv` (`147` leaf rows, `178` quantity instances). It has 16 links, 15 joints and **21.355633 kg**, with the articulated drill sampler, 206.3 mm PETG wheels, 177 g gearmotors, battery, electronics and covers. A final material/mass recheck is included in this document.

## Summary

| Item | REV00 (`../simulation/`) | REV01 final (`simulation_rev01/`) | Change |
|---|---|---|---|
| Links | 12 | 16 | +4 drill links (`drill_mast`, `drill_carriage`, `auger`, `transfer_chute`) |
| Joints | 11 (9 independent) | 15 (13 independent) | +4 actuated drill joints (`mast_fold`, `drill_feed`, `auger_spin`, `chute_tilt`) |
| Total mass | 11.8175 kg | **21.355633 kg** | +9.5381 kg (+80.7 %) |
| CoG height above ground | 181.8 mm | 280.07 mm | +98.3 mm |
| CoG x, y (ground) | (4.2, −0.7) mm | (46.33, −0.09) mm | +42.1 mm forward |
| Deployed envelope L × W × H | — (old scene bounds broken) | 804.6 × 543.0 × 823.3 mm | new |
| Stowed envelope L × W × H | — | 887.1 × 543.0 × 463.5 mm | register estimate 837 × 543 × 464 mm; length +50 mm (see README) |
| Wheel diameter | 103.8 mm mesh (collision r = 51.55 mm) | 206.29 mm over grousers (contact r = 103.15 mm) | ×1.99 |
| Wheel width / mass | 58 mm incl. hub; 46 mm collision / 0.22090 kg each | 70 mm tread, 82.5 mm incl. hub; **0.626564 kg** each | collision +24 mm; mass ×2.84 |
| Wheelbase | 598.4 mm | 598.4 mm | unchanged |
| Track (tread centres) | 448.02 mm | 473.00 mm | +25.0 mm (+12.5 mm per side) |
| Ground clearance | 180 mm (base plate) | Base plate bottom 231.6 mm; lowest chassis component 231.4 mm; register 232 mm | +51.6 mm (≈ wheel radius growth) |
| Drive motors | 37 mm gearmotor, 60 rpm, 177 g; 3.9 N·m stall, 6.28 rad/s | 177 g gearmotor; URDF keeps the selected Rhino IG32-class ratings: 6.865 N·m rated, 3.141593 rad/s (30 rpm) | motor mass and geometry updated; same 0.324 m/s top speed |
| Suspension | rocker ±8°, mimic left −1 / diff +0.5, bogie −0.420624…+0.539307 | identical values | unchanged |
| Drill sampler | none (not in URDF) | 4 links / 4 joints, **3.412103 kg** | new articulation |
| Ground plane in CAD | z = 0 | z = −51.62 mm | all ground-frame Z shifted +51.62 mm |
| URDF visual/collision origins | wrong (−link origin; mesh rendered at CAD-global coordinates) | identity (mesh in link frame) | bug fixed; zero-pose scene now matches STEP |
| Gazebo `wheel_separation` / `wheel_radius` | 0.4480 m / 0.05155 m | 0.473 m / 0.10315 m | updated to geometry |
| Gazebo `max_linear_velocity` | 0.324 m/s | 0.324 m/s | unchanged (30 rpm × 103.15 mm = 0.324 m/s) |
| Package extras | `gazebo/lunar_rover/`, `gazebo/test_world.sdf`, `simscape/import_lunar_rover.m` | `gazebo/lunar_rover_rev01/`, `gazebo/test_world.sdf`, `simscape/import_lunar_rover_rev01.m`, validation report | renamed/adapted |

## Final mass recheck (2026-12-15)

The earlier REV01 package was built from `ROVER_MASTER_REV01_FINAL.step` (197 solids). The final files supplied for this recheck are `Rover_Final.f3z` and its STEP export `ROVER_final.step` (82 top-level components, 179 visible solids), together with `parts-list-final-report.csv`. Every mass, material and link assignment was rebuilt from those files and re-validated independently; **102/102 checks pass** in [`validation_report.md`](validation_report.md).

### Mass basis and hidden parts

- Each of the 178 parts-list quantity instances receives its unit mass. The two-body `housing cover` component (324.179 g total) is split between its two STEP bodies by volume, producing 179 solid masses that sum to **21,355.633 g = 21.355633 kg**.
- The parts-list Chassis row 19 totals 5,999.551 g, while its visible descendant leaves total 5,847.446 g. The **152.105 g** difference is a hidden Fusion-only legacy `pipe` + `626-ZZ` pair with no geometry in the exported STEP. It is excluded from the visible-solid model, the same convention as the earlier package. Including it as a lumped base mass would give **21.507737 kg**; the simulation uses 21.355633 kg.

### Material and component corrections

| Item | Earlier REV01 assumption | Final parts-list value |
|---|---|---|
| Six drive motors + auger motor | 300 g Rhino IG32 / 300 g auger | **177.00 g each** `Gearmotor 37mm 177g (equivalent density)`, 50.7206 cm³ each |
| Battery | 735 g | **1,500.00 g** equivalent density, 840.0 cm³ |
| Electronics box | 1,530 g | **500.00 g** equivalent density, 264.0 cm³ |
| Wheel drive | tire + hub + 18.6 g drive sleeve | tire + hub only; **no drive sleeves or adapter plates** in the final export |
| Wheel | 645.13 g | **617.962 g PETG tire + 8.602 g 6063-T5 hub = 626.564 g** |
| Motor-axle brackets | mixed earlier geometry | six **aluminium 6061** brackets at 47.811/47.812 g (17.7082 cm³ each) |
| `bogie-link` (unmirrored) | steel-class part | **64.991 g** `6063-T5 2020 extrusion (equivalent density)` |
| `bogie-link(Mirror)` | symmetric with unmirrored | **263.237 g Steel** (same 33.53 cm³ volume) |

The old `drive-motor-rhino-ig32-30rpm`, `motor-adapter-plate-ig32` and `drive-sleeve-6D` components are absent from the final export. The six drive motors are now single-solid `front/mid/rear-motor` (+ mirrored) bodies, and the auger motor is a single solid as well.

### Final material totals

| Material (as exported) | Solids | Mass (g) |
|---|---:|---:|
| Steel | 71 | 5,539.264 |
| 6063-T5 | 32 | 4,239.157 |
| PETG | 6 | 3,707.772 |
| Battery pack 3S Li-ion (equivalent density) | 1 | 1,500.000 |
| Gearmotor 37 mm 177 g (equivalent density) | 7 | 1,239.000 |
| Aluminum 6061 | 19 | 1,211.151 |
| Aluminum 5052 H32 | 7 | 1,009.180 |
| 6063-T5 2020 extrusion (equivalent density) | 3 | 617.283 |
| Worm gearmotor 0.30 kg (equivalent density) | 2 | 600.000 |
| Stainless Steel | 17 | 555.267 |
| Electronics box (equivalent density) | 1 | 500.000 |
| ABS Plastic | 10 | 344.221 |
| NEMA17 34 mm lead-screw stepper (equivalent density) | 1 | 267.927 |
| MG90S servo (equivalent density) | 1 | 13.361 |
| Brass | 1 | 12.050 |
| **Total** | **179** | **21,355.633** |

## Link mass changes

| Link | REV00 (kg) | Earlier REV01 (kg) | Final REV01 (kg) | Δ final vs earlier REV01 (kg) |
|---|---:|---:|---:|---:|
| `base_link` | 4.79351 | 8.433288 | **8.168248** | −0.265040 |
| `rocker_right` | 1.48273 | 1.705601 | **1.369531** | −0.336070 |
| `rocker_left` | 1.47374 | 1.701889 | **1.564049** | −0.137840 |
| `bogie_right` | 1.10194 | 1.549141 | **1.272037** | −0.277104 |
| `bogie_left` | 1.09922 | 1.546419 | **1.269314** | −0.277105 |
| `diff_gear` | 0.54097 | 0.540886 | **0.540967** | +0.000081 |
| `wheel_*` (6 ×) | 0.22090 each | 0.645130 each | **0.626564 each** | −0.018566 each |
| `drill_mast` | — | 2.279215 | **2.279216** | +0.000001 |
| `drill_carriage` | — | 0.983956 | **0.860955** | −0.123001 |
| `auger` | — | 0.259033 | **0.259051** | +0.000018 |
| `transfer_chute` | — | 0.012881 | **0.012881** | 0 |
| **Total** | **11.81751** | **22.883089** | **21.355633** | **−1.527456** |

What drives the final changes:

- **`base_link` −0.265040 kg** is exactly the battery/electronics correction: battery 0.735 → 1.500 kg (+0.765) and electronics box 1.530 → 0.500 kg (−1.030). The chassis frame, base plate, covers, corner blocks, sample store, mast rest, hinge brackets and two 0.300 kg fold gearmotors are otherwise unchanged in mass.
- **`rocker_right` −0.336070 kg** and **`rocker_left` −0.137840 kg** reflect the drive-train simplification: each rocker loses a 300 g motor in favour of a 177 g motor (−0.123 kg), and the adapter plate and drive-sleeve-related hardware disappear. The left rocker additionally carries the 263.237 g steel mirrored `bogie-link` instead of the 64.991 g aluminium unmirrored part (+0.194246 kg versus the right rocker), which is why its net reduction is smaller.
- **`bogie_right` / `bogie_left` −0.277104 / −0.277105 kg** each carry two motors; 2 × (300 − 177 g) = −0.246 kg, with the remainder from the updated axle brackets and fasteners.
- **Wheels −0.018566 kg each**: the final wheel is tire + 6063-T5 drive hub only. The earlier 0.645130 kg included an 18.6 g drive sleeve that no longer exists.
- **`drill_carriage` −0.123001 kg** is the auger motor changing from the 300 g placeholder to the final 177 g gearmotor.
- **Drill sampler total**: **3.412103 kg** (mast 2.279216, carriage 0.860955, auger 0.259051, chute 0.012881) versus 3.535085 kg earlier. Its CoM is **(293.64, −8.14, 512.32) mm** CAD; the moving carriage group (carriage + auger) is 1.120006 kg at (312.87, −3.33, 646.54) mm CAD.

The overall CoG moves from (42.51, −1.54, 226.01) mm CAD in the earlier package to **(46.33, −0.09, 228.45) mm CAD**; in the ground frame that is (42.51, −1.54, 277.63) → **(46.33, −0.09, 280.07) mm**.

## Geometry and frame changes

- **Ground shift**: the REV01 CAD ground plane is at z = −51.62 mm instead of z = 0. The export applies `G(x, y, z) = (x/1000, y/1000, z/1000 + 0.05162)` m, so the ground stays Z = 0. Every link-frame Z in the ground frame is 51.62 mm higher than the CAD coordinate; parent-relative joint origins are unaffected by the shift.
- **Link frames**: rocker, bogie, differential and chassis pivots remain at the same CAD x and y — rockers at (10.698, −134.247, 242.081) and (10.894, 124.859, 242.195) mm, bogies at (−155.351, −143.999, 151.603) and (−155.352, 198.099, 151.603) mm, diff gear at (13.821, −3.427, 211.021) mm — and all are +51.62 mm in ground-frame Z. Every parent-relative joint origin of the suspension and differential matches REV00.
- **Wheel link frames**: placed at the physical wheel centres: x = +299.127 / −4.001 / −299.313 mm, y = ±230.250 mm, CAD z = 51.527 / 51.595 / 51.443 mm (ground z = 0.103147 / 0.103215 / 0.103063 m, one wheel radius above Z = 0 within 0.09 mm). The wheel joint origins changed only in Y (e.g. front-right rocker-relative origin y: −0.089763 → −0.096003 m).
- **Wheel collisions**: old cylinders were r = 0.05155 m, length 0.046 m, centred on the wheel link frame. New cylinders are r = 0.10315 m (grouser-tip radius of the 206.3 mm tire), length = 0.070 m (70 mm tread), rpy `1.570796 0 0`, offset to the tread centre: `origin y = −0.006250 m` for right wheels and `+0.006250 m` for left wheels. All six cylinder bottoms lie within 0.09 mm of Z = 0.
- **Envelopes**: zero-pose scene bounds are x [−402.41, 402.23], y [−271.50, 271.50], z [−0.04, 823.22] mm (L × W × H = 804.6 × 543.0 × 823.3 mm), verified against tight STEP boxes to ≤ 0.03 mm. Register lists deployed 806 × 543 × 825 mm (≤ 1.7 mm rounding difference) and stowed estimate 837 × 543 × 464 mm; the model folded pose (mast −90°, chute −50°) gives 887.1 × 543.0 × 463.5 mm — height and width agree, but the mast bottom plate swings to x = +484.7 mm in front of the front wheels, adding 50 mm of stowed length (details in README).
- **New link frames for the drill**: `drill_mast` at the fold hinge (266.7, 75.0, 320.0) mm CAD — hinge axis along Y through CAD x = 266.7 mm, z = 320.0 mm, with the frame origin 75 mm off the mast centreline so only the mesh and inertial origins shift, not the rotation axis; `drill_carriage` at (309.0, −45.0, 651.0) mm on the lead-screw / feed-slider axis at the top stroke; `auger` at (320.0, 0.0, 528.75) mm (vertical spin axis through the auger centreline); `transfer_chute` at (276.0, 16.25, 290.0) mm (chute servo tilt pivot). All zero-pose orientations are identity.

## Joint changes

- Suspension and differential joints are **unchanged** from REV00 in name, parent/child, origin, axis, limits, effort, velocity, damping and mimic (rocker_right ±8° about +Y; rocker_left mimic −1; diff_gear mimic +0.5 about (−0.003640, 0, −0.999993); bogies −0.420624…+0.539307 about +Y). `rocker_left` and `diff_gear` remain mimic joints.
- **Wheel joints** remain continuous about +Y with the selected REV01 drive ratings: effort 6.865 N·m (rated torque), velocity 3.141593 rad/s (30 rpm). The final motor mass is 177 g; the effort/velocity ratings are retained conservatively from the selected IG32-class unit and must be replaced if the final 177 g motor has a different datasheet. Top speed stays 0.324 m/s.
- **Drill joints are new**:
  - `mast_fold_joint`: revolute, `base_link` → `drill_mast`, +Y, −1.570796…0 rad (0 deployed, −90° folded onto the mast rest), effort 7.0 N·m, velocity 0.5 rad/s placeholder, damping 0.05. The final Earth fold torque is 3.4121 kg × 9.807 m/s² × 0.1942 m = **6.498 N·m** total (3.25 N·m per fold motor), below the 7.0 N·m effort.
  - `drill_feed_joint`: prismatic, `drill_mast` → `drill_carriage`, +Z, −0.526…0 m (0 top stroke, −0.526 m full 526 mm feed; auger tip +427.6 mm → −98.4 mm), effort 10 N (design thrust limit), velocity 0.01 m/s rapid placeholder, damping 1.0.
  - `auger_spin_joint`: continuous, `drill_carriage` → `auger`, +Z, effort 0.981 N·m (10 kg·cm continuous rating), velocity 31.415927 rad/s (300 rpm), damping 0.05. The final auger motor mass is 177 g.
  - `chute_tilt_joint`: revolute, `drill_mast` → `transfer_chute`, +Y, −0.872665…0 rad (0 deployed, −50° parked), effort 0.2 N·m (MG90S stall class), velocity 6 rad/s placeholder, damping 0.05.

## Old URDF mesh-origin bug (fixed in REV01)

In `../simulation/lunar_rover.urdf` the meshes were already in millimetres in their link frames (header: `rover link mesh (mm, link frame)`), and the link frames were at the pivots, but each visual/collision `<origin>` was set to **minus the link origin in the ground frame** — for example `rocker_right` link origin (0.010698, −0.134247, 0.242081) m, visual/collision origin (−0.010698, +0.134247, −0.242081) m. At zero pose that cancels the link translation, so the mesh appeared at raw CAD-like coordinates instead of around the rocker; the old `yourdfpy` scene bounds were x [−235.5, 315.6], y [−137.1, 137.9], z [−219.9, 304.5] mm instead of the real rover envelope. Rotating a suspension or wheel joint would also swing the mesh/collision around the wrong point, so the old URDF gave physically wrong link motion and contacts.

REV01 fixes this by writing every STL in its link frame and setting all visual and collision `<origin>` tags to `0 0 0` (with `rpy="0 0 0"`); only the wheel collision cylinder keeps a non-zero origin, for the tread-centre offset. Validation confirms the new zero-pose scene bounds equal the STEP envelope. The old `../simulation/` files were intentionally left untouched.

## Other REV01 package changes

- New traceability files: `solid_to_link.csv` (all 179 solids), `joint_table.csv`, `link_mass_properties.csv` with per-link `bodies`, `triangles` and full inertia tensors, and `validation_report.md` (**102/102 independent checks passed**).
- `gazebo/lunar_rover_rev01/model.config` replaces `lunar_rover/model.config` (name `lunar_rover_rev01`, description updated to the final REV01 configuration).
- `gazebo/test_world.sdf` keeps the 100 mm step (now 0.97 × wheel radius) and includes `model://lunar_rover_rev01`.
- `simscape/import_lunar_rover_rev01.m` imports `../lunar_rover_rev01.urdf` as `lunar_rover_rev01_sm`, with updated contact cylinder dimensions (r = 0.10315 m, w = 0.070 m) and notes for the drill joints.
- Gazebo wheel friction blocks (μ = 0.8, kp = 1e6, kd = 100), DiffDrive topics (`cmd_vel`, `odom`) and the JointStatePublisher plugin are retained from REV00.

## Unchanged conventions

Units (m, kg, rad, s); X forward, Y left, Z up; right = negative Y; ground at Z = 0; zero pose = CAD saved pose; link meshes in millimetres in the link frame with `scale="0.001 0.001 0.001"`; joint names with `_joint` suffix; right-side links named `*_right`; rocker_left and diff_gear driven by `<mimic>`; wheel joints continuous about +Y; wheelbase and wheel X positions.
