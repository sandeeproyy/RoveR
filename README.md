# LUNAR REGOLITH ROVER (FINAL YEAR PROJECT)

### Lunar regolith sampling rover (G-10): CAD, multibody simulation and report materials

This repository holds the complete engineering record of the Group G-10 lunar regolith sampling rover: the final Fusion assembly, the REV01 rigid-body model, the MuJoCo lunar test campaign, and the documents used to write the final report. **Writing the report? Start at [`docs/REPORT_MATERIALS.md`](docs/REPORT_MATERIALS.md)** — it maps every report chapter to the files here.

## Current design: REV01 final

The current model is built from the final Fusion archive `Rover_Final.f3z` and its STEP export `ROVER_final.step` (82 top-level components, 179 visible solids), reconciled against the authoritative parts list `parts-list-final-report.csv`.

| Quantity | Value |
|---|---|
| Links / joints | 16 links, 15 joints (13 independently actuated, 2 mimic) |
| Total mass | **21.355633 kg** (visible 179-solid parts-list roll-up) |
| Centre of gravity | Ground frame **(46.33, −0.09, 280.07) mm**; CAD frame (46.33, −0.09, 228.45) mm |
| Deployed envelope (L × W × H) | **804.6 × 543.0 × 823.3 mm** |
| Stowed envelope (L × W × H) | 887.1 × 543.0 × 463.5 mm (mast −90°, chute parked) |
| Wheels | 6 × Ø 206.3 mm over 24 grousers, 70 mm tread, 0.626564 kg each |
| Wheelbase / track | 598.4 mm / 473.0 mm |
| Drill sampler | 4 articulated links, **3.412103 kg**: mast fold, 526 mm feed, auger spin, chute tilt |
| Drive | Six 177 g gearmotors; URDF keeps selected IG32-class ratings 6.865 N·m and 30 rpm (0.324 m/s) |

> **Mass basis:** the parts-list Chassis row is 5,999.551 g, but 152.105 g of that is a hidden Fusion-only legacy `pipe` + `626-ZZ` pair with no geometry in the exported STEP. The simulation uses the **179 visible solids = 21.355633 kg**; including the hidden pair would give 21.507737 kg. The model convention matches the earlier package.

What changed from REV00 — and from the preceding 197-solid REV01 export — is documented in [`cad_model/CHANGES_REV00_to_REV01.md`](cad_model/CHANGES_REV00_to_REV01.md). The REV00 CAD export and its simulation campaigns remain archived in `cad/step/`, `docs/simulation/` and `docs/DESIGN_CHANGES.md`.

## Repository layout

| Folder | What it is |
|---|---|
| [`cad/step/`](cad/step) | Full Fusion assembly STEP: current final `ROVER_final.step`, preceding `ROVER_MASTER_REV01_FINAL.step`, plus archived REV00 as-built/improved and early wheel STEP files |
| [`cad_model/`](cad_model) | Current REV01 simulation model exported from Fusion: `lunar_rover_rev01.urdf` (16 links, 15 joints, 21.356 kg), one binary STL per link, mass/joint/solid traceability CSVs, the 9-sheet component mass workbook, 102/102 validation report, Gazebo and Simscape files |
| [`mujoco_sim/`](mujoco_sim) | REV01 MuJoCo lunar test campaign (obstacles, slopes, crater traverse, drilling), launcher, self-check, and **driving with an Xbox controller** (`python drive.py`) on Windows or Linux |
| [`docs/simulation/`](docs/simulation) | Archived REV00 simulation results: reports, figures, snapshots, summaries and raw time series |
| [`docs/requirements/`](docs/requirements) | Mission requirements MR-01–MR-27 and the archived REV00 status against the simulation |
| [`docs/DESIGN_CHANGES.md`](docs/DESIGN_CHANGES.md) | Historical REV00 change log and design study (REV01 changes: [`cad_model/CHANGES_REV00_to_REV01.md`](cad_model/CHANGES_REV00_to_REV01.md)) |
| [`docs/analysis/`](docs/analysis), [`docs/fea/`](docs/fea) | Design calculations, drill-sampler design, motor check; FEA load cases, setup and guide |
| [`docs/project/`](docs/project), [`docs/drawings/`](docs/drawings), [`docs/diagrams/`](docs/diagrams), [`docs/images/`](docs/images) | Seminar report, presentation, literature review, drawings, diagrams, renders |

## Simulation quick start

```bash
cd mujoco_sim
pip install -r requirements.txt
python launcher.py                  # point-and-click window: drive, self-check, campaign, report
python selfcheck.py                 # must end with "ALL CHECKS PASSED"
python run_tests.py --quick         # reduced campaign, a few minutes, 0.30 m/s
python drive.py                     # drive it yourself (Xbox controller or keyboard)
```

On Windows, double-click `mujoco_sim/Launch Lunar Rover.bat` to open the launcher without a terminal.

`selfcheck.py` verifies that `base_link` is genuinely free-floating, all 16 URDF masses and inertias survive into MuJoCo, the two differential mimic constraints are active, visuals are separate from colliders, rover self-collision is off, and the rover settles on all six wheels with the hand-calculated loads.

## Current results at a glance

Full campaign at **0.30 m/s** (software cap 0.32 m/s, MR-07 limit 0.35 m/s), μ = 0.60 regolith, lunar gravity. Regenerate with `cd mujoco_sim && python run_tests.py --speed 0.30`; the report is written to `mujoco_sim/results/report.html` and `report.md`.

- **Model validation:** **102/102** independent checks pass (`cad_model/validation_report.md`); total mass, CoG, inertias, meshes, joints and the parts-list reconciliation all agree with the STEP.
- **Obstacles:** 100 mm step and one-side 100 mm block cleared; 120 mm is above the 103 mm wheel radius and stops the rover.
- **Slopes:** 25° up, 30° down and 35° across succeed; **30° up fails by sliding** (slip ≈ 1.4) at μ = 0.6, consistent with the archived REV00 finding that the rover needs μ ≈ 0.70 for a 30° climb. The result is reported honestly rather than tuned.
- **Traverse:** all six mare/highland crater runs (three seeds each) reached the goal.
- **Drilling:** the 10 N feed-thrust limit is stable on level ground and up to 15° in every direction, and up to 20° facing up or down the slope; across the slope it falls to 8.3 N at 20°, 5.3 N at 25° and 1.8 N at 30°. Operating limit: ≤ 15° for full thrust.

Full plots, tables and time series are regenerated into `mujoco_sim/results/` (`report.html`, `report.md`, `figures/`, per-campaign CSVs). The 0.30 m/s campaign is archived in [`docs/simulation/rev01_0p30/`](docs/simulation/rev01_0p30/); the REV00 campaign remains under `docs/simulation/`.

## Provenance and caveats

- **Authoritative inputs:** `Rover_Final.f3z`, `ROVER_final.step`, and `parts-list-final-report.csv`. The final STEP is archived at `cad/step/ROVER_final.step`.
- **Inertias** are computed from the STEP solids with OCP `BRepGProp` and parallel-axis shifted to each link CoM; the tessellation is used only for the visual meshes.
- **Materials and masses** come from the final parts list. Equivalent densities are used for the battery, electronics box and gearmotors; per-solid material, density and BOM row are in `cad_model/solid_to_link.csv`.
- **Known caveat — mirrored bogie link:** the final parts list assigns the unmirrored `bogie-link` to 6063-T5 2020-extrusion equivalent density (64.991 g) and the mirrored `bogie-link(Mirror)` to Steel (263.237 g). The model preserves this asymmetry; confirm whether the mirrored part should be aluminium and re-export if it changes.
- **Drive ratings:** the final motor mass is 177 g. The URDF retains the selected IG32-class ratings (6.865 N·m, 30 rpm); replace them if the final motor datasheet differs.
- The early ROS 2/Gazebo Classic placeholder package (`urdf/`, `launch/`, `config/`, `worlds/`, `scripts/`, `package.xml`, `CMakeLists.txt`) and the planning document [`PLAN.md`](PLAN.md) predate the CAD exports and are kept as historical files.

## License

MIT — see [LICENSE](LICENSE).
