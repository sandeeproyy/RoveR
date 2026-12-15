# Validation report — `lunar_rover_rev01.urdf`

Generated 2026-12-15 by an independent validation script that re-reads the URDF, the 16 STL files, the CSVs and the 197 STEP-derived solid records (tight bounding boxes from `BRepBndLib::AddOptimal`), and re-implements forward kinematics and mass-property aggregation from scratch.

> Provenance note: the validation script and its external input files (`step_matched.json`, `report_phase2/ROVER_MASTER_REV01_report_baseline_full.json`, `Rover_REV01_dimensions_register.xlsx`) live in the project workspace and are not included in this repository. The checked deliverables are `lunar_rover_rev01.urdf`, `meshes/`, `link_mass_properties.csv`, `joint_table.csv` and `solid_to_link.csv` in this folder.

## Verdict

**76 / 76 checks passed, 0 failed.**

| Item | Result |
|---|---|
| URDF structure | `<robot name="lunar_rover_rev01">`, 16 links, 15 joints, single root `base_link`, connected tree (13 independently actuated joints, 2 mimic joints) |
| Total mass | 22.883089 kg (STEP × density = report visible total 22.883087 kg; difference 1.8 mg = 6-decimal URDF rounding) |
| Total CoG (ground frame) | (42.51, -1.54, 277.63) mm |
| Total CoG (CAD frame) | (42.51, -1.54, 226.01) mm (report visible 42.5100, −1.5422, 226.0129 mm) |
| Zero-pose envelope (W × L × H) | 543.0 × 804.6 × 823.3 mm; x [-402.4, 402.2], y [-271.5, 271.5], z [-0.04, 823.2] mm |
| Meshes | 16 binary STLs, 399,507 triangles; every link's world bounding box at zero pose agrees with the tight STEP solid-box union to ≤ 0.03 mm (tessellation chord deflection 0.1 mm linear / 0.3 rad angular) |
| Mass properties | All 16 inertia tensors positive definite and satisfy the triangle inequality; match the STEP `BRepGProp` aggregation re-computed from the solid records (max difference 4.4 × 10⁻¹⁰ kg·m²) |
| Wheels | Ø 206.29 mm over grouser tips, tread width 70.0 mm, tread-centre track 473.0 mm, each wheel link 0.64513 kg; collision cylinders r = 0.10315 m, length 0.070 m reach the ground within 0.09 mm |
| Drill sampler | 3.5351 kg = register 3.535 kg; CoM (294.8, −7.9, 520.1) mm = register; moving carriage group 1.2430 kg at z 655.5 mm = register; fold/feed/chute/auger kinematics verified |

## 1. Source and traceability

- Geometry source: `ROVER_MASTER_REV01_FINAL.step`, 197 visible solids in 94 top-level components. Mass, material, density, CoM and nominal bounding boxes: `report_phase2/ROVER_MASTER_REV01_report_baseline_full.json` (144 visible report components). Volumes were verified per solid between STEP and report; max relative error 0.000979.
- Inertia: computed directly from the STEP solids with OCP `BRepGProp` (volume moments × density × 10⁻¹⁵ → kg·m²) and parallel-axis shifted to each link CoM; never from the tessellation.
- Excluded as hidden/stray (as in the visible-solid selection): `chassis:1+pipe:1` and `chassis:1+626-ZZ:1`. Visible total mass 22.883087 kg.
- Ground shift: the REV01 CAD ground plane is at z = −51.62 mm. All link frames, meshes and the URDF are expressed in the simulation frame `G(p) = (x/1000, y/1000, z/1000 + 0.05162)` m, so the ground is Z = 0 and `base_link` sits on it.
- Link grouping reuses the `export_v2/parts.json` / `links.json` rigid-group conventions (which are stale for REV01 masses/materials but correct for what moves with what), extended with the four articulated drill links.
- Every solid appears exactly once in `solid_to_link.csv` (197 rows; rounded mass column sums to 22.883087 kg, STEP × density exact 22.8830872 kg) and the per-link triangle counts in `link_mass_properties.csv` equal the STL triangle counts.

## 2. Link frames, origins and inertial properties

All zero-pose link orientations are identity (rpy = 0). Link frames are at the physical pivots / wheel centres listed below; `origin (base)` is the link-frame origin in the `base_link` frame (ground frame) at zero pose. The inertial origin in the URDF is the link CoM relative to the link frame.

| Link | Parent joint | Solids | Mass (kg) | Frame origin, CAD (mm) | Origin in base_link (m) | CoM in link frame (m) | Ixx / Iyy / Izz (kg·m²) |
|---|---|---:|---:|---|---|---|---|
| `base_link` | — | 72 | 8.433288 | (0.000, 0.000, -51.620) | (0.000000, 0.000000, 0.000000) | (-0.003042, -0.000248, 0.301008) | 9.17542e-02 / 2.13153e-01 / 2.64989e-01 |
| `rocker_right` | base_link (rocker_right_joint) | 20 | 1.705601 | (10.698, -134.247, 242.081) | (0.010698, -0.134247, 0.293701) | (0.139420, -0.012413, -0.065498) | 1.45645e-02 / 5.33083e-02 / 4.56131e-02 |
| `rocker_left` | base_link (rocker_left_joint) | 18 | 1.701889 | (10.894, 124.859, 242.195) | (0.010894, 0.124859, 0.293815) | (0.138719, 0.020293, -0.065728) | 1.49888e-02 / 5.32322e-02 / 4.59848e-02 |
| `bogie_right` | rocker_right (bogie_right_joint) | 19 | 1.549141 | (-155.351, -143.999, 151.603) | (-0.155351, -0.143999, 0.203223) | (-0.024441, -0.012806, -0.049737) | 8.70511e-03 / 3.32170e-02 / 2.77204e-02 |
| `bogie_left` | rocker_left (bogie_left_joint) | 18 | 1.546419 | (-155.352, 198.099, 151.603) | (-0.155352, 0.198099, 0.203223) | (-0.024287, -0.041315, -0.049991) | 8.64802e-03 / 3.31395e-02 / 2.76992e-02 |
| `diff_gear` | base_link (diff_gear_joint) | 1 | 0.540886 | (13.821, -3.427, 211.021) | (0.013821, -0.003427, 0.262641) | (0.000000, 0.000000, -0.000001) | 2.97256e-04 / 2.97418e-04 / 5.34668e-04 |
| `wheel_front_right` | rocker_right (wheel_front_right_joint) | 3 | 0.645130 | (299.127, -230.250, 51.527) | (0.299127, -0.230250, 0.103147) | (-0.000012, 0.000742, -0.000000) | 2.39727e-03 / 4.20182e-03 / 2.39697e-03 |
| `wheel_mid_right` | bogie_right (wheel_mid_right_joint) | 3 | 0.645130 | (-4.001, -230.250, 51.595) | (-0.004001, -0.230250, 0.103215) | (-0.000012, 0.000742, 0.000000) | 2.39727e-03 / 4.20182e-03 / 2.39697e-03 |
| `wheel_rear_right` | bogie_right (wheel_rear_right_joint) | 3 | 0.645130 | (-299.313, -230.250, 51.443) | (-0.299313, -0.230250, 0.103063) | (-0.000012, 0.000742, -0.000000) | 2.39727e-03 / 4.20182e-03 / 2.39697e-03 |
| `wheel_front_left` | rocker_left (wheel_front_left_joint) | 3 | 0.645130 | (299.127, 230.250, 51.527) | (0.299127, 0.230250, 0.103147) | (-0.000011, -0.000742, -0.000000) | 2.39727e-03 / 4.20182e-03 / 2.39697e-03 |
| `wheel_mid_left` | bogie_left (wheel_mid_left_joint) | 3 | 0.645130 | (-4.001, 230.250, 51.595) | (-0.004001, 0.230250, 0.103215) | (-0.000012, -0.000742, 0.000000) | 2.39727e-03 / 4.20182e-03 / 2.39697e-03 |
| `wheel_rear_left` | bogie_left (wheel_rear_left_joint) | 3 | 0.645130 | (-299.313, 230.250, 51.443) | (-0.299313, 0.230250, 0.103063) | (-0.000012, -0.000742, -0.000000) | 2.39727e-03 / 4.20182e-03 / 2.39697e-03 |
| `drill_mast` | base_link (mast_fold_joint) | 14 | 2.279215 | (266.700, 75.000, 320.000) | (0.266700, 0.075000, 0.371620) | (0.017410, -0.085560, 0.127507) | 1.11949e-01 / 1.03626e-01 / 9.64444e-03 |
| `drill_carriage` | drill_mast (drill_feed_joint) | 12 | 0.983956 | (309.000, -45.000, 651.000) | (0.309000, -0.045000, 0.702620) | (0.003670, 0.041207, 0.036903) | 3.16642e-03 / 1.79762e-03 / 2.12935e-03 |
| `auger` | drill_carriage (auger_spin_joint) | 3 | 0.259033 | (320.000, 0.000, 528.750) | (0.320000, 0.000000, 0.580370) | (-0.000046, 0.000044, 0.003482) | 2.12106e-03 / 2.12106e-03 / 8.05790e-06 |
| `transfer_chute` | drill_mast (chute_tilt_joint) | 2 | 0.012881 | (276.000, 16.250, 290.000) | (0.276000, 0.016250, 0.341620) | (0.031500, -0.015360, 0.020951) | 8.16183e-06 / 1.34979e-05 / 1.00911e-05 |

Full tensors including off-diagonal terms are in `lunar_rover_rev01.urdf` and `link_mass_properties.csv` (columns `ixx, iyy, izz, ixy, iyz, ixz`).

Checks:

- Zero-pose FK places all 16 link frames at the CAD origins + 51.62 mm Z, identity orientation; every joint origin equals child frame − parent frame and every joint rpy is 0.
- Link masses, inertial origins and inertia tensors match an independent aggregation of the 197 solid records (max differences 4.7 × 10⁻⁷ kg, 4.4 × 10⁻⁷ m, 4.4 × 10⁻¹⁰ kg·m², all from 6-decimal URDF rounding).
- Principal moments: every link has strictly positive eigenvalues and largest eigenvalue < sum of the other two (triangle inequality holds).

### Link contents

- **`base_link`** — Chassis frame (2020/6063 bars, corner blocks, base plate), 7 covers/panels, battery 0.735 kg, electronics box 1.53 kg, sample store, 2 mast hinge brackets, 2 fold gearmotors (0.300 kg each), mast rest.
- **`rocker_right`** — Right rocker assembly: main rocker, rocker link, bogie link, clamps, front motor + adapter plate + axle bracket, front 2 bearings, bevel pinion, pivot extension, fasteners, front wheel motor (0.300 kg).
- **`rocker_left`** — Mirror of right rocker assembly: rocker, links, clamps, front motor + adapter + bracket, front 2 bearings, bevel pinion, pivot extension, fasteners, front wheel motor.
- **`bogie_right`** — Right bogie: 4040 bogie + rear leg, corner bracket, mid + rear motors (0.300 kg each) with adapter plates and axle brackets, 4 bearings, shoulder screw, bolts/nut.
- **`bogie_left`** — Mirror of right bogie: bogie + rear leg, corner bracket, mid + rear motors, adapter plates, axle brackets, 4 bearings, shoulder screw, bolts/nut.
- **`diff_gear`** — Central 40T straight bevel gear of the rocker differential.
- **`wheel_front_right`** — Front-right wheel: PETG tire 0.61796 kg + 6063 drive hub + steel drive sleeve.
- **`wheel_mid_right`** — Mid-right wheel: PETG tire + drive hub + drive sleeve.
- **`wheel_rear_right`** — Rear-right wheel: PETG tire + drive hub + drive sleeve.
- **`wheel_front_left`** — Front-left wheel (mirrored): PETG tire + drive hub + drive sleeve.
- **`wheel_mid_left`** — Mid-left wheel (mirrored): PETG tire + drive hub + drive sleeve.
- **`wheel_rear_left`** — Rear-left wheel (mirrored): PETG tire + drive hub + drive sleeve.
- **`drill_mast`** — Mast structure fixed to fold hinge: 2 posts (2020), rails, top/bottom plates, lead screw, bearings, stepper (NEMA17 0.268 kg), MG90S servo, chute horn.
- **`drill_carriage`** — Carriage moving on mast: carriage plate, linear blocks, lead nut, auger motor (0.300 kg), bearings, coupler, brackets.
- **`auger`** — Auger flight + shaft + drill tip (3 solids, stainless steel).
- **`transfer_chute`** — Transfer chute trough + side walls (2 solids, 6063/ABS).

## 3. Mesh validation

Each STL is a binary STL in millimetres in its own link frame; the URDF applies `scale="0.001 0.001 0.001"` with identity visual and collision origin. At zero pose the world vertices are compared with the union of the tight STEP bounding boxes (`BRepBndLib::AddOptimal`) of the link's solids.

| Link | Triangles | Zero-area | File size (MB) | World bbox x / y / z (mm) | Max bbox deviation vs STEP (mm) |
|---|---:|---:|---:|---|---:|
| `base_link` | 102844 | 44 | 5.14 | x [-236.6, 286.7], y [-137.7, 137.3], z [231.3, 463.4] | 0.000 |
| `rocker_right` | 51426 | 0 | 2.57 | x [-174.3, 326.3], y [-217.0, -37.3], z [73.8, 321.8] | 0.025 |
| `rocker_left` | 43376 | 0 | 2.17 | x [-174.3, 326.3], y [27.9, 217.0], z [73.8, 321.9] | 0.025 |
| `bogie_right` | 63832 | 0 | 3.19 | x [-328.5, 30.2], y [-217.0, -74.2], z [71.2, 313.7] | 0.000 |
| `bogie_left` | 58547 | 0 | 2.93 | x [-328.5, 30.2], y [74.2, 217.0], z [71.2, 313.7] | 0.000 |
| `diff_gear` | 16278 | 0 | 0.81 | x [-37.6, 65.3], y [-54.9, 48.0], z [241.1, 274.3] | 0.000 |
| `wheel_front_right` | 6476 | 0 | 0.32 | x [196.0, 402.2], y [-271.5, -177.7], z [0.0, 206.2] | 0.000 |
| `wheel_mid_right` | 6476 | 0 | 0.32 | x [-107.1, 99.1], y [-271.5, -177.7], z [0.1, 206.3] | 0.000 |
| `wheel_rear_right` | 6476 | 0 | 0.32 | x [-402.4, -196.2], y [-271.5, -177.7], z [-0.0, 206.2] | 0.000 |
| `wheel_front_left` | 6476 | 0 | 0.32 | x [196.0, 402.2], y [177.7, 271.5], z [0.0, 206.2] | 0.000 |
| `wheel_mid_left` | 6476 | 0 | 0.32 | x [-107.1, 99.1], y [177.7, 271.5], z [0.1, 206.3] | 0.000 |
| `wheel_rear_left` | 6476 | 0 | 0.32 | x [-402.4, -196.2], y [177.7, 271.5], z [-0.0, 206.2] | 0.000 |
| `drill_mast` | 6042 | 0 | 0.30 | x [256.7, 331.0], y [-90.0, 90.0], z [153.6, 807.6] | 0.000 |
| `drill_carriage` | 8256 | 0 | 0.41 | x [279.7, 352.0], y [-95.0, 95.0], z [692.6, 823.2] | 0.000 |
| `auger` | 9342 | 0 | 0.47 | x [307.5, 332.5], y [-12.5, 12.5], z [427.6, 738.1] | 0.004 |
| `transfer_chute` | 708 | 0 | 0.04 | x [258.0, 349.1], y [-17.0, 24.0], z [323.3, 404.2] | 0.000 |
| **Total** | **399,507** | | | | **max 0.03 mm** |

- Tessellation settings: `BRepMesh_IncrementalMesh(solid, 0.1, False, 0.3, True)` (0.1 mm linear deflection, 0.3 rad angular, relative mode off, parallel on), applied per STEP solid.
- `base_link` contains 44 zero-area triangles (out of 102,844; < 0.05 %), degenerate facets produced by the STEP face triangulator; they do not affect volume, inertia, bounding box or rendering (the STL loads normally in trimesh/yourdfpy).
- All 6 wheel meshes are the same tire + hub + sleeve in their link frames: right wheels identical, left wheels mirror images (3 right / 3 left, ≤ 0.02 mm difference).
- Whole-scene zero-pose bounds equal the STEP envelope: x [−402.41, 402.23], y [−271.50, 271.50], z [−0.04, 823.22] mm.

## 4. Wheels, ground contact and drive geometry

Wheel link frames are placed at the physical wheel centres measured from the STEP solids (x, y, z listed in section 2). Each wheel collision primitive is a cylinder with axis along Y, radius 0.10315 m (the grouser-tip radius at the 206.3 mm outer diameter), length 0.070 m (the 70 mm tread width), shifted along Y to the tread centre because the wheel link frame is at the hub/tire centre plane rather than the tread centre.

| Wheel link | Frame origin z (m) | Max radius (mm) | Diameter (mm) | Grouser tips y in link frame (mm) | Collision origin y (m) | Collision centre y in base_link (mm) | Collision bottom z (mm) |
|---|---:|---:|---:|---|---:|---:|---:|
| `wheel_front_right` | 0.10315 | 103.144 | 206.29 | -41.25 .. 28.75 | -0.006250 | -236.50 | -0.0030 |
| `wheel_mid_right` | 0.10321 | 103.144 | 206.29 | -41.25 .. 28.75 | -0.006250 | -236.50 | +0.0650 |
| `wheel_rear_right` | 0.10306 | 103.144 | 206.29 | -41.25 .. 28.75 | -0.006250 | -236.50 | -0.0870 |
| `wheel_front_left` | 0.10315 | 103.144 | 206.29 | -28.75 .. 41.25 | +0.006250 | 236.50 | -0.0030 |
| `wheel_mid_left` | 0.10321 | 103.144 | 206.29 | -28.75 .. 41.25 | +0.006250 | 236.50 | +0.0650 |
| `wheel_rear_left` | 0.10306 | 103.144 | 206.29 | -28.75 .. 41.25 | +0.006250 | 236.50 | -0.0870 |

- All six wheels: outer diameter over grousers 206.29 mm (nominal 206.3 mm), mass 0.645130 kg each (PETG tire 0.617962 kg + 6063 drive hub 0.0086 kg + drive sleeve 0.0186 kg).
- Collision cylinder bottoms relative to the ground plane: front ±0.003 mm, mid +0.065 mm, rear −0.087 mm — the physical wheel centres sit at z = 103.06–103.22 mm rather than exactly one nominal radius (103.15 mm); the residual is below 0.1 mm and within the grouser-tip tolerance.
- Tread-centre track = 2 × 236.50 = 473.00 mm → Gazebo `wheel_separation = 0.473` m; contact radius 0.10315 m → `wheel_radius = 0.10315` m; 30 rpm = 3.141593 rad/s → `max_linear_velocity = 0.324` m/s (3.141593 × 0.10315 = 0.3241 m/s).
- Wheelbase front-to-rear axle: (299.127 − (−299.313)) = 598.44 mm = register 598.4 mm.

## 5. Joints, limits and kinematics

| Joint | Type | Parent → Child | Axis | Lower | Upper | Effort | Velocity | Damping | Mimic |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| `rocker_right_joint` | revolute | `base_link` → `rocker_right` | (0.000000, 1.000000, 0.000000) | -0.139626 | 0.139626 | 50.0 | 2.0 | 0.05 | — |
| `rocker_left_joint` | revolute | `base_link` → `rocker_left` | (0.000000, 1.000000, 0.000000) | -0.139626 | 0.139626 | 50.0 | 2.0 | 0.05 | rocker_right_joint × -1.0 |
| `diff_gear_joint` | revolute | `base_link` → `diff_gear` | (-0.003640, 0.000000, -0.999993) | -0.069813 | 0.069813 | 50.0 | 1.0 | 0.05 | rocker_right_joint × 0.5 |
| `bogie_right_joint` | revolute | `rocker_right` → `bogie_right` | (0.000000, 1.000000, 0.000000) | -0.420624 | 0.539307 | 50.0 | 2.0 | 0.05 | — |
| `bogie_left_joint` | revolute | `rocker_left` → `bogie_left` | (0.000000, 1.000000, 0.000000) | -0.420624 | 0.539307 | 50.0 | 2.0 | 0.05 | — |
| `wheel_front_right_joint` | continuous | `rocker_right` → `wheel_front_right` | (0.000000, 1.000000, 0.000000) | — | — | 6.865 | 3.141593 | 0.05 | — |
| `wheel_mid_right_joint` | continuous | `bogie_right` → `wheel_mid_right` | (0.000000, 1.000000, 0.000000) | — | — | 6.865 | 3.141593 | 0.05 | — |
| `wheel_rear_right_joint` | continuous | `bogie_right` → `wheel_rear_right` | (0.000000, 1.000000, 0.000000) | — | — | 6.865 | 3.141593 | 0.05 | — |
| `wheel_front_left_joint` | continuous | `rocker_left` → `wheel_front_left` | (0.000000, 1.000000, 0.000000) | — | — | 6.865 | 3.141593 | 0.05 | — |
| `wheel_mid_left_joint` | continuous | `bogie_left` → `wheel_mid_left` | (0.000000, 1.000000, 0.000000) | — | — | 6.865 | 3.141593 | 0.05 | — |
| `wheel_rear_left_joint` | continuous | `bogie_left` → `wheel_rear_left` | (0.000000, 1.000000, 0.000000) | — | — | 6.865 | 3.141593 | 0.05 | — |
| `mast_fold_joint` | revolute | `base_link` → `drill_mast` | (0.000000, 1.000000, 0.000000) | -1.570796 | 0.000000 | 7.0 | 0.5 | 0.05 | — |
| `drill_feed_joint` | prismatic | `drill_mast` → `drill_carriage` | (0.000000, 0.000000, 1.000000) | -0.526000 | 0.000000 | 10.0 | 0.01 | 1.0 | — |
| `auger_spin_joint` | continuous | `drill_carriage` → `auger` | (0.000000, 0.000000, 1.000000) | — | — | 0.981 | 31.415927 | 0.05 | — |
| `chute_tilt_joint` | revolute | `drill_mast` → `transfer_chute` | (0.000000, 1.000000, 0.000000) | -0.872665 | 0.000000 | 0.2 | 6.0 | 0.05 | — |

Note: for continuous joints lower/upper do not apply; effort is in N·m for revolute/continuous and N for prismatic; velocity is rad/s for revolute/continuous and m/s for prismatic. All joint rpy = 0; all axes are unit vectors.

### Motion checks (FK + meshes transformed with the URDF definitions)

- **Mast fold** `mast_fold_joint = −π/2` (negative = fold backwards): highest mast point moves from (306, −45, 808) mm to (−133, −68, 436) mm; the mast lies horizontally above the chassis. Folded drill bounds (chute deployed or parked): x [−184.9, 484.7], y [−95.0, 95.0], z [361.6, 456.9] mm. The folded mast sits 0.4 mm above the `mast-rest` bar top (361.2 mm) and never goes below z = 361.6 mm.
- **Stowed envelope** (mast −90°, chute −50°, wheels on ground): 887.1 × 543.0 × 463.5 mm (L × W × H) versus the register estimate 837 × 543 × 464 mm. Height (463.5 mm; top = fold gearmotors at the hinge, 463.4 mm, folded carriage 456.9 mm) and width match. **Length is 50 mm longer than the register estimate**: when the mast folds −90° about the hinge at x = 266.7 mm, the part of the mast below the hinge (`drill-bottom-plate`, CAD z 102–110 mm) swings forward/up to x = +484.7 mm, ahead of the front wheels (+402.2 mm); with the rear wheel at −402.4 mm the folded length is 887.1 mm. This is real geometry, not a tessellation artefact; see README caveats.
- **Drill feed** `drill_feed_joint = −0.526` m (negative = down): auger axis lowers from z = 580.37 mm to 54.37 mm; auger tip (lowest mesh point) goes from +427.62 mm above ground to −98.38 mm below ground, matching the register check 427.6 − 526 = −98.4 mm.
- **Transfer chute** `chute_tilt_joint = −50°` (−0.872665 rad, negative = raise/park): front lip moves from (349.1, −17.0, 389.2) mm to (286.5, −17.0, 428.2) mm, lifting and pulling the chute back toward the stowed position.
- **Auger spin** axis passes through the auger body centre: axis (x, y) = (320.0, 0.0) mm = mesh bbox centre (320.0, 0.0) mm; axis +Z.
- **Suspension**: rotating `rocker_right_joint` moves the wheel links; mimic relations verified: `rocker_left_joint` = −1 × `rocker_right_joint`, `diff_gear_joint` = +0.5 × `rocker_right_joint`. The left/right rockers and bogies are otherwise independent (same convention as REV00; Gazebo ignores `<mimic>` unless a coupling plugin is added).

### Drill sampler mass and CoM (CAD frame)

| Group | Links | Mass (kg) | CoM x / y / z (mm) | Register |
|---|---|---:|---|---|
| Mast assembly (all 4 drill links) | drill_mast + drill_carriage + auger + transfer_chute | 3.5351 | 294.77 / -7.86 / 520.13 | 3.535 kg; CoM (294.8, −7.9, 520.1) mm |
| Moving carriage group (feed) | drill_carriage + auger | 1.2430 | 314.19 / -2.99 / 655.46 | 1.243 kg; CoM z 655.5 mm |
| Mast link only (fixed to fold hinge) | drill_mast | 2.2792 | 284.11 / -10.56 / 447.51 | — |
| Transfer chute | transfer_chute | 0.0129 | 307.50 / 0.89 / 310.95 | — |

## 6. Gazebo blocks and CSV files

- Six `<gazebo reference="wheel_*">` friction/contact blocks (`mu1 = mu2 = 0.8`, `kp = 1e6`, `kd = 100`), same as REV00.
- `gz-sim-diff-drive-system`: left joints `wheel_front/mid/rear_left_joint`, right joints `wheel_front/mid/rear_right_joint`, `wheel_separation = 0.473`, `wheel_radius = 0.10315`, `max_linear_velocity = 0.324`, topics `cmd_vel` / `odom`; `gz-sim-joint-state-publisher-system` present.
- `link_mass_properties.csv`: 16 rows, mass sum 22.883089 kg, triangle counts equal the STL counts (399,507).
- `joint_table.csv`: 15 rows (one per URDF joint).
- `solid_to_link.csv`: 197 unique (top component, solid index) rows; rounded mass column sums to 22.883087 kg (STEP × density exact 22.8830872 kg).

## 7. Check log

```
PASS URDF root <robot name='lunar_rover_rev01'>
PASS 16 links, names as expected (16)
PASS 15 joints (15)
PASS single parent for rocker_right (rocker_right_joint)
PASS single parent for rocker_left (rocker_left_joint)
PASS single parent for diff_gear (diff_gear_joint)
PASS single parent for bogie_right (bogie_right_joint)
PASS single parent for bogie_left (bogie_left_joint)
PASS single parent for wheel_front_right (wheel_front_right_joint)
PASS single parent for wheel_mid_right (wheel_mid_right_joint)
PASS single parent for wheel_rear_right (wheel_rear_right_joint)
PASS single parent for wheel_front_left (wheel_front_left_joint)
PASS single parent for wheel_mid_left (wheel_mid_left_joint)
PASS single parent for wheel_rear_left (wheel_rear_left_joint)
PASS single parent for drill_mast (mast_fold_joint)
PASS single parent for drill_carriage (drill_feed_joint)
PASS single parent for auger (auger_spin_joint)
PASS single parent for transfer_chute (chute_tilt_joint)
PASS unique tree root = ['base_link']
PASS all 16 links reachable from base_link (tree connected)
PASS all 16 visual meshes exist, identity visual origin/rpy, scale 0.001
PASS zero-pose FK places all 16 link frames at the CAD origins shifted +51.62 mm in Z, identity orientation
PASS every joint origin equals child frame minus parent frame at zero pose (rpy = 0)
PASS 197 visible STEP solids assigned to 16 links (each solid once)
PASS URDF link masses match STEP-derived masses (max diff 4.69e-07 kg, rounding of 6-decimal output)
PASS URDF inertial origins match link-frame COM (max diff 4.35e-07 m, rounding of 6-decimal output)
PASS URDF inertia tensors match STEP BRepGProp aggregation about COM (max diff 4.39e-10 kg m^2)
PASS all 16 inertia tensors are positive definite and satisfy the triangle inequality
PASS total URDF mass 22.883089000 kg = STEP x density = report visible total (22.883087 kg)
PASS URDF aggregate CoG ground frame mm = [ 42.51    -1.5423 277.633 ] (report visible CAD CoG 42.5100,-1.5422,226.0129 + 51.62 Z)
PASS CoG in CAD frame matches 42.5100, -1.5422, 226.0129 mm
PASS base_link.stl: 102844 tris, zero-area  44, world bbox vs STEP union max dev  0.00 mm
PASS rocker_right.stl:  51426 tris, zero-area   0, world bbox vs STEP union max dev  0.03 mm
PASS rocker_left.stl:  43376 tris, zero-area   0, world bbox vs STEP union max dev  0.03 mm
PASS bogie_right.stl:  63832 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
PASS bogie_left.stl:  58547 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
PASS diff_gear.stl:  16278 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
PASS wheel_front_right.stl:   6476 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
PASS wheel_mid_right.stl:   6476 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
PASS wheel_rear_right.stl:   6476 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
PASS wheel_front_left.stl:   6476 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
PASS wheel_mid_left.stl:   6476 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
PASS wheel_rear_left.stl:   6476 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
PASS drill_mast.stl:   6042 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
PASS drill_carriage.stl:   8256 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
PASS auger.stl:   9342 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
PASS transfer_chute.stl:    708 tris, zero-area   0, world bbox vs STEP union max dev  0.00 mm
total triangles 399507, worst link bbox deviation 0.03 mm on rocker_left
PASS every link mesh world bbox agrees with the union of its tight STEP solid boxes within 0.03 mm (tessellation deflection)
zero-pose overall bounds mm: [-4.0241e+02 -2.7150e+02 -4.0000e-02] [402.23 271.5  823.22] LxWxH mm [804.6 543.  823.3]
STEP  overall bounds mm: [-4.0241e+02 -2.7150e+02 -4.0000e-02] [402.23 271.5  823.22] LxWxH mm [804.6 543.  823.3]
wheel_front_right: r_max=103.144 mm (D=206.29), grouser y -41.25..28.75, col centre y=-236.50 mm, bottom z=-0.0030 mm
wheel_mid_right: r_max=103.144 mm (D=206.29), grouser y -41.25..28.75, col centre y=-236.50 mm, bottom z=+0.0650 mm
wheel_rear_right: r_max=103.144 mm (D=206.29), grouser y -41.25..28.75, col centre y=-236.50 mm, bottom z=-0.0870 mm
wheel_front_left: r_max=103.144 mm (D=206.29), grouser y -28.75..41.25, col centre y=236.50 mm, bottom z=-0.0030 mm
wheel_mid_left: r_max=103.144 mm (D=206.29), grouser y -28.75..41.25, col centre y=236.50 mm, bottom z=+0.0650 mm
wheel_rear_left: r_max=103.144 mm (D=206.29), grouser y -28.75..41.25, col centre y=236.50 mm, bottom z=-0.0870 mm
PASS all 6 wheels: outer diameter over grousers = 206.3 mm (r = 103.15 mm)
PASS all 6 wheel collision cylinders touch the ground plane Z=0 (|bottom| < 0.1 mm)
PASS tread-centre track = 473.0 mm (wheel_separation = 0.4730 m)
wheel mesh bbox relative to own link frame (mm), right wheels: [-103.1   -41.25 -103.1   103.1    52.54  103.1 ]  left wheels: [-103.1   -52.54 -103.1   103.1    41.25  103.1 ]
PASS all 6 wheel meshes are the same tire+hub+sleeve (3 right identical, 3 left identical, left = mirror of right)
PASS each wheel link = 645.13 g (tire 617.96 + hub 8.60 + sleeve 18.57 g)
PASS wheel link centres sit one wheel radius above the ground (z = 0.1031-0.1032 m)
drill mast_assembly         : 3.5351 kg, CAD CoM (294.77, -7.86, 520.13) mm
drill moving_carriage_group : 1.2430 kg, CAD CoM (314.19, -2.99, 655.46) mm
drill mast_fixed            : 2.2792 kg, CAD CoM (284.11, -10.56, 447.51) mm
drill chute                 : 0.0129 kg, CAD CoM (307.50, 0.89, 310.95) mm
PASS drill-sampler assembly mass = 3.535 kg (register 3.535 kg)
PASS drill-sampler CoM = [294.8  -7.9 520.1] mm (register 294.8, -7.9, 520.1)
PASS moving carriage group = 1.2430 kg, CoM z = 655.5 mm (register 1.243 kg / 655.5 mm)
PASS all joint limits well-formed []
PASS all 15 joints match the specified type / parent / child / axis / limits / effort / velocity / mimic
PASS all joint axes are unit vectors
mast_fold=-90 deg (chute deployed): mast+drill bounds mm [-184.9  -95.   361.6] [484.7  95.  456.9]
PASS mast_fold -90 deg folds mast backward/down: top point [306. -45. 808.] -> [-133.  -68.  436.] mm
mast_fold=-90 deg + chute parked -50 deg: mast+drill bounds mm [-184.9  -95.   361.6] [484.7  95.  456.9] dims LxWxH mm [669.6 190.   95.3]
folded (mast -90 deg + chute parked) whole-rover length 887.1 mm, height 463.5 mm, width 543.0 mm (register stowed estimate 837 x 543 x 464)
PASS mast folded + chute parked: whole-rover height 463.5 mm vs register stowed estimate 464 mm (length 887.1 mm vs estimate 837 mm: the drill bottom plate swings forward to x = 484.7 mm)
PASS folded mast top sits behind the fold hinge above the chassis rear (x=-133.3 mm, z=435.9 mm)
PASS folded drill stays above the chassis top (z_min of folded drill parts 361.6 mm > chassis top 356.1 mm)
PASS drill_feed -0.526 m lowers auger axis to z=0.0544 m; auger tip reaches z=-98.38 mm (register: tip 427.6 - 526 = -98.4 mm below ground)
chute deployed front lip mm [349.1 -17.  389.2] parked (-50 deg) lip mm [286.5 -17.  428.2]
PASS chute_tilt -50 deg raises the transfer chute toward parked (front lip z 389.2 -> 428.2 mm)
PASS auger_spin axis passes through auger body centre (axis x,y = 320.0, 0.0 mm; bbox centre 320.0, 0.0 mm)
PASS rocker joint moves the wheel links (suspension kinematics active)
PASS mimic kinematics: rocker_left = -1 x rocker_right, diff_gear = 0.5 x rocker_right
PASS wheel surface friction blocks and gz-sim DiffDrive plugin present
PASS DiffDrive left/right joint lists correct
PASS DiffDrive wheel_separation=0.473 m, wheel_radius=0.10315 m, max_linear_velocity=0.324 m/s
PASS JointStatePublisher plugin present
PASS link_mass_properties.csv: 16 rows, mass sum consistent
PASS solid_to_link.csv: 197 unique solids, mass sum consistent
PASS triangle counts in link_mass_properties.csv match STL files
CHECK TOTALS: {'pass': 76, 'fail': 0}
Link summary:
base_link          m=  8.4333 kg  solids=72  tris=102844  origin_cad=(   0.00,   0.00,-51.62)  maxbboxdev=0.00 mm
rocker_right       m=  1.7056 kg  solids=20  tris= 51426  origin_cad=(  10.70,-134.25,242.08)  maxbboxdev=0.03 mm
rocker_left        m=  1.7019 kg  solids=18  tris= 43376  origin_cad=(  10.89, 124.86,242.19)  maxbboxdev=0.03 mm
bogie_right        m=  1.5491 kg  solids=19  tris= 63832  origin_cad=(-155.35,-144.00,151.60)  maxbboxdev=0.00 mm
bogie_left         m=  1.5464 kg  solids=18  tris= 58547  origin_cad=(-155.35, 198.10,151.60)  maxbboxdev=0.00 mm
diff_gear          m=  0.5409 kg  solids= 1  tris= 16278  origin_cad=(  13.82,  -3.43,211.02)  maxbboxdev=0.00 mm
wheel_front_right  m=  0.6451 kg  solids= 3  tris=  6476  origin_cad=( 299.13,-230.25, 51.53)  maxbboxdev=0.00 mm
wheel_mid_right    m=  0.6451 kg  solids= 3  tris=  6476  origin_cad=(  -4.00,-230.25, 51.59)  maxbboxdev=0.00 mm
wheel_rear_right   m=  0.6451 kg  solids= 3  tris=  6476  origin_cad=(-299.31,-230.25, 51.44)  maxbboxdev=0.00 mm
wheel_front_left   m=  0.6451 kg  solids= 3  tris=  6476  origin_cad=( 299.13, 230.25, 51.53)  maxbboxdev=0.00 mm
wheel_mid_left     m=  0.6451 kg  solids= 3  tris=  6476  origin_cad=(  -4.00, 230.25, 51.59)  maxbboxdev=0.00 mm
wheel_rear_left    m=  0.6451 kg  solids= 3  tris=  6476  origin_cad=(-299.31, 230.25, 51.44)  maxbboxdev=0.00 mm
drill_mast         m=  2.2792 kg  solids=14  tris=  6042  origin_cad=( 266.70,  75.00,320.00)  maxbboxdev=0.00 mm
drill_carriage     m=  0.9840 kg  solids=12  tris=  8256  origin_cad=( 309.00, -45.00,651.00)  maxbboxdev=0.00 mm
auger              m=  0.2590 kg  solids= 3  tris=  9342  origin_cad=( 320.00,   0.00,528.75)  maxbboxdev=0.00 mm
transfer_chute     m=  0.0129 kg  solids= 2  tris=   708  origin_cad=( 276.00,  16.25,290.00)  maxbboxdev=0.00 mm
TOTAL 22.883089 kg; tris 399507
```
