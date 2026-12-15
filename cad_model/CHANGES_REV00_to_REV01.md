# Changes from REV00 to REV01 (`cad_model/`)

The REV00 CAD export was exported from Fusion `ROVER_MASTER_REV00` v21 (chassis v38) on 2026-12-13: 12 links, 11 joints, 11.8175 kg, no drill, battery or electronics. Its simulation report is archived under `../docs/simulation/`; its STEP files remain in `../cad/step/`. The REV01 package (this folder) is exported from `ROVER_MASTER_REV01_FINAL.step` (197 visible solids, 94 top-level components) on 2026-12-15: 16 links, 15 joints, 22.8831 kg, with the articulated drill sampler, 206.3 mm PETG wheels, Rhino IG32 30 rpm drives, battery, electronics and covers.

## Summary

| Item | REV00 (`ROVER_MASTER_REV00`) | REV01 (`cad_model/` / `ROVER_MASTER_REV01_FINAL`) | Change |
|---|---|---|---|
| Links | 12 | 16 | +4 drill links (`drill_mast`, `drill_carriage`, `auger`, `transfer_chute`) |
| Joints | 11 (9 independent) | 15 (13 independent) | +4 actuated drill joints (`mast_fold`, `drill_feed`, `auger_spin`, `chute_tilt`) |
| Total mass | 11.8175 kg | 22.8831 kg | +11.0656 kg (+93.6 %) |
| CoG height above ground | 181.8 mm | 277.6 mm | +95.8 mm |
| CoG x, y (ground) | (4.2, −0.7) mm | (42.51, −1.54) mm | +38.3 mm forward |
| Deployed envelope L × W × H | — (not reported; old scene bounds broken) | 804.6 × 543.0 × 823.3 mm | new |
| Stowed envelope L × W × H | — | 887.1 × 543.0 × 463.5 mm | register estimate 837 × 543 × 464 mm; length +50 mm (see README) |
| Wheel diameter | 103.8 mm mesh (collision r = 51.55 mm) | 206.29 mm over grousers (contact r = 103.15 mm) | ×1.99 |
| Wheel width / wheel mass | 58 mm mesh incl. hub; 46 mm collision / 0.22090 kg each | 70 mm tread, 82.5 mm incl. hub / 0.64513 kg each | collision width +24 mm; mass ×2.92 |
| Wheelbase | 598.4 mm | 598.4 mm | unchanged |
| Track (collision centres) | 448.02 mm | 473.00 mm | +25.0 mm (+12.5 mm per side) |
| Ground clearance (chassis underside) | 180 mm (base plate) | Base plate bottom 231.6 mm; lowest chassis component (`housing cover` bottom) 231.4 mm; register 232 mm | +51.6 mm (≈ wheel radius growth) |
| Drive motors | 37 mm gearmotor, 60 rpm, 177 g; effort 3.9 N·m (stall), 6.28 rad/s | Rhino RMCS-5029 IG32, 30 rpm, 300 g; effort 6.865 N·m (rated), 3.141593 rad/s | new motor; same 0.324 m/s top speed |
| Suspension | rocker ±8°, mimic left −1 / diff +0.5, bogie −0.420624…+0.539307 | identical values | unchanged |
| Drill sampler | none (fixed lump removed in earlier study; not in URDF) | 4 links / 4 joints, 3.535 kg | new articulation |
| Ground plane in CAD | z = 0 | z = −51.62 mm | all ground-frame Z shifted +51.62 mm |
| URDF visual/collision origins | wrong (−link origin; mesh rendered at CAD-global coordinates) | identity (mesh in link frame) | bug fixed; zero-pose scene now matches STEP |
| Gazebo `wheel_separation` / `wheel_radius` | 0.4480 m / 0.05155 m | 0.473 m / 0.10315 m | updated to geometry |
| Gazebo `max_linear_velocity` | 0.324 m/s | 0.324 m/s | unchanged (30 rpm × 103.15 mm = 0.324 m/s) |
| Package extras | `gazebo/lunar_rover/`, `gazebo/test_world.sdf`, `simscape/import_lunar_rover.m` | `gazebo/lunar_rover_rev01/`, `gazebo/test_world.sdf`, `simscape/import_lunar_rover_rev01.m`, validation report | renamed/adapted |

## Link mass changes

| Link | REV00 (kg) | REV01 (kg) | Δ (kg) |
|---|---:|---:|---:|
| `base_link` | 4.79351 | 8.433288 | +3.6398 |
| `rocker_right` | 1.48273 | 1.705601 | +0.2229 |
| `rocker_left` | 1.47374 | 1.701889 | +0.2281 |
| `bogie_right` | 1.10194 | 1.549141 | +0.4472 |
| `bogie_left` | 1.09922 | 1.546419 | +0.4472 |
| `diff_gear` | 0.54097 | 0.540886 | −0.0001 |
| `wheel_*` (6 ×) | 0.22090 each | 0.645130 each | +0.4242 each |
| `drill_mast` | — | 2.279215 | new |
| `drill_carriage` | — | 0.983956 | new |
| `auger` | — | 0.259033 | new |
| `transfer_chute` | — | 0.012881 | new |
| **Total** | **11.81751** | **22.883089** | **+11.06558** |

What drives the changes:

- **`base_link` +3.6398 kg** is entirely added equipment on the unchanged chassis (the chassis frame, base plate, covers and corner blocks are 4.7935 kg as before): battery pack 3S4P Samsung 25R 0.735 kg; electronics box 1.53 kg; chassis covers/panels 0.495 kg; two fold gearmotors 0.600 kg; sample store 0.116 kg; mast rest 0.109 kg; two mast hinge brackets 0.055 kg. The REV01 `base_link` has 72 STEP solids (the chassis/cover solids plus the 18 added battery, electronics, cover, fold-gearmotor, sample-store, mast-rest and hinge-bracket bodies).
- **Rockers +0.223/+0.228 kg and bogies +0.447 kg each** reflect the drive-train change: six Rhino IG32 300 g motors replace the 37 mm 177 g motors (+0.123 kg × 6 = +0.738 kg), six motor adapter plates, new/larger motor-axle brackets, the drive sleeves now carried on the wheels, and the additional bearings/fasteners (REV01 solid counts: 20 / 18 in the rockers and 19 / 18 in the bogies). The bevel pinions stay grouped with the rockers; the central bevel gear (0.541 kg) is `diff_gear`.
- **Wheels +0.424 kg each (+2.545 kg total)**: 206.3 mm PETG wheel-lunar-v2 tires 0.61796 kg each (vs old 103.8 mm ABS tire 0.212 kg + clamping hub 8.4 g), plus 6063 drive hub 0.0086 kg and a drive sleeve 0.0186 kg (old wheel: tire + clamping hub; new: tire + drive hub + drive sleeve = 3 solids). Register notes the printed mass could be ≈ 520 g per tire with slicer settings; CAD uses solid density 618 g.
- **Drill sampler +3.5351 kg**: mast group 2.2792 kg (incl. NEMA17 lead-screw stepper 0.268 kg, MG90S servo 13.4 g), carriage group 0.9840 kg (incl. 300 g auger motor), auger 0.2590 kg, transfer chute 12.9 g. Total matches the register 3.535 kg; CoM (294.8, −7.9, 520.1) mm CAD matches the register (294.8, −7.9, 520.1) mm; moving carriage group (carriage + auger) 1.2430 kg with CoM z 655.5 mm matches the register.

## Geometry and frame changes

- **Ground shift**: the REV01 CAD ground plane is at z = −51.62 mm instead of z = 0. The export applies `G(x, y, z) = (x/1000, y/1000, z/1000 + 0.05162)` m, so the ground stays Z = 0 and the existing convention is preserved. Every link-frame Z in the ground frame is 51.62 mm higher than the equivalent CAD coordinate; parent-relative joint origins are unchanged by the shift.
- **Link frames**: rocker, bogie, differential and chassis pivots remain at the same CAD x and y — rockers at (10.698, −134.247, 242.081) and (10.894, 124.859, 242.195) mm, bogies at (−155.351, −143.999, 151.603) and (−155.352, 198.099, 151.603) mm, diff gear at (13.821, −3.427, 211.021) mm — and all are +51.62 mm in ground-frame Z. Every parent-relative joint origin of the suspension and differential matches REV00.
- **Wheel link frames**: placed at the new physical wheel centres: x = +299.127 / −4.001 / −299.313 mm (unchanged), y = ±230.250 mm (was ±224.010 mm, moved 6.24 mm outboard per side), CAD z = 51.527 / 51.595 / 51.443 mm (ground z = 0.103147 / 0.103215 / 0.103063 m, one wheel radius above Z = 0 within 0.09 mm). The wheel joint origins changed only in Y (e.g. front right rocker-relative origin y: −0.089763 → −0.096003 m).
- **Wheel collisions**: old cylinders were r = 0.05155 m, length 0.046 m, centred on the wheel link frame (`origin 0 0 0`). New cylinders are r = 0.10315 m (grouser-tip radius of the 206.3 mm tire), length = 0.070 m (70 mm tread), rpy `1.570796 0 0`, offset to the tread centre: `origin y = −0.006250 m` for right wheels and `+0.006250 m` for left wheels (measured grouser-tip y range in the link frame: right −41.25…+28.75 mm, left −28.75…+41.25 mm; tread centres at y = ±236.50 mm in the base frame). All six cylinder bottoms lie within 0.09 mm of Z = 0.
- **Envelopes**: zero-pose scene bounds are x [−402.41, 402.23], y [−271.50, 271.50], z [−0.04, 823.22] mm (L × W × H = 804.6 × 543.0 × 823.3 mm), verified against tight STEP boxes to ≤ 0.03 mm. Register lists deployed 806 × 543 × 825 mm (≤ 1.7 mm rounding difference) and stowed estimate 837 × 543 × 464 mm; the model's folded pose (mast −90°, chute −50°) gives 887.1 × 543.0 × 463.5 mm — height and width agree, but the mast bottom plate swings to x = +484.7 mm in front of the front wheels, adding 50 mm of stowed length (details in README).
- **New link frames for the drill**: `drill_mast` at the fold hinge (266.7, 75.0, 320.0) mm CAD — the hinge axis is along Y through CAD x = 266.7 mm, z = 320.0 mm, and the frame origin is placed at y = +75 mm on that axis (the mast solids span y = −90…+90 mm, so the frame sits 75 mm off the mast centreline; this shifts only the mesh origin and the inertial origin, not the rotation axis); `drill_carriage` at (309.0, −45.0, 651.0) mm (on the lead-screw / feed-slider axis x = 309, y = −45 mm at the top stroke); `auger` at (320.0, 0.0, 528.75) mm (vertical spin axis through the auger centreline, CAD z = 528.75 mm); `transfer_chute` at (276.0, 16.25, 290.0) mm (chute servo tilt pivot). All zero-pose orientations identity.

## Joint changes

- Suspension and differential joints are **unchanged** from REV00 in name, parent/child, origin, axis, limits, effort, velocity, damping and mimic (rocker_right ±8° about +Y; rocker_left mimic −1; diff_gear mimic +0.5 about (−0.003640, 0, −0.999993); bogies ±/−0.420624…+0.539307 about +Y). `rocker_left` and `diff_gear` remain mimic joints.
- **Wheel joints** remain continuous about +Y, but `effort` rises from 3.9 N·m (old 37 mm motor stall) to 6.865 N·m (Rhino RMCS-5029 IG32 rated torque 70 kg·cm), and `velocity` changes from 6.28 rad/s (60 rpm) to 3.141593 rad/s (30 rpm). Rated torque is 6.865 N·m (continuous max 7.355, break 9.807, stall > 19.61 N·m); top speed stays 0.324 m/s because the wheel radius doubled while speed halved.
- **Drill joints are new**:
  - `mast_fold_joint`: revolute, `base_link` → `drill_mast`, +Y, −1.570796…0 rad (0 deployed, −90° folded onto mast-rest), effort 7.0 N·m (Earth fold torque 3.535 kg × 9.807 × 0.2021 m = 7.0 N·m total, 3.5 N·m per fold motor), velocity 0.5 rad/s placeholder, damping 0.05.
  - `drill_feed_joint`: prismatic, `drill_mast` → `drill_carriage`, +Z, −0.526…0 m (0 top stroke, −0.526 m full 526 mm feed; auger tip +427.6 mm → −98.4 mm), effort 10 N (design thrust limit), velocity 0.01 m/s rapid placeholder, damping 1.0.
  - `auger_spin_joint`: continuous, `drill_carriage` → `auger`, +Z, effort 0.981 N·m (10 kg·cm continuous rating of Rhino RMCS-3035 300 rpm), velocity 31.415927 rad/s (300 rpm), damping 0.05.
  - `chute_tilt_joint`: revolute, `drill_mast` → `transfer_chute`, +Y, −0.872665…0 rad (0 deployed, −50° parked), effort 0.2 N·m (MG90S stall class), velocity 6 rad/s placeholder, damping 0.05.

## Old URDF mesh-origin bug (fixed in REV01)

In the REV00 URDF the meshes were already in millimetres in their link frames (header: `rover link mesh (mm, link frame)`), and the link frames were at the pivots, but each visual/collision `<origin>` was set to **minus the link origin in the ground frame** — for example `rocker_right` link origin (0.010698, −0.134247, 0.242081) m, visual/collision origin (−0.010698, +0.134247, −0.242081) m. At zero pose that cancels the link translation, so the mesh appeared at raw CAD-like coordinates instead of around the rocker; the old `yourdfpy` scene bounds were x [−235.5, 315.6], y [−137.1, 137.9], z [−219.9, 304.5] mm instead of the real rover envelope. Rotating a suspension or wheel joint would also swing the mesh/collision around the wrong point (offset from the true pivot), so the old URDF gave physically wrong link motion and contacts.

REV01 fixes this by writing every STL in its link frame and setting all visual and collision `<origin>` tags to `0 0 0` (with `rpy="0 0 0"`); only the wheel collision cylinder keeps a non-zero origin, for the tread-centre offset. Validation confirms the new zero-pose scene bounds equal the STEP envelope. The old REV00 files remain in git history, with the REV00 simulation results archived under `../docs/simulation/`.

## Other REV01 package changes

- New traceability files: `solid_to_link.csv` (all 197 solids), `joint_table.csv`, `link_mass_properties.csv` with per-link `bodies`, `triangles` and full inertia tensors, and `validation_report.md` (76/76 independent checks passed).
- `gazebo/lunar_rover_rev01/model.config` replaces `lunar_rover/model.config` (name `lunar_rover_rev01`, description updated to REV01).
- `gazebo/test_world.sdf` keeps the 100 mm step (now 0.97 × wheel radius) and includes `model://lunar_rover_rev01`.
- `simscape/import_lunar_rover_rev01.m` imports `../lunar_rover_rev01.urdf` as `lunar_rover_rev01_sm`, with updated contact cylinder dimensions (r = 0.10315 m, w = 0.070 m) and notes for the drill joints.
- Gazebo wheel friction blocks (μ = 0.8, kp = 1e6, kd = 100), DiffDrive topics (`cmd_vel`, `odom`) and the JointStatePublisher plugin are retained from REV00.

## Unchanged conventions

Units (m, kg, rad, s); X forward, Y left, Z up; right = negative Y; ground at Z = 0; zero pose = CAD saved pose; link meshes in millimetres in the link frame with `scale="0.001 0.001 0.001"`; joint names with `_joint` suffix; right-side links named `*_right`; rocker_left and diff_gear driven by `<mimic>`; wheel joints continuous about +Y; wheelbase and wheel X positions.
