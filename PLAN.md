> **Historical planning document:** this early ROS 2 / Gazebo Classic concept plan predates the REV00 and REV01 CAD exports and the MuJoCo simulation pipeline. Current model and instructions: `README.md`, `cad_model/README.md`, `mujoco_sim/README.md`.

# Lunar Rover (6-Wheel Rocker-Bogie) — Detailed Build & Simulation Plan

Target stack: **Ubuntu 22.04 · ROS 2 Humble · Gazebo Classic 11**
Scope: rover chassis + rocker-bogie suspension + 6 driven wheels + IMU, with real contact physics under lunar gravity.

This document is the exact, step-by-step plan. Follow the phases in order. Each
phase has a concrete "done when" check so you always know if it worked.

---

## 0. How the rocker-bogie is modeled (read this first)

The real rocker-bogie mechanism has a **closed kinematic loop**: the left and
right rockers are joined across the body by a *differential* (a bar or gear)
that forces the body to sit at the **average pitch** of the two rockers, while
each rocker + bogie passively conforms to the terrain so all six wheels keep
ground contact.

URDF describes a **tree** — it cannot express that closed loop. We chose the
**simplified passive model** (your selection):

- Each side is an open chain:
  `base_link → rocker (passive pivot) → {front wheel + bogie (passive pivot) → {mid wheel, rear wheel}}`.
- The two rocker pivots are **independent passive revolute joints** (damped,
  lightly sprung hinges, no motor). There is no differential bar averaging the
  two sides.

### ⚠️ The chassis pitch trap (why the rover nose-dives if you get this wrong)

Both rocker joints rotate about **Y**, and both sit at the same X and Z — they
are **collinear**, sharing one axis line. A revolute joint transmits forces and
moments about other axes but **never a moment about its own axis**. So the two
hinges together leave the chassis with **one totally unconstrained DOF: pitch.**
The wheels hold up the *rockers*; nothing holds up the *body's pitch*.

Two things keep the body level, and you need both:

1. **The rocker axis passes through the chassis CoM** (`rocker_px = 0`,
   `rocker_pz = 0`, CoM at the `base_link` origin) so gravity has a **zero
   lever arm** about that axis and generates no static pitch torque.
   With the axis 0.08 m off the CoM it produced
   `25 kg × 1.62 m/s² × 0.08 m ≈ 3.2 N·m` of unopposed torque and the rover
   swung to its `±0.7 rad` joint limit — a 40° nose-dive — on spawn.
2. **Soft torsional springs on the passive pivots**
   (`rocker_stiffness`, `bogie_stiffness` via the Gazebo `springStiffness`
   joint extension). Step 1 alone leaves pitch in *neutral* equilibrium — no
   restoring force, so it drifts. The springs supply the restoring torque and
   define the nominal level pose. They are the simplified differential.

Keep the springs **soft**: on the Moon a wheel carries only ~10 N, so terrain
torque on a rocker is only ~3 N·m. Too stiff and the mechanism goes rigid and
stops following the ground, which defeats the whole point of a rocker-bogie.

If you ever move the chassis CoM (add an arm, battery, payload), **move the
rocker axis with it** or re-add a static pitch torque.

The full differential is documented in Phase 8 as an upgrade path.

Per side the joints are:

| Joint | Type | Driven? | Axis |
|---|---|---|---|
| `{side}_rocker_joint` | revolute (±0.7 rad) | passive (damped) | Y |
| `{side}_bogie_joint`  | revolute (±0.7 rad) | passive (damped) | Y |
| `{side}_front_wheel_joint` | continuous | **driven** | Y |
| `{side}_mid_wheel_joint`   | continuous | **driven** | Y |
| `{side}_rear_wheel_joint`  | continuous | **driven** | Y |

10 joints total: 4 passive suspension pivots + 6 driven wheels.

Steering: there are no steering joints, so the rover **skid-steers** — all left
wheels turn at one speed, all right at another. `libgazebo_ros_diff_drive` does
this natively via `num_wheel_pairs = 3`.

Frame convention everywhere: **X forward, Y left, Z up.**

---

## 1. Geometry & mass reference

All values live in [`urdf/properties.xacro`](urdf/properties.xacro) — change one
number and the model + drive config stay consistent.

| Part | Value |
|---|---|
| Chassis (L×W×H) | 0.70 × 0.50 × 0.25 m, 25 kg |
| Wheel | r = 0.15 m, width 0.12 m, 1.5 kg each |
| Rocker arm mass | 1.2 kg | 
| Bogie arm mass | 0.9 kg |
| Half-track (centre→wheel) | 0.34 m → wheel separation 0.68 m |
| Wheelbase (front↔rear wheel) | ≈ 0.72 m |
| Ground clearance (chassis bottom) | ≈ 0.285 m |
| Wheel centres, X | front +0.38, mid −0.02, rear −0.34 |
| Rocker pivot (on base) | (0.00, ±0.26, 0.00) — **on the chassis CoM**, see §0 |
| Bogie pivot (on base) | (−0.14, ±0.26, −0.18) |
| Rocker / bogie spring | 80 / 40 N·m·rad⁻¹, damping 4.0 |
| Total mass | ≈ 38 kg |

Inertia tensors are computed analytically (box + cylinder) in
[`urdf/inertials.xacro`](urdf/inertials.xacro) — correct inertia is what keeps
Gazebo from jittering.

---

## 2. Package layout

```
lunar_rover/
├── package.xml                 # ament_cmake, exec deps
├── CMakeLists.txt              # installs urdf/ launch/ config/ worlds/
├── urdf/
│   ├── properties.xacro        # all dimensions/masses/dynamics
│   ├── materials.xacro         # RViz colours
│   ├── inertials.xacro         # box + wheel inertia macros
│   ├── wheel.xacro             # one driven wheel + contact surface
│   ├── rocker_bogie.xacro      # one full suspension side (macro)
│   ├── rover.gazebo.xacro      # drive plugin, joint-states, IMU, materials
│   └── rover.urdf.xacro        # top-level assembly (include this)
├── launch/
│   ├── display.launch.py       # RViz + joint sliders (no physics)
│   ├── gazebo.launch.py         # spawn in the default lunar world
│   └── gazebo_terrain.launch.py # spawn on the generated heightmap terrain
├── config/
│   └── rover.rviz              # RViz layout
├── worlds/
│   ├── lunar.world             # default: regolith + rocks + craters (self-contained)
│   └── lunar_terrain.world     # optional: rolling heightmap terrain
├── scripts/
│   └── make_heightmap.py       # procedural lunar terrain generator (numpy+pillow)
├── PLAN.md                     # this file
├── README.md                   # quickstart + full setup
├── LICENSE                     # MIT
└── .gitignore
```

---

## 3. Environment setup

### If you are on Windows (you are)
ROS 2 + Gazebo Classic run on Linux. Use **WSL2 with Ubuntu 22.04** (recommended)
or a native Ubuntu 22.04 machine / VM.

1. Install WSL2 + Ubuntu 22.04:
   ```powershell
   wsl --install -d Ubuntu-22.04
   ```
2. WSL2 on Windows 11 supports GUI apps (WSLg), so Gazebo and RViz windows just
   work. Update first: `sudo apt update && sudo apt upgrade`.
3. Copy this `lunar_rover` folder into the Linux filesystem (faster than
   `/mnt/c`). From WSL:
   ```bash
   mkdir -p ~/ros2_ws/src
   cp -r "/mnt/c/Users/sande/OneDrive/Desktop/Claude/lunar_rover" ~/ros2_ws/src/
   ```

### Install ROS 2 Humble + Gazebo Classic + tools
```bash
# ROS 2 Humble desktop (follow docs.ros.org if not already installed)
sudo apt install ros-humble-desktop

# Gazebo Classic 11 + ROS 2 integration
sudo apt install ros-humble-gazebo-ros-pkgs ros-humble-gazebo-plugins

# URDF/robot tooling + teleop + joint GUI
sudo apt install ros-humble-xacro \
                 ros-humble-robot-state-publisher \
                 ros-humble-joint-state-publisher-gui \
                 ros-humble-teleop-twist-keyboard \
                 liburdfdom-tools
```

**Done when:** `gazebo --version` prints 11.x and `ros2 --help` works.

---

## 4. Build

```bash
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select lunar_rover
source install/setup.bash
```

**Done when:** `colcon build` finishes with `Summary: 1 package finished`.

---

## 5. Validate the URDF before touching Gazebo

```bash
# Expand xacro -> flat URDF and run the structural checker
xacro $(ros2 pkg prefix lunar_rover)/share/lunar_rover/urdf/rover.urdf.xacro > /tmp/rover.urdf
check_urdf /tmp/rover.urdf
```

**Done when:** `check_urdf` prints the tree with root `base_link`, 4 suspension
links and 6 wheel links, and **no** "child link ... not found" errors.

Then view it with joint sliders (this needs no physics):
```bash
ros2 launch lunar_rover display.launch.py
```
Drag the `*_rocker_joint` / `*_bogie_joint` sliders — the arms and wheels should
swing about the Y pivots and stay connected. Spin the wheel joints — wheels
rotate about their axle. Fixed frame is `base_link`.

**Done when:** the model looks like a 6-wheeled rover and the suspension
articulates correctly in RViz.

---

## 6. Simulate in Gazebo

```bash
ros2 launch lunar_rover gazebo.launch.py
```

What should happen:
- Gazebo opens the dark "lunar" world with a step, a ramp and rocks.
- The rover spawns ~0.05 m above the ground and **settles gently** (low-gravity
  drop) onto all six wheels. The rocker/bogie arms take up a small angle.

**Done when:** the rover rests stable on six wheels without sinking, vibrating,
or launching itself.

### Drive it
In a second terminal:
```bash
source ~/ros2_ws/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```
Use `i` / `,` to go forward/back, `j` / `l` to turn. Start slow (the teleop `q`/`z`
keys scale speed). Drive at the step and ramp to watch the rocker-bogie keep the
wheels planted and the body pitch average out.

### Inspect the physics
```bash
ros2 topic list                       # /cmd_vel /odom /joint_states /imu /tf ...
ros2 topic echo /odom --once          # pose/twist from wheel odometry
ros2 topic echo /imu  --once          # orientation, angular vel, linear accel
ros2 topic echo /joint_states --once  # all 10 joint positions/velocities
ros2 run tf2_tools view_frames        # generates the TF tree PDF
```

**Done when:** `/odom` moves when you drive, `/imu` shows ~1.62 m/s² on Z at
rest, and `/joint_states` reports the passive pivots changing on obstacles.

---

## 7. Physics tuning guide

Everything below is a knob you already have in the files.

| Symptom | Fix | Where |
|---|---|---|
| **Rover nose-dives / tips onto its front face on spawn** (but looks fine in RViz) | chassis pitch is unconstrained — keep `rocker_px`/`rocker_pz` on the chassis CoM **and** keep `rocker_stiffness` > 0. See §0. | `urdf/properties.xacro` |
| Body sags/rocks slowly fore-aft while driving | raise `rocker_stiffness` (80→150) and/or `susp_damping` | `urdf/properties.xacro` |
| Suspension feels rigid, wheels lift off bumps | lower `rocker_stiffness` (80→40) and `bogie_stiffness` | `urdf/properties.xacro` |
| Rover jitters / vibrates at rest | raise solver `iters` (100→150), lower `max_step_size` (0.001→0.0005) | `worlds/lunar.world` |
| Wheels sink into ground | raise wheel `kp` (1e6→1e7); keep `minDepth` 0.001 | `urdf/wheel.xacro` |
| No traction / wheels spin in place | raise `mu1`,`mu2` (1.1→2.0) | `urdf/wheel.xacro` |
| Suspension bounces / oscillates | raise `susp_damping` (4.0→8.0) | `urdf/properties.xacro` |
| Rover tips over turning | lower speed; raise wheel `mu`; lower CoM (`chassis_hei`) | teleop / properties |
| Turns are sluggish (skid scrub) | reduce `mu2` (lateral) below `mu1`, e.g. mu1=1.5 mu2=0.8 | `urdf/wheel.xacro` |
| Want Earth gravity | set `<gravity>0 0 -9.81` | `worlds/lunar.world` |

Key physics facts baked in:
- **Lunar gravity 1.62 m/s²** → the rover weighs ~61 N total, ~10 N per wheel,
  so contact stiffness is deliberately high relative to load for a crisp stance.
- **dt = 1 ms, 100 ODE iterations** → stable stacked contacts for a 38 kg body.
- Wheel friction is anisotropic-capable via `fdir1`; start isotropic and split
  mu1/mu2 if you want realistic skid-steer scrub.

---

## 8. Roadmap / upgrades (in priority order)

1. **True differential (closed loop).** URDF can't; SDF can. After spawn, add a
   `revolute`/`gearbox` joint or a differential bar linking both rockers through
   the body, or write a small plugin/controller that sets
   `body_pitch = ½(θ_left + θ_right)`. Easiest first cut: a
   `libgazebo_ros_joint_state_publisher`-style plugin that couples the two rocker
   joint angles.
2. **ros2_control instead of the diff-drive plugin.** Add a
   `ros2_control` block + `gazebo_ros2_control` plugin and a
   `velocity_controllers/JointGroupVelocityController` (or a
   `diff_drive_controller` per side) for per-wheel command/feedback and better
   integration with Nav2. This replaces `rover.gazebo.xacro`'s drive plugin.
3. **Sensors.** Add a depth camera (`libgazebo_ros_camera`) and 2D/3D LiDAR
   (`libgazebo_ros_ray_sensor`) on a mast link for perception/SLAM.
4. **Corner steering (Ackermann-like).** Add steering revolute joints on the
   corner wheels for point-turns without scrub — closer to Curiosity/Perseverance.
5. **Terrain.** A generated heightmap world already ships
   (`worlds/lunar_terrain.world` + `scripts/make_heightmap.py`) with rolling
   hills and 3D craters. Next step: swap in a real regolith DEM for a specific
   landing site, and add multi-layer splat textures.
6. **Manipulator arm + solar panel** from the reference image, each as its own
   xacro macro with its own controllers.
7. **Navigation.** Bring up `slam_toolbox` + `nav2` once a LiDAR/odom + TF are in.

---

## 9. Troubleshooting

- **`xacro: command not found`** → `sudo apt install ros-humble-xacro`.
- **`substitution args not supported: find`** → you ran the raw `.xacro` through
  the wrong tool; always expand with `xacro file.xacro`.
- **Rover explodes on spawn** → almost always bad inertia or too-large timestep.
  Verify masses/inertias in `properties.xacro`; drop `max_step_size` to 0.0005.
- **Wheels don't respond to `/cmd_vel`** → confirm the topic
  (`ros2 topic info /cmd_vel`), that Gazebo is unpaused (spacebar), and joint
  names in `rover.gazebo.xacro` match the URDF (`left_front_wheel_joint`, …).
- **RViz shows no robot** → set Fixed Frame to `base_link`, and make sure
  RobotModel's Description Topic is `/robot_description`.
- **No GUI from WSL** → update WSL (`wsl --update`) so WSLg is active; test with
  `sudo apt install x11-apps && xeyes`.
- **`/odom` drifts on turns** → expected: skid-steer odometry from a diff-drive
  model is approximate. Fuse `/imu` (e.g. `robot_localization`) for heading.

---

## 10. One-glance command sequence

```bash
# build
cd ~/ros2_ws && colcon build --packages-select lunar_rover && source install/setup.bash
# check
xacro src/lunar_rover/urdf/rover.urdf.xacro > /tmp/rover.urdf && check_urdf /tmp/rover.urdf
# view
ros2 launch lunar_rover display.launch.py
# simulate
ros2 launch lunar_rover gazebo.launch.py
# drive (second terminal, after sourcing)
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```
