# Lunar rover REV01 simulation model

This folder is the **REV01 rigid-body model** of the lunar regolith sampling rover, generated from the final Fusion export `ROVER_final.step` / `Rover_Final.f3z` and the authoritative parts list `parts-list-final-report.csv`. It is the current model used by the MuJoCo campaign and the Gazebo / Simscape import scripts. The earlier REV00 package in [`../simulation/`](../simulation/) and the archived `export_v2/` data are intentionally left untouched.

The final STEP contains **82 top-level components and 179 visible solids**. Masses and materials come from the final parts list (147 leaf rows, 178 quantity instances); inertia tensors are computed from the STEP solids with OCP `BRepGProp`. Independent validation is in [`validation_report.md`](validation_report.md) — **102/102 checks passed**.

| File | What it is |
|---|---|
| `lunar_rover_rev01.urdf` | 16 links, 15 joints, mass / CoM / inertia from the 179 visible STEP solids; Gazebo plugins |
| `meshes/*.stl` | One binary STL per link, in millimetres, in the link frame (16 files, 389,931 triangles) |
| `link_mass_properties.csv` | Mass, CoM, joint origin, full inertia tensor, solid count and triangle count per link |
| `joint_table.csv` | One row per joint: type, origin, axis, limits, effort, velocity, mimic |
| `solid_to_link.csv` | Traceability of all 179 STEP solids to link, BOM item, part name, material, density, mass, CoM and tight STEP bbox |
| `make_mass_workbook.py` | Builds the formatted Excel workbook from the three CSVs (`python -m pip install openpyxl`, then `python make_mass_workbook.py`) |
| `ROVER_REV01_component_mass_properties.xlsx` | 9-sheet component workbook: summary, 82 components, 179 solids, 147 BOM items, 16 links, 15 joints, materials, charts and notes |
| `validation_report.md` | Independent validation: 102/102 checks, full check log, materials and parts-list reconciliation |
| `CHANGES_REV00_to_REV01.md` | REV00 → REV01 changes, the final mass/material recheck, and the old URDF mesh-origin bug |
| `gazebo/lunar_rover_rev01/model.config`, `gazebo/test_world.sdf` | Gazebo Sim metadata and test world with a 100 mm step |
| `simscape/import_lunar_rover_rev01.m` | MATLAB / Simscape Multibody import script |
| `mujoco/build_mjcf.py` | Builds a native MJCF model and scenes from the URDF (free-floating base, mimic equalities, wheel primitives, CAD hulls) |
| `mujoco/lunar_rover_rev01.xml`, `mujoco/scene*.xml` | Generated rover MJCF, flat-ground scene and 100 mm step scene |

`ROVER_REV01_component_mass_properties.xlsx` is the shareable component list: one row per top-level Fusion component with its actual assembly name, material(s), mass and weight, CoM and CoG in CAD and ground frames, volume, effective density and tight STEP bounding box. The **Solid details** sheet keeps the 179-solid traceability, **BOM items** reconciles the 147 parts-list leaves, **Links** and **Joints** carry the URDF mass/inertia and limits, and **Notes** documents the 21.355633 kg mass basis and the 152.105 g hidden-part caveat. It is generated from the CSVs by `make_mass_workbook.py`, so it can be rebuilt after any model change.

## At a glance

| Quantity | REV01 final value |
|---|---|
| Links / joints | 16 links, 15 joints (13 independently actuated, 2 mimic) |
| Total mass | **21.355633 kg** (visible 179-solid model, equals parts-list leaf roll-up) |
| Centre of gravity | Ground frame **(46.33, −0.09, 280.07) mm**; CAD frame (46.33, −0.09, 228.45) mm |
| Deployed envelope (L × W × H) | **804.6 × 543.0 × 823.3 mm** (register: 806 × 543 × 825 mm) |
| Stowed envelope (L × W × H) | 887.1 × 543.0 × 463.5 mm (mast −90°, chute parked; see caveat) |
| Wheelbase / track | 598.4 mm / 473.0 mm |
| Ground clearance | 231.4 mm lowest chassis point (base-plate bottom 231.6 mm; register 232 mm) |
| Wheels | 6 × Ø 206.3 mm over grousers (contact radius 103.15 mm), 70 mm tread, **0.626564 kg each** |
| Drill sampler | 4 articulated links, **3.412103 kg**, mast fold / 526 mm feed / auger spin / chute tilt |
| Hidden legacy parts | 152.105 g (`pipe` + `626-ZZ`) absent from the STEP; if included, total = 21.507737 kg |

## Source, mass basis and provenance

- **Authoritative inputs:** final Fusion archive `Rover_Final.f3z` and its STEP export `ROVER_final.step`; parts list `parts-list-final-report.csv`. The STEP is archived in the repository at `cad/step/ROVER_final.step`. The earlier `ROVER_MASTER_REV01_FINAL.step` / `ROVER_MASTER_REV01_FINAL.f3z` (197 solids, 94 top-level components) is the preceding REV01 export and is kept as history.
- **Mass basis:** each of the 178 parts-list quantity instances receives its unit mass. The two-body `housing cover` component (324.179 g total) is split between its two STEP bodies by volume, giving 179 solid masses that sum to **21,355.633 g**.
- **Hidden-part reconciliation:** the parts-list Chassis row 19 is 5,999.551 g, while its visible descendant leaf roll-up is 5,847.446 g. The 152.105 g difference is a hidden Fusion-only legacy `pipe` + `626-ZZ` pair with no geometry in the exported STEP. It is excluded from the visible-solid model (the same convention as the earlier package). If the hidden mass were included as a lumped base mass, the model would weigh 21.507737 kg.
- **Inertia:** each solid's inertia is taken from the STEP `BRepGProp` volume moments, scaled by its assigned density, then parallel-axis shifted to the link CoM. The tessellation is used only for the visual meshes, never for mass properties.
- **Fusion archive caveat:** `Rover_Final.f3z` is the final file supplied for this recheck. Its internal root lineage is `ROVER_MASTER_REV00` (the Fusion document was started from the REV00 master), so the file name and internal lineage differ. The exported STEP, the 179-solid inventory and the parts list agree, and they are treated as authoritative here.

## Model conventions

- **Units:** metres, kilograms, radians, seconds. **Frames:** X forward, Y left, Z up; ground at Z = 0. Right is negative Y (ROS REP-103, same as REV00).
- **Ground shift:** the final CAD ground plane is at z = −51.62 mm. Everything is expressed in the simulation frame `G(p) = (x/1000, y/1000, z/1000 + 0.05162)` m. To convert a CAD coordinate in mm to the ground frame, add 51.62 mm to Z.
- **Zero pose = CAD saved pose:** rockers level, bogies at their flat-ground rest angle, drill mast upright and deployed, drill carriage at top stroke (auger tip 427.6 mm above ground), transfer chute deployed. All joint values are 0 at zero pose.
- **Link frames** sit at the physical pivots / wheel centres. All zero-pose link orientations are identity (rpy = 0 everywhere).
- **Meshes:** each STL is in millimetres in its own link frame; the URDF uses `scale="0.001 0.001 0.001"` with identity visual and collision origin. Every link except the wheels collides with its mesh. Wheel collisions are smooth cylinders at the grouser-tip radius.
- **Old URDF mesh-origin bug fixed:** in `../simulation/lunar_rover.urdf` the STLs were in the link frame but the visual/collision `<origin>` was set to −(link origin in the ground frame), so every link except `base_link` was drawn and collided at the wrong place relative to its pivot. Here all visual/collision origins are `0 0 0` except the wheel-cylinder tread offset; zero-pose scene bounds equal the STEP envelope.
- **Welded groups:** `base_link` includes the chassis, covers, 1.500 kg battery, 0.500 kg electronics box, sample store, mast hinge brackets, the two fold gearmotors (0.300 kg each) and the mast rest. Each rocker and bogie includes its drive motors, aluminium axle brackets, bearings and fasteners.
- **Materials:** each solid's material and mass come from the final parts list; density is back-calculated as mass / STEP volume (so `equivalent density` appears for battery, electronics and gearmotors). Per-solid material, density and BOM row are in `solid_to_link.csv`.

## Links

Frame origin is the link-frame origin at zero pose. For every link except `base_link`, it is given in CAD mm (add 51.62 mm to Z for the ground frame); `base_link` is at (0, 0, 0) on the ground. The URDF inertial origin is the link CoM relative to the link frame.

| Link | Parent joint | Solids | Mass (kg) | Frame origin, CAD (mm) | Contents |
|---|---|---:|---:|---|---|
| `base_link` | — (root) | 72 | 8.168248 | ground (0, 0, 0) | Chassis, covers, battery 1.500 kg, electronics 0.500 kg, sample store, 2 hinge brackets, 2 fold gearmotors (0.300 kg each), mast rest |
| `rocker_right` | `rocker_right_joint` | 18 | 1.369531 | (10.698, −134.247, 242.081) | Rocker, rocker/bogie links, clamps, front motor 177 g + aluminium bracket, 2 bearings, bevel pinion, pivot extension, fasteners |
| `rocker_left` | `rocker_left_joint` | 16 | 1.564049 | (10.894, 124.859, 242.195) | Mirror of right rocker; includes the heavier 263.237 g steel mirrored bogie link (see caveat) |
| `bogie_right` | `bogie_right_joint` | 15 | 1.272037 | (−155.351, −143.999, 151.603) | Bogie, rear leg, corner bracket, mid + rear motors 177 g each with aluminium brackets, 4 bearings, fasteners |
| `bogie_left` | `bogie_left_joint` | 14 | 1.269314 | (−155.352, 198.099, 151.603) | Mirror of right bogie |
| `diff_gear` | `diff_gear_joint` | 1 | 0.540967 | (13.821, −3.427, 211.021) | Central 40T straight bevel gear |
| `wheel_front_right` | `wheel_front_right_joint` | 2 | 0.626564 | (299.127, −230.250, 51.527) | PETG tire 0.617962 kg + 6063-T5 wheel-drive hub 0.008602 kg |
| `wheel_mid_right` | `wheel_mid_right_joint` | 2 | 0.626564 | (−4.001, −230.250, 51.595) | Same wheel assembly |
| `wheel_rear_right` | `wheel_rear_right_joint` | 2 | 0.626564 | (−299.313, −230.250, 51.443) | Same wheel assembly |
| `wheel_front_left` | `wheel_front_left_joint` | 2 | 0.626564 | (299.127, 230.250, 51.527) | Mirrored wheel assembly |
| `wheel_mid_left` | `wheel_mid_left_joint` | 2 | 0.626564 | (−4.001, 230.250, 51.595) | Mirrored wheel assembly |
| `wheel_rear_left` | `wheel_rear_left_joint` | 2 | 0.626564 | (−299.313, 230.250, 51.443) | Mirrored wheel assembly |
| `drill_mast` | `mast_fold_joint` | 14 | 2.279216 | (266.700, 75.000, 320.000) | Mast posts, rails, plates, lead screw, bearings, NEMA17 lead-screw stepper (0.268 kg), MG90S servo |
| `drill_carriage` | `drill_feed_joint` | 12 | 0.860955 | (309.000, −45.000, 651.000) | Carriage plate, linear blocks, lead nut, auger motor 177 g, bearings, coupler, brackets |
| `auger` | `auger_spin_joint` | 3 | 0.259051 | (320.000, 0.000, 528.750) | Auger flight, shaft and drill tip |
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
| `wheel_*_joint` (6) | continuous | rocker/bogie → wheel | +Y | — | 6.865 N·m | 3.141593 rad/s | 0.05 | REV01 drive rating: rated torque / 30 rpm |
| `mast_fold_joint` | revolute | `base_link` → `drill_mast` | +Y | −1.570796 … 0 (−90° … 0) | 7.0 N·m | 0.5 rad/s | 0.05 | 0 = deployed upright; −90° folds mast back onto mast rest |
| `drill_feed_joint` | prismatic | `drill_mast` → `drill_carriage` | +Z | −0.526 … 0 | 10 N | 0.01 m/s | 1.0 | 0 = top stroke; −0.526 m = full 526 mm feed |
| `auger_spin_joint` | continuous | `drill_carriage` → `auger` | +Z | — | 0.981 N·m | 31.415927 rad/s | 0.05 | 300 rpm auger; 10 kg·cm continuous class |
| `chute_tilt_joint` | revolute | `drill_mast` → `transfer_chute` | +Y | −0.872665 … 0 (−50° … 0) | 0.2 N·m | 6.0 rad/s | 0.05 | 0 = deployed; −50° = parked (raised) |

### Suspension and differential (unchanged from REV00)

Rocker travel stays ±8° because beyond about 9° the inboard bogie-pivot dome nut hits the bottom frame bar; ±8° still covers a 100 mm step under one front wheel (about 6.4° rocker travel with the differential). `rocker_left` and `diff_gear` use URDF `<mimic>` tags; Gazebo Sim ignores `<mimic>` unless a coupling plugin is added (see Gazebo notes). Effort, velocity and damping of the suspension joints are simulation placeholders carried over from REV00.

### Drive wheels

The final parts list gives six drive motors as `Gearmotor 37mm 177g (equivalent density)` at **177 g each**, replacing the 300 g placeholder used in the earlier REV01 export. The URDF retains the REV01 drive ratings: **6.865 N·m rated torque** and **3.141593 rad/s (30 rpm)**, selected from the Rhino RMCS-5029 IG32 class. At the 103.15 mm contact radius this gives **0.324 m/s**. The rated torque is a conservative continuous cap (continuous max 7.355 N·m, break 9.807 N·m, stall > 19.61 N·m for that class). If the final 177 g motor is a different unit, its datasheet must replace these effort/velocity values; the mass in this package is the final parts-list mass.

### Drill sampler (new in REV01)

The drill is modelled as four links and four joints, with zero at the CAD saved pose and all travel in the negative direction:

- **`mast_fold_joint` (−90° … 0, +Y):** 0 is mast upright; −90° folds the whole mast/carriage/auger/chute backward and down onto the mast rest. **Effort 7.0 N·m** covers the Earth fold torque from the final mass: 3.4121 kg × 9.807 m/s² × 0.1942 m hinge-to-CoM arm = **6.498 N·m** total, i.e. 3.25 N·m per fold gearmotor. On the Moon the static demand is only ≈ 1.07 N·m, so the Earth value is conservative. The two fold gearmotors are 0.300 kg each in the final parts list. **Velocity 0.5 rad/s is a placeholder** (90° in 3.14 s).
- **`drill_feed_joint` (prismatic, −0.526 … 0 m, +Z):** 0 is the top stroke; −0.526 m is the full 526 mm feed from the register (carriage bottom 641 mm to bottom plate 110 mm, less end stops). At −0.526 the auger axis drops from z = 580.37 mm to 54.37 mm and the auger tip reaches z = −98.38 mm. **Effort 10 N** is the design feed-thrust limit set by the NEMA17 driver current limit. **Velocity 0.01 m/s is a rapid-motion placeholder**: nominal drilling feed is 1–2 mm/s, so a full feed takes 263–526 s at nominal rate. Damping 1.0 N·m·s/m represents lead-screw/guide friction.
- **`auger_spin_joint` (continuous, +Z):** 300 rpm = 31.415927 rad/s about the vertical axis through (x, y) = (320, 0) mm. **Effort 0.981 N·m** = 10 kg·cm continuous class. The final auger motor mass is **177 g**; the earlier package used a 300 g placeholder. Vendor stall for the selected class is about 40 kg·cm ≈ 3.9 N·m, while the drill design note uses a more conservative ~1 N·m stall figure; 0.981 N·m is a safe continuous working limit.
- **`chute_tilt_joint` (−50° … 0, +Y):** 0 is deployed under the auger; −50° raises and pulls the chute back toward the parked position. **Effort 0.2 N·m** ≈ 2 kg·cm, the stall class of the MG90S micro servo (13.361 g in the final parts list); **velocity 6 rad/s** is a loaded-speed placeholder. The chute is a thin printed trough (12.9 g).

**Stowed envelope check.** Folding the mast −90° and parking the chute −50° gives a folded drill occupying x [−184.9, 484.7], y [−95.0, 95.0], z [361.6, 456.9] mm in the ground frame. The lowest folded drill point sits 0.4 mm above the mast-rest bar and above the chassis top. The whole-rover stowed envelope is **887.1 × 543.0 × 463.5 mm (L × W × H)** against the register estimate 837 × 543 × 464 mm. Width and height match; the stowed length is **50 mm longer** because the mast hinge is at CAD z = 320 mm while the mast bottom plate is at z = 102–110 mm, so the lower 210 mm of mast swings forward/up to x = +484.7 mm when folded. This is real STEP geometry, not tessellation. Either accept ~887 mm stowed length, fold less than 90°, or move the hinge / shorten the lower mast if 837 mm is a hard requirement.

## Materials and parts-list reconciliation

| Material (as exported) | Solids | Mass (g) |
|---|---:|---:|
| Steel | 71 | 5,539.264 |
| 6063-T5 | 32 | 4,239.157 |
| PETG | 6 | 3,707.772 |
| Battery pack 3S Li-ion (equivalent density) | 1 | 1,500.000 |
| Gearmotor 37mm 177g (equivalent density) | 7 | 1,239.000 |
| Aluminium 6061 | 19 | 1,211.151 |
| Aluminium 5052 H32 | 7 | 1,009.180 |
| 6063-T5 2020 extrusion (equivalent density) | 3 | 617.283 |
| Worm gearmotor 0.300 kg (equivalent density) | 2 | 600.000 |
| Stainless Steel | 17 | 555.267 |
| Electronics box (equivalent density) | 1 | 500.000 |
| ABS Plastic | 10 | 344.221 |
| NEMA17 34 mm lead-screw stepper (equivalent density) | 1 | 267.927 |
| MG90S servo (equivalent density) | 1 | 13.361 |
| Brass | 1 | 12.050 |
| **Total** | **179** | **21,355.633** |

Key checks (all verified in [`validation_report.md`](validation_report.md)):

- Seven gearmotors (six drive + auger) are 177.00 g each at 50.721 cm³ (3,489.7 kg/m³ equivalent density).
- Battery 1,500.00 g / 840 cm³; electronics box 500.00 g / 264 cm³.
- Six wheels 617.962 g PETG each; six 6063-T5 wheel-drive hubs 8.602 g each; no drive sleeves or adapter plates.
- Six motor-axle brackets are aluminium 6061 at 47.811/47.812 g (17.7082 cm³ each).
- **Bogie-link material asymmetry (CAD/BOM caveat):** the unmirrored `bogie-link` is 64.991 g of 6063-T5 2020-extrusion equivalent density, while the mirrored `bogie-link(Mirror)` has the same volume (33.53 cm³) but is assigned Steel at 263.237 g. This is what the final parts list and STEP say; it makes the left rocker about 198 g heavier than a symmetric part would. The model preserves it. Confirm whether the mirrored link should be aluminium; if so, change the material in Fusion and re-export — the total mass and lateral CoG will shift noticeably.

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

## Assumptions and caveats to confirm

- **Drive motors:** final parts-list mass **177 g each**; the URDF keeps the REV01 selected ratings (6.865 N·m rated, 30 rpm, 0.324 m/s). Confirm the supplier datasheet and mounting pattern for the final 177 g motor.
- **Auger motor:** final mass **177 g**; 0.981 N·m / 300 rpm retained from the drill design. If a different motor is used, update `auger_spin_joint` effort/velocity.
- **Wheel mass:** CAD uses solid PETG density (617.962 g per tire). A printed wheel with slicer settings may weigh less; confirm the printed mass and re-export if it differs materially.
- **PETG material:** wheels are PETG per the design card; all densities/materials are in `solid_to_link.csv`.
- **Fold gearmotors:** model, torque and speed not finally selected. Effort 7.0 N·m covers the Earth fold torque 6.498 N·m (3.25 N·m per motor); velocity 0.5 rad/s is a placeholder; 0.300 kg each is the parts-list equivalent mass.
- **Drill feed:** effort 10 N = design thrust limit (current-limited NEMA17); velocity 0.01 m/s = rapid bound, not the 1–2 mm/s drilling feed. Lead-screw final cut length and root diameter still need measuring.
- **Chute servo:** MG90S-class, effort 0.2 N·m and velocity 6 rad/s are class approximations; servo horn/linkage compliance not modelled.
- **Battery and electronics:** modelled as CAD bodies with equivalent densities — battery 1.500 kg / 840 cm³, electronics box 0.500 kg / 264 cm³. Actual pack and enclosure masses still to be confirmed; if they change, the CoG and total mass change.
- **Bogie-link asymmetry:** the final parts list assigns the mirrored bogie link to Steel (263.237 g) while the unmirrored link is 64.991 g 2020-extrusion equivalent. The model preserves the final values; confirm whether this is intended.
- **Wheel contact:** smooth cylinder at grouser-tip radius 103.15 mm, width 70 mm; physical wheel centres are at z = 103.06–103.22 mm, so cylinder bottoms sit at −0.003 / +0.065 / −0.087 mm (front / mid / rear) relative to Z = 0 — below 0.1 mm and ignored. Grouser/soil interaction is not modelled in rigid-body simulation.
- **Hidden solids:** `pipe` and `626-ZZ` (152.105 g) are hidden legacy bodies with no STEP geometry and are excluded. The register CoG (42.4, −1.3, 226.4) mm and the all-body report CoG (43.72, −4.53, 226.33) mm differ slightly from the visible model CoG (46.33, −0.09, 228.45) mm because of hidden-body inclusion, the final material assignments and rounding.
- **Register vs model envelope:** deployed 804.6 × 543.0 × 823.3 mm vs register 806 × 543 × 825 mm (register rounded/conservative; tight STEP boxes agree with the tessellation to 0.03 mm). Stowed 887.1 × 543.0 × 463.5 mm vs register estimate 837 × 543 × 464 mm (50 mm length difference explained above).
- **Suspension joint effort/velocity** (50 N·m / 2.0 rad/s, bogies same; diff gear 1.0 rad/s) and damping 0.05 are simulation placeholders inherited from REV00, not actuator ratings.
- **Unresolved supplier data:** R12 pivot bearing C/C0 ratings, bevel gear module/tooth counts, fastener property classes, 4040/2020 supplier profile drawings, actual electronics enclosure, lead-screw final cut length. These do not change the URDF kinematics; update masses/inertias if real parts differ.
