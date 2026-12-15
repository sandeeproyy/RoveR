# Validation report — `lunar_rover_rev01.urdf`

Generated 2026-12-15 by an independent validation script that re-reads the URDF, the 16 STL files, the CSVs, the authoritative parts list (`parts-list-final-report.csv`) and the 179 STEP-derived solid records (`ROVER_final.step`, tight bounding boxes from `BRepBndLib::AddOptimal`), and re-implements forward kinematics and mass-property aggregation from scratch.

## Verdict

**102 / 102 checks passed, 0 failed.**

| Item | Result |
|---|---|
| URDF structure | `<robot name="lunar_rover_rev01">`, 16 links, 15 joints, single root `base_link`, connected tree (13 independently actuated joints, 2 mimic joints) |
| Total mass | 21.355633 kg = visible 179-solid roll-up = parts-list leaf roll-up 21,355.633 g |
| Total CoG (ground frame) | (46.33, -0.09, 280.07) mm |
| Total CoG (CAD frame) | (46.33, -0.09, 228.45) mm |
| Zero-pose envelope (W × L × H) | 543.0 × 804.6 × 823.3 mm; x [-402.4, 402.2], y [-271.5, 271.5], z [-0.04, 823.2] mm |
| Meshes | 16 binary STLs, 389,931 triangles; every link's world bounding box at zero pose agrees with the tight STEP solid-box union to ≤ 0.03 mm (tessellation chord deflection 0.1 mm linear / 0.3 rad angular) |
| Mass properties | All 16 inertia tensors positive definite and satisfy the triangle inequality; match the STEP `BRepGProp` aggregation re-computed from the solid records (max difference 4.9 × 10⁻¹⁰ kg·m²) |
| Wheels | Ø 206.29 mm over grouser tips, tread width 70.0 mm, tread-centre track 473.0 mm, each wheel link 0.626564 kg; collision cylinders r = 0.10315 m, length 0.070 m reach the ground within 0.09 mm |
| Drill sampler | 3.412103 kg; CoM (293.64, −8.14, 512.32) mm CAD; moving carriage group 1.120006 kg at z 646.54 mm; fold/feed/chute/auger kinematics verified |

## 1. Source and traceability

- Geometry source: `ROVER_final.step` (Fusion `Rover_Final.f3z`), 179 visible solids in 82 top-level components. The authoritative final parts-list export is `parts-list-final-report.csv` (147 leaf rows, 178 quantity instances).
- Mass basis: each of the 178 leaf part instances receives the unit mass in the parts list; the two-solid `housing cover` component (324.179 g total) is split between its two STEP bodies by volume. The resulting 179-solid total is **21,355.633 g = 21.355633 kg**.
- Hidden-part reconciliation: the parts-list Chassis row 19 is 5,999.551 g while its visible descendant leaf roll-up is 5,847.446 g. The 152.105 g difference is the hidden Fusion-only legacy `pipe` + `626-ZZ` pair, which has no geometry in the exported STEP and is excluded from the visible-solid model (the same convention as the earlier package). If it were included, the lump-sum total would be 21.507737 kg; the simulation uses 21.355633 kg.
- Inertia: computed directly from the STEP solids with OCP `BRepGProp` (volume moments × density × 10⁻¹⁵ → kg·m²) and parallel-axis shifted to each link CoM; never from the tessellation.
- Link grouping reuses the rigid-group conventions of the prior REV01 package and the physical pivots; the four drill links are `drill_mast`, `drill_carriage`, `auger` and `transfer_chute`.
- Ground shift: the REV01 CAD ground plane is at z = −51.62 mm. All link frames, meshes and the URDF are expressed in the simulation frame `G(p) = (x/1000, y/1000, z/1000 + 0.05162)` m, so the ground is Z = 0 and `base_link` sits on it.
- Every solid appears exactly once in `solid_to_link.csv` (179 rows; mass column sums to 21.355633 kg) and the per-link triangle counts in `link_mass_properties.csv` equal the STL triangle counts.

## 2. Link frames, origins and inertial properties

All zero-pose link orientations are identity (rpy = 0). Link frames are at the physical pivots / wheel centres listed below; `origin (base)` is the link-frame origin in the `base_link` frame (ground frame) at zero pose. The inertial origin in the URDF is the link CoM relative to the link frame.

| Link | Parent joint | Solids | Mass (kg) | Frame origin, CAD (mm) | Origin in base_link (m) | CoM in link frame (m) | Ixx / Iyy / Izz (kg·m²) |
|---|---|---:|---:|---|---|---|---|
| `base_link` | — | 72 | 8.168248 | (0.000, 0.000, -51.620) | (0.000000, 0.000000, 0.000000) | (0.001207, -0.000256, 0.295806) | 9.24979e-02 / 2.09714e-01 / 2.61571e-01 |
| `rocker_right` | base_link (rocker_right_joint) | 18 | 1.369531 | (10.698, -134.247, 242.081) | (0.010698, -0.134247, 0.293701) | (0.159323, -0.014193, -0.057263) | 1.17804e-02 / 3.55335e-02 / 2.96492e-02 |
| `rocker_left` | base_link (rocker_left_joint) | 16 | 1.564049 | (10.894, 124.859, 242.195) | (0.010894, 0.124859, 0.293815) | (0.125531, 0.024483, -0.055411) | 1.26328e-02 / 4.78243e-02 / 4.23106e-02 |
| `bogie_right` | rocker_right (bogie_right_joint) | 15 | 1.272037 | (-155.351, -143.999, 151.603) | (-0.155351, -0.143999, 0.203223) | (-0.029989, -0.025626, -0.040110) | 6.93220e-03 / 2.65676e-02 / 2.06038e-02 |
| `bogie_left` | rocker_left (bogie_left_joint) | 14 | 1.269314 | (-155.352, 198.099, 151.603) | (-0.155352, 0.198099, 0.203223) | (-0.029813, -0.028472, -0.040398) | 6.88279e-03 / 2.65000e-02 / 2.05855e-02 |
| `diff_gear` | base_link (diff_gear_joint) | 1 | 0.540967 | (13.821, -3.427, 211.021) | (0.013821, -0.003427, 0.262641) | (0.000000, 0.000000, -0.000001) | 2.97300e-04 / 2.97463e-04 / 5.34749e-04 |
| `wheel_front_right` | rocker_right (wheel_front_right_joint) | 2 | 0.626564 | (299.127, -230.250, 51.527) | (0.299127, -0.230250, 0.103147) | (-0.000012, -0.000292, -0.000000) | 2.37202e-03 / 4.20154e-03 / 2.37172e-03 |
| `wheel_mid_right` | bogie_right (wheel_mid_right_joint) | 2 | 0.626564 | (-4.001, -230.250, 51.595) | (-0.004001, -0.230250, 0.103215) | (-0.000013, -0.000292, 0.000000) | 2.37202e-03 / 4.20154e-03 / 2.37172e-03 |
| `wheel_rear_right` | bogie_right (wheel_rear_right_joint) | 2 | 0.626564 | (-299.313, -230.250, 51.443) | (-0.299313, -0.230250, 0.103063) | (-0.000013, -0.000292, -0.000000) | 2.37202e-03 / 4.20154e-03 / 2.37172e-03 |
| `wheel_front_left` | rocker_left (wheel_front_left_joint) | 2 | 0.626564 | (299.127, 230.250, 51.527) | (0.299127, 0.230250, 0.103147) | (-0.000011, 0.000292, -0.000000) | 2.37202e-03 / 4.20154e-03 / 2.37172e-03 |
| `wheel_mid_left` | bogie_left (wheel_mid_left_joint) | 2 | 0.626564 | (-4.001, 230.250, 51.595) | (-0.004001, 0.230250, 0.103215) | (-0.000012, 0.000292, -0.000000) | 2.37202e-03 / 4.20154e-03 / 2.37172e-03 |
| `wheel_rear_left` | bogie_left (wheel_rear_left_joint) | 2 | 0.626564 | (-299.313, 230.250, 51.443) | (-0.299313, 0.230250, 0.103063) | (-0.000013, 0.000292, -0.000000) | 2.37202e-03 / 4.20154e-03 / 2.37172e-03 |
| `drill_mast` | base_link (mast_fold_joint) | 14 | 2.279216 | (266.700, 75.000, 320.000) | (0.266700, 0.075000, 0.371620) | (0.017410, -0.085560, 0.127507) | 1.11949e-01 / 1.03626e-01 / 9.64444e-03 |
| `drill_carriage` | drill_mast (drill_feed_joint) | 12 | 0.860955 | (309.000, -45.000, 651.000) | (0.309000, -0.045000, 0.702620) | (0.001735, 0.040660, 0.029939) | 2.77917e-03 / 1.38648e-03 / 2.08488e-03 |
| `auger` | drill_carriage (auger_spin_joint) | 3 | 0.259051 | (320.000, 0.000, 528.750) | (0.320000, 0.000000, 0.580370) | (-0.000046, 0.000044, 0.003481) | 2.12119e-03 / 2.12119e-03 / 8.05839e-06 |
| `transfer_chute` | drill_mast (chute_tilt_joint) | 2 | 0.012881 | (276.000, 16.250, 290.000) | (0.276000, 0.016250, 0.341620) | (0.031501, -0.015360, 0.020952) | 8.16164e-06 / 1.34975e-05 / 1.00907e-05 |

Full tensors including off-diagonal terms are in `lunar_rover_rev01.urdf` and `link_mass_properties.csv` (columns `ixx, iyy, izz, ixy, iyz, ixz`).

Checks:

- Zero-pose FK places all 16 link frames at the CAD origins + 51.62 mm Z, identity orientation; every joint origin equals child frame − parent frame and every joint rpy is 0.
- Link masses, inertial origins and inertia tensors match an independent aggregation of the 179 solid records (max differences 3.6 × 10⁻¹⁵ kg, 4.9 × 10⁻⁷ m, 4.9 × 10⁻¹⁰ kg·m², all from 6-decimal URDF rounding).
- Principal moments: every link has strictly positive eigenvalues and largest eigenvalue < sum of the other two (triangle inequality holds).

### Link contents

- **`base_link`** — Chassis frame (2020/6063 bars, corner blocks, base plate), 7 covers/panels, battery 1.500 kg, electronics box 0.500 kg, sample store, 2 mast hinge brackets, 2 fold gearmotors (177 g each), mast rest.
- **`rocker_right`** — Right rocker assembly: main rocker, rocker link, bogie link (64.991 g 2020-extrusion equivalent density), clamps, front motor 177 g + aluminium axle bracket, front 2 bearings, bevel pinion, pivot extension, fasteners.
- **`rocker_left`** — Mirror of right rocker assembly: rocker, links, clamps, front motor 177 g + aluminium axle bracket, front 2 bearings, bevel pinion, pivot extension, fasteners.
- **`bogie_right`** — Right bogie: 4040 bogie + rear leg, corner bracket, mid + rear motors 177 g each with aluminium axle brackets, 4 bearings, shoulder screw, bolts/nut.
- **`bogie_left`** — Mirror of right bogie: bogie + rear leg, corner bracket, mid + rear motors 177 g, axle brackets, 4 bearings, shoulder screw, bolts/nut.
- **`diff_gear`** — Central 40T straight bevel gear of the rocker differential.
- **`wheel_front_right`** — Front-right wheel: PETG tire 617.962 g + 6063-T5 wheel-drive hub 8.602 g.
- **`wheel_mid_right`** — Mid-right wheel: PETG tire + 6063-T5 wheel-drive hub.
- **`wheel_rear_right`** — Rear-right wheel: PETG tire + 6063-T5 wheel-drive hub.
- **`wheel_front_left`** — Front-left wheel (mirrored): PETG tire + 6063-T5 wheel-drive hub.
- **`wheel_mid_left`** — Mid-left wheel (mirrored): PETG tire + 6063-T5 wheel-drive hub.
- **`wheel_rear_left`** — Rear-left wheel (mirrored): PETG tire + 6063-T5 wheel-drive hub.
- **`drill_mast`** — Mast structure fixed to fold hinge: 2 posts (2020), rails, top/bottom plates, lead screw, bearings, stepper (NEMA17 0.268 kg), MG90S servo, chute horn.
- **`drill_carriage`** — Carriage moving on mast: carriage plate, linear blocks, lead nut, auger motor 177 g, bearings, coupler, brackets.
- **`auger`** — Auger flight + shaft + drill tip (3 solids, stainless steel).
- **`transfer_chute`** — Transfer chute trough + side walls (2 solids, 6063/ABS).

## 3. Mesh validation

Each STL is a binary STL in millimetres in its own link frame; the URDF applies `scale="0.001 0.001 0.001"` with identity visual and collision origin. At zero pose the world vertices are compared with the union of the tight STEP bounding boxes (`BRepBndLib::AddOptimal`) of the link's solids.

| Link | Triangles | Zero-area | File size (MB) | World bbox x / y / z (mm) | Max bbox deviation vs STEP (mm) |
|---|---:|---:|---:|---|---:|
| `base_link` | 102844 | 44 | 5.14 | x [-236.6, 286.7], y [-137.7, 137.3], z [231.3, 463.4] | 0.000 |
| `rocker_right` | 50302 | 0 | 2.52 | x [-174.3, 326.3], y [-218.0, -37.3], z [73.8, 321.8] | 0.025 |
| `rocker_left` | 42252 | 0 | 2.11 | x [-174.3, 326.3], y [27.9, 218.0], z [73.8, 321.9] | 0.025 |
| `bogie_right` | 61668 | 0 | 3.08 | x [-328.5, 30.2], y [-218.0, -121.4], z [71.2, 313.7] | 0.000 |
| `bogie_left` | 56383 | 0 | 2.82 | x [-328.5, 30.2], y [121.4, 218.0], z [71.2, 313.7] | 0.000 |
| `diff_gear` | 16278 | 0 | 0.81 | x [-37.6, 65.3], y [-54.9, 48.0], z [241.1, 274.3] | 0.000 |
| `wheel_front_right` | 5976 | 0 | 0.30 | x [196.0, 402.2], y [-271.5, -189.0], z [0.0, 206.2] | 0.000 |
| `wheel_mid_right` | 5976 | 0 | 0.30 | x [-107.1, 99.1], y [-271.5, -189.0], z [0.1, 206.3] | 0.000 |
| `wheel_rear_right` | 5976 | 0 | 0.30 | x [-402.4, -196.2], y [-271.5, -189.0], z [-0.0, 206.2] | 0.000 |
| `wheel_front_left` | 5976 | 0 | 0.30 | x [196.0, 402.2], y [189.0, 271.5], z [0.0, 206.2] | 0.000 |
| `wheel_mid_left` | 5976 | 0 | 0.30 | x [-107.1, 99.1], y [189.0, 271.5], z [0.1, 206.3] | 0.000 |
| `wheel_rear_left` | 5976 | 0 | 0.30 | x [-402.4, -196.2], y [189.0, 271.5], z [-0.0, 206.2] | 0.000 |
| `drill_mast` | 6042 | 0 | 0.30 | x [256.7, 331.0], y [-90.0, 90.0], z [153.6, 807.6] | 0.000 |
| `drill_carriage` | 8256 | 0 | 0.41 | x [279.7, 352.0], y [-95.0, 95.0], z [692.6, 823.2] | 0.000 |
| `auger` | 9342 | 0 | 0.47 | x [307.5, 332.5], y [-12.5, 12.5], z [427.6, 738.1] | 0.004 |
| `transfer_chute` | 708 | 0 | 0.04 | x [258.0, 349.1], y [-17.0, 24.0], z [323.3, 404.2] | 0.000 |
| **Total** | **389,931** | | | | **max 0.03 mm** |

- Tessellation settings: `BRepMesh_IncrementalMesh(solid, 0.1, False, 0.3, True)` (0.1 mm linear deflection, 0.3 rad angular, relative mode off, parallel on), applied per STEP solid.
- `base_link` contains 44 zero-area triangles (out of 102,844; < 0.05 %), degenerate facets produced by the STEP face triangulator; they do not affect volume, inertia, bounding box or rendering (the STL loads normally in trimesh/yourdfpy).
- All 6 wheel meshes are the same tire + hub in their link frames: right wheels identical, left wheels mirror images (3 right / 3 left, ≤ 0.02 mm difference).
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

- All six wheels: outer diameter over grousers 206.29 mm (nominal 206.3 mm), mass 0.626564 kg each (PETG tire 0.617962 kg + 6063-T5 wheel-drive hub 0.008602 kg; no drive sleeve).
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

- **Mast fold** `mast_fold_joint = −π/2` (negative = fold backwards): highest mast point moves from (306, −45, 808) mm to (-133.3, -68.0, 435.9) mm; the mast lies horizontally above the chassis. Folded drill bounds (chute parked) are x [-184.9, 484.7], y [-95.0, 95.0], z [361.6, 456.9] mm.
- **Stowed envelope** (mast −90°, chute −50°, wheels on ground): 887.1 × 543.0 × 463.5 mm (L × W × H) versus the register estimate 837 × 543 × 464 mm. Height and width match; length is 50 mm longer because the lower mast swings forward of the front wheel face. This is real STEP geometry, not a tessellation artefact; see README caveats.
- **Drill feed** `drill_feed_joint = −0.526` m (negative = down): auger axis lowers from z = 580.37 mm to 54.37 mm; auger tip (lowest mesh point) goes from +427.62 mm above ground to −98.38 mm below ground, matching the register check 427.6 − 526 = −98.4 mm.
- **Transfer chute** `chute_tilt_joint = −50°` (−0.872665 rad, negative = raise/park): front lip moves from (349.1, −17.0, 389.2) mm to (286.5, −17.0, 428.2) mm, lifting and pulling the chute back toward the stowed position.
- **Auger spin** axis passes through the auger body centre: axis (x, y) = (320.0, 0.0) mm = mesh bbox centre (320.0, 0.0) mm; axis +Z.
- **Suspension**: rotating `rocker_right_joint` moves the wheel links; mimic relations verified: `rocker_left_joint` = −1 × `rocker_right_joint`, `diff_gear_joint` = +0.5 × `rocker_right_joint`. The left/right rockers and bogies are otherwise independent (same convention as REV00; Gazebo ignores `<mimic>` unless a coupling plugin is added).

### Drill sampler mass and CoM (CAD frame)

| Group | Links | Mass (kg) | CoM x / y / z (mm) |
|---|---|---:|---|
| Mast assembly (all 4 drill links) | drill_mast + drill_carriage + auger + transfer_chute | 3.4121 | 293.64 / -8.14 / 512.32 |
| Moving carriage group (feed) | drill_carriage + auger | 1.1200 | 312.87 / -3.33 / 646.54 |
| Mast link only (fixed to fold hinge) | drill_mast | 2.2792 | 284.11 / -10.56 / 447.51 |
| Transfer chute | transfer_chute | 0.0129 | 307.50 / 0.89 / 310.95 |

Mast-fold Earth static torque = 3.4121 kg × 9.807 m/s² × 0.1942 m = 6.498 N·m, below the URDF `effort = 7.0` N·m (3.25 N·m per fold gearmotor).

## 6. Materials and parts-list reconciliation

| Material (as exported) | Solids | Mass (kg) |
|---|---:|---:|
| Steel | 71 | 5.5393 |
| 6063-T5 | 32 | 4.2392 |
| PETG | 6 | 3.7078 |
| Battery pack 3S Li-ion (equivalent density) | 1 | 1.5000 |
| Gearmotor 37mm 177g (equivalent density) | 7 | 1.2390 |
| Aluminum 6061 | 19 | 1.2112 |
| Aluminum 5052 H32 | 7 | 1.0092 |
| 6063-T5 2020 extrusion (equivalent density) | 3 | 0.6173 |
| Worm gearmotor 0.30kg (equivalent density) | 2 | 0.6000 |
| Stainless Steel | 17 | 0.5553 |
| Electronics box (equivalent density) | 1 | 0.5000 |
| ABS Plastic | 10 | 0.3442 |
| NEMA17 34mm lead-screw stepper (equivalent density) | 1 | 0.2679 |
| MG90S servo (equivalent density) | 1 | 0.0134 |
| Brass | 1 | 0.0120 |

Key assignments verified directly against the parts list: all seven 37 mm gearmotors (six drive + auger) = 177.00 g equivalent density (50.721 cm³, 3489.7 kg/m³); battery pack = 1500.00 g equivalent density; electronics box = 500.00 g equivalent density; six wheels = PETG 617.962 g each; six wheel-drive hubs = 6063-T5 8.602 g each; six motor-axle brackets = Aluminium 6061 at 47.811/47.812 g; and the unmirrored `bogie-link` = 64.991 g 6063-T5 2020-extrusion equivalent density while the mirrored part is 263.237 g steel. The old Rhino IG32 motor, adapter plate and 6D drive-sleeve bodies are absent from the final 179-solid export; the motors are single-body STEP solids.

## 7. Gazebo blocks and CSV files

- Six `<gazebo reference="wheel_*">` friction/contact blocks (`mu1 = mu2 = 0.8`, `kp = 1e6`, `kd = 100`), same as REV00.
- `gz-sim-diff-drive-system`: left joints `wheel_front/mid/rear_left_joint`, right joints `wheel_front/mid/rear_right_joint`, `wheel_separation = 0.473`, `wheel_radius = 0.10315`, `max_linear_velocity = 0.324`, topics `cmd_vel` / `odom`; `gz-sim-joint-state-publisher-system` present.
- `link_mass_properties.csv`: 16 rows, mass sum 21.355633 kg, triangle counts equal the STL counts (389,931).
- `joint_table.csv`: 15 rows (one per URDF joint).
- `solid_to_link.csv`: 179 unique (top component, solid index) rows with BOM item, part name, material, density, mass, CoM, tight STEP bbox and triangle count; mass column sums to 21.355633 kg.

## 8. Check log

```
PASS parts-list-final-report.csv: 147 leaf rows, 178 qty instances, leaf roll-up = 21355.633 g
PASS top-level qty x mass roll-up = 21507.737 g; hidden Fusion-only legacy parts = 21507.737 - 21355.633 = 152.104 g
PASS Chassis row 19 = 5999.551 g vs descendant leaf roll-up 5847.446 g; difference = 152.105 g (hidden legacy pipe + 626-ZZ)
PASS independent mapping assigns all 179 STEP solids to 147 leaf BOM rows (178 leaf instances + second housing-cover body)
PASS final STEP has 82 top-level components (4 multi-solid assemblies + 78 single-solid components) and 179 solids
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
PASS collision definitions: wheel cylinders r=0.10315 w=0.070 offset +/-6.25 mm; all other links identity mesh colliders
PASS all link inertial frames have rpy = 0
PASS zero-pose FK places all 16 link frames at the CAD origins shifted +51.62 mm in Z, identity orientation
PASS every joint origin equals child frame minus parent frame at zero pose (rpy = 0)
PASS solid counts per link: base 72, rockers 18/16, bogies 15/14, diff 1, wheels 2 each, drill 14/12/3/2 (total 179)
PASS URDF link masses match parts-list/STEP masses (max diff 3.55e-15 kg, 6-decimal output rounding)
PASS URDF inertial origins match link-frame COM (max diff 4.87e-07 m, 6-decimal output rounding)
PASS URDF inertia tensors match STEP BRepGProp aggregation about COM (max diff 4.86e-10 kg m^2)
PASS all 16 independent link inertia tensors are symmetric
PASS total URDF mass 21.355633000 kg = visible 179-solid sum = CSV leaf roll-up (21.355633 kg)
PASS URDF aggregate CoG ground frame mm = [ 4.632960e+01 -8.900000e-02  2.800726e+02] (CAD 46.3294, -0.0890, 228.4526 + 51.62 Z)
PASS CoG in CAD frame matches 46.3294, -0.0890, 228.4526 mm from the final parts list/STEP
PASS all 16 inertia tensors are positive definite and satisfy the triangle inequality
PASS solid_to_link.csv: 179 unique solids, mass sum = URDF total
PASS solid_to_link.csv: every solid's link, BOM item, part name, material and BOM qty match independent mapping
PASS solid_to_link.csv mass/density/CoM/bbox values match CSV+STEP mapping (max diffs: 6.1e-16 kg, 4.9e-04 kg/m3, 4.9e-05 mm, 5.0e-05 mm)
PASS solid_to_link.csv carries all 147 BOM leaf rows with correct unit masses/qty; qty x unit-mass roll-up = 21355.633 g
PASS all 7 gearmotors (6 drive + auger) = Gearmotor 37mm 177g (equivalent density), 177.00 g, 50.721 cm3, rho 3489.7 kg/m3
PASS battery pack: 1500.00 g, 840.0 cm3, equivalent density 1785.714 kg/m3, base_link
PASS electronics box: 500.00 g, 264.0 cm3, equivalent density 1893.939 kg/m3, base_link
PASS bogie-link asymmetry: rocker_right = 64.991 g 6063-T5 2020 extrusion (equiv., 1938 kg/m3) vs rocker_left = 263.237 g Steel (7850 kg/m3)
PASS six motor-axle brackets: Aluminum 6061, 47.811/47.812 g ([47.811, 47.812, 47.811, 47.811, 47.812, 47.811]), 17.7082 cm3, rho ~2700 kg/m3
PASS six wheels: PETG, 617.962 g tire each, density 1270 kg/m3
PASS six wheel-drive hubs: 6063-T5, 8.602 g each; no drive-sleeve bodies remain
PASS removed baseline components (Rhino drive motor, IG32 adapter plate, 6D drive sleeve) and hidden pipe/626-ZZ are absent from the 179-solid package
PASS base_link.stl: 102844 tris, zero-area  44, world bbox vs tight STEP union max dev  0.00 mm
PASS rocker_right.stl:  50302 tris, zero-area   0, world bbox vs tight STEP union max dev  0.03 mm
PASS rocker_left.stl:  42252 tris, zero-area   0, world bbox vs tight STEP union max dev  0.03 mm
PASS bogie_right.stl:  61668 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS bogie_left.stl:  56383 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS diff_gear.stl:  16278 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS wheel_front_right.stl:   5976 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS wheel_mid_right.stl:   5976 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS wheel_rear_right.stl:   5976 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS wheel_front_left.stl:   5976 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS wheel_mid_left.stl:   5976 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS wheel_rear_left.stl:   5976 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS drill_mast.stl:   6042 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS drill_carriage.stl:   8256 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS auger.stl:   9342 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS transfer_chute.stl:    708 tris, zero-area   0, world bbox vs tight STEP union max dev  0.00 mm
PASS every link mesh world bbox agrees with the union of its tight STEP solid boxes within 0.03 mm (tessellation deflection)
PASS deployed zero-pose envelope 804.6 x 543.0 x 823.3 mm matches tight STEP envelope and register/design 804.6 x 543.0 x 823.3 mm
PASS ground plane Z=0 is at the wheel bottoms (STEP min z = -0.037 mm, mesh min z = -0.037 mm)
PASS all 6 wheels: outer diameter over grousers = 206.3 mm (r = 103.15 mm)
PASS all 6 wheel collision cylinders touch the ground plane Z=0 (|bottom| < 0.1 mm)
PASS tread-centre track = 473.0 mm (wheel_separation = 0.4730 m)
PASS all 6 wheel meshes are the same tire+hub (3 right identical, 3 left identical, left = mirror of right)
PASS each wheel link = 626.564 g (PETG tire 617.962 + 6063-T5 hub 8.602 g; no drive sleeve)
PASS wheel link centres sit one wheel radius above the ground (z = 0.1031-0.1032 m)
PASS drill mast defines top of deployed envelope (z_max = 823.2 mm)
PASS drill-sampler assembly = 3.412103 kg, matching CSV item 46 = 3412.102 g (was 3.535 kg in old baseline)
PASS drill-sampler CoM = [293.64  -8.14 512.32] mm CAD from final STEP/parts list
PASS moving carriage group = 1.120006 kg, CoM (312.87, -3.33, 646.54) mm CAD
PASS mast-fold Earth static torque = 3.4121 kg x 9.807 x 0.1942 m = 6.498 N*m < URDF effort 7.0 N*m (conservative)
PASS all joint limits well-formed []
PASS all 15 joints match specified type / parent / child / axis / limits / effort / velocity / mimic
PASS all joint axes are unit vectors
PASS joint damping values match specification (0.05 except drill_feed_joint = 1.0)
PASS mast_fold -90 deg folds mast backward/down: top point [306. -45. 808.] -> [-133.  -68.  436.] mm
PASS mast folded + chute parked: whole-rover stowed envelope 887.1 x 543.0 x 463.5 mm = geometry unchanged from baseline (height matches 464 mm estimate; length 887.1 mm vs 837 mm estimate explained by lower mast swing)
PASS folded mast top sits behind the fold hinge above the chassis rear (x=-133.3 mm, z=435.9 mm)
PASS folded drill stays above the chassis top (z_min of folded drill parts 361.6 mm > chassis top 356.1 mm)
PASS drill_feed -0.526 m lowers auger axis to z=0.0544 m; auger tip reaches z=-98.38 mm (register: tip 427.6 - 526 = -98.4 mm below ground)
PASS chute_tilt -50 deg raises the transfer chute toward parked (front lip z 389.2 -> 428.2 mm)
PASS auger_spin axis passes through auger body centre (axis x,y = 320.0, 0.0 mm; bbox centre 320.0, 0.0 mm)
PASS rocker joint moves the wheel links (suspension kinematics active)
PASS mimic kinematics: rocker_left = -1 x rocker_right, diff_gear = 0.5 x rocker_right
PASS wheel surface friction blocks and gz-sim DiffDrive plugin present
PASS DiffDrive left/right joint lists correct
PASS DiffDrive wheel_separation=0.473 m, wheel_radius=0.10315 m, max_linear_velocity=0.324 m/s
PASS JointStatePublisher plugin present
PASS link_mass_properties.csv: 16 rows, mass sum consistent
PASS link_mass_properties.csv: per-link mass, body count, triangle count, CoM and inertia consistent with URDF/independent recompute
PASS triangle counts in link_mass_properties.csv match STL files (total 389931)
PASS joint_table.csv: 15 rows match URDF joint types, frames, limits, efforts, velocities, mimics
```
