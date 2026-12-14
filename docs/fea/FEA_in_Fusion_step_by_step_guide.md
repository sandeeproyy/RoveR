# Rover FEA in Fusion: step-by-step guide per part

Dec 13, 2026 · @Sandeep

## Before you start

Each part gets its own Static Stress study in Fusion's Simulation workspace, solved with **Local Solve** on your PC (no cloud credits). The common steps are in the next section; each part section then lists the bodies, faces, values and the result you should roughly get.

**Axes.** All forces and moments use the CAD axes of `ROVER_MASTER_REV00`: **X = forward, Y = left, Z = up**, origin under the rover centre, millimetres. Fusion's camera shows Y up by default, so the model may look lying down. That does not matter: the X/Y/Z boxes in the load dialogs use the design axes. Always check the preview arrow before clicking OK.

**Units.** Forces in N, moments in N·mm or N·m (type the unit in the box, for example `-8478 N mm`). Loads are **Earth gravity**, because the prototype is tested on Earth. "3 g" is the bump or drop case.

**Materials.** Check these under **Study Materials** in every study. Use Edit to fix a value that is wrong.

| Material | Used for | E (GPa) | ν | Density (kg/m³) | Yield (MPa) |
| --- | --- | --- | --- | --- | --- |
| 6063-T5 | 2020 and 4040 extrusions | 69 | 0.33 | 2700 | 145 |
| Aluminum 6061-T6 | brackets, plates, spacer | 69 | 0.33 | 2700 | 276 |
| Aluminum 5052-H32 | 2 mm base plate | 70 | 0.33 | 2680 | 193 |
| Steel | clamps, bogie-link plates, housings, gears, pipes | 200 | 0.30 | 7850 | 207 |
| Stainless 304 | auger, lead screw | 193 | 0.29 | 8000 | 205 |
| PA12-CF (EOS PA 603-CF) | wheels | 7.9 | 0.35 | 1190 | 85 (tensile strength) |

**Pass criterion.** Safety factor (yield / max von Mises) **≥ 1.5** in the 3 g case.

## Common steps (do these for every part)

Every part follows the same 10 steps. The part sections below only tell you what to pick in steps 1, 5, 6 and 8.

**Step 1: Make a study file with only the bodies you need.**

1. Open `ROVER_MASTER_REV00` in the **Design** workspace.
2. In the **Browser**, Ctrl-click the components listed for the part (for example `rocker:1`, `rocker-link:1`).
3. Right-click one of them, then **Copy**.
4. **File → New… → Design**, then press **Ctrl+V**. A Move box appears: click **OK** without moving anything, so the part keeps its rover position (the coordinates in this guide assume that).
5. **File → Save As**, name it `FEA_<part>`, folder **FEA\_studies** in your project.

**If Ctrl+V does nothing:**

- Use **File → New… → Design**, not **New Part Design**. A Part Design file holds only one component, so it refuses pasted components.
- **The chassis is a separate file**, linked into the master, so it does not paste like the other components. Open the `chassis` file itself from the Data Panel (same project folder), then **File → Save As** `FEA_chassis` in **FEA\_studies**, and delete the bodies you don't need in that copy. Never edit the original `chassis` file.
- Paste only works between two open **Design** workspaces. If the new file is in Simulation, switch it back to DESIGN first.

The rocker file already exists: `FEA_studies/FEA_rocker` (rocker, rocker-link and two clamps, plus an empty Study 1). You can start that one at step 4.

**Step 2: Create the study.**

1. Top-left workspace switch: **DESIGN ▾ → SIMULATION**.
2. The **New Study** dialog opens. Pick **Static Stress**, then **Create Study**.

**Step 3: Check materials.**

1. **MATERIALS → Study Materials**.
2. Each body should show the material from the table above. If a body says Generic or something wrong, set the **Study Material** column to the right one.
3. To check a value: **MATERIALS → Manage Physical Materials**, open the material, look at Young's Modulus and Yield Strength.

**Step 4: Contacts (only if the study has more than one body).**

1. **CONTACTS → Automatic Contacts**.
2. Set **Solids** tolerance to `0.5 mm`, then **Generate**.
3. **CONTACTS → Manage Contacts**: every pair should be **Bonded**. Bolted joints are modelled as bonded (glued), which is normal for a first analysis.

**Step 5: Constraints.**

1. **CONSTRAINTS → Structural Constraints**.
2. **Type**: Fixed (or Pin where the part section says so).
3. Click the faces listed for the part. Hold Ctrl to add more faces. To reach a hidden face, hide other bodies with the eye icon in the Browser, or orbit with Shift + middle mouse.
4. Keep **Ux, Uy, Uz** all on, then **OK**.

**Step 6: Loads.**

1. **LOADS → Structural Loads**.
2. **Type**: Force, Moment or Bearing Load (as the part section says).
3. Click the target faces.
4. **Direction**: click the third icon (**Vectors (x, y, z)**). Three boxes appear: Fx, Fy, Fz (or Mx, My, Mz).
5. Type each value with its unit, for example `-99.6 N`. Leave **Force Per Entity** unticked: the force is the total over all selected faces.
6. Check the arrows in the preview point the way you expect, then **OK**.
7. For a gravity case: **LOADS → Edit Gravity**. Tick it on, magnitude `9.807 m/s^2` for 1 g or `29.42 m/s^2` for 3 g, direction **-Z** (use the vector option: Z = -1).

**Step 7: Second and third load cases.**

1. In the Browser, right-click **Load Case1 → Clone Load Case**. Double-click the new one to rename it (for example `LC2 side slope`).
2. Expand it, double-click each load to edit its values for the new case. Constraints are copied with it.

**Step 8: Mesh.**

1. **MANAGE → Settings → Mesh**.
2. **Average Element Size**: tick **Absolute Size** and type the size given in the part section.
3. **Element Order**: Parabolic. Tick **Create Curved Mesh Elements**.
4. OK. Then **SOLVE ▾ → Generate Mesh**. Look at it (Browser: Mesh eye icon): thin walls need at least 2 elements through the thickness.
5. For small loaded or fixed faces (holes, grousers), add **MESH → Local Mesh Control** on those faces with the finer size given.

**Step 9: Pre-check and solve locally.**

1. **SOLVE → Pre-check** (green tick = ready). A red or yellow mark lists what is missing.
2. **SOLVE → Solve**. In the Solve dialog pick **On local machine**, tick all load cases, then **Solve**.
3. Wait for the job status to show complete. Fusion switches to the **Results** environment.

**Step 10: Results and report images.**

1. The **legend** (right side) has a drop-down: pick **Stress → Von Mises**, then **Displacement → Total**, then **Safety Factor**.
2. Pick the load case at the top of the legend.
3. **Deformation** drop-down in the toolbar: **Adjusted 2x** (or higher) so the bending is visible. Write the scale on the image caption.
4. Orbit to a clear 3D view (ViewCube corner = isometric).
5. **File → Capture Image**: 1920 × 1080, tick **Anti-aliasing**, untick **Transparent background**. Save as `FEA_<part>_<LC>_<result>.png` in `rover_analysis_package/fea/report_figures`.
6. Faster for many images: **RESULTS → Report**. It writes one HTML report with every load case, the setup, mesh and result pictures. Save it in the same folder.
7. Write down max von Mises, max displacement and min safety factor per load case for the report table.

## Part 1: Chassis frame

Goal: stress and deflection of the 2020 frame under the rover's own weight, the drill mast and drilling. Expected peak 10–30 MPa (higher spots at the bonded corner joints), deflection about 0.1 mm, safety factor above 5.

**Step 1: bodies.** `Open the separate chassis file from the Data Panel and Save As FEA_chassis in FEA_studies (it does not paste, because it is a linked file). In FEA_chassis` delete (right-click → Delete in the Browser): `housing cover`, `L-clamp`, `pipe`, `626-ZZ`, the `AST_Bearings_R12ZZ` sub-components, both `straight bevel` gears, both `diff pipe` bodies. Keep: all 2020 bars, the 23 corner brackets (`Component22–44`), the 4 bearing bars, both bearing `housing` bodies, `diff-housing`, `diff-housing-spacer`, `base-plate-2mm`, `diff-chassis-fixture`.

Name note: in the chassis file the bar names are reversed. The bars at **x ≈ +246 mm (drill end, rover front)** are called `back-top-bar` / `back-bottom-bar`.

**Step 4: contacts.** Automatic Contacts, 0.5 mm. Expect about 60–80 bonded pairs.

**Step 5: constraint.** Fixed, on the **inner cylindrical face of both bearing housings** (the Ø41.3 mm bore where the R12 bearing sits, at x ≈ 11, z ≈ 242, y ≈ ±125). These are the rocker pivots.

**Step 6: loads, LC1 "3 g bump".**

| # | Type | Target face | Values |
| --- | --- | --- | --- |
| 1 | Gravity | whole model | 29.42 m/s², direction −Z |
| 2 | Force | top face of `back-top-bar` (drill-end top cross bar; the mast hinge brackets sit here) | Fx 0, Fy 0, Fz −119.7 N (drill 3.41 kg + fold motors + brackets, × 3 g) |
| 3 | Moment | same face | Mx 0, My +5.19 N·m, Mz 0 (the drill's centre of gravity is 48 mm ahead of and 209 mm above that face) |
| 4 | Force | top face of `base-plate-2mm` | Fz −44.1 N (1.5 kg battery and electronics × 3 g) |
| 5 | Force | top face of `diff-housing` | Fz −27.8 N (gear set × 3 g) |

**Step 7: more load cases** (clone LC1, then edit):

| Load case | Gravity | Load 2 (Force on drill-end top bar) | Load 3 (Moment) | Load 4 | Load 5 |
| --- | --- | --- | --- | --- | --- |
| LC2 drilling at full depth, 1 g | 9.807 m/s², −Z | Fz +34.1 N (74 N auger thrust up minus 39.9 N weight) | My −3.75 N·m, Mz −1.0 N·m (auger torque) | Fz −14.7 N | Fz −9.3 N |
| LC3 30° fore-aft slope, 1 g | 9.807 m/s², vector (0.5, 0, −0.866) | Fx +19.9 N, Fz −34.5 N | My +5.14 N·m | Fx +7.4 N, Fz −12.7 N | Fx +4.6 N, Fz −8.0 N |

**Step 8: mesh.** Absolute size **3 mm**, Local Mesh Control **1.5 mm** on the drill-end top bar and the 4 bearing bars. The 2020 walls are about 1.8 mm thick, so this is the minimum. Solve time can be 10–30 minutes.

**What to capture.** For each load case: von Mises (isometric, whole frame), displacement (same view, Adjusted scale), safety factor. One close-up of the hottest joint.

## Part 2: Rocker arm

Goal: bending and stress of the rocker (horizontal 4040) and rocker-link (vertical 4040) under the front-wheel and bogie loads. Expected: about 12 MPa in the beam away from holes, higher around the Ø7 pivot hole (stress concentration), safety factor above 5. The rocker pivot holds the arm, so the hole is the fixed support.

**Step 1: bodies.** Use the ready file **`FEA_studies/FEA_rocker`**. It holds `rocker`, `rocker-link`, `clamp-rocker`, `clamp-rocker-top` in their rover positions, and Study 1 (Static Stress) already exists. Open it, switch to SIMULATION, and start at step 3. If Study 1 shows old loads or constraints, delete them (right-click → Delete) and start clean.

**Faces you will need** (on the right-side rocker, y ≈ −168):

- **Pivot hole**: the Ø7 mm hole through the rocker at **x ≈ 10 mm** (the hole nearest the rover centre).
- **Bogie-link bolt holes**: the two Ø7 mm holes at **x ≈ −30 and −20 mm** (rear end of the rocker).
- **Front-wheel face**: the **bottom end face of `rocker-link`** (z ≈ 72 mm). The motor bracket bolts on here.

**Step 4: contacts.** Automatic Contacts at 0.5 mm. If the pre-check later says "fully unconstrained group", run it again at 1.0 mm (the clamps must bond to both extrusions).

**Step 5: constraint.** Fixed on the **pivot hole** face only.

**Step 6 and 7: loads per load case.** Three loads in each case.

| Load case | Force on link bottom face (N) | Moment on link bottom face (N·mm) | Force on the 2 bogie-link holes (N) |
| --- | --- | --- | --- |
| LC1 3 g bump + front-wheel impact (100 mm step) | Fx −99.6, Fy 0, Fz +124.5 | Mx −8478, My +7191, Mz −6783 | Fx 0, Fy 0, Fz +142.2 |
| LC2 30° side slope, 1 g | Fx 0, Fy −23.9, Fz +35.9 | Mx −4158, My +14, Mz +10 | Fx 0, Fy −27.4, Fz +41.0 |
| LC3 all motors at stall, 1 g | Fx +75.7, Fy 0, Fz +41.5 | Mx −2826, My −5411, Mz +5155 | Fx +151.4, Fy 0, Fz +47.4 |

Why a moment: the wheel touches the ground 68 mm outboard of the rocker and 72 mm below the link face. The moment carries that offset into the link, so you can load the face instead of modelling the bracket and wheel.

Type the minus sign normally. If a box shows a strange value like `--9.6`, click in it, Ctrl+A, and type it again.

**Step 8: mesh.** Absolute size **2 mm**, Local Mesh Control **0.8 mm** on the pivot hole and the two bogie-link holes.

**What to capture.** Per load case: von Mises (isometric), displacement (Adjusted), safety factor, plus a close-up of the pivot hole in LC1.

## Part 3: Bogie arm

Goal: strength of the bogie (diagonal 4040), rear leg and the two 3 mm steel bogie-link plates that hang the bogie from the rocker. Expected: bogie about 5 MPa; **link plates about 47 MPa (3 g) and 63 MPa (side slope)**, safety factor about 3–4 on 207 MPa steel. The plates are the critical part here.

**Step 1: bodies.** Copy `bogie:1`, `bogie-rear-leg:1`, `bogie-corner-bracket:1`, `bogie-link:1` into `FEA_bogie`.

**Faces you will need** (right side, y ≈ −168):

- **Link-to-rocker holes**: the bolt holes at the **upper end of both bogie-link plates** (x ≈ −30 mm, z ≈ 242 mm). Select the hole face in each plate (and the second hole at x ≈ −20 if your plates have it).
- **Mid-wheel face**: the **lower end face of the bogie** (x ≈ −20, z ≈ 61). The tilted mid motor bracket bolts on here.
- **Rear-wheel face**: the **bottom end face of `bogie-rear-leg`** (z ≈ 72).

**Step 4: contacts.** Automatic Contacts at 0.5 mm. The plates sit 0.4 mm from the bogie at the pivot, so they bond there: this stands in for the shoulder screw. Check in Manage Contacts that plate ↔ bogie and corner bracket ↔ bogie / rear leg pairs exist.

**Step 5: constraint.** Fixed on the **link-to-rocker holes** (both plates). Nothing else is fixed: the bogie hangs from the plates as on the rover.

**Step 6 and 7: loads per load case.**

| Load case | Mid-wheel face: Force (N) | Mid-wheel face: Moment (N·mm) | Rear-leg face: Force (N) | Rear-leg face: Moment (N·mm) |
| --- | --- | --- | --- | --- |
| LC1 3 g bump | Fz +69.3 | Mx −4719, My −1109 | Fz +72.9 | Mx −4964, My −51 |
| LC2 30° side slope, 1 g | Fy −13.3, Fz +20.0 | Mx −2177, My −320, Mz −213 | Fy −14.0, Fz +21.0 | Mx −2432, My −15, Mz −10 |
| LC3 mid wheel hits a 100 mm step, 3 g | Fx −55.4, Fz +69.3 | Mx −4719, My +2287, Mz −3773 | Fz +72.9 | Mx −4964, My −51 |

The moments move each wheel's ground force from the tyre contact (68 mm outboard, at ground level) to the face you load.

**Step 8: mesh.** Absolute size **2 mm**; Local Mesh Control **1 mm** on both bogie-link plates (they are 3 mm thick) and their holes.

**What to capture.** Per load case: von Mises of the whole bogie, a close-up of the outer bogie-link plate (the one at y ≈ −190 carries more), displacement, safety factor.

## Part 4: Wheel

Goal: radial load on the grousers and rim, and torque transmission from the hub through the drive web. Expected: roughly 10–40 MPa, highest at the rim edge and the grouser roots, safety factor above 2 against 85 MPa. On hard ground the whole load can sit on one grouser, which is the worst case.

**Step 1: bodies.** Copy `front-wheel:1` (right front wheel, PA12-CF) into `FEA_wheel`. Check its study material shows E 7.9 GPa and yield (tensile strength) 85 MPa; if it shows PA12 without carbon fibre, edit the values.

**Faces you will need** (wheel axle at x 299.1, z 51.5; the wheel sits at y ≈ −189 to −272):

- **Bearing seats**: the two Ø37 mm bores inside the boss, at **y ≈ −189.5 to −196.5** and **y ≈ −209.5 to −216.5**. The 61805 bearings sit here.
- **Hub screw holes**: the three small holes (Ø2.8 mm) in the drive web (y ≈ −218 to −222), on a 16.5 mm circle around the axle. The hub flange bolts here and drives the wheel.
- **Bottom grouser face**: the outer flat face of the **grouser pointing straight down** (lowest point of the wheel, x ≈ 299, z ≈ 0).
- For LC4 also the outer faces of the **two grousers either side** of it.

**Step 4: contacts.** None (one body).

**Step 5: constraint.** Fixed on both bearing-seat faces **and** the three hub screw-hole faces (select all five faces in one Fixed constraint).

**Step 6 and 7: loads per load case** (all Force loads):

| Load case | Target | Fx (N) | Fz (N) | Meaning |
| --- | --- | --- | --- | --- |
| LC1 3 g bump, hard ground | bottom grouser face | 0 | +124.5 | front-wheel share of the rover weight × 3 |
| LC2 3 g + motor stall | bottom grouser face | +75.7 | +124.5 | 3.9 N·m stall torque / 51.55 mm radius = 75.7 N traction |
| LC3 normal driving worst case, 1 g + stall | bottom grouser face | +75.7 | +41.5 |  |
| LC4 3 g, soft soil | 3 bottom grouser faces | 0 | +124.5 | load shared over three grousers |

**Step 8: mesh.** Absolute size **1.5 mm**; Local Mesh Control **0.6 mm** on the loaded grouser(s), the drive web and the screw holes. The rim is 3 mm and the grousers 3 mm thick.

**What to capture.** LC2 von Mises from the outside and from the hub side, LC2 displacement (Adjusted), a close-up of the loaded grouser, and the safety factor for LC1 and LC2.

## Part 5: Differential assembly

The differential carries the body's whole pitching moment: 9.2 N·m at 1 g, 27.5 N·m at 3 g, and 13.7 N·m while drilling. Run two studies: **5a the bevel pinion** (gear teeth) and **5b the pivot bearing housing** (bearing support). The pinion shaft (Ø19.05 × 1.525 mm steel pipe) is covered by the hand calculation in the report (91 MPa at 3 g, safety factor 2.3); FEA of it is optional.

**Load values** (from the gear calculation; Ft = tangential tooth force, Fr = radial, which includes the extra push from the rocker's roll moment because each pipe has only one bearing, Fa = axial):

| Load case | Ft (N) | Fr (N) | Fa (N) | Bearing down (N) | Bearing fore-aft (N) |
| --- | --- | --- | --- | --- | --- |
| LC1 1 g static | 203.5 | 175.0 | 33.1 | 197.8 | 203.5 |
| LC2 3 g bump | 610.4 | 525.0 | 99.3 | 593.0 | 610.4 |
| LC3 drilling, 1 g | 303.5 | 207.6 | 49.4 | 197.8 | 303.5 |

### 5a Bevel pinion (10 DP, 20 teeth, steel)

Expected: about 64 MPa at the tooth root in LC2 by Lewis, higher at the root fillet in FEA (up to about 100 MPa). Safety factor about 2–3 on 207 MPa; real gear steel (EN8/C45) is stronger.

1. **Bodies.** Copy the right-side pinion: `chassis:1 → Assembly:1 → straight bevel pinion … :2` (the one at y ≈ −37 to −70) into `FEA_pinion`.
2. **Faces.** **Bore**: the Ø19.05 mm bore (fits on the pipe). **Loaded tooth**: on the **underside** of the pinion (the side facing the gear, z ≈ 214–225, x ≈ 11), pick the **one tooth flank** facing +X. Zoom in: a tooth flank is the curved face between the tip land and the root.
3. **Constraint.** Fixed on the bore.
4. **Loads** (one Force on the tooth flank per case): **Fx = +Ft**, **Fz = +Fr** (the gear pushes the pinion up), **Fy = −Fa** (away from the gear centre). Example LC2: Fx +610.4, Fy −99.3, Fz +525.0.
5. **Mesh.** Absolute **0.6 mm**, Local Mesh Control **0.25 mm** on the loaded tooth and its two neighbours.
6. **Capture.** LC2 von Mises close-up of the tooth root, displacement, safety factor.

### 5b Pivot bearing housing (steel block holding the R12 bearing)

Expected: about 2–4 MPa, safety factor above 50. It is a heavy steel block, far stronger than needed (a candidate for a lighter aluminium housing).

1. **Bodies.** Copy `chassis:1 → bearing-housing:1 → housing:1` (right side, y ≈ −115 to −135) into `FEA_bearing_housing`.
2. **Faces.** **Bolt holes**: the 4 M4 holes at the corners (x ≈ −12 and +33, z ≈ 211 and 273). **Bearing bore**: the Ø41.3 mm bore at x ≈ 11, z ≈ 242.
3. **Constraint.** Fixed on the 4 bolt-hole faces.
4. **Loads.** **LOADS → Structural Loads → Type: Bearing Load** on the bore. Direction: vectors, **Fx = fore-aft value**, **Fz = −(down value)**. Example LC2: Fx +610.4, Fz −593.0.
5. **Mesh.** Absolute **1.5 mm**, local **0.7 mm** on the bore and holes.
6. **Capture.** LC2 von Mises and displacement.

## Part 6: Differential mounting plate

Goal: show whether the 2 mm base plate can hold the differential. The gear housing is pushed sideways by the pitching moment (1.22 kN at 3 g) and down by the gear thrust (about 1.07 kN at 3 g). My plate analysis says **the 2 mm 5052 plate fails** (well above 193 MPa, several mm of bending) and a **6 mm 6061-T6 mounting plate** fixes it (about 50–90 MPa, safety factor about 3). Run the study twice: **6a as built**, **6b with the 6 mm plate**.

### 6a As built

1. **Bodies.** Copy from `chassis:1`: `base-plate-2mm`, `diff-housing-spacer`, and from `chassis:1 → Assembly:1`: `diff-housing`, into `FEA_diffmount`.
2. **Faces.** **Base plate bolt holes**: the M4 holes along the plate edges, where it bolts to the bottom bars (14 holes). **Housing top face**: the flat top face of `diff-housing` (z ≈ 209.6, around the Ø40 bore).
3. **Contacts.** Automatic, 0.5 mm: housing ↔ spacer and spacer ↔ base plate become bonded (stands in for the 4 M4 bolts).
4. **Constraint.** Fixed on all base-plate bolt-hole faces.
5. **Loads** on the housing top face, per load case (a Force and a Moment). The moment moves the gear force from the mesh height (10 mm above this face) to the face.

| Load case | Force Fx (N) | Force Fz (N) | Moment My (N·mm) |
| --- | --- | --- | --- |
| LC1 1 g static | +406.9 | −357.4 | +4069 |
| LC2 3 g bump | +1220.7 | −1072.1 | +12207 |
| LC3 drilling, 1 g | −607.0 | −422.5 | −6070 |

6. **Mesh.** Absolute **2 mm**, Local Mesh Control **0.7 mm** on the base plate under and around the spacer (the plate is 2 mm thick, so it needs elements smaller than 1 mm there).
7. **Capture.** LC1 and LC2 von Mises looking at the plate from below, displacement (Adjusted), safety factor. Expect red (safety factor below 1) around the housing in LC2.

### 6b With the 6 mm mounting plate

1. **Save As** `FEA_diffmount_6mm`.
2. Switch to **DESIGN**. **Create Sketch** on the **bottom face** of the base plate. Draw a **2-Point Rectangle** from (x −40, y −135.5) to (x +68, y +135.3): 108 mm long, the full plate width, so its ends sit under the two bottom side bars.
3. **Extrude** the rectangle **6 mm downward**, Operation **New Body**. Rename it `diff-mount-plate-6mm`, material **Aluminum 6061**.
4. Back to **SIMULATION**. The study updates: run **Automatic Contacts** again so the new plate bonds to the base plate.
5. Keep the same constraint, loads and mesh (add local 1 mm on the new plate), and solve.
6. **Capture** the same views. Put 6a and 6b side by side in the report: this is the main design change the analysis found.

(If you would rather mount the differential on a cross-bar than a plate, model a 2020 bar between the two bottom side bars at x ≈ 14 instead and repeat.)

## Part 7: Auger

Goal: torsion from the cutting torque, axial thrust, and bending from a side load (hitting a stone). Expected: about 4 MPa normal drilling, 9 MPa at motor stall, 30 MPa with a 10 N side load; tip moves about 0.7–1 mm sideways in that case; twist about 0.2°. Safety factor above 6 on 205 MPa.

1. **Bodies.** Copy `drill-sampler:1 → auger-25mm:1` (stainless, Ø25 flights on a Ø10 shaft) into `FEA_auger`. In the CAD it is in the raised position: shaft top at z ≈ 673.5, tip at z ≈ 376, axis at x 320, y 0.
2. **Split the shaft face** so you can fix only the part held by the carriage bearings. In DESIGN: **CONSTRUCT → Offset Plane** from the XY plane, distance **641 mm**. Then **MODIFY → Split Face**: faces to split = the Ø10 shaft face, splitting tool = that plane. Back to SIMULATION.
3. **Faces.** **Bearing zone**: the shaft face **above z 641** (the new face from step 2) plus the shaft's top end face. **Tip**: the bottom end face(s) of the auger (lowest point, z ≈ 376). **Flights**: the helical flight face(s); for the torque use the **lowest flight turn** (the cutting edge). If the flight is one long face, select it all.
4. **Constraint.** Fixed on the bearing zone faces.
5. **Loads per load case.**

| Load case | Force on tip face (N) | Moment on lowest flight face (N·mm) |
| --- | --- | --- |
| LC1 normal drilling in compact sand | Fz +40 | Mz −500 |
| LC2 motor stall (worst normal case) | Fz +74 | Mz −1000 |
| LC3 stall + 10 N side load from a stone | Fx +10, Fz +74 | Mz −1000 |

Fz is up: the soil pushes back on the tip. Mz is minus because the soil resists the auger turning. 74 N is the most thrust before the front wheels lift; 1.0 N·m is the stall torque of the 300 rpm motor.

6. **Mesh.** Absolute **1 mm**, Local Mesh Control **0.5 mm** on the flights (2 mm thick) and the tip.
7. **Capture.** LC2 von Mises (whole auger and a close-up of the lowest flight root), LC3 displacement with the deflected tip visible (Adjusted 5x or more), safety factor.

## Part 8: Drill support frame

Goal: deformation of the mast (posts, plates, rails, carriage) under drilling forces, with the carriage at full drilling depth. Expected: stresses below 10 MPa, carriage sideways movement below about 0.3 mm (the auger itself adds about 0.7 mm at its tip with a 10 N side load, see Part 7), lead screw carrying about 63 N.

1. **Bodies.** Copy from `drill-sampler:1` into `FEA_drillframe`: `post-2020:1`, `post-2020:2`, `drill-top-plate`, `drill-bottom-plate`, `rail-mgn12:1`, `rail-mgn12:2`, `block-mgn12h:1`, `block-mgn12h:2`, `drill-carriage`, `t8-lead-nut`, `lead-screw-tr8x2`, `stepper-nema17-leadscrew`.
2. **Move the carriage to drilling depth** (only in this FEA file). DESIGN → **MODIFY → Move/Copy**, select `drill-carriage`, both `block-mgn12h` and `t8-lead-nut`, Move Type **Translate**, Z distance **−526 mm**, OK. The carriage now sits about 115 mm above the ground.
3. **Posts note.** In the CAD the posts are solid 20 × 20 mm blocks, not the slotted 2020 profile, so they are about 1.6 times too stiff. For the right deflection, give the two posts their own material: copy 6063-T5, name it `2020 post equivalent`, set **E = 42 GPa** (69 × 8111 / 13333). Read post stress from the hand calculation, not from this study.
4. **Contacts.** Automatic, 0.5 mm. Then **Manage Contacts**: change the two **rail ↔ block** pairs to **Sliding** (the blocks slide on the rails, so the drilling thrust must go through the nut and lead screw, as on the real mast). Everything else stays Bonded.
5. **Faces.** **Hinge holes**: the ×8.2 mm cross hole in each post at z ≈ 320 (the fold-motor shafts go through here). **Auger bearing bore**: the ×26 mm pocket in the carriage arm at x 320, y 0 (holds the 6000ZZ bearings).
6. **Constraint.** Fixed on both hinge-hole faces. That stands for the hinge pins plus the self-locking worm fold motors holding the mast upright.
7. **Loads per load case** (on the auger bearing bore):

| Load case | Gravity | Force (N) | Moment (N·mm) |
| --- | --- | --- | --- |
| LC1 drilling at full depth | 9.807 m/s², −Z | Fz +74 | Mz −1000 |
| LC2 drilling + 10 N side load at the auger tip | 9.807 m/s², −Z | Fx +10, Fz +74 | My −2650, Mz −1000 |
| LC3 30° fore-aft slope, no drilling | 9.807 m/s², vector (0.5, 0, −0.866) | none | none |

The My in LC2 moves the 10 N tip load (265 mm below the bearing) up to the bore. For LC3, add a Force on the same bore of Fx +4.8 N, Fz −8.2 N for the auger and its motor (0.97 kg on a 30° slope).

8. **Mesh.** Absolute **2 mm**, Local Mesh Control **1 mm** on both plates, the carriage arm and the hinge holes.
9. **Capture.** LC2 displacement of the whole mast from the side (Adjusted 20x or more, so the lean is visible), LC1 von Mises, a close-up of the top plate around the stepper, and the safety factor.

## Part 9: Lead-screw supports

The drill feed uses a **Tr8 × 2 lead screw** (not a ball screw). It is held by the stepper motor on the **top plate**, which takes the axial load, and by a **608ZZ bearing in the bottom plate**, which only guides it sideways. Both are 8 mm 6061-T6 plates. Expected: top plate about 10 MPa drilling, 50 MPa in a jam (300 N), safety factor above 5; bottom plate under 20 MPa. The screw itself (buckling, thread pressure) is in the hand calculation: 63 N load against 486 N buckling, nut pressure 0.4 MPa.

### 9a Top plate (motor support, axial load)

1. **Bodies.** Copy `drill-sampler:1 → drill-top-plate` into `FEA_screw_top`.
2. **Faces.** **Post bolt holes**: the two M5 holes (×5.5) at x ≈ 266.7, y ≈ ±70, where the plate bolts onto the post ends. **Motor pilot hole**: the ×22.4 mm hole at x 309, y −45. The NEMA17's centring boss sits in it, and its four M3 screws are just around it.
3. **Constraint.** Fixed on both M5 hole faces.
4. **Loads** (Force on the pilot-hole face):

| Load case | Fz (N) | Meaning |
| --- | --- | --- |
| LC1 drilling | +63 | the screw pushes the motor up while the auger drills |
| LC2 3 g bump, carriage raised | −45 | carriage hanging on the screw (37 N) + motor weight × 3 g |
| LC3 jam (abuse case) | +300 | stepper driving into rock at full force, current limit not working |

5. **Mesh.** Absolute **1 mm**, local **0.5 mm** on all three holes.
6. **Capture.** LC1 and LC3 von Mises (view from above at an angle), displacement, safety factor.

### 9b Bottom plate (608ZZ bearing support, radial load)

1. **Bodies.** Copy `drill-sampler:1 → drill-bottom-plate` into `FEA_screw_bottom`.
2. **Faces.** **Post bolt holes**: the two M5 holes at x ≈ 266.7, y ≈ ±70. **Bearing pocket bore**: the ×22 mm pocket at x 309, y −45 (608ZZ outer ring). **Pocket floor**: the flat face at the bottom of that pocket (z ≈ 103).
3. **Constraint.** Fixed on both M5 hole faces.
4. **Loads.**

| Load case | Load | Values |
| --- | --- | --- |
| LC1 screw whip / side load | Bearing Load on the pocket bore | Fx +50 N |
| LC2 jam, screw end pushed onto the bearing | Bearing Load on the bore + Force on the pocket floor | Fx +50 N; Fz −300 N |

5. **Mesh.** Absolute **1 mm**, local **0.5 mm** on the pocket and holes.
6. **Capture.** LC2 von Mises and displacement.

## Troubleshooting and checking results

**Pre-check problems.**

| Message | Cause | Fix |
| --- | --- | --- |
| Missing structural loads / no structural constraint | the load or constraint was not created, or belongs to another load case | check the Browser under the active load case; re-add it |
| Model contains N fully unconstrained groups | a body is not bonded to the rest | Automatic Contacts again at 1.0 mm, or add a Manual Contact (Bonded) between the two faces |
| Mesh failed | tiny sliver faces, very thin walls | bigger local size on that body, or Simplify → remove small fillets/chamfers |
| Solve stops or runs for hours | mesh too fine for your PC | raise the absolute size by 0.5 mm; keep local controls only on the loaded spots |

**Is the answer right?** Compare with the expected values from the analysis already done:

| Part | Critical load case | Expected max von Mises | Expected min safety factor |
| --- | --- | --- | --- |
| Chassis frame | LC1 3 g | 10–30 MPa | > 5 |
| Rocker arm | LC1 3 g + impact | about 12 MPa away from holes | > 5 |
| Bogie (link plates) | LC2 side slope | about 47–63 MPa in the plates | about 3 |
| Wheel | LC2 3 g + stall | 10–40 MPa | > 2 |
| Bevel pinion | LC2 3 g | 64–100 MPa at the tooth root | 2–3 |
| Pivot bearing housing | LC2 3 g | 2–4 MPa | > 50 |
| Diff mounting, 2 mm as built | LC2 3 g | > 193 MPa (fails) | < 1 |
| Diff mounting, with 6 mm plate | LC2 3 g | 50–90 MPa | about 3 |
| Auger | LC3 stall + stone | about 30 MPa | > 6 |
| Drill frame | LC2 | < 10 MPa | > 10 |
| Lead-screw top plate | LC3 jam | about 50 MPa | > 5 |

Within about ±50% of these is normal: FEA sees stress concentrations at holes and joints that hand calculations do not. **Ten times off** usually means a unit mistake (N·m typed as N·mm), a wrong sign, or the wrong face.

**Peaks at a single point.** A red spot exactly at a fixed face edge or a sharp corner is a singularity. It grows every time you refine the mesh and is not real. Report the value just beside it, or the value in the smooth region, and say so in one line.

**Check the reactions.** In Results, the **Reaction Force** on the fixed faces should add up to the loads you applied (for gravity: the weight). If it does not, a load is on the wrong face or in the wrong direction.

**For the report, per part.** One setup picture (constraints and loads visible), one mesh picture with the element count, von Mises and displacement per load case, the safety factor, and one line comparing FEA with the hand calculation.
