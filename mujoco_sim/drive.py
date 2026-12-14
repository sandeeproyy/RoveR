#!/usr/bin/env python3
"""Drive the rover yourself in the MuJoCo viewer, with an Xbox (or any SDL) controller
or the keyboard. Works on Windows and Linux.

    python drive.py                            # test track: blocks, steps, ramps, rocks
    python drive.py --scene terrain --kind highland --seed 3
    python drive.py --scene step --height 0.10
    python drive.py --scene slope --angle 30 --heading cross
    python drive.py --design improved          # 206 mm wheels (config.DESIGN_CHANGES)
    python drive.py --scene terrain --auto     # follows the A* path by itself

Xbox controller (plug in or pair before starting). Windows: read through XInput, nothing to
install. Linux: needs `pip install pygame`. Check it first with:  python drive.py --test-gamepad
    Right trigger / Left trigger   drive forward / reverse (analog)
    Left stick                     up/down also drives, left/right steers (skid steer)
    A  park brake on/off      B  stop      X  reset to start      Y  change camera
    LB / RB   lower / raise the speed limit      Start  auto-drive on/off (terrain)
    The controller rumbles when pitch or roll passes 25 deg or a wheel leaves the ground.

Keyboard (click the 3D view first):
    Up / Down  faster / slower     Left / Right  turn     Space  stop
    B  park     R  reset
Drill (controller):  right stick up/down = raise / lower the auger,  right-stick click or
    D-pad right = auger on/off,  D-pad left = chute under auger / away,  D-pad down / up =
    fold / deploy the mast.   Keyboard: J lower, U raise (press again to stop), K auger,
    C chute, M mast.  Interlocks as designed: lower the auger only with the chute away and
    the mast up; move the chute or the mast only with the auger at the top.
MuJoCo's own keys still work (Tab: panels, F1: help, Ctrl+right-drag: push the rover).
Live telemetry is shown in the viewer and printed in the terminal.
"""
import os
import sys

if "--design" in sys.argv:                      # must be set before config is imported
    os.environ["ROVER_DESIGN"] = sys.argv[sys.argv.index("--design") + 1]

import argparse  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402

import mujoco  # noqa: E402
import mujoco.viewer  # noqa: E402

import config as C  # noqa: E402
import terrain as T  # noqa: E402
from sim import RoverSim, WaypointFollower  # noqa: E402

KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_SPACE = 265, 264, 263, 262, 32
V_TOP = min(0.95 * C.MOTOR_NO_LOAD_SPEED * C.WHEEL_RADIUS, C.MAX_DRIVE_SPEED)   # m/s at full stick
WZ_TOP = 1.2                                                 # rad/s at full steer
DEADZONE = 0.12


class XInputPad:
    """Xbox controller on Windows, read directly through XInput (xinput1_4.dll). No extra
    packages: this is the same interface Windows games use."""
    BUTTONS = dict(A=0x1000, B=0x2000, X=0x4000, Y=0x8000, LB=0x0100, RB=0x0200, START=0x0010,
                   UP=0x0001, DOWN=0x0002, LEFT=0x0004, RIGHT=0x0008, RS=0x0080)

    def __init__(self):
        import ctypes
        from ctypes import wintypes as w

        class GP(ctypes.Structure):
            _fields_ = [("wButtons", w.WORD), ("bLeftTrigger", ctypes.c_ubyte), ("bRightTrigger", ctypes.c_ubyte),
                        ("sThumbLX", ctypes.c_short), ("sThumbLY", ctypes.c_short),
                        ("sThumbRX", ctypes.c_short), ("sThumbRY", ctypes.c_short)]

        class ST(ctypes.Structure):
            _fields_ = [("dwPacketNumber", w.DWORD), ("Gamepad", GP)]

        class VIB(ctypes.Structure):
            _fields_ = [("wLeftMotorSpeed", w.WORD), ("wRightMotorSpeed", w.WORD)]

        self.ctypes, self.ST, self.VIB = ctypes, ST, VIB
        self.x = None
        for dll in ("xinput1_4", "xinput1_3", "xinput9_1_0"):
            try:
                self.x = ctypes.windll.LoadLibrary(dll)
                break
            except OSError:
                continue
        self.slot = None
        self.rumble_until = 0.0
        if self.x is not None:
            for i in range(4):
                if self.x.XInputGetState(i, ctypes.byref(ST())) == 0:
                    self.slot = i
                    break
        self.ok = self.slot is not None
        self.name = f"Xbox controller (XInput slot {self.slot})" if self.ok else ""

    def state(self):
        st = self.ST()
        if self.x.XInputGetState(self.slot, self.ctypes.byref(st)) != 0:
            return None
        if self.rumble_until and time.time() > self.rumble_until:
            self.x.XInputSetState(self.slot, self.ctypes.byref(self.VIB(0, 0)))
            self.rumble_until = 0.0
        g = st.Gamepad
        down = {n for n, bit in self.BUTTONS.items() if g.wButtons & bit}
        return (g.bRightTrigger / 255.0, g.bLeftTrigger / 255.0,
                max(-1.0, g.sThumbLX / 32767.0), max(-1.0, g.sThumbLY / 32767.0), down,
                max(-1.0, g.sThumbRY / 32767.0))

    def rumble(self, strength, ms):
        v = int(65535 * max(0.0, min(1.0, strength)))
        self.x.XInputSetState(self.slot, self.ctypes.byref(self.VIB(v, v)))
        self.rumble_until = time.time() + ms / 1000.0


class Gamepad:
    """Xbox / game controller. Windows: XInput directly (nothing to install). Linux (or a
    non-Xbox pad on Windows): pygame, using SDL's controller mapping."""

    def __init__(self):
        self.ok = False
        self.pad = self.joy = self.xi = None
        self._prev = {}
        if sys.platform.startswith("win"):
            try:
                xi = XInputPad()
                if xi.ok:
                    self.xi, self.ok = xi, True
                    print(f"[gamepad] {xi.name} connected")
                    return
                print("[gamepad] no Xbox controller on XInput, trying pygame")
            except Exception as e:  # noqa: BLE001
                print(f"[gamepad] XInput not usable ({e}), trying pygame")
        try:
            os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
            os.environ.setdefault("SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS", "1")   # read it while MuJoCo has focus
            import pygame
            self.pg = pygame
            pygame.init()
            pygame.joystick.init()
        except Exception as e:  # noqa: BLE001
            print(f"[gamepad] pygame not available ({e}); keyboard only.  pip install pygame")
            return
        self.connect()

    def connect(self):
        pg = self.pg
        try:
            from pygame._sdl2 import controller
            controller.init()
            for i in range(controller.get_count()):
                if controller.is_controller(i):
                    self.pad = controller.Controller(i)
                    self.ok = True
                    print(f"[gamepad] {self.pad.name} connected (pygame)")
                    return
        except Exception:  # noqa: BLE001
            self.pad = None
        if pg.joystick.get_count() > 0:                      # raw joystick fallback
            self.joy = pg.joystick.Joystick(0)
            self.joy.init()
            self.ok = True
            print(f"[gamepad] {self.joy.get_name()} connected (pygame raw joystick mapping)")
        else:
            print("[gamepad] no controller found; keyboard only (plug it in and restart)")

    @staticmethod
    def _dz(x):
        return 0.0 if abs(x) < DEADZONE else math.copysign((abs(x) - DEADZONE) / (1 - DEADZONE), x)

    def read(self):
        """Return (throttle -1..1, steer -1..1 (left +), newly pressed buttons, right stick up -1..1)."""
        if not self.ok:
            return 0.0, 0.0, set(), 0.0
        if self.xi is not None:
            s = self.xi.state()
            if s is None:
                return 0.0, 0.0, set(), 0.0
            rt, lt, lx, ly, down, ry = s
            ly, lx, ry = self._dz(ly), self._dz(lx), self._dz(ry)     # XInput: stick up is +
        elif self.pad is not None:
            self.pg.event.pump()
            c, p = self.pg, self.pad
            ax = lambda a: p.get_axis(a) / 32767.0  # noqa: E731
            rt = max(0.0, ax(c.CONTROLLER_AXIS_TRIGGERRIGHT))
            lt = max(0.0, ax(c.CONTROLLER_AXIS_TRIGGERLEFT))
            ly = -self._dz(ax(c.CONTROLLER_AXIS_LEFTY))     # SDL: stick up is -
            lx = self._dz(ax(c.CONTROLLER_AXIS_LEFTX))
            ry = -self._dz(ax(c.CONTROLLER_AXIS_RIGHTY))
            names = dict(A=c.CONTROLLER_BUTTON_A, B=c.CONTROLLER_BUTTON_B, X=c.CONTROLLER_BUTTON_X,
                         Y=c.CONTROLLER_BUTTON_Y, LB=c.CONTROLLER_BUTTON_LEFTSHOULDER,
                         RB=c.CONTROLLER_BUTTON_RIGHTSHOULDER, START=c.CONTROLLER_BUTTON_START,
                         UP=c.CONTROLLER_BUTTON_DPAD_UP, DOWN=c.CONTROLLER_BUTTON_DPAD_DOWN,
                         LEFT=c.CONTROLLER_BUTTON_DPAD_LEFT, RIGHT=c.CONTROLLER_BUTTON_DPAD_RIGHT,
                         RS=c.CONTROLLER_BUTTON_RIGHTSTICK)
            down = {n for n, b in names.items() if p.get_button(b)}
        else:
            self.pg.event.pump()
            j = self.joy
            win = sys.platform.startswith("win")
            n = j.get_numaxes()
            axis = lambda i: j.get_axis(i) if i < n else -1.0  # noqa: E731
            # XInput order on Windows: LX LY RX RY LT RT; Linux xpad: LX LY LT RX RY RT
            lt_i, rt_i = (4, 5) if win else (2, 5)
            lt = (axis(lt_i) + 1) / 2
            rt = (axis(rt_i) + 1) / 2
            ly = -self._dz(axis(1))
            lx = self._dz(axis(0))
            ry = -self._dz(axis(3 if win else 4))
            idx = dict(A=0, B=1, X=2, Y=3, LB=4, RB=5, START=7, RS=9 if win else 10)
            down = {k for k, i in idx.items() if i < j.get_numbuttons() and j.get_button(i)}
            if j.get_numhats() > 0:
                hx, hy = j.get_hat(0)
                down |= {n for n, on in (("UP", hy > 0), ("DOWN", hy < 0), ("LEFT", hx < 0), ("RIGHT", hx > 0)) if on}
        pressed = {b for b in down if not self._prev.get(b)}
        self._prev = {b: (b in down) for b in ("A", "B", "X", "Y", "LB", "RB", "START", "UP", "DOWN", "LEFT", "RIGHT", "RS")}
        throttle = max(-1.0, min(1.0, rt - lt + ly))
        return throttle, -lx, pressed, ry

    def rumble(self, strength, ms=150):
        try:
            if self.xi is not None:
                self.xi.rumble(strength, ms)
            elif self.pad is not None:
                self.pad.rumble(strength, strength, ms)
            elif self.joy is not None:
                self.joy.rumble(strength, strength, ms)
        except Exception:  # noqa: BLE001
            pass


def test_gamepad(seconds=20):
    """Print what the controller sends, to check it before driving."""
    pad = Gamepad()
    if not pad.ok:
        print("No controller found. Windows: check it shows in 'Set up USB game controllers' (joy.cpl). "
              "Linux: check /dev/input/js0 exists.")
        return
    print(f"Move the sticks, pull the triggers and press buttons for {seconds} s (Ctrl+C to stop).")
    t_end = time.time() + seconds
    while time.time() < t_end:
        thr, steer, pressed, ry = pad.read()
        if pressed:
            pad.rumble(0.5, 120)
        print(f"throttle {thr:+.2f}  steer {steer:+.2f}  right stick {ry:+.2f}  pressed {sorted(pressed) or ''}          ", end="\r")
        time.sleep(0.05)
    print()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scene", default="track", choices=["track", "flat", "step", "block", "slope", "terrain"])
    ap.add_argument("--kind", default="mare", choices=list(T.PRESETS))
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--height", type=float, default=0.10)
    ap.add_argument("--angle", type=float, default=20)
    ap.add_argument("--heading", default="up", choices=["up", "down", "cross"])
    ap.add_argument("--friction", type=float, default=C.FRICTION_REGOLITH)
    ap.add_argument("--design", default="as_built", choices=["as_built", "improved"])
    ap.add_argument("--auto", action="store_true", help="terrain: follow the planned path")
    ap.add_argument("--no-gamepad", action="store_true")
    ap.add_argument("--test-gamepad", action="store_true", help="only show what the controller sends, then exit")
    a = ap.parse_args()
    if a.test_gamepad:
        test_gamepad()
        return

    kw = dict(friction=a.friction)
    path = None
    if a.scene == "terrain":
        terr = T.make_terrain(a.kind, a.seed)
        kw["terr"] = terr
        path = T.plan_path(terr)
        print("planned path:", "none found" if path is None else f"{len(path)} waypoints (Start / --auto to follow)")
    elif a.scene in ("step", "block"):
        kw["height"] = a.height
    elif a.scene == "slope":
        kw.update(angle_deg=a.angle, heading=a.heading)

    sim = RoverSim(a.scene, **kw)
    fol = WaypointFollower(path, v=0.2) if (path and a.auto) else None
    if path and len(path) > 1:
        sim.reset(yaw=math.atan2(path[1][1] - path[0][1], path[1][0] - path[0][0]))
    pad = Gamepad() if not a.no_gamepad else None
    cmd = dict(v=0.0, wz=0.0, park=False, reset=False)
    state = dict(vmax=0.5, cam=0, last_rumble=0.0)
    print(f"design: {C.DESIGN}, wheels {2000 * C.WHEEL_RADIUS:.0f} mm, mass {sim.total_mass:.2f} kg, "
          f"top speed {V_TOP:.2f} m/s")

    def on_key(k):
        if k == KEY_UP:
            cmd["v"] = min(cmd["v"] + 0.05, V_TOP)
        elif k == KEY_DOWN:
            cmd["v"] = max(cmd["v"] - 0.05, -V_TOP)
        elif k == KEY_LEFT:
            cmd["wz"] = min(cmd["wz"] + 0.2, WZ_TOP)
        elif k == KEY_RIGHT:
            cmd["wz"] = max(cmd["wz"] - 0.2, -WZ_TOP)
        elif k == KEY_SPACE:
            cmd.update(v=0.0, wz=0.0)
        elif k == ord("B"):
            cmd["park"] = not cmd["park"]
        elif k == ord("R"):
            cmd["reset"] = True
        elif sim.has_drill:
            D = sim.drill
            if k == ord("U"):
                D["feed"] = C.FEED_SPEED if D["feed"] <= 0 else 0.0
            elif k == ord("J"):
                D["feed"] = -C.FEED_SPEED if D["feed"] >= 0 else 0.0
            elif k == ord("K"):
                D["spin"] = not D["spin"]
            elif k == ord("C"):
                D["chute"] = 0.0 if D["chute"] < -0.1 else C.CHUTE_AWAY
            elif k == ord("M"):
                D["mast"] = 0.0 if D["mast"] < -0.1 else -1.5708

    def set_camera(v):
        mode = state["cam"] % 3
        if mode == 2:
            v.cam.type = mujoco.mjtCamera.mjCAMERA_FREE
            return
        v.cam.type = mujoco.mjtCamera.mjCAMERA_TRACKING
        v.cam.trackbodyid = sim.base
        if mode == 0:     # chase, behind and above
            v.cam.distance, v.cam.elevation, v.cam.azimuth = 2.2, -20, sim.frame()[3]
        else:             # side view, good for obstacles and the suspension
            v.cam.distance, v.cam.elevation, v.cam.azimuth = 1.8, -5, 90 + sim.frame()[3]

    with mujoco.viewer.launch_passive(sim.m, sim.d, key_callback=on_key) as v:
        set_camera(v)
        last_print = 0.0
        while v.is_running():
            t0 = time.time()
            # ---- controller
            if pad is not None and pad.ok:
                thr, steer, pressed, ry = pad.read()
                if sim.has_drill:
                    D = sim.drill
                    D["feed"] = ry * C.FEED_SPEED
                    if "RS" in pressed or "RIGHT" in pressed:
                        D["spin"] = not D["spin"]
                    if "LEFT" in pressed:
                        D["chute"] = 0.0 if D["chute"] < -0.1 else C.CHUTE_AWAY
                    if "DOWN" in pressed:
                        D["mast"] = -1.5708
                    if "UP" in pressed:
                        D["mast"] = 0.0
                if "X" in pressed:
                    cmd["reset"] = True
                if "B" in pressed:
                    cmd.update(v=0.0, wz=0.0, park=False)
                if "A" in pressed:
                    cmd["park"] = not cmd["park"]
                if "Y" in pressed:
                    state["cam"] += 1
                    set_camera(v)
                if "LB" in pressed:
                    state["vmax"] = max(0.1, state["vmax"] - 0.1)
                if "RB" in pressed:
                    state["vmax"] = min(1.0, state["vmax"] + 0.1)
                if "START" in pressed and path:
                    fol = None if fol is not None else WaypointFollower(path, v=0.2)
                if thr or steer:
                    cmd["park"] = False
                cmd["v"] = thr * state["vmax"] * V_TOP
                cmd["wz"] = steer * WZ_TOP * (0.6 if abs(thr) > 0.1 else 1.0)
            # ---- apply
            if cmd["reset"]:
                sim.reset(yaw=(math.atan2(path[1][1] - path[0][1], path[1][0] - path[0][0]) if path and len(path) > 1 else None))
                cmd.update(v=0.0, wz=0.0, reset=False, park=False)
                if fol is not None:
                    fol = WaypointFollower(path, v=0.2)
            if sim.has_drill and sim.drill["depth"] > 0.002:
                cmd["park"] = True                                     # auger in the ground: stay parked
            if fol is not None and not fol.done:
                vv, wz = fol.command(sim)
                sim.drive(vv, wz)
            elif cmd["park"]:
                if not sim.parked:
                    sim.park()
            else:
                if sim.parked:
                    sim.unpark()
                sim.drive(cmd["v"], cmd["wz"])
            sim.step(1 / 60)
            if state["cam"] % 3 == 0 and v.cam.type == mujoco.mjtCamera.mjCAMERA_TRACKING:
                v.cam.azimuth = sim.frame()[3]        # keep the chase camera behind
            # ---- telemetry
            if sim.log:
                r = sim.log[-1]
                recent = sim.log[-10:]                                   # last 0.2 s: grousers make loads flicker
                fn = [sum(q[k] for q in recent) / len(recent) for k in r if k.startswith("N_")]
                tau = [abs(r[k]) for k in r if k.startswith("tau_")]
                warn = abs(r["pitch"]) > 25 or abs(r["roll"]) > 25 or min(fn) < 0.05
                if pad is not None and warn and time.time() - state["last_rumble"] > 0.4:
                    pad.rumble(0.6)
                    state["last_rumble"] = time.time()
                text = (f"{'PARKED' if sim.parked else ('AUTO' if fol is not None else 'DRIVE')}  "
                        f"v {r['v_fwd']:+.2f} m/s (limit {state['vmax'] * V_TOP:.2f})\n"
                        f"pitch {r['pitch']:+5.1f}  roll {r['roll']:+5.1f} deg\n"
                        f"rocker {r['rocker_R']:+5.1f}  bogie L/R {r.get('bogie_L', 0):+5.1f}/{r.get('bogie_R', 0):+5.1f}\n"
                        f"slip {r['slip']:+.2f}   power {r['power_W']:5.1f} W\n"
                        f"max wheel torque {max(tau) if tau else 0:.2f} N.m ({100 * (max(tau) if tau else 0) / C.MOTOR_STALL_TORQUE:.0f}% stall)\n"
                        f"min wheel load {min(fn):.1f} N" + ("   <- WHEEL OFF THE GROUND" if min(fn) < 0.05 else ""))
                if sim.has_drill:
                    D = sim.drill
                    text += (f"\n-- drill --\nmast {r['mast_deg']:+5.0f} deg   chute {'away' if r['chute_deg'] < -45 else ('under auger' if r['chute_deg'] > -10 else 'moving')}\n"
                             f"auger {'ON' if D['spin'] else 'off'} {r['auger_rpm']:4.0f} rpm  {r['auger_torque_Nm']:.2f} N.m\n"
                             f"feed {r['drill_feed_mm']:6.0f} mm   depth {r['drill_depth_mm']:5.0f} mm\n"
                             f"thrust {r['drill_thrust_N']:5.1f} N (limit {C.DRILL_THRUST_LIMIT:.0f})" +
                             (f"\n! {D['msg']}" if D["msg"] else ""))
                try:
                    v.set_texts((mujoco.mjtFontScale.mjFONTSCALE_150, mujoco.mjtGridPos.mjGRID_TOPLEFT,
                                 "", text))
                except Exception:  # noqa: BLE001  (older MuJoCo: terminal only)
                    pass
                if sim.d.time - last_print > 0.5:
                    print(text.replace("\n", " | "), end="\r")
                    last_print = sim.d.time
            v.sync()
            dt = 1 / 60 - (time.time() - t0)
            if dt > 0:
                time.sleep(dt)
            sim.log[:] = sim.log[-200:]
            sim.qpos_hist[:] = sim.qpos_hist[-2:]


if __name__ == "__main__":
    main()
