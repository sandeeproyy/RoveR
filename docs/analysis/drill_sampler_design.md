> **Historical REV00 design note (13 Dec 2026).** The REV01 drill sampler is modelled as four articulated links (`drill_mast`, `drill_carriage`, `auger`, `transfer_chute`, 3.412103 kg total) with the 10 N feed-thrust limit, 300 rpm auger and 7.0 N*m fold effort (final Earth fold demand 6.498 N*m); current REV01 values and assumptions are in `cad_model/README.md` and `cad_model/joint_table.csv`.

# Drill-sampler module (v2)

Fusion: component `drill-sampler` in `ROVER_MASTER_REV00` (saved 2026-12-13). Mass 3.71 kg. Mounted on the front of the chassis; the sample box sits inside the chassis front bay.

## Why v2
- **No casing in the ground.** v1 drove a tube into the soil with the auger. That roughly doubles the area pushing into the soil, adds wall friction and can jam. v2 uses an **open auger** in the ground, which is the normal choice for shallow (≤ 150 mm) holes.
- **Soil is collected in a separate box inside the chassis**, not on the drill head or in the auger.

## Sequence
1. **Drill**: chute parked (tilted up). The auger spins forward (300 rpm) and the feed lowers it 1–2 mm/s to **150 mm depth**. Cuttings climb the flights.
2. **Retract** to the top (tip 376 mm above ground), turning slowly forward so the soil stays on the flights.
3. **Deploy the chute**: the servo tilts the transfer chute down under the auger.
4. **Discharge**: lower the auger 46 mm (tip 330 mm, 15 mm above the chute floor) and spin it in **reverse**. The flights push the soil down and off the tip into the chute.
5. Soil slides down the 40° transfer chute, drops into the 40° **fixed chute**, passes through the front frame window and falls into the **sample box** inside the chassis.
6. Raise the auger to the top, then tilt the chute back up (park). The auger must be at the top before the chute moves: the chute sweeps through the space below it.

## Key numbers
| Item | Value |
|---|---|
| Drill depth | 150 mm (auger flights 167 mm long, Ø25 mm, pitch 25 mm, Ø10 shaft) |
| Feed stroke | 526 mm (tip +376 mm → −150 mm) |
| Lowest fixed part / carriage at full depth | 102 mm / 115 mm above ground (clears the 100 mm obstacle when driving) |
| Height of the mast | 772 mm above ground (rover frame top is 303 mm) |
| Sample per hole | ≈ 74 cm³ (≈ 95 cm³ loose) |
| Sample box | inside 89 × 86 × 38 mm ≈ 290 cm³: about 3 full holes |
| Chute slopes | 40° (transfer and fixed) — steeper than the repose angle of dry regolith simulant (30–38°) |
| Clearances | No interference at 12 positions through the stroke and the chute swing. Smallest gaps: chute parked to carriage 3 mm, drill motor to stepper 5 mm |
| Max thrust before the front wheels lift | ≈ 74 N on Earth, ≈ 12 N in lunar gravity |

## Parts and materials
| Part | Material / standard part | Qty | Mounting |
|---|---|---|---|
| post-2020 × 602 mm | 2020 aluminium extrusion 6063-T5 | 2 | 4 × 2020 corner brackets (6061) to the front top and bottom chassis bars, M5 T-nuts |
| drill-top-plate, drill-bottom-plate | 6061, 8 mm | 2 | M5 into the tapped post ends |
| mast-braces | 6061 flat bar 16 × 5 with blocks | 2 | M5 T-nuts into the posts and the chassis side top bars |
| rail-mgn12 × 598 mm + block-mgn12h | MGN12 linear guide (hardened steel) | 2 + 2 | on the post front faces |
| stepper-nema17-leadscrew | NEMA17 34 mm with integrated Tr8×2 lead screw (stainless) | 1 | on the top plate; screw end in a 608ZZ in the bottom plate |
| t8-lead-nut | brass Tr8×2 flange nut | 1 | 4 × M3 on the carriage |
| drill-carriage | 6061 (8 mm plate + 20 mm arm) | 1 | 4 × M3 per MGN block |
| bearing-6000zz + shaft-collar-10mm | 6000ZZ (10 × 26 × 8), steel collar | 2 + 1 | pockets top and bottom of the arm; the collar takes the drilling thrust |
| auger-gearmotor-37mm | 37 mm 12 V gearmotor, **300 rpm** | 1 | motor plate (6061, 4 mm) on 4 × M3 × 46 standoffs; 6–10 mm coupler |
| auger-25mm | stainless steel 304 (Ø10 shaft, 2 mm flights) | 1 | |
| transfer-chute | printed PETG/ABS, 1.5 mm walls | 1 | pivots on the MG90S servo and a Ø4 pin |
| servo-mg90s + servo-bracket + pivot-bracket | MG90S metal-gear micro servo; printed brackets | 1 | M5 T-nuts into the post inner faces |
| fixed-chute | printed PETG/ABS | 1 | 2 × M5 T-nuts into the underside of the front top chassis bar |
| sample-box + lid + cradle | printed PETG/ABS | 1 each | cradle 2 × M5 T-nuts to the front bottom chassis bar; the box slides back and lifts out |

In the CAD the printed parts use ABS as the material; PETG has nearly the same density.

## Drives
- **Auger: 300 rpm.** An open Ø25 mm auger only lifts soil well above about 270 rpm. Drilling torque is typically 0.2–0.5 N·m in compact sand; the 300 rpm motor stalls at about 1 N·m.
- **Feed: NEMA17 + Tr8×2** (self-locking). It can push far more than the rover weighs, so limit thrust in software: low current, 1–2 mm/s, back off when the auger current rises.
- **Chute: MG90S**, 0° (deployed) to 50° (parked).

## Fusion assembly
- `post-2020:1` is grounded in the sub-assembly; `drill-sampler` is rigid-grouped to `chassis`.
- Rigid groups: `drill-frame`, `drill-carriage`, `auger-rotor`, `transfer-chute-rotor`.
- Joints: `drill-feed-slider` (0 to −526 mm), `auger-spin`, `chute-tilt` (0 to −50°). The model is saved with the auger at the top and the chute deployed.

Not yet in the simulation and FEA package.
