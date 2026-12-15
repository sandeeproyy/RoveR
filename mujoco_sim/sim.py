"""RoverSim: one rover in one world, with a realistic drive-motor model,
skid-steer and waypoint control, and per-step measurements.

Motor model (each wheel, final 177 g 37 mm gearmotor; the URDF keeps the
selected IG32-class ratings as conservative caps):
  * speed loop: torque = KV * (w_ref - w), applied implicitly by MuJoCo;
  * torque-speed limit of a DC motor: |tau| <= tau_max * (1 - |w|/w_max)
    in the driving direction, up to tau_max when braking. REV01 uses the
    conservative rated torque 6.865 N*m and 30 rpm rated speed 3.141593 rad/s
    (URDF effort/velocity) as tau_max / w_max;
  * current I = I0 + (Istall - I0) * |tau| / tau_max, power = V * I.
Parking switches every wheel to a position hold limited to BRAKE_TORQUE
(a non-back-drivable gearbox).
"""
import csv
import math

import numpy as np
import mujoco

import config as C
import rover_model as RM
import worlds as W


def _contact_geom_pairs(d):
    """(ncon, 2) array of geom ids, across MuJoCo versions."""
    n = d.ncon
    if n == 0:
        return np.zeros((0, 2), dtype=int)
    c = d.contact
    try:
        g = np.asarray(c.geom)[:n]
        if g.ndim == 2:
            return g
    except AttributeError:
        pass
    return np.stack([np.asarray(c.geom1)[:n], np.asarray(c.geom2)[:n]], axis=1)


class RoverSim:
    def __init__(self, scene="flat", **kw):
        self.m, self.d, self.info = W.compile_scene(scene, **kw)
        m = self.m
        self.R_ground = np.asarray(self.info["R_ground"])
        self.base = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "base_link")
        self.wheel_body = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, w) for w in RM.WHEELS]
        self.wheel_jnt = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, w + "_joint") for w in RM.WHEELS]
        self.wheel_dof = [m.jnt_dofadr[j] for j in self.wheel_jnt]
        self.wheel_qadr = [m.jnt_qposadr[j] for j in self.wheel_jnt]
        self.act = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, "m_" + w) for w in RM.WHEELS]
        self.susp = {}
        for jn in ("rocker_left_joint", "rocker_right_joint", "bogie_left_joint", "bogie_right_joint"):
            j = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, jn)
            self.susp[jn] = m.jnt_qposadr[j]
        self.body_to_wheel = {b: i for i, b in enumerate(self.wheel_body)}
        self.ground_geoms = set()
        for name in ["ground", "obstacle"]:
            g = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, name)
            if g >= 0:
                self.ground_geoms.add(g)
        self.drill_site = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "drill_axis")
        # drill mechanism (mast fold, feed, auger, chute), if the model has it
        self.has_drill = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, "a_feed") >= 0
        if self.has_drill:
            aid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, n)  # noqa: E731
            jid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)  # noqa: E731
            self.da = dict(mast=aid("a_mast"), feed=aid("a_feed"), auger=aid("a_auger"), chute=aid("a_chute"))
            self.dq = {k: m.jnt_qposadr[jid(n)] for k, n in (("mast", "mast_fold_joint"), ("feed", "drill_feed_joint"),
                                                           ("auger", "auger_spin_joint"), ("chute", "chute_tilt_joint"))}
            self.dv = {k: m.jnt_dofadr[jid(n)] for k, n in (("feed", "drill_feed_joint"), ("auger", "auger_spin_joint"))}
            self.auger_body = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "auger")
            self.feed_lo = float(m.jnt_range[jid("drill_feed_joint")][0])
        self.total_mass = float(np.sum(m.body_mass))
        self.w_ref = np.zeros(6)
        self.w_cmd = np.zeros(6)
        self.parked = False
        self.park_q = np.zeros(6)
        self.energy = 0.0
        self.log = []
        self.qpos_hist = []
        self.ext_force = None              # (force_world, torque_world, point_world) or callable(sim)
        self._next_ctrl = 0.0
        self._next_log = 0.0
        self.reset()

    # ------------------------------------------------------------ setup
    def reset(self, pos=None, yaw=None, lift=0.002):
        m, d = self.m, self.d
        mujoco.mj_resetData(m, d)
        p = np.array(self.info["spawn"] if pos is None else pos, dtype=float)
        yaw = self.info.get("yaw", 0.0) if yaw is None else yaw
        Rz = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
        R = self.R_ground @ Rz
        n = self.R_ground[:, 2]
        lift += max(0.0, C.WHEEL_RADIUS - C.WHEEL_RADIUS_CAD)        # bigger wheels in design studies
        d.qpos[0:3] = p + n * lift
        d.qpos[3:7] = W.mat2quat(R)
        mujoco.mj_forward(m, d)
        self.energy = 0.0
        self.w_cmd = np.zeros(6)
        self.log.clear()
        self.qpos_hist.clear()
        self._next_ctrl = 0.0
        self._next_log = 0.0
        self.drive(0.0, 0.0)
        # drill commands: feed speed (m/s, + = up), auger on/off, mast and chute targets (rad)
        self.drill = dict(feed=0.0, spin=False, mast=0.0, chute=0.0, msg="", depth=0.0, soil_F=0.0, soil_T=0.0,
                          feed_target=0.0, mast_now=0.0)
        if self.has_drill:
            self.d.ctrl[self.da["feed"]] = 0.0
            self.d.ctrl[self.da["mast"]] = 0.0
            self.d.ctrl[self.da["chute"]] = 0.0

    # ------------------------------------------------------------ commands
    def drive(self, v, yaw_rate=0.0):
        """Skid steer: forward speed v (m/s) and yaw rate (rad/s)."""
        wl = (v - yaw_rate * C.TRACK / 2) / C.WHEEL_RADIUS
        wr = (v + yaw_rate * C.TRACK / 2) / C.WHEEL_RADIUS
        self.set_wheel_speeds([wl] * 3 + [wr] * 3)

    def set_wheel_speeds(self, w):
        if self.parked:
            self.unpark()
        lim = C.MOTOR_NO_LOAD_SPEED * 0.98
        self.w_ref = np.clip(np.asarray(w, dtype=float), -lim, lim)

    def park(self):
        m, d = self.m, self.d
        self.parked = True
        for i, a in enumerate(self.act):
            self.park_q[i] = d.qpos[self.wheel_qadr[i]]
            m.actuator_gainprm[a, 0] = C.PARK_KP
            m.actuator_biasprm[a, :3] = [0.0, -C.PARK_KP, -C.WHEEL_KV]
            m.actuator_forcerange[a] = [-C.BRAKE_TORQUE, C.BRAKE_TORQUE]
            d.ctrl[a] = self.park_q[i]

    def unpark(self):
        m = self.m
        self.parked = False
        self.w_cmd = np.zeros(6)
        for a in self.act:
            m.actuator_gainprm[a, 0] = C.WHEEL_KV
            m.actuator_biasprm[a, :3] = [0.0, 0.0, -C.WHEEL_KV]

    # ------------------------------------------------------------ control
    def _control(self):
        m, d = self.m, self.d
        if self.parked:
            return
        ts, w0 = C.MOTOR_STALL_TORQUE, C.MOTOR_NO_LOAD_SPEED
        dw = C.DRIVE_ACCEL / C.WHEEL_RADIUS * C.CONTROL_DT          # speed ramp
        self.w_cmd += np.clip(self.w_ref - self.w_cmd, -dw, dw)
        for i, a in enumerate(self.act):
            w = d.qvel[self.wheel_dof[i]]
            avail = max(0.05, ts * (1.0 - min(abs(w), w0) / w0))
            m.actuator_forcerange[a] = [-ts, avail] if w >= 0 else [-avail, ts]
            d.ctrl[a] = self.w_cmd[i]

    # ------------------------------------------------------------ drill
    def _drill_control(self):
        """Drill actuators with the interlocks of the design (MR-25):
        the auger goes down only with the chute swung away and the mast deployed;
        the chute and the mast move only with the carriage at the top."""
        d, D = self.d, self.drill
        q = {k: d.qpos[a] for k, a in self.dq.items()}
        top = q["feed"] > -0.003
        msg = ""
        # mast: ramp toward the target, only with the carriage up and the auger stopped
        if abs(D["mast"] - D["mast_now"]) > 1e-6:
            if top and not D["spin"]:
                step = C.MAST_RATE * C.CONTROL_DT
                D["mast_now"] += max(-step, min(step, D["mast"] - D["mast_now"]))
            else:
                msg = "mast moves only with the auger up and stopped"
        d.ctrl[self.da["mast"]] = D["mast_now"]
        # chute: only with the carriage at the top
        if top:
            d.ctrl[self.da["chute"]] = D["chute"]
        elif abs(D["chute"] - d.ctrl[self.da["chute"]]) > 1e-3:
            msg = "chute moves only with the auger at the top"
        # feed: lead screw position loop driven by a speed command (no wind-up)
        v = max(-C.FEED_SPEED, min(C.FEED_SPEED, D["feed"]))
        if v < 0 and (q["chute"] > C.CHUTE_AWAY + 0.08 or abs(q["mast"]) > 0.03):
            v = 0.0
            msg = "swing the chute away (and deploy the mast) before lowering the auger"
        tgt = D["feed_target"] + v * C.CONTROL_DT
        tgt = max(q["feed"] - 0.004, min(q["feed"] + 0.004, tgt))      # stall against the soil, no wind-up
        tgt = max(self.feed_lo, min(0.0, tgt))
        D["feed_target"] = tgt
        d.ctrl[self.da["feed"]] = tgt
        if D["spin"] and abs(q["mast"]) > 0.03:
            D["spin"] = False
            msg = "deploy the mast before starting the auger"
        d.ctrl[self.da["auger"]] = C.AUGER_SPEED if D["spin"] else 0.0
        D["msg"] = msg

    def _soil(self):
        """Auger in regolith: axial resistance that grows with depth (much higher if the auger is
        not turning) and a resisting torque. Applied to the auger; the reaction reaches the rover
        through the lead screw, so a too-high feed thrust lifts the wheels as it would for real."""
        m, d, D = self.m, self.d, self.drill
        b = self.auger_body
        R = d.xmat[b].reshape(3, 3)
        ax = R[:, 2]                                       # auger axis, pointing up the mast
        tip = d.xpos[b] - ax * C.AUGER_LENGTH
        terr = self.info.get("terrain")
        if terr is not None:
            depth = terr.height_at(tip[0], tip[1]) - tip[2]
        else:
            depth = -float(tip @ self.R_ground[:, 2])
        d.xfrc_applied[b] = 0.0
        D["depth"], D["soil_F"], D["soil_T"] = max(0.0, depth), 0.0, 0.0
        if depth <= 0.0:
            return
        vel = np.zeros(6)
        mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, b, vel, 0)
        v_ax = float(vel[3:] @ ax)                        # + = moving up / out of the hole
        w = d.qvel[self.dv["auger"]]
        spinning = abs(w) > 5.0
        req = (C.SOIL_F0 + C.SOIL_K * depth) * (1.0 if spinning else C.SOIL_NOSPIN)
        eps = 5e-4
        if v_ax <= 0:
            F = req * min(1.0, -v_ax / eps) + C.SOIL_C * (-v_ax)          # pushes back up
        else:
            F = -C.SOIL_WITHDRAW * min(1.0, v_ax / eps)                   # drags while pulling out
        T = -(C.SOIL_T0 + C.SOIL_TK * depth) * math.tanh(w / 2.0) if spinning or abs(w) > 0.1 else 0.0
        d.xfrc_applied[b, :3] = F * ax
        d.xfrc_applied[b, 3:] = T * ax
        D["soil_F"], D["soil_T"] = F, T

    def _apply_external(self):
        d = self.d
        d.qfrc_applied[:] = 0.0
        if self.ext_force is None:
            return
        f = self.ext_force(self) if callable(self.ext_force) else self.ext_force
        if f is None:
            return
        force, torque, point = (np.asarray(v, dtype=float) for v in f)
        mujoco.mj_applyFT(self.m, d, force, torque, point, self.base, d.qfrc_applied)

    def step(self, duration, callback=None):
        """Advance by `duration` s. callback(sim) runs at every control tick
        and may return True to stop early."""
        m, d = self.m, self.d
        t_end = d.time + duration
        while d.time < t_end - 1e-9:
            if d.time >= self._next_ctrl:
                self._control()
                if self.has_drill:
                    self._drill_control()
                self._apply_external()
                self._next_ctrl += C.CONTROL_DT
                if callback is not None and callback(self):
                    return True
            if self.has_drill:
                self._soil()
            mujoco.mj_step(m, d)
            self._integrate_energy()
            if d.time >= self._next_log:
                self.log.append(self.measure())
                self.qpos_hist.append(d.qpos.copy())
                self._next_log += C.LOG_DT
        return False

    def _integrate_energy(self):
        tau = self.d.actuator_force[self.act]
        I = C.MOTOR_NO_LOAD_CURRENT + (C.MOTOR_STALL_CURRENT - C.MOTOR_NO_LOAD_CURRENT) * np.abs(tau) / C.MOTOR_STALL_TORQUE
        self.energy += float(np.sum(C.MOTOR_VOLTAGE * I)) * self.m.opt.timestep if not self.parked else 0.0

    # ------------------------------------------------------------ measurements
    def wheel_contact_forces(self):
        """Per wheel: (normal N, tangential N), summed over all its contacts."""
        m, d = self.m, self.d
        fn = np.zeros(6)
        ft = np.zeros(6)
        f6 = np.zeros(6)
        pairs = _contact_geom_pairs(d)
        for i in range(len(pairs)):
            g1, g2 = int(pairs[i, 0]), int(pairs[i, 1])
            b1, b2 = m.geom_bodyid[g1], m.geom_bodyid[g2]
            w = self.body_to_wheel.get(b1, self.body_to_wheel.get(b2))
            if w is None:
                continue
            mujoco.mj_contactForce(m, d, i, f6)
            fn[w] += f6[0]
            ft[w] += math.hypot(f6[1], f6[2])
        return fn, ft

    def frame(self):
        """Body rotation expressed in the ground frame, and roll/pitch/yaw (deg)."""
        Rb = self.d.xmat[self.base].reshape(3, 3)
        R = self.R_ground.T @ Rb
        roll = math.degrees(math.atan2(R[2, 1], R[2, 2]))
        pitch = math.degrees(math.asin(max(-1.0, min(1.0, -R[2, 0]))))
        yaw = math.degrees(math.atan2(R[1, 0], R[0, 0]))
        return R, roll, pitch, yaw

    def measure(self):
        m, d = self.m, self.d
        R, roll, pitch, yaw = self.frame()
        pos_g = self.R_ground.T @ d.xpos[self.base]
        vel6 = np.zeros(6)
        mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, self.base, vel6, 0)
        v_g = self.R_ground.T @ vel6[3:]
        fwd = R[:, 0].copy()
        fwd[2] = 0.0
        nf = np.linalg.norm(fwd)
        v_fwd = float(v_g @ fwd / nf) if nf > 1e-6 else 0.0
        w = np.array([d.qvel[k] for k in self.wheel_dof])
        tau = np.array(d.actuator_force[self.act])
        fn, ft = self.wheel_contact_forces()
        w_mean = float(np.mean(w))
        slip = 1.0 - v_fwd / (w_mean * C.WHEEL_RADIUS) if abs(w_mean * C.WHEEL_RADIUS) > 0.01 else 0.0
        I = C.MOTOR_NO_LOAD_CURRENT + (C.MOTOR_STALL_CURRENT - C.MOTOR_NO_LOAD_CURRENT) * np.abs(tau) / C.MOTOR_STALL_TORQUE
        rec = dict(t=d.time, x=pos_g[0], y=pos_g[1], z=pos_g[2],
                   wx=d.xpos[self.base][0], wy=d.xpos[self.base][1], wz=d.xpos[self.base][2],
                   roll=roll, pitch=pitch, yaw=yaw, v_fwd=v_fwd, slip=slip,
                   power_W=float(np.sum(C.MOTOR_VOLTAGE * I)) if not self.parked else 0.0,
                   energy_Wh=self.energy / 3600.0,
                   rocker_L=math.degrees(d.qpos[self.susp["rocker_left_joint"]]),
                   rocker_R=math.degrees(d.qpos[self.susp["rocker_right_joint"]]),
                   bogie_L=math.degrees(d.qpos[self.susp["bogie_left_joint"]]),
                   bogie_R=math.degrees(d.qpos[self.susp["bogie_right_joint"]]))
        if self.has_drill:
            D = self.drill
            rec.update(drill_depth_mm=1000 * D["depth"], drill_feed_mm=1000 * d.qpos[self.dq["feed"]],
                       drill_thrust_N=-float(d.actuator_force[self.da["feed"]]),
                       auger_rpm=d.qvel[self.dv["auger"]] * 60 / (2 * math.pi),
                       auger_torque_Nm=float(d.actuator_force[self.da["auger"]]),
                       soil_force_N=D["soil_F"], mast_deg=math.degrees(d.qpos[self.dq["mast"]]),
                       chute_deg=math.degrees(d.qpos[self.dq["chute"]]))
        for i, wn in enumerate(RM.WHEELS):
            tag = wn.replace("wheel_", "")
            rec[f"w_{tag}"] = w[i]
            rec[f"tau_{tag}"] = tau[i]
            rec[f"N_{tag}"] = fn[i]
            rec[f"Ft_{tag}"] = ft[i]
            wp = self.R_ground.T @ d.xpos[self.wheel_body[i]]
            rec[f"x_{tag}"], rec[f"z_{tag}"] = wp[0], wp[2]
        return rec

    # ------------------------------------------------------------ helpers
    def tipped(self, limit_deg=60.0):
        _, roll, pitch, _ = self.frame()
        return abs(roll) > limit_deg or abs(pitch) > limit_deg

    def wheel_pos_ground(self, name):
        i = RM.WHEELS.index(name)
        return self.R_ground.T @ self.d.xpos[self.wheel_body[i]]

    def settle(self, seconds=2.0):
        self.drive(0.0, 0.0)
        self.step(seconds)

    def save_csv(self, path):
        if not self.log:
            return
        keys = list(self.log[0].keys())
        with open(path, "w", newline="") as fh:
            wr = csv.writer(fh)
            wr.writerow(keys)
            for r in self.log:
                wr.writerow([f"{r[k]:.5g}" if isinstance(r[k], float) else r[k] for k in keys])

    # ------------------------------------------------------------ pictures
    def render_state(self, qpos, path, camera="chase", width=1280, height=800):
        """Render a stored state to PNG. Needs an OpenGL context
        (desktop, or MUJOCO_GL=egl on a headless NVIDIA machine)."""
        try:
            import matplotlib.pyplot as plt
            d2 = mujoco.MjData(self.m)
            d2.qpos[:] = qpos
            mujoco.mj_forward(self.m, d2)
            r = mujoco.Renderer(self.m, height, width)
            r.update_scene(d2, camera=camera)
            img = r.render()
            r.close()
            plt.imsave(path, img)
            return True
        except Exception as e:  # noqa: BLE001
            print(f"[render] skipped ({e})")
            return False


class WaypointFollower:
    """Pure-pursuit style follower for skid steer."""

    def __init__(self, waypoints, v=C.DRIVE_SPEED, lookahead=0.7, goal_tol=0.5):
        self.wp = [np.array(p, dtype=float) for p in waypoints]
        self.v = v
        self.look = lookahead
        self.tol = goal_tol
        self.k = 0
        self.done = False

    def command(self, sim):
        d = sim.d
        p = d.xpos[sim.base][:2]
        R = d.xmat[sim.base].reshape(3, 3)
        heading = math.atan2(R[1, 0], R[0, 0])
        while self.k < len(self.wp) - 1 and np.linalg.norm(self.wp[self.k] - p) < self.look:
            self.k += 1
        tgt = self.wp[self.k]
        if self.k == len(self.wp) - 1 and np.linalg.norm(tgt - p) < self.tol:
            self.done = True
            return 0.0, 0.0
        err = math.atan2(tgt[1] - p[1], tgt[0] - p[0]) - heading
        err = (err + math.pi) % (2 * math.pi) - math.pi
        yaw_rate = max(-0.6, min(0.6, 1.5 * err))
        v = self.v * max(0.0, math.cos(err)) if abs(err) < math.radians(50) else 0.0
        return v, yaw_rate
