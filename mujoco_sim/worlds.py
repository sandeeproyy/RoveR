"""Lunar test worlds: flat ground, steps and blocks, inclined planes, crater terrain.

MuJoCo uses the larger friction of the two touching geoms, so the wheels
carry a low value (0.1) and the ground / rocks set the real coefficient.
"""
import math

import numpy as np

import config as C
import rover_model
import terrain as T

try:
    import mujoco
except ImportError:          # allows the XML builders to be imported without MuJoCo
    mujoco = None


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def mat2quat(R):
    q = np.zeros(4)
    if mujoco is not None:
        mujoco.mju_mat2Quat(q, np.asarray(R, dtype=float).flatten())
        return q
    # fallback (no MuJoCo): standard conversion
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        q[:] = [0.25 * s, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s]
    else:
        i = int(np.argmax(np.diag(R)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(1.0 + R[i, i] - R[j, j] - R[k, k]) * 2
        q[0] = (R[k, j] - R[j, k]) / s
        q[i + 1] = 0.25 * s
        q[j + 1] = (R[j, i] + R[i, j]) / s
        q[k + 1] = (R[k, i] + R[i, k]) / s
    return q


def _header(gravity=(0, 0, -C.G_MOON)):
    return f"""<mujoco model="lunar_rover">
  <compiler angle="radian" meshdir="{C.MESH_DIR.as_posix()}" autolimits="true" inertiafromgeom="false"/>
  <option timestep="{C.TIMESTEP}" gravity="{gravity[0]:.5f} {gravity[1]:.5f} {gravity[2]:.5f}"
          integrator="implicitfast" cone="elliptic" impratio="10" noslip_iterations="{C.NOSLIP_ITERATIONS}"
          density="0" viscosity="0">
    <flag energy="enable"/>
  </option>
  <size memory="600M"/>
  <visual>
    <global offwidth="1600" offheight="1000" azimuth="-130" elevation="-18"/>
    <quality shadowsize="8192" offsamples="8"/>
    <headlight ambient="0.18 0.18 0.18" diffuse="0.45 0.45 0.45" specular="0 0 0"/>
    <map znear="0.01" zfar="200" shadowclip="2.5"/>
  </visual>"""


def _assets(extra=""):
    parts = rover_model.rover_parts(use_meshes=_assets.use_meshes)
    xml = f"""
  <asset>
    <texture name="sky" type="skybox" builtin="gradient" rgb1="0.02 0.02 0.03" rgb2="0 0 0" width="512" height="512"
             mark="random" markrgb="0.9 0.9 0.9" random="0.0015"/>
    <texture name="regolith_tex" type="2d" builtin="flat" rgb1="0.55 0.53 0.50" mark="random"
             markrgb="0.46 0.45 0.43" random="0.25" width="1024" height="1024"/>
    <material name="regolith" texture="regolith_tex" texrepeat="60 60" texuniform="false" reflectance="0" specular="0.05" shininess="0.05"/>
    <material name="rock" rgba="0.45 0.44 0.42 1" reflectance="0" specular="0.05"/>
    <material name="obstacle" rgba="0.34 0.31 0.28 1" specular="0.1"/>
    {parts['assets']}
    {extra}
  </asset>
  <default>{parts['defaults']}
  </default>"""
    return xml, parts


_assets.use_meshes = True


def _footer(parts):
    return f"""
  <actuator>
    {parts['actuators']}
  </actuator>
  <equality>
    {parts['equality']}
  </equality>
</mujoco>"""


def _sun():
    return ('<light name="sun" directional="true" castshadow="true" pos="0 0 10" dir="-0.6 0.3 -0.6" '
            'diffuse="1.1 1.1 1.05" specular="0.1 0.1 0.1"/>')


def ground_xml(R=np.eye(3), friction=C.FRICTION_REGOLITH, size=30):
    sr = " ".join(str(v) for v in C.SOLREF)
    si = " ".join(str(v) for v in C.SOLIMP)
    q = mat2quat(R)
    return (f'<geom name="ground" type="plane" size="{size} {size} 0.1" quat="{q[0]:.6f} {q[1]:.6f} {q[2]:.6f} {q[3]:.6f}" '
            f'material="regolith" contype="2" conaffinity="1" condim="6" '
            f'friction="{friction} 0.005 0.0001" solref="{sr}" solimp="{si}"/>')


def _track(fric):
    """Driving test track for drive.py: obstacles one after another along +x."""
    g = []
    rock = f'material="obstacle" contype="2" conaffinity="1" condim="6" friction="{C.FRICTION_ROCK} 0.005 0.0001"'
    soil = f'material="regolith" contype="2" conaffinity="1" condim="6" friction="{fric} 0.005 0.0001"'
    yl = C.TRACK / 2
    # 1) 50 mm block under the left wheels, 2) 80 mm full-width step up and down, 3) 100 mm block right
    g.append(f'<geom name="t_block50" type="box" size="0.15 0.10 0.025" pos="1.65 {yl:.3f} 0.025" {rock}/>')
    g.append(f'<geom name="t_step80" type="box" size="0.40 0.60 0.04" pos="3.4 0 0.04" {rock}/>')
    g.append(f'<geom name="t_block100" type="box" size="0.15 0.10 0.05" pos="5.15 {-yl:.3f} 0.05" {rock}/>')
    # 4) ramp up 20 deg to a 0.25 m platform, ramp down 25 deg
    x, H, t = 6.5, 0.25, 0.2
    for a_deg, up in ((20, True), (25, False)):
        a = math.radians(a_deg)
        L = H / math.sin(a)
        if up:
            x0, z0, ang = x, 0.0, a
        else:
            x0, z0, ang = x, H, -a
        cx = x0 + L / 2 * math.cos(ang) + t / 2 * math.sin(ang)
        cz = z0 + L / 2 * math.sin(ang) - t / 2 * math.cos(ang)
        g.append(f'<geom type="box" size="{L / 2:.4f} 0.6 {t / 2}" pos="{cx:.4f} 0 {cz:.4f}" '
                 f'euler="0 {-ang:.5f} 0" {soil}/>')
        x += L * math.cos(a)
        if up:
            g.append(f'<geom type="box" size="0.6 0.6 {H / 2}" pos="{x + 0.6:.4f} 0 {H / 2}" {soil}/>')
            x += 1.2
    # 5) rock garden: half-buried rocks 50-140 mm
    rng = np.random.default_rng(7)
    for _ in range(26):
        d = rng.uniform(0.05, 0.14)
        px, py = rng.uniform(x + 1.0, x + 4.0), rng.uniform(-0.7, 0.7)
        g.append(f'<geom type="ellipsoid" size="{d / 2:.3f} {d / 2 * rng.uniform(0.8, 1.2):.3f} {d / 2 * 0.8:.3f}" '
                 f'pos="{px:.3f} {py:.3f} {d * 0.15:.3f}" {rock}/>')
    return g


def build(scene="flat", **kw):
    """Return (xml, info). Scenes:
        flat                            level regolith
        track                           test track for drive.py (blocks, step, ramps, rocks)
        step        height, x0          full-width step at x0
        block       height, x0, length  block under the LEFT wheels only
        slope       angle_deg, heading  inclined plane; heading = 'up' | 'down' | 'cross'
        terrain     kind, seed          crater + rock field (heightfield)
    kw: friction (ground), use_meshes
    """
    _assets.use_meshes = kw.get("use_meshes", True)
    fric = kw.get("friction", C.FRICTION_REGOLITH)
    info = dict(scene=scene, R_ground=np.eye(3), spawn=np.array([0.0, 0.0, 0.0]), yaw=0.0, terrain=None)
    world = [_sun()]
    extra_assets = ""
    gravity = (0, 0, -C.G_MOON)

    if scene == "flat":
        world.append(ground_xml(friction=fric))

    elif scene == "track":
        world.append(ground_xml(friction=fric))
        world += _track(fric)

    elif scene in ("step", "block"):
        h = kw.get("height", 0.10)
        x0 = kw.get("x0", 0.8)
        world.append(ground_xml(friction=fric))
        if scene == "step":
            L = 2.5
            world.append(f'<geom name="obstacle" type="box" size="{L / 2} 1.2 {h / 2:.4f}" pos="{x0 + L / 2} 0 {h / 2:.4f}" '
                         f'material="obstacle" contype="2" conaffinity="1" condim="6" friction="{C.FRICTION_ROCK} 0.005 0.0001"/>')
            info["clear_rear_x"] = x0 + 0.06     # rear wheel centre past the edge = on top
        else:
            L = kw.get("length", 0.30)
            world.append(f'<geom name="obstacle" type="box" size="{L / 2} 0.10 {h / 2:.4f}" '
                         f'pos="{x0 + L / 2} {C.TRACK / 2:.4f} {h / 2:.4f}" '
                         f'material="obstacle" contype="2" conaffinity="1" condim="6" friction="{C.FRICTION_ROCK} 0.005 0.0001"/>')
            info["clear_rear_x"] = x0 + L + C.WHEEL_RADIUS + 0.03   # rear-left wheel back down
        info["obstacle_x0"] = x0
        info["obstacle_h"] = h

    elif scene == "slope":
        a = math.radians(kw.get("angle_deg", 0.0))
        heading = kw.get("heading", "up")
        R = {"up": rot_y(-a), "down": rot_y(a), "cross": rot_x(-a)}[heading]   # cross: left side downhill
        world.append(ground_xml(R, friction=fric))
        info["R_ground"] = R
        info["angle_deg"] = kw.get("angle_deg", 0.0)
        info["heading"] = heading

    elif scene == "terrain":
        terr = kw.get("terr") or T.make_terrain(kw.get("kind", "mare"), kw.get("seed", 1))
        a, b, hmin, elev = T.mjcf(terr, fric, C.FRICTION_ROCK, C.SOLREF, C.SOLIMP)
        extra_assets = a
        world.append(b)
        info["terrain"] = terr
        info["hmin"], info["elev"] = hmin, elev
        sx, sy = terr.start
        info["spawn"] = np.array([sx, sy, terr.height_at(sx, sy)])
        info["yaw"] = math.atan2(terr.goal[1] - sy, terr.goal[0] - sx)
    else:
        raise ValueError(scene)

    assets, parts = _assets(extra_assets)
    xml = (_header(gravity) + assets + "\n  <worldbody>\n    " + "\n    ".join(world) + "\n" +
           parts["body"] + "\n  </worldbody>" + _footer(parts))
    info["parts"] = parts
    return xml, info


def ray(m, d, pnt, vec, geomid):
    """mj_ray across MuJoCo versions (3.3+ added an optional normal output)."""
    try:
        return mujoco.mj_ray(m, d, pnt, vec, None, 1, -1, geomid)
    except TypeError:
        return mujoco.mj_ray(m, d, pnt, vec, None, 1, -1, geomid, None)


def load_heightfield(m, d, info):
    """Copy terrain heights into the compiled model, then check the row
    orientation against ray casts (and flip if this MuJoCo build differs)."""
    terr = info["terrain"]
    data = ((terr.h - info["hmin"]) / info["elev"]).astype(np.float32)
    hid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_HFIELD, "terrain")
    adr = m.hfield_adr[hid]
    n = terr.n * terr.n

    def ray_err():
        mujoco.mj_forward(m, d)
        gid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "ground")
        geomid = np.zeros(1, dtype=np.int32)
        err = 0.0
        for (x, y) in [(3.1, -7.3), (-6.2, 5.4), (8.8, 8.1), (-9.5, -9.9)]:
            pnt = np.array([x, y, 20.0])
            dist = ray(m, d, pnt, np.array([0.0, 0.0, -1.0]), geomid)
            if geomid[0] == gid:
                err = max(err, abs((20.0 - dist) - terr.height_at(x, y)))
        return err

    m.hfield_data[adr:adr + n] = data.flatten()
    e1 = ray_err()
    if e1 > 0.01:
        m.hfield_data[adr:adr + n] = data[::-1, :].flatten()
        e2 = ray_err()
        if e2 < e1:
            info["hfield_flipped"] = True
            return e2
        m.hfield_data[adr:adr + n] = data.flatten()
    return e1


def compile_scene(scene="flat", **kw):
    """Build, compile and return (model, data, info). Falls back to
    primitive shapes if the CAD meshes fail to load."""
    xml, info = build(scene, **kw)
    try:
        m = mujoco.MjModel.from_xml_string(xml)
    except Exception as e:  # noqa: BLE001
        if kw.get("use_meshes", True):
            print(f"[worlds] mesh model failed ({e}); retrying with simple shapes")
            kw = dict(kw, use_meshes=False)
            xml, info = build(scene, **kw)
            m = mujoco.MjModel.from_xml_string(xml)
        else:
            raise
    d = mujoco.MjData(m)
    if info["terrain"] is not None:
        info["hfield_check_err"] = load_heightfield(m, d, info)
    info["xml"] = xml
    return m, d, info
