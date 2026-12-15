# Report materials: where everything is

To have another AI write the report, use [`REPORT_GENERATION_PROMPT.md`](REPORT_GENERATION_PROMPT.md) (written for the REV00 state; the current final REV01 values are in `cad_model/README.md` and `cad_model/CHANGES_REV00_to_REV01.md`).

This is an index for writing the final project report ("Design, development and experimental investigation of a lunar regolith sampling rover", Group G-10). It follows the chapters planned in the first progress report. The FEA results of the CAD parts are not in this repository yet; they are added separately.

## 1. Introduction, literature review, problem definition, objectives
| What | File |
|---|---|
| First progress (seminar) report | `docs/project/1st_seminar_report_G10.pdf` |
| Project presentation | `docs/project/G10_project_presentation.pdf` (+ `.pptx`) |
| Literature review table | `docs/project/literature_review.xlsx` |
| References (third-party papers not stored here) | `docs/references.md` |

## 2. Mission and design requirements
| What | File |
|---|---|
| Mission statement, 27 requirements (MR-01–MR-27), design codes, wheel design study, hand calculations | `docs/requirements/mission_requirements_and_wheel_design.md` (+ `.docx`) |
| Requirements checked against the archived REV00 simulation | `docs/requirements/requirements_vs_simulation.md` |
| System requirement / architecture diagrams | `docs/diagrams/system_requirements_1.png`, `system_requirements_2.png`, `mermaid_workflow.png`, `diagram_2026-09-30_*.png` |

## 3. Mechanical design (CAD)
| What | File |
|---|---|
| Full assembly STEP, current final (82 top-level components, 179 visible solids) | `cad/step/ROVER_final.step` |
| Full assembly STEP, preceding REV01 export (94 components, 197 solids) | `cad/step/ROVER_MASTER_REV01_FINAL.step` |
| Full assembly STEP, archived REV00 (103 mm wheels; improved 206 mm wheels) | `cad/step/ROVER_MASTER_REV00_as_built.step`, `cad/step/ROVER_MASTER_REV00_improved_206mm_wheels.step` |
| REV01 model overview, links, joints, conventions and assumptions | `cad_model/README.md` |
| REV01 model summary | `cad_model/lunar_rover_rev01.urdf` (16 links, 15 joints, 21.355633 kg; meshes in `cad_model/meshes/`) |
| REV01 changes from REV00 and the fixed URDF mesh-origin bug | `cad_model/CHANGES_REV00_to_REV01.md` |
| REV01 traceability: all 179 visible STEP solids → links, material, mass, CoG | `cad_model/solid_to_link.csv` |
| REV01 mass, CoG, inertia, joint origins and joint table | `cad_model/link_mass_properties.csv`, `cad_model/joint_table.csv` |
| REV01 independent validation (102/102 checks passed) | `cad_model/validation_report.md` |
| Fusion renders, colour by material (REV00 era) | `docs/images/fusion_as_built_iso.png`, `fusion_as_built_side.png`, `fusion_improved_*.png` |
| Drawings | `docs/drawings/chassis_drawing.pdf`, `docs/drawings/suspension_dimensions.pdf` |
| Mechanism diagrams | `docs/diagrams/differential_diagram.png`, `differential_pivot.png`, `rocker_bogie_inside.png`, `exploded_mechanical.png`, `body_axial_clamp*.png` |
| Early design renders and animations | `docs/images/early_design/`, `docs/media/*.avi`, `cad/step/wheel_early_design.STEP` |
| Drill sampler design | `docs/analysis/drill_sampler_design.md` |

## 4. Analytical calculations
| What | File |
|---|---|
| Wheel loads, motor torque, axle and bearings, hub screws, suspension, frame | `docs/analysis/design_calcs.py` → `docs/analysis/design_calcs_output.txt`; also chapter "Design calculations" in the requirements doc |
| Motor and mobility check | `docs/analysis/motor_and_mobility_check.md` |
| Static wheel loads from the REV01 model (statics) | `mujoco_sim/rover_model.py` → `hand_wheel_loads()` (front 7.8 N, mid 4.45 N, rear 5.05 N per side on the Moon, total 34.6 N) |

## 5. FEA
| What | File |
|---|---|
| Load cases, setup, materials | `docs/fea/FEA_load_cases.md`, `docs/fea/FEA_setup.md`, `docs/fea/materials_by_part.csv` |
| Step-by-step Fusion FEA procedure per part | `docs/fea/FEA_in_Fusion_step_by_step_guide.md` |
| Results | *to be added by the team* |

## 6. Multibody simulation in a lunar environment (MuJoCo)
| What | File |
|---|---|
| How the REV01 model is built from the CAD, how to run it | `mujoco_sim/README.md`, `cad_model/README.md`, `cad_model/CHANGES_REV00_to_REV01.md` |
| Model check for REV01 (run it locally) | `cd mujoco_sim && python selfcheck.py` (checks mass, free base_link, mimics, wheel loads vs hand calculation, differential, terrain) |
| Model check output, archived REV00 run | `docs/simulation/selfcheck_output.txt` |
| Test campaigns, REV01 (current) | `cd mujoco_sim && python launcher.py` (point-and-click) or `python run_tests.py --speed 0.30` → `mujoco_sim/results/` (report, figures, CSVs; not committed) |
| Archived REV01 full campaign at 0.30 m/s (16 Dec 2026) | `docs/simulation/rev01_0p30/report.html`, `report.md`, `figures/`, `run_config.json`, `*/summary.json` |
| Test campaigns, archived REV00 as built / improved | `docs/simulation/as_built/report.md`, `docs/simulation/improved/report.md` (figures, snapshots, `*/summary.json`) |
| Archived REV00 design study: speed, mass, wheel size, soil traction | `docs/simulation/design_study/summary.csv` (scripts: legacy `mujoco_sim/design_study.py`) |
| Archived REV00 raw time series (50 Hz; wheel speed, torque, load, pose, energy) | `docs/simulation/data/as_built_timeseries.tar.xz`, `improved_timeseries.tar.xz` |
| Simulation renders (REV00-era material colours) and the test track | `docs/images/mujoco_*.png` |
| REV01 Simscape Multibody / Gazebo versions of the model | `cad_model/simscape/import_lunar_rover_rev01.m`, `cad_model/gazebo/lunar_rover_rev01/`, `cad_model/gazebo/test_world.sdf` |

## 7. Design changes and conclusions
| What | File |
|---|---|
| Historical REV00 change log: CAD export, Fusion changes, design study, improved design | `docs/DESIGN_CHANGES.md` |
| REV01 design changes from REV00 (CAD, URDF, meshes, joints, validation) | `cad_model/CHANGES_REV00_to_REV01.md`, `cad_model/README.md` |

## 8. Still to do (not in the repository)
- FEA results for each part (team).
- Fabrication, instrumentation and experimental results (progress report, sections 8.6 and 9).
- Confirm the printed REV01 wheel mass with slicer settings (CAD uses solid PETG density), and the remaining supplier items listed under "Assumptions to confirm" in `cad_model/README.md`.
