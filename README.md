# LUNAR REGOLITH ROVER(FINAL YEAR PROJECT)



> Full design notes, physics tuning table and roadmap are in **[PLAN.md](PLAN.md)**.

### Lunar regolith sampling rover (G-10): CAD, simulation and report materials

**Writing the report? Start at [`docs/REPORT_MATERIALS.md`](docs/REPORT_MATERIALS.md)**: it maps every report chapter to the files in this repository.

| Folder | What it is |
|---|---|
| [`cad/step/`](cad/step) | Full Fusion assembly `ROVER_MASTER_REV00` as STEP: as built (103 mm wheels) and improved (206 mm wheels) |
| [`cad_model/`](cad_model) | Simulation model exported from Fusion: URDF with CAD masses and inertias, meshes coloured by material, parts list, Gazebo and Simscape files |
| [`mujoco_sim/`](mujoco_sim) | MuJoCo lunar test campaign (obstacles, 30° slopes, crater traverse, drilling), design study, and **driving with an Xbox controller** (`python drive.py`) on Windows or Linux |
| [`docs/simulation/`](docs/simulation) | Simulation results for both designs: reports, figures, snapshots, summaries and raw time series |
| [`docs/requirements/`](docs/requirements) | Mission requirements MR-01…MR-27 and their status against the simulation |
| [`docs/DESIGN_CHANGES.md`](docs/DESIGN_CHANGES.md) | Every change made to the CAD and the simulation, and why |
| [`docs/analysis/`](docs/analysis), [`docs/fea/`](docs/fea) | Design calculations, drill-sampler design, motor check; FEA load cases, setup and guide |
| [`docs/project/`](docs/project), [`docs/drawings/`](docs/drawings), [`docs/diagrams/`](docs/diagrams), [`docs/images/`](docs/images) | Seminar report, presentation, literature review, drawings, diagrams, renders |

## License
MIT — see [LICENSE](LICENSE).
