"""All numbers the lunar simulation uses, in one place.

Units: metres, kilograms, seconds, radians, newtons.
Frame: X forward (drill end), Y left, Z up. Ground at Z = 0 in the CAD pose.

Rover geometry and link inertias come from cad_model/lunar_rover_rev01.urdf
(exported from Fusion Rover_Final.f3z / ROVER_final.step). Values marked
ASSUMPTION are engineering estimates: change them here and every test picks
them up.
"""
import math
from pathlib import Path

DESIGN = "rev01"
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
# REV01 wheel-lunar-v2 (PETG tire 0.617962 kg + 6063-T5 hub 0.008602 kg =
# 0.626564 kg each): 206.29 mm over 24 grousers (contact radius 103.15 mm),
# 70 mm tread. There are no drive sleeves or adapter plates in the final export.
# The URDF collision is a smooth cylinder at the grouser-tip radius; the
# MuJoCo campaign uses the same rim radius + 24 grouser boxes as primitives so
# the rover can key onto step edges as the real wheel does.
WHEEL_RADIUS_CAD = 0.10315  # to the grouser tips (206.3 mm OD) as in the REV01 CAD
WHEEL_SCALE = 1.0           # REV01 already has the 206 mm wheels
WHEEL_RADIUS = WHEEL_RADIUS_CAD * WHEEL_SCALE
RIM_RADIUS = 0.0891         # rim outer radius (grousers 14 mm tall in the CAD)
WHEEL_HALF_WIDTH = 0.035    # 70 mm tread
TREAD_OFFSET = 0.00625      # tread centre is 6.25 mm outboard of the wheel link origin
N_GROUSERS = 24
GROUSER_THICK = 0.003       # 3 mm
USE_GROUSERS = True         # primitive wheels only: False -> smooth cylinders
USE_CAD_COLLISION = True    # convex hulls for non-wheel links (collision/hulls.json, see make_collision.py)
TRACK = 0.473               # tread centre-to-centre, left to right (CAD)

# ---------------------------------------------------------------- drive motors
# Final 177 g gearmotor (parts list: Gearmotor 37mm 177g, equivalent density).
# The URDF keeps the selected IG32-class ratings as conservative caps:
# effort 6.865 N*m = rated torque (continuous max 7.355, break 9.807,
# stall > 19.61); velocity 3.141593 rad/s = 30 rpm rated speed.
# Replace these ratings if the final 177 g motor has a different datasheet.
MOTOR_STALL_TORQUE = 6.865        # N*m, max wheel torque used (URDF effort = rated torque)
MOTOR_NO_LOAD_SPEED = 3.141593    # rad/s (30 rpm rated speed; URDF velocity)
MOTOR_RATED_TORQUE = 6.865        # N*m (continuous)
MOTOR_VOLTAGE = 12.0
MOTOR_STALL_CURRENT = 5.5         # A   ASSUMPTION (typical for this motor size)
MOTOR_NO_LOAD_CURRENT = 0.3       # A   ASSUMPTION
WHEEL_KV = 6.0                    # N*m per rad/s, speed-loop gain (implicit, stable)
BRAKE_TORQUE = 2 * MOTOR_STALL_TORQUE   # N*m a parked, non-back-drivable gearbox holds  ASSUMPTION
PARK_KP = 60.0                    # N*m/rad, parked position hold
DRIVE_SPEED = 0.30                # m/s, default test / demo speed (0.32 m/s software cap, 0.324 m/s physical)
MAX_DRIVE_SPEED = 0.32            # m/s, software speed cap (requirement MR-07: max speed <= 0.35 m/s)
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
# REV01 includes the final battery (1.500 kg), electronics box (0.500 kg) and
# covers in base_link, so no lumped payloads are added. The mechanism is kept
# for future sensitivity studies: list of (name, mass kg, (x, y, z) m, box half-sizes).
PAYLOADS = []

CHUTE_AWAY = -0.872665            # rad, chute tilted away (REV01 chute_tilt_joint lower limit -50 deg)

# Drill: auger axis position in base_link (x 320, y 0 mm) and loads
# (docs/analysis/drill_sampler_design.md, cad_model/joint_table.csv).
DRILL_AXIS_XY = (0.320, 0.0)
DRILL_THRUST_MAX = 10.0           # N, REV01 design feed-thrust limit (drill_feed_joint effort)
DRILL_TORQUE_STALL = 0.981        # N*m, REV01 auger motor effort (10 kg*cm continuous class)
DRILL_THRUST_LIMIT = 10.0         # N, feed controller force limit

# Drill mechanism (REV01 URDF: mast_fold, drill_feed, auger_spin, chute_tilt)
MAST_KP, MAST_KV, MAST_TORQUE = 300.0, 10.0, 7.0      # fold worm gearmotors: stiff, non-back-drivable
MAST_RATE = 0.5                   # rad/s fold / deploy speed (URDF velocity placeholder)
FEED_KP, FEED_KV = 20000.0, 300.0  # lead screw + NEMA17 position loop; force limited to DRILL_THRUST_LIMIT
FEED_SPEED = 0.010                # m/s max feed (URDF velocity placeholder)
AUGER_SPEED = 31.415927           # rad/s (300 rpm)
AUGER_KV = 0.05                   # N*m per rad/s
CHUTE_KP, CHUTE_KV, CHUTE_TORQUE = 0.5, 0.02, 0.2   # MG90S servo
AUGER_LENGTH = 0.15275            # m, auger link origin to drill tip (mesh min z = -152.75 mm)
# Soil model for the auger (rigid ground can't be drilled). ASSUMPTION - tune with tests in simulant:
SOIL_F0 = 1.0                     # N to start penetrating with the auger turning
SOIL_K = 30.0                     # N per m of depth (packed regolith gets harder with depth)
SOIL_C = 400.0                    # N*s/m, rate resistance (sets the penetration speed)
SOIL_NOSPIN = 6.0                 # resistance x6 when the auger is not turning
SOIL_WITHDRAW = 0.5               # N, friction pulling the auger out
SOIL_T0, SOIL_TK = 0.05, 2.0      # auger torque: N*m + N*m per m of depth

# REV01 is the single current design (the REV00 as-built/improved switch and
# design study are historical; old results remain in docs/simulation/).
DESIGN_CHANGES = {"rev01": []}

# ---------------------------------------------------------------- requirements
REQ_OBSTACLE = 0.100              # m, climb obstacles up to 100 mm
REQ_SLOPE_DEG = 30.0              # climb / cross 30 deg slopes
REQ_DRILL_DEPTH = 0.150           # m (not simulated: soil cutting)
