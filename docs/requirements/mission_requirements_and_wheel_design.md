> **REV00-era baseline (13 Dec 2026).** The requirement IDs MR-01 to MR-27 are still the mission requirements, but the mass, wheel and motor figures in this document describe the earlier 15.5 kg REV00 concept. Current REV01 final values (21.355633 kg visible mass, 206.3 mm wheels, final 177 g gearmotors with selected 30 rpm ratings, 10 N drill feed limit, 0.32 m/s software cap) are in `cad_model/README.md` and `cad_model/CHANGES_REV00_to_REV01.md`.

<!-- Text copy of mission_requirements_and_wheel_design.docx (13 Dec 2026). -->

# Lunar sampling rover: mission requirements and wheel design

Dec 13, 2026 · @Sandeep


## Mission statement and scope

The rover is a 15.5 kg, six-wheel rocker-bogie technology demonstrator. It drives to a site, drills to 150 mm, transfers the soil into a sealed box inside the chassis, and returns the box intact. The prototype is built and tested on Earth in dry sand and a lunar regolith simulant. All flight-environment requirements are written for a reference mission so that the design choices can be traced and defended.

| Item | Reference mission | Prototype test campaign |
|---|---|---|
| Site | Lunar mare plains (Mars sandy plains as a secondary case) | Outdoor sand bed and a simulant test bed |
| Gravity | 1.62 m/s² (Mars 3.71 m/s²) | 9.81 m/s²: all structural sizing uses Earth gravity |
| Soil | Lunar regolith: c ≈ 0.17 kPa, φ ≈ 35° | Dry sand: c ≈ 1.0 kPa, φ ≈ 28° |
| Temperature | −173 °C to +127 °C (lunar day/night) | 0–45 °C |
| Atmosphere | Vacuum, abrasive dust | Air, dust |
| Duration | 1 lunar day (≈ 14 Earth days), 3 samples | 2 h per test day, 3 samples |

Out of scope for the prototype: launch and landing loads, thermal control for lunar night, radiation hardening and the communication link. They are listed in the requirements as reference-mission items so the report can say how they would be met.


## Mission requirements

27 requirements cover mobility, sampling, structure, power and the environment. The current CAD meets 16. Five are at risk, five need data not yet chosen (TBD) and one applies to the reference mission only. Status is against ROVER_MASTER_REV00 as saved on 13 Dec 2026 (15.46 kg without battery and electronics).

| ID | Requirement | Value | Why this value | Verified by | Current design | Status |
|---|---|---|---|---|---|---|
| MR-01 | Total mass, ready to drive | ≤ 18 kg | Two-person carry; 6 × 37 mm motors at rated torque on 15° | Weighing | 15.46 kg + ≈ 1.5 kg battery and electronics | Meets |
| MR-02 | Stowed envelope (L × W × H) | ≤ 850 × 600 × 450 mm stowed | Stowed volume drives lander and transport cost; folding the mast cuts it by 37% | CAD | 837 × 543 × 412 mm stowed (mast folded back); 704 × 543 × 772 mm deployed | Meets |
| MR-03 | Max slope, driving up and down | 30° | Lunar crater rims are mostly below 25°; 5° margin | Analysis + slope test | Torque at 120–138% of rated on 30° | At risk |
| MR-04 | Max step obstacle | 100 mm | ≈ 1 wheel diameter, typical rocker-bogie capability | Analysis + step test | 85% of stall torque at the front wheel | At risk |
| MR-05 | Static tip-over angle | ≥ 40° all directions | 30° slope + 10° for dynamics | Analysis + tilt table | 42.6° sideways, 41.4° forward | Meets |
| MR-06 | Ground clearance, chassis / drill | ≥ 150 / ≥ 100 mm | Must clear the 100 mm obstacle | CAD | 180 / 102 mm | Meets |
| MR-07 | Nominal / max speed | ≥ 0.10 / ≤ 0.35 m/s | Yutu-2 drove at ≈ 0.06 m/s; prototype must cover 100 m in < 20 min | Timed run | 0.54 m/s max at 100 rpm (0.32 at 60 rpm) | Meets |
| MR-08 | Suspension travel | Rocker ±8°, bogie −25°/+30° | Covers MR-04 with one wheel lifted | CAD sweep | No collision in range | Meets |
| MR-09 | Wheel sinkage in test sand | ≤ 30 mm | < 1/3 of wheel diameter keeps rolling resistance low | Bekker analysis + test | 30.0 mm (new wheel), 38 mm (old) | Meets |
| MR-10 | Drawbar pull on 30° slope | ≥ sin 30° × weight | Needed to climb without sliding | Slope test | Needs μ ≥ 0.68 on loose soil | At risk |
| MR-11 | Drill depth | 150 mm | User requirement; captures the reworked layer | CAD + test | 150 mm stroke below ground | Meets |
| MR-12 | Sample volume per hole | ≥ 50 cm³ | Enough for 3 lab analyses | Weighing | ≈ 74 cm³ (≈ 95 cm³ loose) | Meets |
| MR-13 | Samples stored, kept separate from mechanism | 3, inside chassis | Contamination and loss control | CAD + test | Sample box 290 cm³ inside the front bay | Meets |
| MR-14 | Drill thrust available | ≥ 40 N Earth | Penetration of compacted sand by a Ø25 mm auger | Analysis | ≈ 74 N before front wheels unload | Meets |
| MR-15 | Time per sample | ≤ 15 min | 3 samples in one test session | Test | ≈ 8 min estimated | TBD |
| MR-16 | Structural safety factor | Yield ≥ 1.5, ultimate ≥ 2.0 at 3 g | See design codes | FEA + hand calcs | Not yet run | TBD |
| MR-17 | Wheel load path | Wheel loads not carried by gearbox shaft | Gearmotor bearings are not rated for 3 g radial loads | Calc | 300 MPa shaft bending at 3 g | At risk |
| MR-18 | Dust protection | Differential and drill drives covered | Regolith is abrasive | Inspection | Diff cover + 4 slotted side panels | Meets |
| MR-19 | Operating time per charge | ≥ 2 h | One test session | Power budget + test | Battery not chosen (≈ 75 Wh needed) | TBD |
| MR-20 | Bus voltage | 12 V nominal | All motors are 12 V | Design | 3S Li-ion recommended | Meets |
| MR-21 | Operating temperature (prototype) | 0–45 °C | Outdoor tests | Datasheets | PA12-CF wheels to 80 °C, ABS parts to 80 °C | Meets |
| MR-22 | Operating temperature (reference) | −173 to +127 °C | Lunar day/night | Material selection | Aluminium + Ti wheels for flight | Reference only |
| MR-23 | Deployment from lander | Drive off a 20° ramp, mast unfolds | Standard lander egress | Procedure + test | Ramp within MR-03 | Meets |
| MR-24 | Assembly | Hand tools only, M3/M5 hex | Field repair | Assembly test | All joints M3/M5, T-nuts | Meets |
| MR-25 | Drill safety interlock | Chute moves only with auger at top | Chute sweeps under the auger | Software + test | Required in control code | At risk |
| MR-26 | Teleoperation range | ≥ 50 m line of sight | Test field size | Test | Radio not chosen | TBD |
| MR-27 | Cost of prototype | Within project budget | Student project | Bill of materials | Expense sheet to follow | TBD |


## Design codes and safety factors

Each part is checked against the code that matches its job, with Earth gravity and a 3 g bump load as the design case. Where no Indian Standard covers a space item, the ECSS or NASA standard is used.

| Element | Code used | Factor or rule |
|---|---|---|
| Aluminium frame, brackets, plates (6061, 6063, 5052) | IS 8147 (aluminium alloys in structures) | Permissible stress per IS 8147; FEA yield factor ≥ 1.5 |
| Steel parts, pins, shafts in bending and torsion | IS 800 (general steel) and the ASME shaft equation | Combined shock factors Km = 1.5, Kt = 1.0 |
| Bolted joints (M3, M5) | IS 1367 (fasteners), property class 8.8 / A2-70 | Proof load factor ≥ 1.25; preload 70% of proof |
| Ball bearings (608, 6000, 6800 series) | IS 3824 / ISO 281 | Basic rating life L10 ≥ 500 h at mission loads |
| Linear guides and lead screw | Manufacturer ratings (MGN12, Tr8×2) | Static factor ≥ 3 |
| Printed polymer parts (wheels, chutes, covers) | Material datasheet (PA12-CF, PETG, ABS) | Yield factor ≥ 2.0 (anisotropy, layer bonding) |
| Flight structure (reference mission) | ECSS-E-ST-32-10C | Yield 1.25, ultimate 2.0 on limit loads |
| Electronics and wiring | IS 694 cables, IPC-2221 track width | 50% current derating |


## Wheel design

The new wheel keeps the 103.1 mm outside diameter, so ride height and every clearance stay the same. It is 70 mm wide instead of 46 mm and has 24 straight grousers 7 mm tall. It weighs 120 g instead of 212 g. In the Bekker model it cuts sinkage in test sand by 21% and drive torque by 16%. It is now on all six wheels in ROVER_MASTER_REV00.


### What the literature says

| Source | Finding used here |
|---|---|
| Skonieczny et al., IROS 2012 | Too few grousers push soil ahead of the wheel and raise resistance. A minimum grouser count follows from wheel radius, grouser height, sinkage and slip; more grousers than that stop helping |
| Sutoh, Nagatani, Yoshida, JSME 2012 | More grousers improve slope climbing in Toyoura sand and lunar simulant; the gain is larger in lunar simulant. Taller grousers help even when there are few of them |
| Inotsume et al., J. Terramechanics 2019 | Design guidelines for rigid grousered wheels in loose soil; grousers reduce forward soil flow and raise net traction |
| Meirion-Griffith and Spenko, J. Terramechanics 2011 | Classic Bekker sinkage is inaccurate for wheels under about 50 cm diameter and loads under about 45 N, which is this rover's range |
| Lunar Sourcebook Bekker set, via arXiv 2610.30080 | Lunar soil: kc = 1.4 kN/m², kφ = 820 kN/m³, n = 1, c = 0.17 kPa |

Because of the small-wheel limitation, the Bekker numbers below are used to compare wheel options, not as absolute predictions. Absolute traction will come from the sand-bed test.


### Method

Sinkage and torque come from the Bekker pressure–sinkage law with the Wong–Reece stress distribution, solved for vertical equilibrium at 20% slip:

p = \left(\frac{k_c}{b} + k_\phi\right) z^{n}, \qquad \tau = \left(c + \sigma \tan\phi\right)\left(1 - e^{-j/K}\right)

The minimum grouser count uses the geometry of Skonieczny et al.: the wheel must not turn more than one grouser pitch before the rim reaches the soil the previous grouser cleared. With r the rim radius, h the grouser height, z the sinkage and i the slip:

N_{min} = \frac{2\pi (1 - i)}{\sqrt{(1+\hat h)^2 - (1-\hat z)^2} - \sqrt{1 - (1-\hat z)^2}}, \qquad \hat h = h/r, \; \hat z = z/r

This form gives 23, 27 and 42 grousers for the three wheels in the paper, against the paper's 24, 29 and 42, so it is used as the check.


### Inputs

| Input | Value | Source or reason |
|---|---|---|
| Front wheel load, Earth, design case | 42.6 N | 17.0 kg design mass; the drill puts most of its weight on the front wheels |
| Average wheel load, Earth | 27.8 N | 17.0 kg / 6 wheels |
| Front wheel load, Moon | 7.0 N | Earth load / 6.05 |
| Test sand | n = 1.1, kc = 0.99, kφ = 1528, c = 1.04 kPa, φ = 28°, K = 25 mm | Dry sand, Wong, Theory of Ground Vehicles |
| Lunar soil | n = 1.0, kc = 1.4, kφ = 820, c = 0.17 kPa, φ = 35°, K = 18 mm | Lunar Sourcebook |
| Slip | 20% | Same as the grouser studies |


### Options compared

| Wheel | Sinkage, Earth front (mm) | Torque, Earth front (N·m) | Sinkage, Moon front (mm) | Torque, Moon front (N·m) |
|---|---|---|---|---|
| Old: Ø103 × 46, 3 mm lugs, ABS | 38.0 | 0.71 | 12.5 | 0.071 |
| New: Ø103 × 70, rim Ø89 + 7 mm grousers | 30.0 | 0.60 | 9.8 | 0.060 |
| Ø103 × 80, rim Ø89 + 7 mm grousers | 27.5 | 0.56 | 9.0 | 0.056 |
| Ø126 × 80, rim Ø110 + 8 mm grousers | 25.3 | 0.62 | 8.3 | 0.067 |

A larger diameter lowers sinkage but raises motor torque and lifts the whole rover 11.5 mm, which would shorten the drill's reach. Going from 70 to 80 mm wide gains little and lengthens the overhang on the motor shaft (see open issues). 70 mm is the chosen width.

Grouser count: for 7 mm grousers on the 44.55 mm rim radius, N_min is 18 at 5 mm sinkage, 21 at 8 mm and 23 at 12 mm. 24 grousers meets the worst lunar case. Shorter 4 mm grousers would need 30–42.


### Chosen wheel

| Feature | Value |
|---|---|
| Outside diameter (grouser tips) | 103.1 mm, same ride height as before |
| Rim | Ø89.1 mm, 3 mm wall, 70 mm wide |
| Grousers | 24, straight, 7 mm tall, 3 mm thick, full width |
| Web | 4 mm, six Ø18 mm lightening holes |
| Hub boss | Ø28 × 8 mm, Ø6.6 mm centre bore, 5 × M3 counterbored on the existing clamp-hub pattern (14.52 mm PCD) |
| Mass | 120 g each, 720 g for six (was 1275 g) |
| Prototype material | PA12-CF (SLS, EOS PA 603-CF): stiff, tough, no layer weakness of FDM |
| Flight material | Rim and grousers in Al 7075-T73 or Ti-6Al-4V; polymers are not used in lunar vacuum and night cold |

Grouser strength check at motor stall: 2.35 N·m at 51.55 mm gives 45.6 N on one grouser. Bending at the root, with M = 45.6 × 7 = 319 N·mm and section modulus 70 × 3² / 6 = 105 mm³, is 3.0 MPa. That is about 4% of the strength of PA12-CF.


## Design calculations

Hand calculations for the main parts, at the accuracy needed to pick sizes and find weak points. The FEA checks the critical parts afterwards. Values come from ROVER_MASTER_REV00 (saved 2026-12-13, wheel support v3).

Basis

- Design mass 18.14 kg = 16.64 kg CAD (visible bodies) + 1.5 kg battery and electronics placed behind the mid axle (x = −150 mm). Centre of gravity x = 56.6 mm ahead of the mid axle.
- Earth gravity (g = 9.81 m/s²). The prototype is built and tested on Earth, which is 6 times harsher than the Moon, so every part that passes here passes on the Moon.
- 3 g vertical for bumps and drops on structural parts. Required factor of safety (FoS) on yield at 3 g: ≥ 1.5 (IS 8147 for aluminium, IS 800 for steel).
- Wheel outer radius r = 51.55 mm. Wheel centres x = +299.1 (front), −4.0 (mid), −299.3 mm (rear). Bogie pivot x = −155.4 mm, rocker pivot x ≈ −10 mm.
- Materials: 6061-T6 (yield 276 MPa), 6063-T5 extrusion (145 MPa), mild steel (207 MPa), A2-70 stainless bolts (450 MPa), class 8.8 screws (640 MPa).

### 1. Wheel loads

Per side, the three wheel loads F (front), M (mid) and R (rear) come from three conditions: they carry half the weight, the bogie balances about its pivot, and the moments balance about the centre of gravity.

F + M + R = \tfrac{W}{2}, \qquad M\,(x_m - x_b) = R\,(x_b - x_r), \qquad F x_f + M x_m + R x_r = \tfrac{W}{2}\,x_{cg}

| Wheel | Load at 1 g (N) | Load at 3 g (N) |
|---|---|---|
| Front | 41.5 | 124.5 |
| Mid | 23.1 | 69.3 |
| Rear | 24.3 | 72.9 |

The front wheels carry the most because the drill sits over the front axle. All later checks use the front wheel.


### 2. Wheel motors

Torque per wheel on a slope of angle θ with rolling resistance coefficient C_rr, shared by six driven wheels:

T = \frac{W(\sin\theta + C_{rr}\cos\theta)}{6}\, r

For a 100 mm step, which is about twice the wheel radius, the front wheel has to lift its own load with the grousers gripping the step face, so the torque is T ≈ F·r.

| Case | Torque (N·m) | 100 rpm motor (rated 0.637, stall 2.35) | 60 rpm motor (rated ≈ 1.0, stall ≈ 3.9) |
|---|---|---|---|
| Flat, C_rr 0.10 | 0.15 | 24% of rated | 15% of rated |
| 30° slope, C_rr 0.10 | 0.90 | 141% of rated | 90% of rated |
| 30° slope, C_rr 0.20 (loose soil) | 1.03 | 162% of rated | 103% of rated |
| 100 mm step | 2.14 | 91% of stall | 55% of stall |

Decision: use the 60 rpm version of the same 37 mm, 12 V gearmotor. It climbs 30° at about its rated torque and keeps a 45% margin to stall on the step. With the 100 rpm motor the step needs 91% of stall, which is not a dependable margin. The 60 rpm motor fits without CAD changes. Top speed is 0.32 m/s, against 0.54 m/s with the 100 rpm motor.


### 3. Wheel axle, bearings and hub

Each wheel turns on two 61805 bearings (25 × 37 × 7 mm, C = 4.36 kN, C₀ = 2.6 kN) on a fixed Ø25/Ø22 aluminium tube that is part of the bracket. The bearings sit 20 mm apart. The tread centre is 23.5 mm outboard of the outer bearing and 43.5 mm outboard of the inner one. The gearmotor shaft only carries torque.

R_{outer} = W_w\,\frac{43.5}{20}, \qquad R_{inner} = W_w\,\frac{23.5}{20}, \qquad \sigma = \frac{M}{Z}, \; Z_{tube} = \frac{\pi (D^4 - d^4)}{32 D}

| Item | Value | Result |
|---|---|---|
| Bearing loads, 1 g | outer 90 N, inner 49 N |  |
| Bearing loads, 3 g | outer 271 N, inner 146 N | Static safety s₀ = C₀/P = 9.6 |
| Bearing life L10 = (C/P)³, ISO 281 / IS 3824 | 1.1 × 10⁵ million revolutions | Far beyond the mission. The real limit is dust, so shielded (ZZ) bearings are used |
| Axle tube at 3 g | M = 2.93 N·m, Z = 614 mm³, σ = 4.8 MPa | FoS 58 |
| Bracket face plate, 6 mm × ≈ 40 mm, at 3 g | M = 6.45 N·m, Z = 240 mm³, σ = 26.9 MPa | FoS 10 (the old 1.5 mm steel bend reached ≈ 413 MPa) |
| Hub screws, 3 × M2.5 on r = 8.25 mm, 60 rpm stall torque 3.9 N·m | 158 N per screw, τ = 46 MPa | FoS 8.3 on class 8.8 (IS 1367) |

This closes the shaft-overload issue listed under Open issues (MR-17).


### 4. Rocker-bogie suspension

The rocker and bogie are treated as cantilevers from their pivots, loaded by the wheel loads at 3 g. Section: 40 × 40 aluminium extrusion, I ≈ 7.0 cm⁴, Z ≈ 3,500 mm³. This is a typical supplier value for a light 4040 profile and should be confirmed against the profile actually bought.

| Part | Load and lever | Stress | FoS |
|---|---|---|---|
| Rocker, at the pivot | 124.5 N × 309 mm = 38.5 N·m | 11.0 MPa | 13 |
| Bogie, at the pivot | 69.3 N × 151 mm = 10.5 N·m | 3.0 MPa | 48 |
| Bogie pivot, Ø6 shoulder screw ISO 7379, single shear | 142 N | 5.0 MPa | 54 |
| Rocker pivot pipe, Ø19.05 × 1.6 mm steel, 45 mm overhang (assumed wall) | 267 N, 12.0 N·m | 34 MPa | 6.1 |

The suspension has large margins. The pipe is the least-margin part, and its wall thickness should be measured.


### 5. Chassis frame

The frame is 2020 aluminium extrusion (6063-T5, Z ≈ 690 mm³ per bar). Two load cases at 3 g are checked, with conservative assumptions: each bar works alone, and the top and bottom bars are not counted as one deep beam.

| Case | Moment | Stress per bar | FoS |
|---|---|---|---|
| Drill (3.41 kg) cantilevered 304 mm ahead of the pivot, shared by 4 side bars | 30.5 N·m total, 7.6 N·m per bar | 11.1 MPa | 13 |
| Body, covers and battery (7.84 kg) on 4 side bars, 450 mm span | 6.5 N·m per bar | 9.4 MPa | 15 |

The frame is stiffness-driven, not strength-driven. The FEA should check deflection at the drill mount.


### 6. Drill-sampler

| Item | Calculation | Result |
|---|---|---|
| Auger power | P = Tω = 0.5 N·m × 31.4 rad/s (300 rpm) | 15.7 W (the 37 mm 300 rpm motor is enough) |
| Auger shaft, Ø10 stainless, at motor stall 1.0 N·m | τ = 16T/(πd³) | 5.1 MPa, no risk |
| Thrust limit | front wheels lift at about 74 N on Earth and 12 N on the Moon | Thrust limited in software |
| Lead screw torque, Tr8 × 2, at 74 N | T = F·(d_m/2)·tan(λ + φ), λ = 5.2°, φ = 11.3° | 0.077 N·m against 0.28 N·m stepper holding torque. Self-locking because λ < φ |
| Lead screw buckling, Ø5.5 root, 600 mm, pinned ends | P_cr = π²EI/L² | 238 N, FoS 3.2 on the 74 N thrust |
| Mast fold hinge pins, 2 × Ø8, at 3 g | 50 N each | τ = 1.0 MPa |
| Fold motors | peak gravity torque 6.5 N·m, drilling reaction 3.9 N·m | Each motor ≥ 6.5 N·m rated (worm-gear type, self-locking) |


### 7. Power and battery

All motor and driver losses are lumped into one drive efficiency of 40%. One sortie is 30 minutes of driving (20% of it on slopes), three holes of 7 minutes each, two mast folds, and 1 hour of electronics.

| Load | Power | Energy per sortie |
|---|---|---|
| Driving, flat (0.32 m/s) | 14 W |  |
| Driving, 30° slope | 85 W |  |
| Driving, average (80/20) | 28 W | 14.0 Wh |
| Drilling (auger + stepper + servo) | 42 W | 14.7 Wh |
| Electronics (computer, controllers, sensors) | 10 W | 10.0 Wh |
| Mast fold (2 × 12 W, 30 s total) | 24 W | 0.2 Wh |
| Total |  | 39 Wh, 51 Wh with 30% margin |

Battery: 3S Li-ion, 11.1 V, 5 Ah (55 Wh), for example a 3S2P 18650 pack (≈ 0.3 kg). Peak current while climbing is about 8.5 A, well within a 2C rating. The 12 V motors run directly from the pack. A 5 V buck converter supplies the electronics. The 1.5 kg allowance for battery and electronics therefore has margin.


### Summary

Every part passes at 3 g with FoS ≥ 3, so no redesign is needed. The one design change is the 60 rpm wheel motor. Parts sent to FEA: the motor-axle bracket, rocker, chassis frame at the drill mount, and the rocker pivot pipe.


## Open issues and next steps

The most important finding is that each wheel hangs on its gearmotor's 6 mm output shaft. At a 3 g bump that shaft sees about 300 MPa in bending, and the gearbox bearing is not rated for it.

| Case | Arm from gearbox face to wheel centre | Load | Bending moment | Shaft stress (Ø6 mm) |
|---|---|---|---|---|
| Old wheel, 1 g | 42.3 mm | 38.8 N | 1.64 N·m | 77 MPa |
| New wheel, 1 g | 54.8 mm | 38.8 N | 2.13 N·m | 100 MPa |
| New wheel, 3 g bump | 54.8 mm | 116 N | 6.37 N·m | 300 MPa |

Stress uses σ = 32M / (πd³). The fix is to carry the wheel on two 6800 bearings (10 × 19 × 5 mm) on a fixed Ø10 mm stub axle bolted to the motor bracket. The motor then only drives the wheel through the clamp hub. This is the next CAD change.

Next analytical calculation packages, in order:

- Wheel axle, bearings and motor bracket (fixes MR-17), with shaft sizing and IS 3824 bearing life.
- Drive train: torque, speed, current and the 60 rpm motor decision (MR-03, MR-04).
- Rocker-bogie geometry and static load distribution, including the differential bevel gears (Lewis bending and AGMA contact stress).
- Frame members, joints and bolts per IS 8147 and IS 1367.
- Drill: feed thrust, lead screw buckling and efficiency, auger torque and power, MGN12 loads, chute servo torque.
- Power and energy budget, battery selection (MR-19), and wiring.
- FEA load cases on every structural part, then MATLAB/Simscape terrain runs, Gazebo, then the cost sheet and assembly procedures.

## References

- Skonieczny, Moreland, Wettergreen, "A Grouser Spacing Equation for Determining Appropriate Geometry of Planetary Rover Wheels", IROS 2012. PDF
- Sutoh, Nagatani, Yoshida, "Traveling performance evaluation of wheeled rover climbing various soil slopes", JSME Robomec 2012. Link
- Inotsume, Moreland, Skonieczny, Wettergreen, "Parametric Study and Design Guidelines for Rigid Wheels for Planetary Rovers", J. Terramechanics 85 (2019) 39–57. Link
- Meirion-Griffith, Spenko, "A modified pressure–sinkage model for small, rigid wheels on deformable terrains", J. Terramechanics 2011. Link
- Lunar Sourcebook Bekker parameters, as quoted in arXiv 2610.30080. PDF
- Wong, J.Y., Theory of Ground Vehicles, 4th ed., Wiley, 2008 (dry sand parameters; Wong–Reece stress distribution). Not opened here: values from the textbook table.
