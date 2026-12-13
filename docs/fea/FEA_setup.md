# FEA setup: 3 critical parts (ANSYS Workbench, Static Structural)

Prepared 2026-12-13 from `ROVER_MASTER_REV00` (wheel support v3, 60 rpm motors, design mass 18.14 kg).
All loads are **Earth gravity at 3 g** (bump/drop case). Pass criterion: **FoS = yield / max von Mises ≥ 1.5**.
Units: mm, N, MPa. Compare every result with the hand calculation in the report ("Design calculations").

The rocker pivot pipe (Ø19.05 × 1.525 mm wall steel tube, measured from the CAD) is a plain tube: the hand calculation (35 MPa, FoS 5.9) is enough, so it is not run in FEA.

## General settings (all three)
1. Engineering Data: add the material of each part (table below). Use linear isotropic values.
2. Geometry: import the STEP file. Units mm.
3. Mesh: tetrahedral, element size given per part; at least 2 elements through every wall. Turn on Curvature/Proximity sizing.
4. Analysis settings: large deflection off, one step.
5. Results to insert: Equivalent (von Mises) stress, Total deformation, Safety factor (Stress Tool, max equivalent, yield).
6. Report: one picture each of stress and deformation, with max value labels, and the FoS.

| Material | E (GPa) | ν | Density (kg/m³) | Yield (MPa) |
|---|---|---|---|---|
| Aluminium 6061-T6 | 69 | 0.33 | 2700 | 276 |
| Aluminium 6063-T5 (extrusions) | 69 | 0.33 | 2700 | 145 |
| Structural steel | 200 | 0.30 | 7850 | 207 (use 250 if bought as IS 2062 E250) |
| ABS (printed covers) | 2.2 | 0.35 | 1050 | 20 (suppress for structural runs) |

---

## FEA 1: Motor-axle bracket (front, the most loaded)
File: `01_motor_axle_bracket.step` (rover world coordinates: X forward, Y left, Z up). Material: 6061-T6. Mesh 1.5 mm.

| Item | Setting |
|---|---|
| Fixed support | Inner faces of the 8 Ø4.2 bolt holes in the top flange (they bolt to the rocker-link / bogie) |
| Wheel load | **Remote Force, Z = +124.5 N** (upward on the axle), scoped to the outer cylindrical face of the Ø25 axle tube, remote point at **(299.1, −236.5, 51.5)** = tread centre. Behaviour: Deformable |
| Motor stall reaction | **Moment 3.9 N·m about Y**, scoped to the 2 counterbored M3 hole faces on the motor face plate |
| Expected (hand calc) | ≈ 27 MPa at the face-plate / tube root; FoS ≈ 10; deflection at the tube end well under 0.1 mm |

## FEA 2: Rocker
File: `02_rocker.step` (component coordinates). Optional: also import `02b_rocker_link.step` and connect with Bonded contact. Material: 6063-T5. Mesh 3 mm (2 mm near holes).

| Item | Setting |
|---|---|
| Support | **Fixed support** on the faces of the three Ø7 clamp-bolt holes at the pivot (rear) end, where the rocker clamps to the differential pipe |
| Front-wheel load | **Remote Force** scoped to the bolt-hole faces at the front end (where the rocker-link bolts on): **124.5 N upward + 99.6 N rearward** (0.8 × vertical, front-wheel impact LC3). The front-wheel axle is 309 mm in front of the pivot and about 190 mm below the rocker |
| Expected | ≈ 11 MPa (bending at the pivot end), FoS ≈ 13 |

## FEA 3: Chassis frame with drill load
File: `03_chassis_frame.step` (component coordinates). Suppress: housing cover, bearings (626-ZZ), base plate only if the mesh fails (otherwise keep it, 2 mm 5052-H32, yield 167 MPa). Bars 6063-T5, steel fixtures steel. Contacts: Bonded everywhere (first pass). Mesh 4 mm, 2 mm on the 2020 bars.

| Item | Setting |
|---|---|
| Supports | **Cylindrical support** (radial fixed, axial fixed, tangential free) on the two rocker-pivot bearing seats of the differential assembly (left and right), so the frame can rotate about the pivot axis like the real rover; add a **Fixed** Y-only displacement on one seat if the model is unstable, or fix tangential on one seat only |
| Self weight | Standard Earth gravity × 3 → Acceleration 29.43 m/s² in −Z |
| Drill (3.41 kg) | **Remote Force −Z 100.4 N**, scoped to the top face of the **front top bar** under the two mast-hinge brackets (two pads, about 32 × 40 mm each, centred 98 mm left and right of the centreline). Remote point: 27 mm forward of the hinge axis and 192 mm above it, on the centreline (= drill centre of gravity, mast upright) |
| Battery + electronics (1.5 kg) | **Force −Z 44.1 N** on the base plate area behind the mid axle (about 150 mm behind the pivot) |
| Drilling case (run 2, 1 g + thrust) | Same supports, gravity 1 g, drill weight 33.5 N down, plus **74 N upward** at the auger axis (thrust reaction) via a Remote Force on the same pads, point 33 mm ahead of the drill CoG at ground level |
| Expected | ≈ 10–11 MPa in the side bars, FoS ≈ 13; check the **vertical deflection of the front top bar** (mast stiffness), target < 0.5 mm |

---

## What to put in the report from each run
- Model picture with supports and loads.
- Mesh picture with element count.
- Von Mises stress plot (max value), deformation plot (max value), FoS.
- One line: FEA vs hand calculation (difference in %), and why they differ (stress concentration at holes and fillets, which the hand calc does not see).
