# LUNAR REGOLITH ROVER (FINAL YEAR PROJECT)

### Lunar regolith sampling rover (G-10): CAD, simulation and report materials

**Writing the report? Start at [`docs/REPORT_MATERIALS.md`](docs/REPORT_MATERIALS.md)**: it maps every report chapter to the files in this repository.

**Current design: REV01** — Fusion `ROVER_MASTER_REV01_FINAL`, 16 links, 15 joints, 22.883 kg, 206.3 mm PETG wheels, articulated 4-DOF drill sampler, Rhino IG32 30 rpm drive motors. What changed from REV00 is summarised in [`cad_model/CHANGES_REV00_to_REV01.md`](cad_model/CHANGES_REV00_to_REV01.md); the REV00 CAD export and its simulation campaigns are kept as archive in `cad/step/`, `docs/simulation/` and `docs/DESIGN_CHANGES.md`.

| Folder | What it is |
|---|---|
| [`cad/step/`](cad/step) | Full Fusion assembly STEP: current `ROVER_MASTER_REV01_FINAL.step`, plus archived REV00 as-built/improved and early wheel STEP files |
| [`cad_model/`](cad_model) | Current REV01 simulation model exported from Fusion: `lunar_rover_rev01.urdf` (16 links, 15 joints, 22.883 kg), one binary STL per link, mass/joint/solid traceability CSVs, validation report, Gazebo and Simscape files |
| [`mujoco_sim/`](mujoco_sim) | REV01 MuJoCo lunar test campaign (obstacles, 30° slopes, crater traverse, drilling), launcher, self-check, and **driving with an Xbox controller** (`python drive.py`) on Windows or Linux |
| [`docs/simulation/`](docs/simulation) | Archived REV00 simulation results: reports, figures, snapshots, summaries and raw time series |
| [`docs/requirements/`](docs/requirements) | Mission requirements MR-01–MR-27 and the archived REV00 status against the simulation |
| [`docs/DESIGN_CHANGES.md`](docs/DESIGN_CHANGES.md) | Historical REV00 change log and design study (REV01 changes: [`cad_model/CHANGES_REV00_to_REV01.md`](cad_model/CHANGES_REV00_to_REV01.md)) |
| [`docs/analysis/`](docs/analysis), [`docs/fea/`](docs/fea) | Design calculations, drill-sampler design, motor check; FEA load cases, setup and guide |
| [`docs/project/`](docs/project), [`docs/drawings/`](docs/drawings), [`docs/diagrams/`](docs/diagrams), [`docs/images/`](docs/images) | Seminar report, presentation, literature review, drawings, diagrams, renders |

The early ROS 2/Gazebo Classic placeholder package (`urdf/`, `launch/`, `config/`, `worlds/`, `scripts/`, `package.xml`, `CMakeLists.txt`) and the planning document [`PLAN.md`](PLAN.md) predate the CAD exports and are kept as historical files; the models generated from the Fusion assemblies are in `cad_model/`, and the MuJoCo simulation is in `mujoco_sim/`.

## License
MIT — see [LICENSE](LICENSE).
