"""Build the MuJoCo (MJCF) model of the REV01 rover from cad_model/lunar_rover_rev01.urdf.

The URDF is read at run time, so a re-export from Fusion is picked up
automatically. What this adds on top of the URDF:
  * the bevel differential as equality constraints (left rocker = -right,
    gear = 0.5 x right), which MuJoCo enforces exactly;
  * contact shapes: rim + grouser primitives for the wheels, two boxes for the
    chassis, and one convex hull per remaining CAD link mesh (collision/hulls.json,
    make_collision.py), or simple primitives if that file is missing;
  * optional lumped payloads (config.PAYLOADS; empty for REV01 because the
    battery and electronics are in base_link in the CAD);
  * one torque-limited speed-controlled actuator per wheel and four drill actuators.
"""
import json
import math
import xml.etree.ElementTree as ET

import numpy as np

import config as C

URDF_PATH = C.ROOT.parent / "cad_model" / "lunar_rover_rev01.urdf"

WHEELS = ["wheel_front_left", "wheel_mid_left", "wheel_rear_left",
          "wheel_front_right", "wheel_mid_right", "wheel_rear_right"]
LEFT_WHEELS = WHEELS[:3]
RIGHT_WHEELS = WHEELS[3:]

# Visual-only colours (the REV01 URDF carries no material blocks).
LINK_COLORS = {
    "base_link": "0.72 0.74 0.78 1",
    "rocker_right": "0.25 0.36 0.52 1",
    "rocker_left": "0.25 0.36 0.52 1",
    "bogie_right": "0.31 0.43 0.60 1",
    "bogie_left": "0.31 0.43 0.60 1",
    "diff_gear": "0.58 0.58 0.60 1",
    "drill_mast": "0.78 0.79 0.82 1",
    "drill_carriage": "0.50 0.34 0.24 1",
    "auger": "0.68 0.69 0.72 1",
    "transfer_chute": "0.92 0.55 0.16 1",
}

# base_link collision boxes in the base_link frame (metres), approximating the
# chassis hull and the front hinge / fold-gearmotor cluster (REV01 geometry).
BASE_BOXES = [
    ("base_link_collision_chassis", (0.0100, -0.0002, 0.2937), (0.2466, 0.1375, 0.0624)),
    ("base_link_collision_hinge", (0.26135, 0.0, 0.3917), (0.02535, 0.117, 0.0717)),
]


def _f(s):
    return [float(v) for v in s.split()]


def _fmt(v):
    return " ".join(f"{x:.6g}" for x in v)


def parse_urdf(path=URDF_PATH):
    root = ET.parse(path).getroot()
    links, joints = {}, {}
    for ln in root.findall("link"):
        name = ln.get("name")
        inert = ln.find("inertial")
        I = inert.find("inertia")
        vis = ln.find("visual")
        visuals = []
        for v in ln.findall("visual"):
            me = v.find("geometry/mesh")
            if me is None:
                continue
            mat = v.find("material")
            col = mat.find("color") if mat is not None else None
            visuals.append(dict(file=me.get("filename").split("/")[-1],
                                material=mat.get("name") if mat is not None else "frame",
                                rgba=col.get("rgba") if col is not None else None))
        links[name] = dict(
            visuals=visuals,
            mass=float(inert.find("mass").get("value")),
            com=_f(inert.find("origin").get("xyz")),
            inertia=[float(I.get(k)) for k in ("ixx", "iyy", "izz", "ixy", "ixz", "iyz")],
            mesh=vis.find("geometry/mesh").get("filename").split("/")[-1] if vis is not None else None,
            mesh_origin=_f(vis.find("origin").get("xyz")) if vis is not None else [0, 0, 0],
        )
    for jn in root.findall("joint"):
        lim = jn.find("limit")
        mim = jn.find("mimic")
        dyn = jn.find("dynamics")
        joints[jn.get("name")] = dict(
            type=jn.get("type"),
            parent=jn.find("parent").get("link"),
            child=jn.find("child").get("link"),
            origin=_f(jn.find("origin").get("xyz")),
            axis=_f(jn.find("axis").get("xyz")) if jn.find("axis") is not None else [0, 0, 1],
            lower=float(lim.get("lower")) if lim is not None and lim.get("lower") else None,
            upper=float(lim.get("upper")) if lim is not None and lim.get("upper") else None,
            effort=float(lim.get("effort")) if lim is not None and lim.get("effort") else None,
            velocity=float(lim.get("velocity")) if lim is not None and lim.get("velocity") else None,
            damping=float(dyn.get("damping")) if dyn is not None and dyn.get("damping") is not None else None,
            mimic=(mim.get("joint"), float(mim.get("multiplier", 1)), float(mim.get("offset", 0)))
            if mim is not None else None,
        )
    return links, joints


def link_origins(joints):
    origin = {"base_link": np.zeros(3)}
    pending = dict(joints)
    while pending:
        for jn, j in list(pending.items()):
            if j["parent"] in origin:
                origin[j["child"]] = origin[j["parent"]] + np.array(j["origin"])
                del pending[jn]
    return origin


def payloads(links=None, joints=None):
    """Lumped masses not modelled in the CAD (config.PAYLOADS)."""
    return list(C.PAYLOADS)


# ------------------------------------------------------------------ collisions
HULLS_PATH = C.ROOT / "collision" / "hulls.json"


def _wheel_scale(link):
    """Mesh scale; wheels are scaled radially (x, z) in wheel-size design studies."""
    k = getattr(C, "WHEEL_SCALE", 1.0) if link.startswith("wheel") else 1.0
    return f"{0.001 * k:.6g} 0.001 {0.001 * k:.6g}"


def load_hulls():
    if C.USE_CAD_COLLISION and HULLS_PATH.exists():
        h = json.loads(HULLS_PATH.read_text())
        k = getattr(C, "WHEEL_SCALE", 1.0)
        if k != 1.0:
            for ln in h:
                if ln.startswith("wheel"):
                    h[ln] = [[[p[0] * k, p[1], p[2] * k] for p in hull] for hull in h[ln]]
        return h
    return None

ROBOT_COL = 'contype="1" conaffinity="2"'     # robot touches terrain only
VIS_ONLY = 'contype="0" conaffinity="0" group="1"'


def _wheel_geoms(name):
    """Rim cylinder (+ grousers) about the local Y axis, centred on the tread."""
    out = []
    w = C.WHEEL_HALF_WIDTH
    yo = C.TREAD_OFFSET * (1 if name.endswith("left") else -1)
    if C.USE_GROUSERS:
        out.append(f'<geom name="{name}_rim" class="wheel" type="cylinder" size="{C.RIM_RADIUS} {w}" '
                   f'pos="0 {yo} 0" euler="1.5707963 0 0"/>')
        h = (C.WHEEL_RADIUS - C.RIM_RADIUS) / 2 + 0.0005      # radial half-height, small overlap
        rc = C.WHEEL_RADIUS - h
        for k in range(C.N_GROUSERS):
            a = 2 * math.pi * k / C.N_GROUSERS
            out.append(
                f'<geom name="{name}_g{k}" class="wheel" type="box" '
                f'size="{C.GROUSER_THICK / 2:.5f} {w:.5f} {h:.5f}" '
                f'pos="{rc * math.sin(a):.6f} {yo} {rc * math.cos(a):.6f}" euler="0 {a:.6f} 0"/>')
    else:
        out.append(f'<geom name="{name}_rim" class="wheel" type="cylinder" size="{C.WHEEL_RADIUS} {w}" '
                   f'pos="0 {yo} 0" euler="1.5707963 0 0"/>')
    return out


def _arm_capsules(link, links, joints):
    """Capsules along the rocker and bogie arms, at the arm's own Y offset."""
    y = links[link]["com"][1]
    r = 0.016
    caps = []
    kids = [j for j in joints.values() if j["parent"] == link and j["type"] != "fixed"]
    for j in kids:
        ox, oy, oz = j["origin"]
        # stop short of the wheel axle so the capsule sits on the arm, not in the tyre
        if j["child"].startswith("wheel"):
            L = math.hypot(ox, oz)
            s = max(0.0, (L - C.WHEEL_RADIUS - 0.01) / L)
            ox, oz = ox * s, oz * s
        caps.append(f'<geom class="arm" type="capsule" size="{r}" fromto="0 {y:.4f} 0 {ox:.4f} {y:.4f} {oz:.4f}"/>')
    return caps


# ------------------------------------------------------------------ model text
def rover_parts(use_meshes=True):
    """Return dict of MJCF snippets: assets, defaults, body, actuators, equality."""
    links, joints = parse_urdf()

    children = {}
    for jn, j in joints.items():
        children.setdefault(j["parent"], []).append((jn, j))

    assets = []
    mats = {}
    if use_meshes:
        for ln, L in links.items():
            for k, v in enumerate(L["visuals"]):
                assets.append(f'<mesh name="m_{ln}_{k}" file="{v["file"]}" scale="{_wheel_scale(ln)}"/>')
                if v["rgba"]:
                    mats[v["material"]] = v["rgba"]
    for mn, rgba in mats.items():
        spec = "0.5" if "steel" in mn or "alumin" in mn or mn == "brass" else "0.15"
        assets.append(f'<material name="mat_{mn}" rgba="{rgba}" specular="{spec}" shininess="0.4"/>')
    for ln in links:
        rgba = ("0.13 0.13 0.14 1" if ln.startswith("wheel")
                else LINK_COLORS.get(ln, "0.72 0.74 0.78 1"))
        spec = "0.15" if ln.startswith("wheel") else "0.35"
        assets.append(f'<material name="link_{ln}" rgba="{rgba}" specular="{spec}" shininess="0.35"/>')
    hulls = load_hulls()
    if hulls:
        for ln, hl in hulls.items():
            for k, h in enumerate(hl):
                v = " ".join(f"{c:.6f}" for p in h for c in p)
                assets.append(f'<mesh name="c_{ln}_{k}" vertex="{v}"/>')
    assets.append('<material name="frame" rgba="0.72 0.74 0.78 1"/>')
    assets.append('<material name="wheelmat" rgba="0.15 0.15 0.16 1"/>')
    assets.append('<material name="payload" rgba="0.80 0.50 0.15 1"/>')
    assets.append('<material name="drillmat" rgba="0.55 0.60 0.70 1"/>')

    defaults = f"""
    <default class="rover">
      <joint damping="{C.JOINT_DAMPING}" armature="0.0005"/>
      <default class="wheel">
        <geom {ROBOT_COL} material="wheelmat" group="{3 if use_meshes else 0}" friction="0.1 {C.TORSIONAL_FRICTION} {C.ROLLING_FRICTION}"
              condim="6" mass="0" solref="{C.SOLREF[0]} {C.SOLREF[1]}" solimp="{' '.join(str(v) for v in C.SOLIMP)}"/>
      </default>
      <default class="arm">
        <geom {ROBOT_COL} material="frame" friction="0.1 0.005 0.0001" condim="3" mass="0" group="3"
              solref="{C.SOLREF[0]} {C.SOLREF[1]}" solimp="{' '.join(str(v) for v in C.SOLIMP)}"/>
      </default>
      <default class="vis">
        <geom {VIS_ONLY} material="frame" mass="0"/>
      </default>
    </default>"""

    def body_xml(link, pos, joint=None, indent="    "):
        L = links[link]
        cc = '' if joint is None else ' childclass="rover"'
        s = [f'{indent}<body name="{link}" pos="{_fmt(pos)}"{cc}>']
        if joint is None:
            s.append(f'{indent}  <freejoint name="root"/>')
        elif joint[1]["type"] == "fixed":
            pass
        else:
            jn, j = joint
            ax = _fmt(j["axis"])
            jd = j.get("damping")
            if j["type"] == "continuous":
                damp = jd if jd is not None else C.JOINT_DAMPING
                s.append(f'{indent}  <joint name="{jn}" type="hinge" axis="{ax}" damping="{damp}"/>')
            elif j["type"] == "prismatic":
                damp = jd if jd is not None else 1.0
                s.append(f'{indent}  <joint name="{jn}" type="slide" axis="{ax}" limited="true" '
                         f'range="{j["lower"]:.6f} {j["upper"]:.6f}" damping="{damp}" armature="0.01"/>')
            else:
                lo, hi = j["lower"], j["upper"]
                if jn.startswith("rocker"):
                    lo, hi = -C.ROCKER_LIMIT, C.ROCKER_LIMIT
                if jn.startswith("bogie"):
                    lo, hi = C.BOGIE_LIMITS
                if jn.startswith("diff"):          # follows the rockers through the equality;
                    lo, hi = 1.25 * lo, 1.25 * hi  # keep its own stop out of the way
                damp = C.SUSP_DAMPING if jn.startswith(("rocker", "bogie")) else C.JOINT_DAMPING
                s.append(f'{indent}  <joint name="{jn}" type="hinge" axis="{ax}" limited="true" '
                         f'range="{lo:.6f} {hi:.6f}" damping="{damp}"/>')
        mass, inertia = L["mass"], L["inertia"]
        k = getattr(C, "WHEEL_SCALE", 1.0)
        if link.startswith("wheel") and k != 1.0:       # scaled wheel: mass ~ k^2 (same section), inertia ~ k^4
            mass, inertia = mass * k ** 2, [v * k ** 4 for v in inertia]
        s.append(f'{indent}  <inertial pos="{_fmt(L["com"])}" mass="{mass:.5f}" '
                 f'fullinertia="{_fmt(inertia)}"/>')
        if use_meshes:
            for k, v in enumerate(L["visuals"]):
                mat = f'mat_{v["material"]}' if v["rgba"] else f'link_{link}'
                s.append(f'{indent}  <geom class="vis" type="mesh" mesh="m_{link}_{k}" material="{mat}"/>')
        # collision shapes: wheel primitives, base boxes, convex CAD pieces for the other links
        if link.startswith("wheel"):
            s += [indent + "  " + g for g in _wheel_geoms(link)]
        elif link == "base_link":
            for bname, bpos, bsize in BASE_BOXES:
                s.append(f'{indent}  <geom name="{bname}" class="arm" type="box" size="{_fmt(bsize)}" pos="{_fmt(bpos)}"/>')
        elif link == "auger":
            pass                                                   # the auger meets the soil model, not the ground
        elif hulls and link in hulls:
            for k in range(len(hulls[link])):
                s.append(f'{indent}  <geom class="arm" type="mesh" mesh="c_{link}_{k}"/>')
        elif link.startswith(("rocker", "bogie")):
            s += [indent + "  " + g for g in _arm_capsules(link, links, joints)]
        if link == "base_link":
            if not use_meshes:
                s.append(f'{indent}  <geom class="vis" type="box" size="0.246 0.135 0.06" pos="0.010 0 0.242"/>')
            for name, m, p, hs in payloads(links, joints):
                ix = m / 3 * (hs[1] ** 2 + hs[2] ** 2)
                iy = m / 3 * (hs[0] ** 2 + hs[2] ** 2)
                iz = m / 3 * (hs[0] ** 2 + hs[1] ** 2)
                s.append(f'{indent}  <body name="{name}" pos="{_fmt(p)}">')
                s.append(f'{indent}    <inertial pos="0 0 0" mass="{m}" diaginertia="{ix:.6g} {iy:.6g} {iz:.6g}"/>')
                s.append(f'{indent}    <geom class="vis" type="box" size="{_fmt(hs)}" material="payload" group="3"/>')
                s.append(f'{indent}  </body>')
            s.append(f'{indent}  <site name="drill_axis" pos="{C.DRILL_AXIS_XY[0]} {C.DRILL_AXIS_XY[1]} 0.30" size="0.01" rgba="1 0 0 1"/>')
            s.append(f'{indent}  <site name="imu" pos="0.018 0 0.235" size="0.01"/>')
            # chase camera that follows the rover (REV01 is 0.80 m long, 0.82 m tall)
            s.append(f'{indent}  <camera name="chase" mode="trackcom" pos="-1.75 -1.35 1.05" xyaxes="{_chase_xyaxes()}"/>')
            s.append(f'{indent}  <camera name="side" mode="trackcom" pos="0.0 -2.0 0.45" xyaxes="1 0 0 0 0.12 1"/>')
        elif link.startswith("diff"):
            pass
        for jn, j in children.get(link, []):
            s += body_xml(j["child"], j["origin"], (jn, j), indent + "  ")
        s.append(f"{indent}</body>")
        return s

    body = "\n".join(body_xml("base_link", [0, 0, 0]))

    # actuators: general, affine bias -> velocity servo (kv) that we can switch
    # to a position hold (kp) at run time for parking.
    act = []
    for w in WHEELS:
        act.append(f'<general name="m_{w}" joint="{w}_joint" gaintype="fixed" biastype="affine" '
                   f'gainprm="{C.WHEEL_KV}" biasprm="0 0 {-C.WHEEL_KV}" '
                   f'forcelimited="true" forcerange="{-C.MOTOR_STALL_TORQUE} {C.MOTOR_STALL_TORQUE}"/>')
    if "drill_feed_joint" in joints:          # drill sampler mechanism (see config: drill)
        act.append(f'<general name="a_mast" joint="mast_fold_joint" gaintype="fixed" biastype="affine" '
                   f'gainprm="{C.MAST_KP}" biasprm="0 {-C.MAST_KP} {-C.MAST_KV}" forcelimited="true" '
                   f'forcerange="{-C.MAST_TORQUE} {C.MAST_TORQUE}"/>')
        act.append(f'<general name="a_feed" joint="drill_feed_joint" gaintype="fixed" biastype="affine" '
                   f'gainprm="{C.FEED_KP}" biasprm="0 {-C.FEED_KP} {-C.FEED_KV}" forcelimited="true" '
                   f'forcerange="{-C.DRILL_THRUST_LIMIT} {C.DRILL_THRUST_LIMIT}"/>')
        act.append(f'<general name="a_auger" joint="auger_spin_joint" gaintype="fixed" biastype="affine" '
                   f'gainprm="{C.AUGER_KV}" biasprm="0 0 {-C.AUGER_KV}" forcelimited="true" '
                   f'forcerange="{-C.DRILL_TORQUE_STALL} {C.DRILL_TORQUE_STALL}"/>')
        act.append(f'<general name="a_chute" joint="chute_tilt_joint" gaintype="fixed" biastype="affine" '
                   f'gainprm="{C.CHUTE_KP}" biasprm="0 {-C.CHUTE_KP} {-C.CHUTE_KV}" forcelimited="true" '
                   f'forcerange="{-C.CHUTE_TORQUE} {C.CHUTE_TORQUE}"/>')
    actuators = "\n    ".join(act)

    eq = []
    for jn, j in joints.items():
        if j["mimic"]:
            src, mult, off = j["mimic"]
            eq.append(f'<joint name="eq_{jn}" joint1="{jn}" joint2="{src}" polycoef="{off} {mult} 0 0 0" '
                      f'solref="{C.EQ_SOLREF[0]} {C.EQ_SOLREF[1]}"/>')
    equality = "\n    ".join(eq)

    return dict(assets="\n    ".join(assets), defaults=defaults, body=body,
                actuators=actuators, equality=equality, links=links, joints=joints)


def _chase_xyaxes():
    pos = np.array([-1.75, -1.35, 1.05])
    target = np.array([0.0, 0.0, 0.25])
    f = target - pos
    f /= np.linalg.norm(f)
    x = np.cross(f, [0, 0, 1.0])
    x /= np.linalg.norm(x)
    y = np.cross(x, f)
    return _fmt(list(x) + list(y))


def total_mass_and_cog():
    """Hand check of mass and CoG (CAD pose) without MuJoCo."""
    links, joints = parse_urdf()
    origin = link_origins(joints)          # world position of each link frame in the CAD pose
    M = 0.0
    S = np.zeros(3)
    k2 = getattr(C, "WHEEL_SCALE", 1.0) ** 2
    for ln, L in links.items():
        m = L["mass"] * (k2 if ln.startswith("wheel") else 1.0)
        M += m
        S += m * (origin[ln] + np.array(L["com"]))
    for _, m, p, _ in payloads(links, joints):
        M += m
        S += m * np.array(p)
    return M, S / M, origin


def hand_wheel_loads(g=C.G_MOON):
    """Static wheel loads on flat ground (N per wheel: front, mid, rear),
    from the rover mass, CoG and the as-built geometry. Per side (the rover is
    symmetric): vertical balance, pitch balance of the whole rover, and moment
    balance of the free bogie (incl. the weight of the bogie and its wheels)."""
    links, joints = parse_urdf()
    org = link_origins(joints)
    M, cog, _ = total_mass_and_cog()
    xf, xm, xr = (org[f"wheel_{p}_right"][0] for p in ("front", "mid", "rear"))
    xb = org["bogie_right"][0]
    sub = ["bogie_right", "wheel_mid_right", "wheel_rear_right"]
    mb = sum(links[n]["mass"] for n in sub)
    xcb = sum(links[n]["mass"] * (org[n][0] + links[n]["com"][0]) for n in sub) / mb
    W = M * g / 2                                       # per side
    A = np.array([[1, 1, 1], [xf, xm, xr], [0, xm - xb, -(xb - xr)]])
    b = np.array([W, W * cog[0], mb * g * (xcb - xb)])
    return np.linalg.solve(A, b)
