> **Archived REV00 analysis (14 Dec 2026).** This page evaluates the REV00 design (`ROVER_MASTER_REV00`) using the archived simulation results in `docs/simulation/`. The current design is REV01 final (`Rover_Final.f3z` / `ROVER_final.step`, 21.355633 kg visible mass, 206.3 mm wheels, 10 N feed limit, final 177 g gearmotors with selected IG32-class 30 rpm ratings); see `cad_model/README.md`, `cad_model/CHANGES_REV00_to_REV01.md` and run `mujoco_sim/selfcheck.py` or `run_tests.py` for REV01.

# Mission requirements vs. simulation results (14 Dec 2026)

This table updates the status column of `mission_requirements_and_wheel_design.md` (13 Dec) using the MuJoCo lunar simulation. The model is built from the Fusion master `ROVER_MASTER_REV00`.

- **As built:** the CAD exactly, plus 1.5 kg battery and 0.5 kg electronics. 18.61 kg, CoG (54.1, −1.6, 254.8) mm.
- **Improved:** 206 mm wheels and a 10 N drill feed-thrust limit. 21.17 kg, CoG (47.4, −1.4, 281.7) mm.

Evidence is in `docs/simulation/as_built/report.md`, `docs/simulation/improved/report.md` and `docs/simulation/design_study/summary.csv`.

The simulation uses lunar gravity (1.62 m/s²) and rigid ground with friction 0.6 (loose case 0.45, rock 0.8). It does not model soil sinkage or soil shear, so MR-09 and the soil side of MR-10 still need the Bekker analysis and physical tests.

| ID | Requirement | As built (sim) | Improved (sim) | Status |
|---|---|---|---|---|
| MR-01 | Mass ≤ 18 kg ready to drive | 16.61 kg CAD + 2.0 kg (assumed battery and electronics) = **18.61 kg** | 21.17 kg (wheels scaled ×4 in mass; a redesigned 206 mm wheel of 300–400 g gives ≈ 19.5 kg) | **At risk**: over by 0.6 kg (as built) / 1.5–3 kg (improved) |
| MR-03 | Drive up and down 30° | Up: slides back. Down: slides (cannot hold speed). 25° is fine. | Same: limited by soil friction, not motors (peak torque 37 % of stall) | **Not met on μ 0.6**; met if the soil gives μ ≥ 0.70 (design study S2) |
| MR-03 (cross) | Drive across 30° | Drives across without tipping, but slides 0.56 m downhill in 2.5 m and an uphill wheel briefly unloads | Same, 0.35 m downhill drift | At risk (soil friction) |
| MR-04 | 100 mm step obstacle | Stuck at 60 mm. Highest cleared step and one-side block: **50 mm** | **Clears 100 mm** step and one-side block, also on loose soil (μ 0.45) | **Met by the improved design only** |
| MR-05 | Static tip-over ≥ 40° | Side 42.9°, forward 43.9°, back 54.2° | Side 40.0°, forward 41.8°, back 50.9° | Met (improved: no margin; widen the track by about 40 mm for margin) |
| MR-06 | Clearance chassis / drill ≥ 150 / 100 mm | 180 / 102 mm | 231 / 153 mm | Met |
| MR-07 | Speed ≥ 0.10, ≤ 0.35 m/s | Tests at 0.15 m/s; top speed 0.32 m/s | Motors could reach 0.65 m/s: software cap set to 0.32 m/s (`MAX_DRIVE_SPEED`) | Met (improved: with the speed cap) |
| MR-08 | Rocker ±8°, bogie −25°/+30° | Used as joint limits; differential mirrors the rockers to 0.003° | Same | Met |
| MR-10 | Drawbar pull on 30° | Needs traction coefficient ≥ 0.70 (sim) vs ≥ 0.68 (hand calculation) | Same | At risk: depends on the soil, needs a slope test |
| MR-14 | Drill thrust ≥ 40 N (Earth) | On the Moon a wheel lifts at 14.4 N (rover weighs 30 N there). 74 N is impossible. | Thrust limited to 10 N: safe on 0–15° (lowest safe 11.6 N) | **Re-state for the Moon:** ≤ 10 N feed thrust, slopes ≤ 15° |
| — | Crater traverse, mare + highland | 5 of 6 reached the goal (highland seed 3 stuck) | 6 of 6 reached the goal | Improved better |
| — | Energy per metre on crater terrain | 49–66 mWh/m | 60–69 mWh/m (heavier wheels) | Input to the MR-19 battery sizing |

Not covered by the simulation: MR-02, MR-09, MR-11–13, MR-15–27 (CAD, structural, power, thermal and operations items). The FEA will cover MR-16 and MR-17.

## What changes to make (from the design study)
1. Wheels of 206 mm diameter, the only change that meets MR-04. 155 mm wheels reach 80 mm. Speed (0.08 m/s) and +5 kg of ballast change nothing.
2. Limit the drill feed thrust to 10 N on the Moon, and drill only on slopes of 15° or less.
3. Cap the drive speed at 0.32 m/s in software, or use a 30 rpm gearmotor if one with enough gearbox torque is available.
4. MR-03 / MR-10: the rover's motors are not the limit, the soil is. Either qualify the requirement ("30° on firm regolith, μ ≥ 0.7; 25° on loose regolith") or verify grouser traction in a soil-bin test.
5. MR-01: redesign the 206 mm wheel's spokes to bring it down to 300–400 g. Add the real battery and electronics to the CAD.
