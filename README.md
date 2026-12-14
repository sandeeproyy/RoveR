# 🌑 Lunar Rover — 6-Wheel Rocker-Bogie (ROS 2 + Gazebo)

A physics-accurate **6-wheel rocker-bogie lunar rover** for **ROS 2 Humble +
Gazebo Classic 11**, driving on a **lunar surface** (1.62 m/s² gravity, harsh
sunlight, regolith, craters and rocks).

- Rocker-bogie suspension modeled as a URDF tree: passive, damped rocker +
  bogie pivots (simplified differential) so all six wheels track the terrain.
- Skid-steer drive over all 6 wheels (`libgazebo_ros_diff_drive`) → drive with
  `/cmd_vel`, get `/odom`, `/imu`, `/joint_states`, TF.
- Fully parametric xacro — tune the whole rover from one file.
- Two lunar worlds: an instant self-contained rock/crater scene, and an
  optional generated **heightmap terrain** with rolling hills and 3D craters.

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

The ROS 2 + Gazebo package below still uses the simplified parametric xacro rover.

---

## 1. Prerequisites

- **Ubuntu 22.04** (Jammy) — you have this dual-booted. ✅
- Internet access to install ROS 2 + Gazebo.

---

## 2. Install ROS 2 Humble + Gazebo Classic

If ROS 2 Humble isn't installed yet, set up the apt source (once):

```bash
sudo apt update && sudo apt install -y software-properties-common curl
sudo add-apt-repository universe -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
  -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" \
  | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
sudo apt update
```

Install ROS 2, Gazebo Classic, and the packages this project uses:

```bash
sudo apt install -y \
  ros-humble-desktop \
  ros-humble-gazebo-ros-pkgs \
  ros-humble-gazebo-plugins \
  ros-humble-xacro \
  ros-humble-robot-state-publisher \
  ros-humble-joint-state-publisher-gui \
  ros-humble-teleop-twist-keyboard \
  liburdfdom-tools \
  python3-colcon-common-extensions
```

Add ROS to every new shell:

```bash
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

**Check:** `gazebo --version` → 11.x, and `ros2 --help` works.

---

## 3. Get the code & build

```bash
# create a workspace and clone this repo into it
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/sandeeproyy/lunar-rover-rocker-bogie.git lunar_rover

# build
cd ~/ros2_ws
colcon build --packages-select lunar_rover
source install/setup.bash
```

**Check:** `Summary: 1 package finished`.

> Tip: add `source ~/ros2_ws/install/setup.bash` to `~/.bashrc` too, so the
> package is available in new terminals.

---

## 4. Inspect the model (RViz, no physics)

```bash
ros2 launch lunar_rover display.launch.py
```
Drag the `*_rocker_joint` / `*_bogie_joint` sliders — the suspension should
swing about the Y pivots and stay connected; the wheels spin about their axles.

---

## 5. Simulate on the Moon (Gazebo)

```bash
ros2 launch lunar_rover gazebo.launch.py
```
The rover spawns above the regolith and settles gently (low gravity) onto all
six wheels amid rocks and craters under harsh sunlight.

Drive it from a second terminal:

```bash
source ~/ros2_ws/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```
`i`/`,` forward-back, `j`/`l` turn, `k` stop. Drive at the step and ramp to
watch the rocker-bogie keep the wheels planted.

---

## 6. The lunar environment

**Default world — `worlds/lunar.world`** (used by `gazebo.launch.py`, no extra
setup):

- Moon gravity **1.62 m/s²**
- near-black space sky + very low ambient → **hard shadows** (no atmosphere)
- **regolith** ground with high friction
- **14 scattered rocks**, two **crater floors**, a **step** and a **ramp**

**Optional world — rolling heightmap terrain (`worlds/lunar_terrain.world`)**
with hills and 3D impact craters. Generate the terrain, rebuild, then launch:

```bash
# one-time: install the tiny generator deps
pip3 install numpy pillow

# generate heightmap + regolith textures into worlds/media/
cd ~/ros2_ws/src/lunar_rover
python3 scripts/make_heightmap.py

# rebuild so the generated PNGs get installed, then launch the terrain world
cd ~/ros2_ws && colcon build --packages-select lunar_rover && source install/setup.bash
ros2 launch lunar_rover gazebo_terrain.launch.py
```

Regenerate different terrain any time with `--seed`:
`python3 scripts/make_heightmap.py --seed 7`

---

## 7. Topics

| Topic | Type | Direction |
|---|---|---|
| `/cmd_vel` | `geometry_msgs/Twist` | in (drive) |
| `/odom` | `nav_msgs/Odometry` | out |
| `/imu` | `sensor_msgs/Imu` | out |
| `/joint_states` | `sensor_msgs/JointState` | out (all 10 joints) |
| `/tf`, `/tf_static` | TF | out |

---

## 8. Repository layout

```
urdf/        parametric rover (properties, inertials, wheel, rocker_bogie,
             gazebo plugins/IMU, top-level rover.urdf.xacro)
launch/      display.launch.py, gazebo.launch.py, gazebo_terrain.launch.py
worlds/      lunar.world (default), lunar_terrain.world (heightmap)
scripts/     make_heightmap.py (procedural lunar terrain generator)
config/      rover.rviz
PLAN.md      detailed build/physics/tuning/roadmap
cad_model/   CAD-exported URDF, STL meshes and mass properties (Fusion)
mujoco_sim/  MuJoCo lunar test campaign + report generator
docs/        design calculations, drill design, FEA load cases
```

---

## 9. Tuning & troubleshooting

Common issues (rover jitters, wheels sink, no traction, sluggish turns, GUI on
Wayland, etc.) and the exact knob to turn are in **[PLAN.md](PLAN.md) §7–§9**.

Quick validation of the URDF before Gazebo:

```bash
xacro ~/ros2_ws/src/lunar_rover/urdf/rover.urdf.xacro > /tmp/rover.urdf
check_urdf /tmp/rover.urdf
```

## License
MIT — see [LICENSE](LICENSE).
