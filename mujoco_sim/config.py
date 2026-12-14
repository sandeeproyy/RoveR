"""All numbers the lunar simulation uses, in one place.

Units: metres, kilograms, seconds, radians, newtons.
Frame: X forward (drill end), Y left, Z up. Ground at Z = 0 in the CAD pose.

Rover geometry and link inertias come from cad_model/lunar_rover.urdf
(exported from Fusion ROVER_MASTER_REV00). Values marked ASSUMPTION are
engineering estimates: change them here and every test picks them up.
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MESH_DIR = (ROOT.parent / "cad_model" / "meshes").resolve()
RESULTS_DIR = ROOT / "results"

# ---------------------------------------------------------------- environment
G_MOON = 1.62            # m/s^2
G_EARTH = 9.807
TIMESTEP = 0.001         # s, physics step
CONTROL_DT = 0.01        # s, motor controller update
LOG_DT = 0.02            # s, data logging (50 Hz)

# Contact with the ground. MuJoCo terrain is rigid: there is no sinkage.
# Lunar regolith gives a traction coefficient of roughly 0.5-0.7 for a
# grousered wheel on compacted soil (Apollo LRV / Lunokhod data).  ASSUMPTION
FRICTION_REGOLITH = 0.60          # sliding friction, wheel on regolith
FRICTION_LOOSE = 0.45             # "loose regolith" sensitivity case
FRICTION_ROCK = 0.80              # wheel on rock / step edge
TORSIONAL_FRICTION = 0.005
ROLLING_FRICTION = 0.0001
# soft-ish contact so the ground behaves a little like packed regolith
SOLREF = (0.010, 1.0)             # contact time constant (s) and damping ratio: packed regolith
SOLIMP = (0.9, 0.95, 0.001, 0.5, 2.0)

# ---------------------------------------------------------------- wheels
# wheel-lunar-v2 (PETG), dimensions measured in Fusion
WHEEL_RADIUS = 0.0515    # to the grouser tips (OD 103 mm)
RIM_RADIUS = 0.0445      # rim outer radius (rim 3 mm, grousers 7 mm tall)
WHEEL_HALF_WIDTH = 0.035 # 70 mm tread
TREAD_OFFSET = 0.0125    # tread centre is 12.5 mm outboard of the wheel link origin
N_GROUSERS = 24
GROUSER_THICK = 0.003    # 3 mm
USE_GROUSERS = True      # primitive wheels only: False -> smooth cylinders
USE_CAD_COLLISION = True # contact shapes built from the CAD meshes (collision/hulls.json, see make_collision.py)
TRACK = 0.473            # tread centre-to-centre, left to right (v2 wheels)

# ---------------------------------------------------------------- drive motors
# 37 mm 12 V metal gearmotor, 60 rpm version (decision 2026-12-13).
MOTOR_STALL_TORQUE = 3.9          # N*m at the wheel
MOTOR_NO_LOAD_SPEED = 2 * math.pi # rad/s (60 rpm)
MOTOR_RATED_TORQUE = 1.0          # N*m (continuous)
MOTOR_VOLTAGE = 12.0
MOTOR_STALL_CURRENT = 5.5         # A   ASSUMPTION (typical for this motor size)
MOTOR_NO_LOAD_CURRENT = 0.3       # A   ASSUMPTION
WHEEL_KV = 6.0                    # N*m per rad/s, speed-loop gain (implicit, stable)
BRAKE_TORQUE = 2 * 3.9            # N*m a parked, non-back-drivable gearbox holds  ASSUMPTION
PARK_KP = 60.0                    # N*m/rad, parked position hold
DRIVE_SPEED = 0.15                # m/s, default test speed (max 0.32)
DRIVE_ACCEL = 0.25                # m/s^2, speed ramp of the wheel controller
NOSLIP_ITERATIONS = 5             # hard friction (no creep near the friction limit)
SMOOTH_S = 0.2                    # s, moving average for wheel loads / torques in the metrics

# ---------------------------------------------------------------- suspension
ROCKER_LIMIT = 0.139626           # +/- 8 deg (dome nut clearance)
BOGIE_LIMITS = (-0.420624, 0.539307)
JOINT_DAMPING = 0.05              # wheel / gear joints
SUSP_DAMPING = 0.5                # N*m*s/rad, rocker and bogie pivots (bearings + cables)
EQ_SOLREF = (0.005, 1.0)          # differential coupling stiffness

# ---------------------------------------------------------------- extra masses
# The URDF (11.82 kg) has no drill, battery or electronics.  Add them as
# lumped masses fixed to the chassis so the rover matches the design case:
# 18.14 kg, CoG x = 56.6 mm (analysis/design_calcs.py).
# name, mass kg, (x, y, z) m, box half-sizes for inertia + drawing
PAYLOADS = [
    # drill sampler v2 (mast stowed): 3.71 kg, CoG over the front axle
    ("drill_sampler", 3.71, (0.287, 0.0, 0.498), (0.06, 0.06, 0.15)),
    # battery behind the mid axle (recommended placement)
    ("battery", 1.50, (-0.150, 0.0, 0.200), (0.07, 0.05, 0.03)),
    # electronics, wiring, sample box: mass and x are computed in rover_model so the
    # rover totals DESIGN_MASS with its CoG at DESIGN_XCG (None = computed)
    ("electronics_misc", None, (None, 0.0, 0.250), (0.06, 0.06, 0.03)),
]
DESIGN_MASS = 18.14
DESIGN_XCG = 0.0566

# Drill: auger axis position and loads (analysis/drill_sampler_design.md)
DRILL_AXIS_XY = (0.320, 0.0)
DRILL_THRUST_MAX = 74.0           # N, the Earth-gravity design value
DRILL_TORQUE_STALL = 1.0          # N*m, 300 rpm auger motor stall

# ---------------------------------------------------------------- requirements
REQ_OBSTACLE = 0.100              # m, climb obstacles up to 100 mm
REQ_SLOPE_DEG = 30.0              # climb / cross 30 deg slopes
REQ_DRILL_DEPTH = 0.150           # m (not simulated: soil cutting)
