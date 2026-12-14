# Report materials: where everything is

To have another AI write the report, use [`REPORT_GENERATION_PROMPT.md`](REPORT_GENERATION_PROMPT.md).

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
| Mission statement, 27 requirements (MR-01…MR-27), design codes, wheel design study, hand calculations | `docs/requirements/mission_requirements_and_wheel_design.md` (+ `.docx`) |
| Requirements checked against the simulation | `docs/requirements/requirements_vs_simulation.md` |
| System requirement / architecture diagrams | `docs/diagrams/system_requirements_1.png`, `system_requirements_2.png`, `mermaid_workflow.png`, `diagram_2026-09-30_*.png` |

## 3. Mechanical design (CAD)
| What | File |
|---|---|
| Full assembly STEP, as built (103 mm wheels) | `cad/step/ROVER_MASTER_REV00_as_built.step` |
| Full assembly STEP, improved (206 mm wheels) | `cad/step/ROVER_MASTER_REV00_improved_206mm_wheels.step` |
| Parts list: 130 occurrences with link, material, mass, CoG | `cad_model/parts_list.csv` |
| Mass, CoG and inertia per moving part | `cad_model/link_mass_properties.csv`, `cad_model/README.md` (mass breakdown) |
| Fusion renders, colour by material | `docs/images/fusion_as_built_iso.png`, `fusion_as_built_side.png`, `fusion_improved_*.png` |
| Drawings | `docs/drawings/chassis_drawing.pdf`, `docs/drawings/suspension_dimensions.pdf` |
| Mechanism diagrams | `docs/diagrams/differential_diagram.png`, `differential_pivot.png`, `rocker_bogie_inside.png`, `exploded_mechanical.png`, `body_axial_clamp*.png` |
| Early design renders and animations | `docs/images/early_design/`, `docs/media/*.avi`, `cad/step/wheel_early_design.STEP` |
| Drill sampler design | `docs/analysis/drill_sampler_design.md` |

## 4. Analytical calculations
| What | File |
|---|---|
| Wheel loads, motor torque, axle and bearings, hub screws, suspension, frame | `docs/analysis/design_calcs.py` → `docs/analysis/design_calcs_output.txt`; also chapter "Design calculations" in the requirements doc |
| Motor and mobility check | `docs/analysis/motor_and_mobility_check.md` |
| Static wheel loads from the model (statics) | `mujoco_sim/rover_model.py` → `hand_wheel_loads()` (front 7.1 N, mid 3.7 N, rear 4.3 N per wheel on the Moon) |

## 5. FEA
| What | File |
|---|---|
| Load cases, setup, materials | `docs/fea/FEA_load_cases.md`, `docs/fea/FEA_setup.md`, `docs/fea/materials_by_part.csv` |
| Step-by-step Fusion FEA procedure per part | `docs/fea/FEA_in_Fusion_step_by_step_guide.md` |
| Results | *to be added by the team* |

## 6. Multibody simulation in a lunar environment (MuJoCo)
| What | File |
|---|---|
| How the model is built from the CAD, how to run it | `mujoco_sim/README.md`, `cad_model/README.md` |
| Model check (mass, wheel loads vs hand calculation, differential) | `docs/simulation/selfcheck_output.txt` |
| Test campaign, as built: obstacles, slopes, crater traverse, drilling | `docs/simulation/as_built/report.md` (figures, snapshots, `*/summary.json`) |
| Test campaign, improved design | `docs/simulation/improved/report.md` |
| Design study: speed, mass, wheel size, soil traction | `docs/simulation/design_study/summary.csv`, section 5 of each report |
| Raw time series (50 Hz, every wheel's speed, torque and load; pose; energy) | `docs/simulation/data/as_built_timeseries.tar.xz`, `improved_timeseries.tar.xz` |
| Simulation renders (material colours) and the test track | `docs/images/mujoco_*.png` |
| Simscape Multibody / Gazebo versions of the model | `cad_model/import_lunar_rover.m`, `cad_model/gazebo/` |

## 7. Design changes and conclusions
| What | File |
|---|---|
| Change log: CAD export, Fusion changes, design study, improved design | `docs/DESIGN_CHANGES.md` |

## 8. Still to do (not in the repository)
- FEA results for each part (team).
- Fabrication, instrumentation and experimental results (progress report, sections 8.6 and 9).
- Battery and electronics in the CAD (now lumped masses), and the redesigned 206 mm wheel spokes.
