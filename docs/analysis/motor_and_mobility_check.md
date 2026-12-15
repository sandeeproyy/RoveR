> **Historical REV00 analysis (13 Dec 2026).** This note evaluates the REV00 rover with 37 mm 60 rpm wheel motors and is kept for the design history. REV01 uses six final 177 g gearmotors with selected IG32-class 30 rpm ratings (6.865 N*m rated effort, 0.324 m/s) and a 21.355633 kg visible CAD mass including the 1.500 kg battery and 0.500 kg electronics box; current values and assumptions are in `cad_model/README.md`, `cad_model/link_mass_properties.csv` and `mujoco_sim/config.py`.

# Motor and mobility check

Updated 2026-12-13 for `ROVER_MASTER_REV00` with chassis v39 and the **drill-sampler v2**.

Wheel motor: 37 mm gearmotor, 12 V, 100 rpm, rated 0.637 N·m, stall 2.35 N·m; wheel radius 51.55 mm.

Masses: **current model 15.52 kg** = rover 11.82 kg + drill-sampler 3.71 kg. Drill CoG at x = 287 mm, z = 498 mm (over the front axle). Rover CoG (72, -2, 257) mm. **Design case 17.0 kg** adds 1.5 kg for battery and electronics.

| Check | Current 15.5 kg | Design 17.0 kg | Verdict |
|---|---|---|---|
| 30° slope, rolling resistance 0.10 | 0.77 N·m/wheel (120% rated, 33% stall) | 0.84 N·m (132%, 36%) | Short climbs only |
| 30° slope, rolling resistance 0.20 | 0.88 N·m (138% rated, 37% stall) | 0.97 N·m (152%, 41%) | Short climbs only |
| 100 mm step, front wheel | 2.01 N·m (85% stall) | — | **Critical**: little margin |
| Static tip-over angle (sideways / forward) | 41° / 41° | — | OK for 30° slopes |

Static wheel loads (Earth): front 38.9 N, mid 17.0 N, rear 20.3 N per wheel. The drill puts almost all of its weight on the front wheels.

## What to do
1. **Battery behind the mid axle** (1.5 kg at x ≈ −150 mm takes about 3 N off each front wheel and is the cheapest fix).
2. **Wheel motors: change to the 60 rpm version** of the same 37 mm motor (≈ 1.0 N·m rated, ≈ 3.9 N·m stall). Same body and shaft, no CAD change. This gives margin on the step and makes 30° climbs continuous. Top speed drops to 0.32 m/s.
3. If the drill must get lighter: MGN9 rails instead of MGN12 (−0.4 kg), pocketed carriage (−0.15 kg).

## Decision (2026-12-13)
**Wheel motors: 60 rpm version** of the 37 mm 12 V gearmotor (rated about 1.0 N·m, stall about 3.9 N·m, 0.32 m/s). Design mass 18.1 kg: 30° slope 0.90–1.03 N·m (90–103% of rated), 100 mm step 2.14 N·m (55% of stall). Confirm the rated and stall torque on the seller's datasheet. Details in `design_calcs.py` and in the report doc.
