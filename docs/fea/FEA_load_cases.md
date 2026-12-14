# FEA package: geometry, materials and load cases

Prepared from Fusion `ROVER_MASTER_REV00` v21 (chassis v38) on 2026-12-13. Use with ANSYS Mechanical / Discovery / SpaceClaim.

## Files
- `ROVER_MASTER_full_assembly.step`: whole rover in its flat-ground rest pose (X forward, Z up, mm). Includes the clamping hubs, drilled bolt holes and the 2 mm 5052-H32 base plate with the differential-housing spacer.
- `parts/*.step`: structural parts (rocker, rocker-link, bogie, bogie-rear-leg, bogie-link, motor-bracket, clamps, bogie-corner-bracket, pivot extensions, bearing housing, diff housing, diff pipe, diff-chassis fixture, frame bars, wheel hub, base plate, diff-housing spacer).
- `materials_by_part.csv`: material, instances, mass each and total, density, E, ν, yield and tensile strength per part (visible bodies only; totals 11.82 kg).

## Before meshing
1. Suppress fasteners, bearing balls and the wheels for structural runs.
2. Bolted joints: bonded contact first; bolt pretension + frictional contact for the detailed pass.
3. Pivots: cylindrical (revolute) support on the bore, not a fixed face.
4. At least two elements through extrusion walls, the 1.5 mm bracket plates and the 2 mm base plate (or mesh the plate as a shell).
5. Base plate to frame: bonded contact at the 14 M4 holes on the bottom frame bars for a first pass.

## Static wheel loads
Current model 11.82 kg (incl. 2 mm base plate). Design case 15.32 kg adds a placeholder 2.0 kg front auger (100 mm ahead of the front axle) and 1.5 kg of electronics. The prototype is tested on Earth, so **size for Earth gravity**.

| Wheel | Load (kg) | Earth 1 g (N) | Moon 1 g (N) | Earth 3 g bump (N) | Design case, Earth (N) |
|---|---|---|---|---|---|
| right front | 2.163 | 21.2 | 3.50 | 63.6 | 36.0 |
| right mid | 1.703 | 16.7 | 2.76 | 50.1 | 17.9 |
| right rear | 2.046 | 20.1 | 3.32 | 60.2 | 21.4 |
| left front | 2.152 | 21.1 | 3.49 | 63.3 | 35.9 |
| left mid | 1.703 | 16.7 | 2.76 | 50.1 | 17.9 |
| left rear | 2.046 | 20.1 | 3.32 | 60.2 | 21.3 |

## Load cases
| Case | Loads | Supports | Checks |
|---|---|---|---|
| LC1 static | 1 g on all bodies (design case 150 N total) | Six axle bores | Stress, deflection baseline |
| LC2 drop / bump | 3 g vertical (≈ 451 N, design case) | Six axle bores | Yield margin ≥ 1.5: 6063-T5 145 MPa, ABS 20 MPa |
| LC3 front-wheel impact | Front axle: 3 × 36.0 N vertical + 0.8 × that rearward | Rocker and bogie pivot bores | Rocker, rocker-link, front motor bracket, clamps |
| LC4 three-wheel stance | Up to ≈ 76 N through one rocker | Pivot bearings | Ø19.05 pivot pipe bending, bearing housing |
| LC5 motor stall | 2.35 N·m stall torque at each motor bracket | Bracket bolt holes | 1.5 mm bracket plate |
| LC6 drilling reaction | Auger thrust up + reaction torque at the front mount | Six wheels | Front frame, auger mount; thrust < front wheel load or the front lifts |
| LC7 hub clamp | 2.35 N·m shaft torque through the M3 clamp | Hub bore | Hub collar slip / stress |
