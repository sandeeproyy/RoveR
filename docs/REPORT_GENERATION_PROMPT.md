> **Note:** this prompt was written for the REV00 repository state. The current CAD export is REV01 final (`cad_model/lunar_rover_rev01.urdf`, 16 links, 15 joints, 21.355633 kg visible mass, 206.3 mm wheels, 4-DOF drill, final 177 g gearmotors with selected 30 rpm ratings); REV00 campaign results in `docs/simulation/` are archived, and the REV01 MuJoCo pipeline is in `mujoco_sim/`. Check `docs/REPORT_MATERIALS.md` and `cad_model/CHANGES_REV00_to_REV01.md` before using this prompt.

# Prompt: write the final project report from the RoveR repository

Copy everything below the line into the other AI, together with the repository (https://github.com/sandeeproyy/RoveR, branch `main`, or a zip of it).

---

You are writing the **final-year B.E. project report** for a mechanical engineering project. All the project material is in the attached repository. Write the complete report **except the FEA chapter**, which the team will add later: leave that chapter as a structured placeholder (details below).

## 1. The project
- **Title:** Design, Development and Experimental Investigation of a Lunar Regolith Sampling Rover
- **Team (Group G-10):** Sandeep Roy (230710102098), Shobhitya Raj Borah (230710002084), Udipta Kumar Sarma (230710002095), Upasana Sharma (230710002096)
- **Guide:** Mr. Saptarshi Borkakoti, Assistant Professor, Department of Mechanical Engineering, Jorhat Engineering College, Jorhat, Assam
- **Academic year / submission date:** `[to be filled by the team]`
- **What it is:** a six-wheel rocker-bogie rover with a bevel-gear differential, a 2020/4040 aluminium-extrusion chassis, six 37 mm 60 rpm gearmotors and a folding drill mast. The drill has a 25 mm auger on a Tr8×2 lead screw and samples regolith to 150 mm depth. It was designed in Autodesk Fusion (`ROVER_MASTER_REV00`) and tested in a lunar-gravity multibody simulation (MuJoCo). The physical prototype and experiments are not done yet.

## 2. Sources: use the repository as the only source of facts
Start with **`docs/REPORT_MATERIALS.md`**. It maps every chapter to the files to use. The most important files:

| Topic | Files |
|---|---|
| Earlier report (style, introduction, literature review, objectives, methodology) | `docs/project/1st_seminar_report_G10.pdf`, `docs/project/G10_project_presentation.pdf`, `docs/project/literature_review.xlsx` |
| Mission statement, 27 requirements MR-01…MR-27, design codes, wheel design study, hand calculations | `docs/requirements/mission_requirements_and_wheel_design.md` |
| Requirements vs simulation (latest status) | `docs/requirements/requirements_vs_simulation.md` |
| CAD, mass properties, parts list | `cad_model/README.md`, `cad_model/parts_list.csv`, `cad_model/link_mass_properties.csv`, `cad/step/*.step` |
| Drill sampler design | `docs/analysis/drill_sampler_design.md` |
| Analytical calculations | `docs/analysis/design_calcs.py`, `docs/analysis/design_calcs_output.txt`, `docs/analysis/motor_and_mobility_check.md` |
| Simulation method | `mujoco_sim/README.md`, `mujoco_sim/config.py` (every parameter; `ASSUMPTION` marks estimates), `mujoco_sim/rover_model.py`, `cad_model/split_drill.py` |
| Simulation results, as built | `docs/simulation/as_built/report.md` and its `figures/`, `obstacle/`, `slope/`, `traverse/`, `drill/` folders (`summary.json` holds the numbers) |
| Simulation results, improved design | `docs/simulation/improved/report.md` (same structure) |
| Design study | `docs/simulation/design_study/summary.csv` |
| Model verification | `docs/simulation/selfcheck_output.txt` |
| Raw data | `docs/simulation/data/*.tar.xz` (50 Hz time series) |
| Design changes and reasons | `docs/DESIGN_CHANGES.md` |
| Figures | `docs/images/` (Fusion and MuJoCo renders, test track), `docs/images/early_design/`, `docs/diagrams/`, `docs/drawings/*.pdf` |
| References | `docs/references.md` and the references section of the requirements document |

### Rules
1. **Do not invent numbers, results, tests or sources.** Every figure, value and claim must come from a file in the repository. If something is missing, write `[TBD: …]` and list it at the end in a "Missing information" note to the team.
2. **No experimental results exist yet.** Fabrication, instrumentation and the physical tests are future work, not results. Do not describe prototype tests as done.
3. **Mark assumptions** as assumptions: the soil friction coefficients, the soil (auger) model, battery and electronics masses, and the motor current model. Most of these are flagged `ASSUMPTION` in `config.py`.
4. **Report the failures honestly.** As built, the rover fails the 100 mm obstacle requirement (it clears 50 mm) and the 30° slope requirement (up to 25° is fine), and cannot react the 74 N drill thrust on the Moon (a wheel lifts at about 14 N). The improved design (206 mm wheels, 10 N feed-thrust limit, 0.32 m/s speed cap) passes the 100 mm obstacles and drilling. 30° slopes still need a wheel–soil traction coefficient of about 0.70. Present this as the design iteration it is: problem → design study → change → verification.
5. **Where sources disagree, use the newest and say so.** Known cases:
   - Mass: the requirements doc (13 Dec) says 15.46 kg CAD + about 1.5 kg; the CAD export (14 Dec) gives 16.61 kg + 2.0 kg assumed = 18.61 kg. Use the export.
   - Wheel material: PA12-CF in the CAD, PETG in the wheel FEA setup. State both and leave the choice to the team as `[TBD]`.
   - Design mass: the objectives in the first report say 40 kg; the later requirement MR-01 says 18 kg. Explain that the requirement was tightened.
   - Simulation tool: the first report planned Gazebo; MuJoCo was used. A Gazebo model is still provided in `cad_model/gazebo/`. Explain why MuJoCo was chosen: an exact differential constraint, CAD-derived contact shapes, Python test automation and a lunar environment, using `mujoco_sim/README.md`.
6. **Copyright:** do not copy text or figures from third-party papers. Cite them, paraphrased, from `docs/references.md`.
7. **Units and style:** SI units, formal third person, past tense for work done. Number every figure, table and equation by chapter (Fig. 4.3, Table 5.2, Eq. 3.1), and give every figure a caption plus its source file path in a comment for the team.

## 3. Report structure
Front matter:
- title page,
- certificate from the guide and the HOD (placeholder signatures),
- declaration,
- acknowledgement,
- abstract (250–300 words, with the key numbers),
- table of contents,
- lists of figures and tables,
- nomenclature and abbreviations (symbols with units).

**Chapter 1. Introduction:** background on lunar regolith sampling and rocker-bogie rovers; motivation; scope (prototype vs reference lunar mission); report outline.

**Chapter 2. Literature review:** wheels, grousers and terramechanics (Bekker), rocker-bogie mobility, sampling drills and augers, research gap. Base it on the first report, `literature_review.xlsx` and the references. Paraphrase.

**Chapter 3. Problem definition, objectives and mission requirements:** mission statement; reference mission vs prototype test table; the 27 requirements (MR-01…MR-27, with value, rationale and verification method); design codes and safety factors (IS 8147, IS 800, IS 1367, IS 3824/ISO 281, ECSS/NASA where relevant).

**Chapter 4. Methodology:** design → CAD → analytical calculations → FEA → multibody simulation → design iteration → (future) fabrication and experiments. Include a workflow figure from `docs/diagrams/`.

**Chapter 5. Mechanical design (CAD):**
- overall architecture;
- chassis (2020/4040 extrusions, 2 mm 5052 base plate, covers);
- rocker-bogie suspension and joint limits (rocker ±8°, bogie −24°/+31°);
- bevel-gear differential (40T gear, 20T pinions; left rocker = −right; gear = ½ × right);
- wheels (wheel-lunar-v2: 103 mm, 70 mm tread, 24 grousers), drive hub and motors (37 mm, 60 rpm, 3.9 N·m stall);
- drill sampler (mast, carriage, lead screw, auger, chute, fold mechanism, interlocks);
- materials (one table by part, using `parts_list.csv`);
- mass breakdown and CoG (table from `cad_model/README.md`);
- figures: Fusion renders coloured by material, drawings, diagrams.

**Chapter 6. Analytical design calculations:**
- wheel loads (statics of the rocker-bogie);
- motor torque on slopes and steps;
- axle, bearing life (L10) and hub screws;
- suspension and frame checks;
- drill thrust and torque;
- power and battery sizing;
- static tip-over angles;
- wheel sinkage (Bekker).

Show the equations with symbols, then the numbers from `design_calcs_output.txt` and the requirements document. Note that the calculations predate the final CAD mass, where they do.

**Chapter 7. Finite element analysis: PLACEHOLDER, do not write the content.** Insert only:
- the headings 7.1 Objectives and approach, 7.2 Load cases and boundary conditions, 7.3 Materials, 7.4 Meshing, 7.5 Results per part (wheel, chassis, rocker, bogie, differential, drill frame, auger, lead-screw supports, bearing housing), 7.6 Discussion and design changes;
- a one-sentence note: "[To be added by the team: FEA results from Autodesk Fusion.]"

You may list the planned load cases from `docs/fea/FEA_load_cases.md` under 7.2, marked as planned, with no results.

**Chapter 8. Multibody simulation in a lunar environment:**
- **Tool and model:** how the model is built from the CAD (`fusion_export.py` → URDF → MuJoCo); differential as an exact constraint; contact shapes from CAD; motor model; lunar environment (1.62 m/s², regolith friction, procedural craters and rocks); drill mechanism and soil model.
- **Verification:** self-check, with wheel loads within 0.1 % of statics and the differential mirroring the rockers.
- **Test campaign:**
  1. obstacles: full-width step and one-side block, 20–120 mm, plus loose-soil and high-grip-rock cases;
  2. slopes 0–35°, up, down and across, plus parked;
  3. crater traverse: mare and highland terrain, 3 seeds each, A* path, energy per metre;
  4. drilling stability on 0–30°.
- Present the as-built results: tables and the key figures from `docs/simulation/as_built/`.
- Physical explanation of each limit: step height vs wheel radius; slope vs traction coefficient; drill thrust vs lunar weight.

**Chapter 9. Design study and improved design:**
- the variants table from `design_study/summary.csv` (slower drive, +5 kg ballast, wheels 155/206/258 mm, soil checks);
- the chosen changes and why;
- improved-design results from `docs/simulation/improved/`;
- side effects: mass +2.6 kg, CoG higher, sideways tip angle 42.9° → 40.0°, energy per metre up;
- the change log (`DESIGN_CHANGES.md`);
- the updated requirements status table (`requirements_vs_simulation.md`).

**Chapter 10. Fabrication, instrumentation and experimental plan (future work):** the plan from the first report (sections 8.6 and 9) and the measurements planned. No results.

**Chapter 11. Conclusions and future scope:** what was achieved; requirements met, not met, or depending on soil traction; recommended next steps. These come from `requirements_vs_simulation.md` and `DESIGN_CHANGES.md`: wheel spoke redesign, track widening, battery and electronics in the CAD, soil-bin traction test, FEA at the new wheel size, prototype tests.

Back matter:
- references, in IEEE style: number them, and only cite items that are listed in the repository;
- appendices:
  - A: full requirements table;
  - B: parts list (`parts_list.csv`);
  - C: simulation parameters (`config.py`, as a table);
  - D: how to run the simulation (from `mujoco_sim/README.md`, including the Xbox-controller driving and the launcher);
  - E: repository structure.

## 4. Output
- **Format:** a Word document (.docx) with real heading styles, automatic table of contents, numbered captions, and figures embedded from the repository paths. If you cannot produce .docx, produce Markdown that converts cleanly with Pandoc, with figure paths relative to the repository root.
- **Length:** about 60–90 pages including figures (FEA chapter excluded).
- **At the end:** a short "Notes for the team" list covering every `[TBD]`, every assumption the team should confirm, and every figure you wanted but could not find.
