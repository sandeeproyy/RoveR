# Lunar rover simulation model

Exported from Fusion `ROVER_MASTER_REV00` on 2026-12-14 by a read-only script (the master was not modified or saved). Every **visible** solid of the assembly is included, assigned to the link it moves with (the as-built rigid groups), with Fusion's mass properties for the materials assigned in the CAD.

| File | What it is |
|---|---|
| `lunar_rover.urdf` | 13 links (12 moving + the stowed drill mast, fixed), masses and inertias from the CAD, one coloured visual per material, Gazebo Sim drive plugin |
| `meshes/<link>__<material>.stl` | The solids of one link made of one material, in millimetres, in the link frame |
| `parts_list.csv` | All 130 exported occurrences: link, material, number of bodies, mass, CoG |
| `gazebo/` | Gazebo Sim model folder and a lunar test world with a 100 mm step |
| `link_mass_properties.csv` | Mass, centre of mass and inertia (about the CoM) per link |
| `fusion_export.py` | The Fusion script (run with the Fusion MCP / Scripts and Add-Ins): occurrence → link table, world-coordinate meshes and mass properties |
| `fusion_export_build_links.py` | Turns that export into one mesh per link in its link frame + `links.json` |
| `make_urdf.py` | Writes the URDF, meshes and CSV from `links.json` |
| `import_lunar_rover.m` | MATLAB / Simscape Multibody import script |

The full assembly as STEP is in [`../cad/step`](../cad/step): `ROVER_MASTER_REV00_as_built.step` and `ROVER_MASTER_REV00_improved_206mm_wheels.step` (the improved design from the design study; see `../docs/DESIGN_CHANGES.md`). The STEP files may include hidden (unused) components of the Fusion file.

Re-export after a CAD change: run `fusion_export.py` in Fusion, then `python3 fusion_export_build_links.py` in the export folder, then `python3 make_urdf.py <export>/links` here and `python3 ../mujoco_sim/make_collision.py`.

The MuJoCo lunar test campaign in [`../mujoco_sim`](../mujoco_sim) builds its model from this URDF.

## Mass breakdown (from the CAD)

| Link | Mass kg | Contents |
|---|---|---|
| base_link | 6.168 | 2020/4040 frame, base plate, covers, bearing housings, differential housing, sample store, mast hinge brackets and fold gearmotors, mast rest |
| drill_mast (fixed) | 3.412 | drill sampler, stowed: posts, MGN12 rails, Tr8 lead screw + NEMA17, carriage, auger 25 mm + gearmotor, transfer chute |
| rocker_right / left | 1.536 / 1.559 | rocker tubes, front motor + bracket, clamps, bogie link, pivot extension, diff pipe and pinion, bearings |
| bogie_right / left | 1.272 / 1.269 | bogie tubes, mid and rear motors + brackets, bearings |
| diff_gear | 0.541 | 40T bevel gear |
| wheel_* (6) | 0.142 each | wheel-lunar-v2 (133.8 g, material in CAD: PA12-CF) + drive hub 8.6 g |
| **Total** | **16.61** | CoG (74.2, −1.8, 259.1) mm |

The MuJoCo model adds the battery (1.5 kg) and electronics/wiring (0.5 kg), which are not in the CAD yet: 18.61 kg, CoG x 54.1 mm.

Left out of the export: `bearing-61805:2` (floating 580 mm in front of the rover, x 580 / y −410 mm: it is misplaced in the assembly) and all hidden occurrences (the old `*-wheel(Mirror)` wheels and spare motor brackets).

## Model conventions
- Units: metres, kilograms, radians. Frames: X forward, Y left, Z up. Ground at Z = 0.
- The CAD pose is the joint zero pose: rockers level, bogies at their rest angle in the CAD (−0.9°).
- Link frames sit on the joint axes: rocker pivots (10.7, ∓134.2 / +124.9, 242.1) mm, bogie pivots (−155.4, −144.0 / +198.1, 151.6) mm, wheel axles x = 299.1 / −4.0 / −299.3 mm, z = 51.5 mm. Wheel tread centres are 236.5 mm either side of the centre line (track 473 mm).

## Joints
| Joint | Type | Limits | Notes |
|---|---|---|---|
| rocker_right_joint | revolute about +Y | ±8° | the one independent suspension DOF |
| rocker_left_joint | revolute about +Y | ±8° | mimic: −1 × rocker_right (bevel differential) |
| diff_gear_joint | revolute about −Z | ±4° | mimic: 0.5 × rocker_right (40T gear, 20T pinions) |
| drill_mast_joint | fixed | — | mast stowed (the fold joint in the CAD at 0°) |
| bogie_right/left_joint | revolute about +Y | −24.1° / +30.9° | |
| wheel_*_joint (6) | continuous about +Y | — | effort 3.9 N·m (stall), 6.28 rad/s (60 rpm) |

Wheel collisions in the URDF are cylinders (r = 51.5 mm, w = 70 mm). The MuJoCo model collides with convex pieces cut from the CAD meshes instead (`../mujoco_sim/make_collision.py`), including each of the 24 grousers.

## Material colours
Each part is drawn in the colour of its CAD material, the same as the appearances in Fusion:

| Material | Colour |
|---|---|
| 6063-T5 extrusions | silver |
| 6061 brackets | light blue |
| 5052-H32 plates and covers | sage |
| steel | dark grey |
| stainless steel | warm grey |
| brass | gold |
| ABS | orange |
| PA12-CF wheels | black |
| motors | red |

## Gazebo Sim
```bash
cd gazebo
gz sdf -p ../lunar_rover.urdf > lunar_rover/model.sdf     # convert URDF -> SDF
cp -r ../meshes lunar_rover/                              # meshes beside model.sdf
export GZ_SIM_RESOURCE_PATH=$PWD
gz sim test_world.sdf
gz topic -t /cmd_vel -m gz.msgs.Twist -p 'linear: {x: 0.15}'   # drive forward (skid steer)
```
If your Gazebo version ignores `<mimic>`, the two rockers move independently (no differential). MuJoCo models the differential exactly.
