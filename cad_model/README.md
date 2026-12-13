# Lunar rover simulation model

Exported from Fusion `ROVER_MASTER_REV00` v21 (chassis v38) on 2026-12-13. `base_link` now includes the 2 mm 5052-H32 base plate (712 g) and the 6061 differential-housing spacer (19 g).

| File | What it is |
|---|---|
| `lunar_rover.urdf` | 12 links, 11 joints, masses and inertias from the CAD materials |
| `meshes/*.stl` | One mesh per link, in millimetres, in the link frame |
| `link_mass_properties.csv` | Mass, centre of mass, joint origin and inertia per link |
| `import_lunar_rover.m` | MATLAB / Simscape Multibody import script |

The MuJoCo lunar test campaign in [`../mujoco_sim`](../mujoco_sim) builds its model from this URDF.

## Model conventions
- Units: metres, kilograms, radians. Frames: X forward, Y left, Z up. Ground at Z = 0.
- The CAD pose is the joint zero pose: rockers level, bogies at their flat-ground rest angle.
- Total mass 11.82 kg; CoG at (4.2, -0.7, 181.8) mm. Underside of the base plate is 180 mm above the ground. Wheel track 448 mm (wheels moved out 9.52 mm for the clamping hubs).

## Joints
Rocker travel is limited to ±8°: beyond about 9° the inboard bogie-pivot dome nut hits the bottom frame bar. ±8° still covers a 100 mm step under one front wheel (about 6.4° rocker-to-body with the differential).

| Joint | Type | Limits | Notes |
|---|---|---|---|
| rocker_right_joint | revolute about +Y | ±8° | the one independent suspension DOF |
| rocker_left_joint | revolute about +Y | ±8° | mimic: -1 × rocker_right (bevel differential) |
| diff_gear_joint | revolute about -Z | ±4° | mimic: 0.5 × rocker_right (40T gear, 20T pinions) |
| bogie_right/left_joint | revolute about +Y | -24.1° / +30.9° | from CAD limits -25° / +30° minus the -0.9° rest angle |
| wheel_*_joint (6) | continuous about +Y | — | effort 3.9 N·m (stall), velocity 6.28 rad/s (60 rpm), 37 mm gearmotor 60 rpm version; rated torque about 1.0 N·m |

Each wheel link includes its clamping hub. Wheel collisions are cylinders (r = 51.55 mm, w = 46 mm) for stable contact; all other links collide with their meshes.

## Assumptions to confirm
- Wheels: ABS (printed) 0.212 kg + 6061 clamping hub 8.4 g. Frame bars: 6063-T5. Base plate: 5052-H32, 2 mm. Motors: 177 g each (datasheet).
- Electronics, batteries, auger and sample collector are **not** in the model yet: re-export after Phase 5.
