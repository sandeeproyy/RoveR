"""All numbers the lunar simulation uses, in one place.

Units: metres, kilograms, seconds, radians, newtons.
Frame: X forward (drill end), Y left, Z up. Ground at Z = 0 in the CAD pose.

Rover geometry and link inertias come from cad_model/lunar_rover.urdf
(exported from Fusion ROVER_MASTER_REV00). Values marked ASSUMPTION are
engineering estimates: change them here and every test picks them up.
"""
import math
import os
from pathlib import Path

# Which design to simulate: "as_built" = the Fusion master exactly; "improved" =
# the changes from the design study (design_study.py, DESIGN_CHANGES below).
DESIGN = os.environ.get("ROVER_DESIGN", "as_built")

ROOT = Path(__file__).resolve().parent
MESH_DIR = (ROOT.parent / "cad_model" / "meshes").resolve()
RESULTS_DIR = ROOT / ("results" if DESIGN == "as_built" else f"results_{DESIGN}")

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
# wheel-lunar-v2 as in ROVER_MASTER_REV00 (PA12-CF in the CAD, 133.8 g + 8.6 g hub)
WHEEL_RADIUS_CAD = 0.0515  # to the grouser tips (OD 103 mm) as in the CAD
WHEEL_SCALE = 2.0 if DESIGN == "improved" else 1.0   # wheels scaled radially (1.0 = as in the CAD)
WHEEL_RADIUS = WHEEL_RADIUS_CAD * WHEEL_SCALE
RIM_RADIUS = 0.0445 * WHEEL_SCALE   # rim outer radius (rim 3 mm, grousers 7 mm tall in the CAD)
WHEEL_HALF_WIDTH = 0.035 # 70 mm tread
TREAD_OFFSET = 0.0125    # tread centre is 12.5 mm outboard of the wheel link origin
N_GROUSERS = 24
GROUSER_THICK = 0.003    # 3 mm
USE_GROUSERS = True      # primitive wheels only: False -> smooth cylinders
USE_CAD_COLLISION = True # contact shapes built from the CAD meshes (collision/hulls.json, see make_collision.py)
TRACK = 0.473            # tread centre-to-centre, left to right (CAD)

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
DRIVE_SPEED = 0.15                # m/s, default test speed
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
# The URDF is the Fusion assembly ROVER_MASTER_REV00 as modelled: 16.61 kg incl.
# the drill sampler (drill_mast link, 3.41 kg), covers and sample store.  Not in
# the CAD yet: battery and electronics/wiring. They are added as lumped masses
# fixed to the chassis.  ASSUMPTION (change here when they are modelled).
# name, mass kg, (x, y, z) m, box half-sizes for inertia + drawing
PAYLOADS = [   # positions as modelled in Fusion since 2026-12-14 (battery-pack-3S, electronics-box)
    ("battery", 1.50, (-0.134, 0.0, 0.219), (0.070, 0.050, 0.030)),        # 140x100x60 mm on the base plate
    ("electronics_misc", 0.50, (-0.134, 0.0, 0.267), (0.055, 0.040, 0.015)),  # 110x80x30 mm above the battery
]
CHUTE_AWAY = -0.872665            # rad, chute tilted away (CAD joint "chute-tilt" limit -50 deg)

# Drill: auger axis position (auger-25mm in the CAD: x 320, y 0 mm) and loads (analysis/drill_sampler_design.md)
DRILL_AXIS_XY = (0.320, 0.0)
DRILL_THRUST_MAX = 74.0           # N, the Earth-gravity design value
DRILL_TORQUE_STALL = 1.0          # N*m, 300 rpm auger motor stall
# Thrust the drill controller may apply (feed current limit on the NEMA17). As built the
# design value; improved: limited to what the rover's lunar weight can react (drill test).
DRILL_THRUST_LIMIT = 10.0 if DESIGN == "improved" else DRILL_THRUST_MAX

# Drill mechanism (cad_model/split_drill.py): mast fold, lead-screw feed, auger spin, chute
MAST_KP, MAST_KV, MAST_TORQUE = 300.0, 10.0, 20.0     # fold worm gearmotors: stiff, non-back-drivable
MAST_RATE = 0.25                  # rad/s fold / deploy speed
FEED_KP, FEED_KV = 20000.0, 300.0  # lead screw + NEMA17 position loop; force limited to DRILL_THRUST_LIMIT
FEED_SPEED = 0.010                # m/s max feed (Tr8x2 lead screw, 300 rpm)
AUGER_SPEED = 31.4                # rad/s (300 rpm)
AUGER_KV = 0.05                   # N*m per rad/s
CHUTE_KP, CHUTE_KV, CHUTE_TORQUE = 0.5, 0.02, 0.2   # MG90S servo
AUGER_LENGTH = 0.265              # m, carriage underside to auger tip
# Soil model for the auger (rigid ground can't be drilled). ASSUMPTION - tune with tests in simulant:
SOIL_F0 = 1.0                     # N to start penetrating with the auger turning
SOIL_K = 30.0                     # N per m of depth (packed regolith gets harder with depth)
SOIL_C = 400.0                    # N*s/m, rate resistance (sets the penetration speed)
SOIL_NOSPIN = 6.0                 # resistance x6 when the auger is not turning
SOIL_WITHDRAW = 0.5               # N, friction pulling the auger out
SOIL_T0, SOIL_TK = 0.05, 2.0      # auger torque: N*m + N*m per m of depth

DESIGN_CHANGES = {
    "as_built": [],
    "improved": [
        "Wheels 206 mm diameter (was 103 mm), same 70 mm tread, 24 grousers scaled to 14 mm; wheel mass "
        "scaled with area (4 x 142 g = 570 g each). Climbing a step needs a wheel radius larger than the step: "
        "103 mm wheels stop at 50 mm, 155 mm wheels at 80 mm, 206 mm wheels clear 100 mm (design_study.py).",
        "Drill feed thrust limited to 10 N by the feed motor current limit (was 74 N, an Earth value). "
        "The rover weighs about 30-35 N on the Moon; above about 14 N of thrust a wheel lifts off.",
        "Drive speed capped at 0.32 m/s in software (MAX_DRIVE_SPEED; requirement MR-07 <= 0.35 m/s): with "
        "206 mm wheels the 60 rpm motors could reach 0.65 m/s.",
        "Kept: 60 rpm gearmotors (peak torque stays below 40 % of stall with the bigger wheels), mass, "
        "drive speed. Slower driving (0.08 m/s) and 5 kg of ballast were tested and changed nothing: "
        "climbing and slope holding are limited by traction (friction), which scales with weight.",
    ],
}

# ---------------------------------------------------------------- requirements
REQ_OBSTACLE = 0.100              # m, climb obstacles up to 100 mm
REQ_SLOPE_DEG = 30.0              # climb / cross 30 deg slopes
REQ_DRILL_DEPTH = 0.150           # m (not simulated: soil cutting)
