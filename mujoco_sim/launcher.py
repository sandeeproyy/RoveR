#!/usr/bin/env python3
"""Point-and-click launcher for the lunar rover simulation (Windows and Linux).

    python launcher.py          (Linux: python3 launcher.py; needs  sudo apt install python3-tk)

Pick the design and the scene, then press a button: drive with the Xbox controller or the
keyboard, check the controller, run the self-check or the test campaign, open the report.
Output of the scripts appears in the window.
"""
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import ttk, messagebox

HERE = Path(__file__).resolve().parent
PY = sys.executable


class Launcher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lunar rover simulation")
        self.geometry("900x640")
        self.proc = None
        self.q = queue.Queue()

        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")

        # ---- choices
        self.design = tk.StringVar(value="as_built")
        self.scene = tk.StringVar(value="track")
        self.kind = tk.StringVar(value="mare")
        self.seed = tk.IntVar(value=1)
        self.height = tk.IntVar(value=100)
        self.angle = tk.IntVar(value=20)
        self.heading = tk.StringVar(value="up")
        self.auto = tk.BooleanVar(value=False)
        self.quick = tk.BooleanVar(value=True)

        f = ttk.LabelFrame(top, text="Design", padding=8)
        f.grid(row=0, column=0, sticky="nsew", padx=4)
        ttk.Radiobutton(f, text="As built (Fusion, 103 mm wheels)", variable=self.design, value="as_built").pack(anchor="w")
        ttk.Radiobutton(f, text="Improved (206 mm wheels)", variable=self.design, value="improved").pack(anchor="w")

        f = ttk.LabelFrame(top, text="Scene to drive", padding=8)
        f.grid(row=0, column=1, sticky="nsew", padx=4)
        scenes = [("Test track (blocks, step, ramps, rocks)", "track"), ("Crater terrain", "terrain"),
                  ("Step obstacle", "step"), ("Block under left wheels", "block"), ("Slope", "slope"), ("Flat", "flat")]
        for txt, val in scenes:
            ttk.Radiobutton(f, text=txt, variable=self.scene, value=val).pack(anchor="w")

        f = ttk.LabelFrame(top, text="Scene settings", padding=8)
        f.grid(row=0, column=2, sticky="nsew", padx=4)
        r = 0
        ttk.Label(f, text="Terrain").grid(row=r, column=0, sticky="w")
        ttk.Combobox(f, textvariable=self.kind, values=["mare", "highland"], width=10, state="readonly").grid(row=r, column=1)
        r += 1
        ttk.Label(f, text="Terrain seed").grid(row=r, column=0, sticky="w")
        ttk.Spinbox(f, from_=1, to=99, textvariable=self.seed, width=10).grid(row=r, column=1)
        r += 1
        ttk.Label(f, text="Obstacle height (mm)").grid(row=r, column=0, sticky="w")
        ttk.Spinbox(f, from_=10, to=200, increment=10, textvariable=self.height, width=10).grid(row=r, column=1)
        r += 1
        ttk.Label(f, text="Slope angle (deg)").grid(row=r, column=0, sticky="w")
        ttk.Spinbox(f, from_=0, to=40, increment=5, textvariable=self.angle, width=10).grid(row=r, column=1)
        r += 1
        ttk.Label(f, text="Slope direction").grid(row=r, column=0, sticky="w")
        ttk.Combobox(f, textvariable=self.heading, values=["up", "down", "cross"], width=10, state="readonly").grid(row=r, column=1)
        r += 1
        ttk.Checkbutton(f, text="Auto-drive the planned path (terrain)", variable=self.auto).grid(row=r, column=0, columnspan=2, sticky="w")

        # ---- buttons
        b = ttk.Frame(self, padding=(10, 0))
        b.pack(fill="x")
        ttk.Button(b, text="▶  Drive", command=self.drive).pack(side="left", padx=3)
        ttk.Button(b, text="Test controller", command=lambda: self.run(["drive.py", "--test-gamepad"])).pack(side="left", padx=3)
        ttk.Button(b, text="Self-check", command=lambda: self.run(["selfcheck.py"])).pack(side="left", padx=3)
        ttk.Button(b, text="Run test campaign", command=self.tests).pack(side="left", padx=3)
        ttk.Checkbutton(b, text="quick", variable=self.quick).pack(side="left")
        ttk.Button(b, text="Design study", command=lambda: self.run(["design_study.py"])).pack(side="left", padx=3)
        ttk.Button(b, text="Open report", command=self.report).pack(side="left", padx=3)
        ttk.Button(b, text="■ Stop", command=self.stop).pack(side="right", padx=3)

        help_txt = ("Drive: Xbox RT/LT forward/reverse, left stick steer, A park, B stop, X reset, Y camera, "
                    "LB/RB speed limit, Start auto-drive.   Drill: right stick feed, right-stick click auger, "
                    "D-pad left chute, D-pad down/up fold/deploy mast.   Keyboard: arrows, Space, B, R; "
                    "drill J/U/K/C/M.")
        ttk.Label(self, text=help_txt, wraplength=870, foreground="#555").pack(fill="x", padx=12, pady=6)

        self.out = tk.Text(self, height=20, bg="#111", fg="#ddd", insertbackground="#ddd", font=("Consolas", 10))
        self.out.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.after(100, self.pump)

    # ------------------------------------------------------------ actions
    def drive(self):
        a = ["drive.py", "--design", self.design.get(), "--scene", self.scene.get()]
        sc = self.scene.get()
        if sc == "terrain":
            a += ["--kind", self.kind.get(), "--seed", str(self.seed.get())]
            if self.auto.get():
                a.append("--auto")
        elif sc in ("step", "block"):
            a += ["--height", f"{self.height.get() / 1000:.3f}"]
        elif sc == "slope":
            a += ["--angle", str(self.angle.get()), "--heading", self.heading.get()]
        self.run(a)

    def tests(self):
        a = ["run_tests.py", "--design", self.design.get()]
        if self.quick.get():
            a.append("--quick")
        self.run(a)

    def report(self):
        d = HERE / ("results" if self.design.get() == "as_built" else "results_improved") / "report.html"
        if not d.exists():
            messagebox.showinfo("No report yet", f"{d.name} not found.\nRun the test campaign for this design first.")
            return
        webbrowser.open(d.as_uri())

    def run(self, args):
        if self.proc and self.proc.poll() is None:
            messagebox.showwarning("Busy", "Something is still running. Press Stop first.")
            return
        cmd = [PY, "-u"] + args
        self.out.insert("end", "\n$ " + " ".join(["python"] + args) + "\n")
        self.out.see("end")
        env = dict(os.environ, PYTHONUNBUFFERED="1")
        self.proc = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, bufsize=1, env=env)
        threading.Thread(target=self._reader, args=(self.proc,), daemon=True).start()

    def _reader(self, p):
        for line in p.stdout:
            self.q.put(line)
        self.q.put(f"[finished, exit code {p.wait()}]\n")

    def pump(self):
        try:
            while True:
                s = self.q.get_nowait()
                s = s.replace("\r", "\n")             # live telemetry lines
                self.out.insert("end", s)
                if int(self.out.index("end-1c").split(".")[0]) > 3000:
                    self.out.delete("1.0", "1000.0")
                self.out.see("end")
        except queue.Empty:
            pass
        self.after(100, self.pump)

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            self.out.insert("end", "[stopped]\n")


if __name__ == "__main__":
    Launcher().mainloop()
