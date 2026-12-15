# Lunar rover REV01 simulation model

Exported 2026-12-15 from Fusion `ROVER_MASTER_REV01_FINAL.step` (197 visible solids, 94 top-level components; STEP archived at [`../cad/step/ROVER_MASTER_REV01_FINAL.step`](../cad/step/ROVER_MASTER_REV01_FINAL.step)). Independent validation is in [`validation_report.md`](validation_report.md) (76/76 checks passed). This is the REV01 replacement for the REV00 CAD export (`ROVER_MASTER_REV00`); the archived REV00 simulation results stay under [`../docs/simulation/`](../docs/simulation/) and the REV00 STEP files remain in [`../cad/step/`](../cad/step/).

| File | What it is |
|---|---|
| `lunar_rover_rev01.urdf` | 16 links, 15 joints, masses, CoM and inertias from the STEP solids × material densities; Gazebo plugins |
| `meshes/*.stl` | One binary STL per link, in millimetres, in the link frame (16 files, 399,507 triangles) |
| `link_mass_properties.csv` | Mass, CoM, joint origin, inertia tensor, solids and triangles per link |
| `joint_table.csv` | One row per URDF joint: type, origin, axis, limits, effort, velocity, mimic |
| `solid_to_link.csv` | Traceability of all 197 visible STEP solids to links, with mass, material, density, CoM and tight STEP bbox |
| `validation_report.md` | Independent validation: 76/76 checks passed, full check log |
| `CHANGES_REV00_to_REV01.md` | What changed against the REV00 model and the old URDF bug that was fixed |
| `gazebo/lunar_rover_rev01/model.config`, `gazebo/test_world.sdf` | Gazebo Sim model metadata and test world with a 100 mm step |
| `simscape/import_lunar_rover_rev01.m` | MATLAB / Simscape Multibody import script |

## At a glance

| Quantity | REV01 value |
|---|---|
| Links / joints | 16 links, 15 joints (13 independently actuated, 2 mimic) |
| Total mass | 22.883 kg (STEP × density; report visible total 22.8831 kg) |
| Centre of gravity | Ground frame (42.51, −1.54, 277.63) mm; CAD frame (42.51, −1.54, 226.01) mm |
| Deployed envelope (L × W × H) | 804.6 × 543.0 × 823.3 mm (register: 806 × 543 × 825 mm) |
| Wheelbase / track | 598.4 mm / 473.0 mm |
| Ground clearance | 231.4 mm lowest chassis point (base plate bottom 231.6 mm); register 232 mm |
| Wheels | 6 × Ø 206.3 mm over grousers (contact radius 103.15 mm), 70 mm tread, 0.64513 kg each |
| Drill sampler | 4 articulated links, 3.535 kg, mast fold / feed / auger spin / chute tilt |

## Model conventions

- **Units**: metres, kilograms, radians, seconds. **Frames**: X forward, Y left, Z up; ground at Z = 0. The right side is negative Y (ROS REP-103, same as the REV00 model).
- **Ground shift**: the REV01 CAD ground plane is at z = −51.62 mm. Everything is expressed in the simulation frame `G(p) = (x/1000, y/1000, z/1000 + 0.05162)` m. To convert a CAD coordinate quoted below in mm to the ground frame, add 51.62 mm to Z.
- **Zero pose = CAD saved pose**: rockers level, bogies at their flat-ground rest angle, drill mast upright and deployed, drill carriage at top stroke (auger tip 427.6 mm above ground), transfer chute deployed. All joint values are 0 at zero pose.
- **Link frames** sit at the physical pivots / wheel centres. All zero-pose link orientations are identity (rpy = 0 everywhere).
- **Meshes**: each STL is in millimetres in its own link frame; the URDF uses `scale="0.001 0.001 0.001"` with identity visual and collision origin. Every link except the wheels collides with its mesh.
- **Old URDF bug fixed**: in the REV00 URDF the mesh files were in the link frame but the visual/collision `<origin>` was set to −(link origin in the ground frame), so every link except `base_link` was drawn and collided at the wrong place relative to its pivot. In this package all visual/collision origins are `0 0 0`, so zero-pose scene bounds equal the true STEP envelope.
- **Welded groups**: `base_link` includes the chassis, covers, 0.735 kg battery, 1.53 kg electronics box, sample store, mast hinge brackets, the two fold gearmotors and the mast rest; each rocker and bogie includes its drive motors, adapter plates, bearings and fasteners. Two hidden/stray solids in the STEP (`chassis:1+pipe:1`, `chassis:1+626-ZZ:1`) are excluded.
- **Materials/mass**: each solid's density and mass come from the REV01 mass-property report; inertia tensors were computed from the STEP solids with OCP `BRepGProp` about each link CoM. Visual appearance is not colour-coded in the URDF; material per solid is in `solid_to_link.csv`.

## Links

Frame origin is the link-frame origin at zero pose. For every link except `base_link`, it is given in CAD mm (add 51.62 mm to Z for the ground frame); `base_link` is at (0, 0, 0) on the ground. The URDF inertial origin is the link CoM relative to the link frame.

| Link | Parent joint | Solids | Mass (kg) | Frame origin, CAD (mm) | Contents |
|---|---|---:|---:|---|---|
| `base_link` | — (root) | 72 | 8.433288 | ground (0, 0, 0) | Chassis, covers, battery 0.735 kg, electronics 1.53 kg, sample store, 2 hinge brackets, 2 fold gearmotors (0.300 kg each), mast rest |
| `rocker_right` | `rocker_right_joint` | 20 | 1.705601 | (10.698, −134.247, 242.081) | Rocker, rocker/bogie links, clamps, front motor + bracket + adapter, 2 bearings, bevel pinion, pivot extension, fasteners |
| `rocker_left` | `rocker_left_joint` | 18 | 1.701889 | (10.894, 124.859, 242.195) | Mirror of right rocker |
| `bogie_right` | `bogie_right_joint` | 19 | 1.549141 | (−155.351, −143.999, 151.603) | Bogie, rear leg, corner bracket, mid + rear motors (0.300 kg each) with brackets/adapters, 4 bearings, fasteners |
| `bogie_left` | `bogie_left_joint` | 18 | 1.546419 | (−155.352, 198.099, 151.603) | Mirror of right bogie |
| `diff_gear` | `diff_gear_joint` | 1 | 0.540886 | (13.821, −3.427, 211.021) | Central 40T straight bevel gear |
| `wheel_front_right` | `wheel_front_right_joint` | 3 | 0.645130 | (299.127, −230.250, 51.527) | PETG tire 0.61796 kg + 6063 drive hub + drive sleeve |
| `wheel_mid_right` | `wheel_mid_right_joint` | 3 | 0.645130 | (−4.001, −230.250, 51.595) | Same wheel assembly |
| `wheel_rear_right` | `wheel_rear_right_joint` | 3 | 0.645130 | (−299.313, −230.250, 51.443) | Same wheel assembly |
| `wheel_front_left` | `wheel_front_left_joint` | 3 | 0.645130 | (299.127, 230.250, 51.527) | Mirrored wheel assembly |
| `wheel_mid_left` | `wheel_mid_left_joint` | 3 | 0.645130 | (−4.001, 230.250, 51.595) | Mirrored wheel assembly |
| `wheel_rear_left` | `wheel_rear_left_joint` | 3 | 0.645130 | (−299.313, 230.250, 51.443) | Mirrored wheel assembly |
| `drill_mast` | `mast_fold_joint` | 14 | 2.279215 | (266.700, 75.000, 320.000) | Mast posts, rails, plates, lead screw, bearings, NEMA17 stepper, MG90S servo |
| `drill_carriage` | `drill_feed_joint` | 12 | 0.983956 | (309.000, −45.000, 651.000) | Carriage plate, linear blocks, lead nut, auger motor 0.300 kg, bearings, coupler |
| `auger` | `auger_spin_joint` | 3 | 0.259033 | (320.000, 0.000, 528.750) | Auger flight, shaft and drill tip |
| `transfer_chute` | `chute_tilt_joint` | 2 | 0.012881 | (276.000, 16.250, 290.000) | Transfer chute trough and side walls |

Full inertia tensors, CoM and link-frame coordinates are in `lunar_rover_rev01.urdf` and `link_mass_properties.csv`.

## Joints

| Joint | Type | Parent → Child | Axis | Limits (rad or m) | Effort | Velocity | Damping | Notes |
|---|---|---|---|---|---|---|---|---|
| `rocker_right_joint` | revolute | `base_link` → `rocker_right` | +Y | ±0.139626 (±8°) | 50 N·m | 2.0 rad/s | 0.05 | Independent suspension DOF; unchanged from REV00 |
| `rocker_left_joint` | revolute | `base_link` → `rocker_left` | +Y | ±0.139626 | 50 N·m | 2.0 rad/s | 0.05 | Mimic: −1.0 × `rocker_right_joint` (bevel differential) |
| `diff_gear_joint` | revolute | `base_link` → `diff_gear` | (−0.003640, 0, −0.999993) | ±0.069813 (±4°) | 50 N·m | 1.0 rad/s | 0.05 | Mimic: 0.5 × `rocker_right_joint` (40T gear, 20T pinions) |
| `bogie_right_joint` | revolute | `rocker_right` → `bogie_right` | +Y | −0.420624 … +0.539307 | 50 N·m | 2.0 rad/s | 0.05 | CAD limits −25°/+30° minus −0.9° rest angle |
| `bogie_left_joint` | revolute | `rocker_left` → `bogie_left` | +Y | −0.420624 … +0.539307 | 50 N·m | 2.0 rad/s | 0.05 | Same limits |
| `wheel_*_joint` (6) | continuous | rocker/bogie → wheel | +Y | — | 6.865 N·m | 3.141593 rad/s | 0.05 | Rhino RMCS-5029 IG32 30 rpm: rated torque / rated speed |
| `mast_fold_joint` | revolute | `base_link` → `drill_mast` | +Y | −1.570796 … 0 (−90° … 0) | 7.0 N·m | 0.5 rad/s | 0.05 | 0 = deployed upright; −90° folds mast back onto mast rest |
| `drill_feed_joint` | prismatic | `drill_mast` → `drill_carriage` | +Z | −0.526 … 0 | 10 N | 0.01 m/s | 1.0 | 0 = top stroke; −0.526 m = full 526 mm feed |
| `auger_spin_joint` | continuous | `drill_carriage` → `auger` | +Z | — | 0.981 N·m | 31.415927 rad/s | 0.05 | Rhino RMCS-3035 300 rpm: 10 kg·cm continuous, 300 rpm |
| `chute_tilt_joint` | revolute | `drill_mast` → `transfer_chute` | +Y | −0.872665 … 0 (−50° … 0) | 0.2 N·m | 6.0 rad/s | 0.05 | 0 = deployed; −50° = parked (raised) |

### Suspension and differential (unchanged from REV00)

Rocker travel stays ±8° because beyond about 9° the inboard bogie-pivot dome nut hits the bottom frame bar; ±8° still covers a 100 mm step under one front wheel (about 6.4° rocker travel with the differential). `rocker_left` and `diff_gear` use URDF `<mimic>` tags; Gazebo Sim ignores `<mimic>` unless a coupling plugin is added (see Gazebo notes). Effort, velocity and damping of the suspension joints are simulation placeholders carried over from REV00.

### Drive wheels (changed in REV01)

Each of the six wheels is driven by a Rhino RMCS-5029 IG32 12 V gearmotor, 30 rpm, 300 g. Datasheet figures used for the URDF:

| Rating | kg·cm | N·m | Used in URDF |
|---|---:|---:|---|
| Rated torque | 70 | 6.865 | **`effort = 6.865` N·m** |
| Continuous max | 75 | 7.355 | — |
| Break / intermittent | 100 | 9.807 | — |
| Stall | > 200 | > 19.61 | — |
| Rated speed | — | 30 rpm = 3.141593 rad/s | **`velocity = 3.141593` rad/s** |

At the 103.15 mm contact radius, 30 rpm gives 0.324 m/s (same top speed as the REV00 60 rpm / 51.55 mm arrangement). The URDF effort is the *rated* torque, a conservative continuous cap: 1.07× below continuous max and 2.86× below stall. If a simulation needs the full stall capability for a step climb, raise `effort` to the stall value in the simulator; friction and skid-steer scrubbing will consume part of it. Wheel joint damping is 0.05 N·m·s/rad (same as REV00).

### Drill sampler (new in REV01)

The drill is modelled as four links and four joints instead of one welded lump, with zero at the CAD saved pose and all travel in the negative direction:

- **`mast_fold_joint` (−90° … 0, +Y)**: 0 is mast upright; −90° folds the whole mast/carriage/auger/chute backward and down onto the mast rest on the chassis. **Effort 7.0 N·m** = Earth fold torque from the register: 3.535 kg × 9.807 m/s² × 0.2021 m hinge-to-CoM arm = 7.0 N·m total, i.e. 3.5 N·m per fold gearmotor (two motors, one each side). On the Moon the static fold demand is only ≈ 1.16 N·m, so the Earth value is conservative. The gearmotor model is not yet chosen (register sheet "Still needed": needs ≥ 3.5 N·m each on Earth plus margin); its 0.300 kg mass each is a placeholder. **Velocity 0.5 rad/s is a placeholder** (90° in 3.14 s at constant speed); replace it when the gearmotor ratio is known.
- **`drill_feed_joint` (prismatic, −0.526 … 0 m, +Z)**: 0 is the top stroke; −0.526 m is the full 526 mm feed from the register (carriage bottom 641 mm to bottom plate 110 mm, less end stops). At −0.526 the auger axis drops from z = 580.37 mm to 54.37 mm and the auger tip reaches z = −98.38 mm (427.6 − 526 = −98.4 mm below ground). **Effort 10 N** is the design feed-thrust limit set by the NEMA17 driver current limit; the design study showed lunar drilling stability limits thrust to about 10 N (safe up to 11.6 N on slopes ≤ 15°), far below the lead-screw buckling limit (≈ 233 N, factor 4.5). **Velocity 0.01 m/s is a rapid-motion placeholder**: nominal drilling feed is 1–2 mm/s (0.001–0.002 m/s), so a full 526 mm feed takes 263–526 s at nominal rate, or 52.6 s at this cap. Damping 1.0 N·m·s/m (equivalent to a small leadscrew/guide friction placeholder).
- **`auger_spin_joint` (continuous, +Z)**: 300 rpm = 31.415927 rad/s, spinning the auger about its vertical axis through (x, y) = (320, 0) mm. **Effort 0.981 N·m** = 10 kg·cm, the continuous torque rating of the Rhino RMCS-3035 IG32 300 rpm motor (300 g). Vendor stall is about 40 kg·cm ≈ 3.9 N·m, while the drill design note uses a more conservative ~1 N·m stall figure; 0.981 N·m is therefore a safe continuous working limit. The CAD envelope is still the 37 mm gearmotor (96.6 × Ø37 mm) while the seller lists a 70 mm body / Ø32 mm gearbox (register "Still needed"); remodelling the motor will slightly change the carriage/auger CoM but not the joint layout.
- **`chute_tilt_joint` (−50° … 0, +Y)**: 0 is deployed under the auger for soil discharge; −50° raises and pulls the chute back to the parked position for drilling/retracting. **Effort 0.2 N·m** ≈ 2 kg·cm, the stall torque class of the MG90S micro servo (13.4 g) driving it; **velocity 6 rad/s** is a loaded-speed placeholder (about 0.17 s per 60°, versus ≈ 0.1 s/60° no-load for this servo class). The chute is a thin printed trough (12.9 g); its own inertia is negligible, so the servo limits, not the joint dynamics, are the binding constraint.

**Stowed envelope check.** Folding the mast −90° and parking the chute −50° gives a folded drill occupying x [−184.9, 484.7], y [−95.0, 95.0], z [361.6, 456.9] mm in the ground frame. The lowest folded drill point (361.6 mm) sits 0.4 mm above the mast-rest bar (top 361.2 mm) and above the chassis top (≈ 356 mm). The whole-rover stowed envelope is **887.1 × 543.0 × 463.5 mm (L × W × H)** against the register estimate 837 × 543 × 464 mm: width and height match (height is set by the fold gearmotors at the hinge, top 463.4 mm; folded carriage top 456.9 mm), but the stowed length is **50 mm longer** than estimated. Cause: the mast hinge is at CAD z = 320 mm while the mast bottom plate is at CAD z = 102–110 mm, so the lower 210 mm of mast swings forward/up to x = +484.7 mm when folded, 82 mm ahead of the front wheel face (+402.2 mm); the rear wheel stays at −402.4 mm. This is real STEP geometry, not tessellation. Either accept ~887 mm stowed length, fold less than 90°, or move the hinge / shorten the lower mast if 837 mm is a hard requirement.

## Gazebo Sim

```bash
cd gazebo
gz sdf -p ../lunar_rover_rev01.urdf > lunar_rover_rev01/model.sdf   # URDF -> SDF, keeps the Gazebo tags
cp -r ../meshes lunar_rover_rev01/                                # meshes beside model.sdf
export GZ_SIM_RESOURCE_PATH=$PWD
gz sim test_world.sdf
gz topic -t /cmd_vel -m gz.msgs.Twist -p 'linear: {x: 0.2}'        # drive forward (skid steer)
```

- Embedded plugins: `gz::sim::systems::DiffDrive` on `cmd_vel` / `odom`, `gz::sim::systems::JointStatePublisher`. DiffDrive drives all three left joints together and all three right joints together with `wheel_separation = 0.473` m, `wheel_radius = 0.10315` m, `max_linear_velocity = 0.324` m/s (the 30 rpm limit). Gazebo's default `max_angular_velocity` (1.0 rad/s) applies because the URDF does not override it.
- Wheel contact: each wheel has a smooth cylinder collision (r = 0.10315 m, length 0.070 m, rpy `1.570796 0 0`) centred on the tread, offset −6.25 mm (right) or +6.25 mm (left) along Y in the link frame. The `<gazebo reference="wheel_*">` blocks set `mu1 = mu2 = 0.8`, `kp = 1e6`, `kd = 100`. Grousers are not modelled in collision.
- Mimic caveat: if your Gazebo version does not enforce `<mimic>`, the two rockers float independently; add a joint-coupling plugin or constrain them in SDF. `rocker_right` is the independent joint, `rocker_left = −1 × rocker_right`, `diff_gear = +0.5 × rocker_right`.
- Drill joints are not driven by the DiffDrive plugin. Command `mast_fold_joint`, `drill_feed_joint`, `auger_spin_joint`, `chute_tilt_joint` with `gz::sim::systems::JointPositionController` / `JointVelocityController` or your own controller. Park the chute and raise the auger to the top before folding the mast; the chute sweeps through the space below the auger.
- `test_world.sdf` keeps the 100 mm step (about 0.97 × the 103.15 mm wheel radius) and defaults to Earth gravity 9.81 m/s² with a comment for lunar 1.62 m/s². The rover is spawned 2 mm above the ground; wheel collision bottoms are within 0.09 mm of Z = 0.

## Simscape Multibody

Run `simscape/import_lunar_rover_rev01.m` from its folder (MATLAB + Simscape Multibody):

```matlab
here = fileparts(mfilename('fullpath'));
urdf = fullfile(here, '..', 'lunar_rover_rev01.urdf');
[mdl, info] = smimport(urdf, 'ModelName', 'lunar_rover_rev01_sm');
```

After import: couple `rocker_left_joint` to `rocker_right_joint` (ratio −1, e.g. Common Gear Constraint or a −1 Gain) and weld or couple `diff_gear_joint` (0.5 × rocker_right); add Spatial Contact Force blocks between each wheel cylinder (r = 0.10315 m, w = 0.070 m, already offset to the tread centre in the URDF) and a ground brick at Z = 0; set Mechanism Configuration gravity to `[0 0 −9.81]` (Earth) or `[0 0 −1.62]` (Moon); actuate the six wheel joints by torque/speed and the four drill joints with the limits from `joint_table.csv`.

## Assumptions to confirm

- **Drive motors**: effort = rated torque 6.865 N·m, velocity = 30 rpm; stall headroom (> 19.6 N·m) is not used in the URDF. Motor mass 300 g each (Rhino RMCS-5029 IG32 30 rpm). Face mounting pattern is not modelled (PCD 26 mm assumed in the adapter plate).
- **Wheel mass**: CAD uses solid PETG density (617.96 g per tire). The register notes a printed wheel with slicer settings may weigh ≈ 520 g (≈ 98 g lighter each, ≈ 0.59 kg over six wheels). This changes total mass, CoG and wheel inertia, so re-run the export if the slicer mass is confirmed.
- **PETG material**: the REV00 confusion between PA12-CF and PETG is resolved in REV01: wheels are PETG per the design card; all densities/materials are in `solid_to_link.csv`.
- **Fold gearmotors**: model, torque and speed not chosen yet. Effort 7.0 N·m total = Earth fold torque (3.5 N·m per motor); velocity 0.5 rad/s is a placeholder; 0.300 kg each is a placeholder mass.
- **Drill feed**: effort 10 N = design thrust limit (current-limited NEMA17); velocity 0.01 m/s = rapid bound, not the 1–2 mm/s drilling feed. Lead screw final cut length (CAD 617 mm vs 560 mm used in the report) and root diameter still need measuring.
- **Auger motor**: Rhino RMCS-3035 IG32 300 rpm, 0.981 N·m = 10 kg·cm continuous, 300 rpm. CAD envelope is still Ø37 × 96.6 mm vs seller 70 mm body / Ø32 gearbox. Vendor stall ≈ 40 kg·cm (3.9 N·m) vs design note ≈ 1 N·m.
- **Chute servo**: MG90S-class, effort 0.2 N·m and velocity 6 rad/s are class approximations; servo horn/linkage compliance not modelled.
- **Battery and electronics**: modelled as CAD bodies with equivalent densities — battery 3S4P Samsung 25R 0.735 kg including tray; electronics box 1.53 kg with the CAD envelope 110 × 80 × 30 mm (the thermal report used 180 × 140 × 50 mm; actual enclosure and contents still to be confirmed).
- **Wheel contact**: smooth cylinder at grouser-tip radius 103.15 mm, width 70 mm; physical wheel centres are at z = 103.06–103.22 mm, so cylinder bottoms sit at −0.003 / +0.065 / −0.087 mm (front / mid / rear) relative to Z = 0 — below 0.1 mm and ignored. Grouser/soil interaction is not modelled in rigid-body simulation.
- **Excluded solids**: `chassis:1+pipe:1` and `chassis:1+626-ZZ:1` are hidden stray bodies in the STEP and are not part of the 22.883 kg model. The register CoG (42.4, −1.3, 226.4) mm / 277.9 mm height and the all-body report CoG (43.72, −4.53, 226.33) mm differ slightly from the visible model CoG (42.51, −1.54, 226.01) mm / 277.63 mm height because of hidden-body inclusion and rounding.
- **Register vs model envelope**: deployed 804.6 × 543.0 × 823.3 mm vs register 806 × 543 × 825 mm (register rounded/conservative; tight STEP boxes agree with the tessellation to 0.03 mm). Stowed 887.1 × 543.0 × 463.5 mm vs register estimate 837 × 543 × 464 mm (50 mm length difference explained above).
- **Suspension joint effort/velocity** (50 N·m / 2.0 rad/s, bogies same; diff gear 1.0 rad/s) and damping 0.05 are simulation placeholders inherited from REV00, not actuator ratings.
- **Unresolved supplier data** (register "Still needed"): R12 pivot bearing C/C0 ratings, bevel gear module/tooth counts, fastener property classes, 4040/2020 supplier profile drawings, actual electronics enclosure, lead screw final cut length. These do not change the URDF kinematics; update masses/inertias if real parts differ.
