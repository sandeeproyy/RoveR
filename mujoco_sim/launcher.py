#!/usr/bin/env python3
"""Point-and-click launcher for the lunar rover simulation (Windows and Linux).

    python launcher.py                 (Linux: python3 launcher.py; needs sudo apt install python3-tk)
    python launcher.py --smoke         build the window, check it, exit (no display needed to test imports)

Everything is configurable in the window:

  * Drive tab    pick a scene and drive it with an Xbox controller or the keyboard.
  * Campaign tab set the drive speed, friction, every obstacle/slope/traverse/drill
                 sweep and the report title, then run the whole test campaign.
  * Report tab   run the self-check, open the generated report, or rebuild it.

Output of the scripts appears live in the console at the bottom. Nothing is typed
into a terminal, so the simulation can be demonstrated on a moment's notice.
"""
import os
import queue
import subprocess
import sys
import threading
import traceback
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import ttk, messagebox

import config as C

HERE = Path(__file__).resolve().parent
PY = sys.executable
RESULTS = C.RESULTS_DIR


def _model_summary():
    """Read the live URDF so the window always shows the model actually loaded."""
    try:
        import rover_model as RM
        m, cog, _ = RM.total_mass_and_cog()
        return (f"REV01 final  ·  Fusion Rover_Final.f3z / ROVER_final.step\n"
                f"{m:.3f} kg  ·  16 links, 15 joints  ·  CoG "
                f"({1000 * cog[0]:.1f}, {1000 * cog[1]:.1f}, {1000 * cog[2]:.1f}) mm\n"
                f"206.3 mm PETG wheels  ·  4-DOF drill sampler  ·  speed cap {C.MAX_DRIVE_SPEED:.2f} m/s")
    except Exception:  # noqa: BLE001 - the window must still open if the URDF is missing
        return ("REV01 final  ·  ROVER_final.step\n"
                f"speed cap {C.MAX_DRIVE_SPEED:.2f} m/s  ·  see cad_model/README.md")


def _floats(s):
    return tuple(float(x) for x in s.replace(";", ",").split(",") if x.strip())


def _ints(s):
    return tuple(int(x) for x in s.replace(";", ",").split(",") if x.strip())


def _names(s):
    return tuple(x.strip() for x in s.replace(";", ",").split(",") if x.strip())


class Launcher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lunar rover simulation — REV01")
        self.geometry("1020x720")
        self.minsize(880, 560)
        self.proc = None
        self.q = queue.Queue()

        self.scene = tk.StringVar(value="track")
        self.kind = tk.StringVar(value="mare")
        self.seed = tk.IntVar(value=1)
        self.height = tk.IntVar(value=100)
        self.angle = tk.IntVar(value=30)
        self.heading = tk.StringVar(value="up")
        self.auto = tk.BooleanVar(value=False)
        self.drive_friction = tk.StringVar(value=f"{C.FRICTION_REGOLITH:.2f}")

        self.campaigns = {k: tk.BooleanVar(value=True) for k in ("obstacle", "slope", "traverse", "drill")}
        self.speed = tk.StringVar(value=f"{C.DRIVE_SPEED:.2f}")
        self.friction = tk.StringVar(value=f"{C.FRICTION_REGOLITH:.2f}")
        self.rock_friction = tk.StringVar(value=f"{C.FRICTION_ROCK:.2f}")
        self.ob_heights = tk.StringVar(value="30,50,80,100")
        self.ob_kinds = {k: tk.BooleanVar(value=True) for k in ("step", "block")}
        self.slope_angles = tk.StringVar(value="0,15,30")
        self.headings = {k: tk.BooleanVar(value=True) for k in ("up", "down", "cross")}
        self.tr_kinds = {k: tk.BooleanVar(value=True) for k in ("mare", "highland")}
        self.tr_seeds = tk.StringVar(value="1")
        self.drill_angles = tk.StringVar(value="0,15,30")
        self.drill_headings = {k: tk.BooleanVar(value=True) for k in ("up", "down", "cross")}
        self.thrust = tk.StringVar(value=f"{C.DRILL_THRUST_MAX:.0f}")
        self.quick = tk.BooleanVar(value=True)
        self.images = tk.BooleanVar(value=True)
        self.sensitivity = tk.BooleanVar(value=False)
        self.title_txt = tk.StringVar(value="REV01 detailed simulation report")

        self._build_header()
        self._build_tabs()
        self._build_console()
        self.after(100, self.pump)

    # ---------------------------------------------------------------- layout
    def _build_header(self):
        top = ttk.Frame(self, padding=(12, 10, 12, 4))
        top.pack(fill="x")
        ttk.Label(top, text="LUNAR REGOLITH ROVER — simulation control",
                  font=("Segoe UI", 15, "bold")).pack(anchor="w")
        ttk.Label(top, text=_model_summary(), foreground="#444").pack(anchor="w", pady=(2, 0))
        ttk.Separator(self).pack(fill="x", padx=12, pady=(6, 0))

    def _build_tabs(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=12, pady=8)
        self._drive_tab(nb)
        self._campaign_tab(nb)
        self._report_tab(nb)

    def _drive_tab(self, nb):
        tab = ttk.Frame(nb, padding=10)
        nb.add(tab, text="Drive the rover")

        left = ttk.LabelFrame(tab, text="Scene", padding=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        scenes = [("Test track — blocks, step, ramps, rocks", "track"),
                  ("Crater terrain (A* path available)", "terrain"),
                  ("Single step obstacle", "step"),
                  ("Block under the left wheels", "block"),
                  ("Slope", "slope"),
                  ("Flat ground", "flat")]
        for txt, val in scenes:
            ttk.Radiobutton(left, text=txt, variable=self.scene, value=val).pack(anchor="w")

        right = ttk.LabelFrame(tab, text="Scene settings", padding=10)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(1, weight=1)
        r = 0
        ttk.Label(right, text="Terrain type").grid(row=r, column=0, sticky="w", pady=2)
        ttk.Combobox(right, textvariable=self.kind, values=["mare", "highland"], width=14,
                     state="readonly").grid(row=r, column=1, sticky="w")
        r += 1
        ttk.Label(right, text="Terrain seed").grid(row=r, column=0, sticky="w", pady=2)
        ttk.Spinbox(right, from_=1, to=99, textvariable=self.seed, width=8).grid(row=r, column=1, sticky="w")
        r += 1
        ttk.Label(right, text="Obstacle height (mm)").grid(row=r, column=0, sticky="w", pady=2)
        ttk.Spinbox(right, from_=10, to=200, increment=10, textvariable=self.height,
                    width=8).grid(row=r, column=1, sticky="w")
        r += 1
        ttk.Label(right, text="Slope angle (deg)").grid(row=r, column=0, sticky="w", pady=2)
        ttk.Spinbox(right, from_=0, to=40, increment=5, textvariable=self.angle,
                    width=8).grid(row=r, column=1, sticky="w")
        r += 1
        ttk.Label(right, text="Slope direction").grid(row=r, column=0, sticky="w", pady=2)
        ttk.Combobox(right, textvariable=self.heading, values=["up", "down", "cross"], width=12,
                     state="readonly").grid(row=r, column=1, sticky="w")
        r += 1
        ttk.Label(right, text="Ground friction μ").grid(row=r, column=0, sticky="w", pady=2)
        ttk.Entry(right, textvariable=self.drive_friction, width=8).grid(row=r, column=1, sticky="w")
        r += 1
        ttk.Checkbutton(right, text="Auto-drive the planned path (terrain)",
                        variable=self.auto).grid(row=r, column=0, columnspan=2, sticky="w", pady=(6, 0))

        buttons = ttk.Frame(tab)
        buttons.grid(row=1, column=0, columnspan=2, sticky="w", pady=(12, 0))
        ttk.Button(buttons, text="▶  Drive", command=self.drive).pack(side="left", padx=(0, 6))
        ttk.Button(buttons, text="Test the controller", command=self.test_gamepad).pack(side="left", padx=6)
        ttk.Button(buttons, text="Self-check the model", command=self.selfcheck).pack(side="left", padx=6)

        help_txt = (
            "Xbox: RT/LT forward/reverse · left stick steer · A park · B stop · X reset · Y camera · "
            "LB/RB speed limit · Start auto-drive.  Drill: right stick feed · right-stick click auger · "
            "D-pad left chute · D-pad down/up fold/deploy mast.\n"
            "Keyboard: arrows drive/steer · Space stop · B park · R reset · Y camera · J/U feed · K auger · "
            "C chute · M mast.  Click the 3D view first so it has keyboard focus.")
        ttk.Label(tab, text=help_txt, wraplength=980, foreground="#555",
                  justify="left").grid(row=2, column=0, columnspan=2, sticky="w", pady=(12, 0))

    def _scrollable(self, parent):
        """A vertically scrollable tab body, so every setting stays reachable on small screens."""
        outer = ttk.Frame(parent)
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, highlightthickness=0, background=self.cget("background"))
        sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        body = ttk.Frame(canvas, padding=10)
        win = canvas.create_window((0, 0), window=body, anchor="nw")

        def _fit(event):
            canvas.itemconfigure(win, width=event.width)
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _wheel(event):
            canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")

        canvas.bind("<Configure>", _fit)
        body.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _wheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        return body

    def _campaign_tab(self, nb):
        tab = ttk.Frame(nb)
        nb.add(tab, text="Test campaign & report")
        body = self._scrollable(tab)

        # --- what to run
        f1 = ttk.LabelFrame(body, text="Campaigns", padding=8)
        f1.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 8))
        for key, label in (("obstacle", "Obstacle climbing"), ("slope", "Slopes"),
                           ("traverse", "Crater traverse"), ("drill", "Drilling stability")):
            ttk.Checkbutton(f1, text=label, variable=self.campaigns[key]).pack(anchor="w")

        f2 = ttk.LabelFrame(body, text="Run settings", padding=8)
        f2.grid(row=0, column=1, sticky="nsew", padx=8, pady=(0, 8))
        f2.columnconfigure(1, weight=1)
        r = 0
        ttk.Label(f2, text="Drive speed (m/s)").grid(row=r, column=0, sticky="w", pady=2)
        ttk.Spinbox(f2, from_=0.05, to=C.MAX_DRIVE_SPEED, increment=0.01, textvariable=self.speed,
                    width=8).grid(row=r, column=1, sticky="w")
        r += 1
        ttk.Label(f2, text=f"Speed cap {C.MAX_DRIVE_SPEED:.2f} m/s (MR-07 ≤ 0.35)",
                  foreground="#666").grid(row=r, column=0, columnspan=2, sticky="w")
        r += 1
        ttk.Label(f2, text="Regolith μ").grid(row=r, column=0, sticky="w", pady=2)
        ttk.Entry(f2, textvariable=self.friction, width=8).grid(row=r, column=1, sticky="w")
        r += 1
        ttk.Label(f2, text="Rock / step-face μ").grid(row=r, column=0, sticky="w", pady=2)
        ttk.Entry(f2, textvariable=self.rock_friction, width=8).grid(row=r, column=1, sticky="w")
        r += 1
        ttk.Label(f2, text="Report title").grid(row=r, column=0, sticky="w", pady=2)
        ttk.Entry(f2, textvariable=self.title_txt, width=34).grid(row=r, column=1, sticky="we")
        r += 1
        ttk.Checkbutton(f2, text="Quick sweep (few minutes)", variable=self.quick).grid(
            row=r, column=0, columnspan=2, sticky="w", pady=(4, 0))
        r += 1
        ttk.Checkbutton(f2, text="Render snapshots (needs OpenGL)", variable=self.images).grid(
            row=r, column=0, columnspan=2, sticky="w")
        r += 1
        ttk.Checkbutton(f2, text="Loose-regolith & rough-rock sensitivity reruns",
                        variable=self.sensitivity).grid(row=r, column=0, columnspan=2, sticky="w")

        f3 = ttk.LabelFrame(body, text="Sweeps (comma-separated)", padding=8)
        f3.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(0, 8))
        for c in range(4):
            f3.columnconfigure(c, weight=1 if c % 2 else 0)
        rows = [
            ("Obstacle heights (mm)", self.ob_heights, "Slope angles (deg)", self.slope_angles),
            ("Traverse seeds", self.tr_seeds, "Drill angles (deg)", self.drill_angles),
            ("Max drill thrust (N)", self.thrust, "", None),
        ]
        for i, (l1, v1, l2, v2) in enumerate(rows):
            ttk.Label(f3, text=l1).grid(row=i, column=0, sticky="w", pady=2)
            ttk.Entry(f3, textvariable=v1, width=22).grid(row=i, column=1, sticky="w", padx=(0, 18))
            if l2:
                ttk.Label(f3, text=l2).grid(row=i, column=2, sticky="w", pady=2)
                ttk.Entry(f3, textvariable=v2, width=22).grid(row=i, column=3, sticky="w")

        f4 = ttk.LabelFrame(body, text="Directions", padding=8)
        f4.grid(row=2, column=0, columnspan=2, sticky="nsew")
        cols = [("Obstacle kind", self.ob_kinds), ("Slope heading", self.headings),
                ("Drill heading", self.drill_headings), ("Traverse terrain", self.tr_kinds)]
        for ci, (title, vars_) in enumerate(cols):
            box = ttk.Frame(f4)
            box.grid(row=0, column=ci, sticky="nw", padx=(0, 22))
            ttk.Label(box, text=title, font=("Segoe UI", 9, "bold")).pack(anchor="w")
            for k, v in vars_.items():
                ttk.Checkbutton(box, text=k, variable=v).pack(anchor="w")

        actions = ttk.Frame(body)
        actions.grid(row=3, column=0, columnspan=2, sticky="w", pady=(12, 0))
        ttk.Button(actions, text="▶  Run campaign + build report", command=self.tests).pack(side="left")
        ttk.Button(actions, text="Rebuild report from saved results",
                   command=self.rebuild_report).pack(side="left", padx=8)
        ttk.Button(actions, text="Preset: quick demo (0.30 m/s)", command=self.preset_demo).pack(side="left", padx=8)
        ttk.Button(actions, text="Preset: full campaign", command=self.preset_full).pack(side="left", padx=8)
        ttk.Button(actions, text="Preset: near-limit (0.32 m/s)", command=self.preset_limit).pack(side="left", padx=8)

    def _report_tab(self, nb):
        tab = ttk.Frame(nb, padding=10)
        nb.add(tab, text="Report & notes")

        f = ttk.LabelFrame(tab, text="Output", padding=10)
        f.pack(fill="x")
        ttk.Button(f, text="Open report (HTML, with figures)", command=self.open_html).pack(side="left", padx=4)
        ttk.Button(f, text="Open report (Markdown)", command=self.open_md).pack(side="left", padx=4)
        ttk.Button(f, text="Open results folder", command=self.open_results).pack(side="left", padx=4)
        ttk.Button(f, text="Rebuild report from saved results", command=self.rebuild_report).pack(side="left", padx=4)
        ttk.Button(f, text="Self-check the model", command=self.selfcheck).pack(side="left", padx=4)

        note = f"""The report is rebuilt from `results/run_config.json` plus every campaign summary and CSV log,
so it always describes the run that produced it.

What each campaign shows
  Obstacle climbing   full-width steps and one-side blocks, 20–160 mm, both drive directions; peak wheel
                      torque, body pitch, bogie travel and wheel loads.
  Slopes              parked brake-hold, then straight up/down/across 0–35°; speed, slip, wheel lift,
                      creep and energy. Sliding at 30° on μ = 0.6 is a real result, not a failure to tune.
  Crater traverse     procedurally generated mare and highland fields, A* path, hazards, recoveries.
  Drilling stability  auger thrust ramped to the feed limit on slopes 0–30°, first wheel lift, sliding
                      and tipping limits, safe thrust.

The model is the final Fusion export (16 links, 15 joints, 21.355633 kg visible mass, CoG
46.33 / −0.09 / 280.07 mm in the ground frame). The default demo speed is 0.30 m/s; the software
cap is 0.32 m/s and the physical limit at 30 rpm is 0.324 m/s.
"""
        t = tk.Text(tab, height=14, wrap="word", relief="flat", background=self.cget("background"),
                    font=("Segoe UI", 9))
        t.insert("1.0", note)
        t.configure(state="disabled")
        t.pack(fill="both", expand=True, pady=(10, 0))

    def _build_console(self):
        bar = ttk.Frame(self, padding=(12, 0))
        bar.pack(fill="x")
        ttk.Button(bar, text="■ Stop", command=self.stop).pack(side="right")
        ttk.Label(bar, text="live output", foreground="#555").pack(side="left")
        wrap = ttk.Frame(self, padding=(12, 4, 12, 12))
        wrap.pack(fill="both", expand=True)
        self.out = tk.Text(wrap, height=7, bg="#111", fg="#ddd", insertbackground="#ddd",
                           font=("Consolas", 9), wrap="none")
        sb = ttk.Scrollbar(wrap, command=self.out.yview)
        self.out.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.out.pack(side="left", fill="both", expand=True)

    # ---------------------------------------------------------------- actions
    def drive(self):
        a = ["drive.py", "--scene", self.scene.get()]
        sc = self.scene.get()
        try:
            fr = float(self.drive_friction.get())
        except ValueError:
            messagebox.showerror("Bad value", "Ground friction must be a number, e.g. 0.6.")
            return
        a += ["--friction", f"{fr:g}"]
        if sc == "terrain":
            a += ["--kind", self.kind.get(), "--seed", str(self.seed.get())]
            if self.auto.get():
                a.append("--auto")
        elif sc in ("step", "block"):
            a += ["--height", f"{self.height.get() / 1000:.3f}"]
        elif sc == "slope":
            a += ["--angle", str(self.angle.get()), "--heading", self.heading.get()]
        self.run(a)

    def test_gamepad(self):
        self.run(["drive.py", "--test-gamepad"])

    def selfcheck(self):
        self.run(["selfcheck.py"])

    def _campaign_args(self):
        try:
            sp = float(self.speed.get())
            fr = float(self.friction.get())
            rf = float(self.rock_friction.get())
            th = float(self.thrust.get())
            hs = _floats(self.ob_heights.get())
            sa = _floats(self.slope_angles.get())
            seeds = _ints(self.tr_seeds.get())
            da = _floats(self.drill_angles.get())
        except ValueError as e:
            messagebox.showerror("Bad value", f"Check the numeric fields: {e}")
            return None
        if not 0 < sp <= C.MAX_DRIVE_SPEED + 1e-9:
            messagebox.showerror("Speed out of range",
                                 f"Drive speed must be between 0 and {C.MAX_DRIVE_SPEED:.2f} m/s "
                                 f"(MR-07: 0.10–0.35 m/s overall).")
            return None
        chosen = [k for k, v in self.campaigns.items() if v.get()]
        if not chosen:
            messagebox.showerror("Nothing to run", "Tick at least one campaign.")
            return None
        a = ["run_tests.py"] + chosen
        if self.quick.get():
            a.append("--quick")
        if not self.images.get():
            a.append("--no-images")
        if not self.sensitivity.get():
            a.append("--no-sensitivity")
        a += ["--speed", f"{sp:g}", "--friction", f"{fr:g}", "--rock-friction", f"{rf:g}",
              "--thrust-max", f"{th:g}", "--title", self.title_txt.get()]
        if hs and "obstacle" in chosen:
            a += ["--obstacle-heights", ",".join(f"{v:g}" for v in hs)]
        kinds = [k for k, v in self.ob_kinds.items() if v.get()]
        if kinds and "obstacle" in chosen:
            a += ["--obstacle-kinds", ",".join(kinds)]
        if sa and "slope" in chosen:
            a += ["--slope-angles", ",".join(f"{v:g}" for v in sa)]
        hd = [k for k, v in self.headings.items() if v.get()]
        if hd and "slope" in chosen:
            a += ["--headings", ",".join(hd)]
        tk_ = [k for k, v in self.tr_kinds.items() if v.get()]
        if tk_ and "traverse" in chosen:
            a += ["--traverse-kinds", ",".join(tk_)]
        if seeds and "traverse" in chosen:
            a += ["--traverse-seeds", ",".join(str(v) for v in seeds)]
        if da and "drill" in chosen:
            a += ["--drill-angles", ",".join(f"{v:g}" for v in da)]
        dh = [k for k, v in self.drill_headings.items() if v.get()]
        if dh and "drill" in chosen:
            a += ["--drill-headings", ",".join(dh)]
        return a

    def tests(self):
        a = self._campaign_args()
        if a:
            self.run(a)

    def rebuild_report(self):
        self.run(["report.py"])

    def open_html(self):
        p = RESULTS / "report.html"
        if not p.exists():
            messagebox.showinfo("No report yet", "Run a campaign first (or rebuild from saved results).")
            return
        webbrowser.open(p.as_uri())

    def open_md(self):
        p = RESULTS / "report.md"
        if not p.exists():
            messagebox.showinfo("No report yet", "Run a campaign first (or rebuild from saved results).")
            return
        try:
            os.startfile(p)  # Windows
        except AttributeError:
            subprocess.Popen(["xdg-open", str(p)])

    def open_results(self):
        RESULTS.mkdir(parents=True, exist_ok=True)
        try:
            os.startfile(RESULTS)  # Windows
        except AttributeError:
            subprocess.Popen(["xdg-open", str(RESULTS)])

    # ---------------------------------------------------------------- presets
    def preset_demo(self):
        self.quick.set(True)
        self.images.set(True)
        self.sensitivity.set(False)
        self.speed.set("0.30")
        self.friction.set(f"{C.FRICTION_REGOLITH:.2f}")
        self.rock_friction.set(f"{C.FRICTION_ROCK:.2f}")
        self.ob_heights.set("30,50,80,100")
        self.slope_angles.set("0,15,30")
        self.tr_seeds.set("1")
        self.drill_angles.set("0,15,30")
        self.thrust.set(f"{C.DRILL_THRUST_MAX:.0f}")
        for v in self.campaigns.values():
            v.set(True)
        self.title_txt.set("REV01 demonstration report (0.30 m/s)")

    def preset_full(self):
        self.quick.set(False)
        self.images.set(True)
        self.sensitivity.set(True)
        self.speed.set("0.30")
        self.friction.set(f"{C.FRICTION_REGOLITH:.2f}")
        self.rock_friction.set(f"{C.FRICTION_ROCK:.2f}")
        self.ob_heights.set("20,30,40,50,60,80,100,120")
        self.slope_angles.set("0,5,10,15,20,25,30,35")
        self.tr_seeds.set("1,2,3")
        self.drill_angles.set("0,5,10,15,20,25,30")
        self.thrust.set(f"{C.DRILL_THRUST_MAX:.0f}")
        for v in self.campaigns.values():
            v.set(True)
        self.title_txt.set("REV01 detailed simulation report (0.30 m/s)")

    def preset_limit(self):
        self.quick.set(True)
        self.images.set(True)
        self.sensitivity.set(True)
        self.speed.set(f"{C.MAX_DRIVE_SPEED:.2f}")
        self.friction.set(f"{C.FRICTION_REGOLITH:.2f}")
        self.rock_friction.set(f"{C.FRICTION_ROCK:.2f}")
        self.ob_heights.set("80,100,120")
        self.slope_angles.set("15,25,30,35")
        self.tr_seeds.set("1")
        self.drill_angles.set("0,15,30")
        self.thrust.set(f"{C.DRILL_THRUST_MAX:.0f}")
        for v in self.campaigns.values():
            v.set(True)
        self.title_txt.set(f"REV01 near-limit report ({C.MAX_DRIVE_SPEED:.2f} m/s)")

    # ---------------------------------------------------------------- process
    def run(self, args):
        if self.proc and self.proc.poll() is None:
            messagebox.showwarning("Busy", "Something is still running. Press Stop first.")
            return
        cmd = [PY, "-u"] + args
        self.out.insert("end", "\n$ " + " ".join(["python"] + args) + "\n")
        self.out.see("end")
        env = dict(os.environ, PYTHONUNBUFFERED="1")
        try:
            self.proc = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                         text=True, bufsize=1, env=env)
        except OSError as e:
            messagebox.showerror("Could not start", str(e))
            return
        threading.Thread(target=self._reader, args=(self.proc,), daemon=True).start()

    def _reader(self, p):
        for line in p.stdout:
            self.q.put(line)
        self.q.put(f"[finished, exit code {p.wait()}]\n")

    def pump(self):
        try:
            while True:
                s = self.q.get_nowait()
                s = s.replace("\r", "\n")
                self.out.insert("end", s)
                if int(self.out.index("end-1c").split(".")[0]) > 6000:
                    self.out.delete("1.0", "2000.0")
                self.out.see("end")
        except queue.Empty:
            pass
        self.after(100, self.pump)

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            self.out.insert("end", "[stopped]\n")
            self.out.see("end")


def main():
    smoke = "--smoke" in sys.argv
    try:
        app = Launcher()
    except Exception:  # noqa: BLE001 - show a useful error instead of a vanishing window
        traceback.print_exc()
        try:
            r = tk.Tk()
            r.withdraw()
            messagebox.showerror("Launcher failed to start",
                                 "The simulation window could not be built.\n\n" + traceback.format_exc())
            r.destroy()
        except Exception:  # noqa: BLE001
            pass
        return 1
    if smoke:
        app.update_idletasks()
        app.update()
        print("launcher OK:", app.winfo_geometry())
        app.destroy()
        return 0
    app.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
