#!/usr/bin/env python3
"""Split the drill sampler (one rigid link in the export) into its moving parts, so the
drill can be operated in the simulation:

  drill_mast      posts, MGN12 rails, plates, NEMA17 + Tr8x2 lead screw, chute servo
                  -> hinge about Y at the fold gearmotors (mast_fold_joint): 0 = deployed
                     (as in the CAD), -90 deg = folded back onto the mast rest
  drill_carriage  carriage, MGN12H blocks, T8 lead nut, auger gearmotor, coupler, bearings
                  -> slides along the mast on the lead screw (drill_feed_joint), 0 = top,
                     -0.525 m = bottom (auger tip about 150 mm below the ground)
  drill_auger     25 mm auger -> spins about its axis (drill_auger_joint)
  drill_chute     transfer chute + servo horn -> hinge about the servo pivot pin
                  (chute_joint, CAD joint "chute-tilt"): 0 = under the auger (CAD pose),
                  -50 deg = tilted away (CAD limit)

Body groups, masses and the joint positions come from the Fusion master (body list of
drill-sampler:1, mast-fold joint at the fold gearmotors, pivot pin of the chute servo).
Runs on lunar_rover.urdf + meshes/drill_mast__*.stl in place; make_urdf.py calls it.
"""
import re
import struct
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
URDF = HERE / "lunar_rover.urdf"

PIVOT_MAST = np.array([266.7, 0.0, 320.0])      # mm, fold gearmotor axis (Y)
CARRIAGE = np.array([320.0, 0.0, 641.0])        # mm, auger axis at the carriage underside
PIVOT_CHUTE = np.array([276.0, 0.0, 290.0])     # mm, MG90S pivot pin axis (Y)
FEED_TRAVEL = 0.525                             # m, carriage underside 641 -> bottom plate 110 (+6 mm margin)

DENSITY = {"aluminum_6061": 2700, "6063_t5": 2700, "steel": 7850, "stainless_steel": 8000, "brass": 8500,
           "abs_plastic": 1050}
KNOWN_MASS = {"gearmotor_37mm_177g_equivalent_density": 0.177, "mg90s_servo_equivalent_density": 0.013,
              "nema17_34mm_lead_screw_stepper_equivalen": 0.268,
              "6063_t5_2020_extrusion_equivalent_densit": 0.276}     # per solid (Fusion)


def load_stl(p):
    b = p.read_bytes()
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(float)


def write_stl(p, T, header):
    rec = np.zeros(len(T), dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    rec["v"] = T.reshape(-1, 9)
    p.write_bytes(header.encode()[:80].ljust(80, b" ") + struct.pack("<I", len(T)) + rec.tobytes())


def components(T):
    V = np.round(T.reshape(-1, 3), 3)
    _, inv = np.unique(V, axis=0, return_inverse=True)
    inv = inv.reshape(-1, 3)
    parent = np.arange(inv.max() + 1)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b, c in inv:
        ra = find(a)
        parent[find(b)] = ra
        parent[find(c)] = ra
    roots = np.array([find(v) for v in inv[:, 0]])
    return [T[roots == r] for r in np.unique(roots)]


def mass_props(T, rho):
    """Mass, CoM and inertia about the CoM (kg, m, kg m^2) of a closed mesh in mm."""
    T = T / 1000.0
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    v = np.einsum("ij,ij->i", a, np.cross(b, c)) / 6.0
    V = v.sum()
    com = (v[:, None] * (a + b + c) / 4).sum(0) / V
    # second moments of each tetrahedron (origin, a, b, c)
    S = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            S[i, j] = np.sum(v / 20.0 * (2 * (a[:, i] * a[:, j] + b[:, i] * b[:, j] + c[:, i] * c[:, j])
                                         + a[:, i] * b[:, j] + a[:, j] * b[:, i] + a[:, i] * c[:, j]
                                         + a[:, j] * c[:, i] + b[:, i] * c[:, j] + b[:, j] * c[:, i]))
    m = rho * V
    S = rho * S - m * np.outer(com, com)            # about the CoM
    I = np.trace(S) * np.eye(3) - S
    return m, com, I, abs(V)


def classify(mat, mn, mx):
    cx = (mn + mx) / 2
    if mat == "stainless_steel" and mn[2] > 300 and mx[2] < 700:
        return "drill_auger"
    if mat == "abs_plastic" and ((258 <= cx[0] <= 350 and abs(cx[1]) < 17.5 and 270 <= cx[2] <= 355)
                                 or (270 <= cx[0] <= 282 and 16 <= cx[1] <= 25 and 284 <= cx[2] <= 296)):
        return "drill_chute"
    if mat.startswith("gearmotor_37mm") or (mn[2] >= 630 and mx[2] <= 711.5):
        return "drill_carriage"
    return "drill_mast"


def main():
    txt = URDF.read_text()
    if "mast_fold_joint" in txt:
        print("drill already split")
        return
    root = ET.fromstring(txt)
    L = root.find("link[@name='drill_mast']")
    m_total = float(L.find("inertial/mass").get("value"))
    vis = []
    for v in L.findall("visual"):
        fn = v.find("geometry/mesh").get("filename").split("/")[-1]
        mat = v.find("material")
        vis.append((fn, mat.get("name"), mat.find("color").get("rgba"), v.tail or ""))
    comment = {}
    for line in txt.splitlines():
        mm = re.search(r'mesh filename="meshes/(drill_mast__[^"]+)".*<!-- (.*) -->', line)
        if mm:
            comment[mm.group(1)] = mm.group(2)

    groups = {k: {"tris": {}, "m": [], "com": [], "I": []} for k in
              ("drill_mast", "drill_carriage", "drill_auger", "drill_chute")}
    for fn, matname, rgba, _ in vis:
        key = fn[len("drill_mast__"):-4]
        T = load_stl(HERE / "meshes" / fn)
        for comp in components(T):
            P = comp.reshape(-1, 3)
            mn, mx = P.min(0), P.max(0)
            g = classify(key, mn, mx)
            _, _, _, V = mass_props(comp, 1.0)
            rho = KNOWN_MASS[key] / V if key in KNOWN_MASS else DENSITY.get(key, 2700)
            m, com, I, _ = mass_props(comp, rho)
            G = groups[g]
            G["tris"].setdefault((key, matname, rgba, comment.get(fn, key)), []).append(comp)
            G["m"].append(m)
            G["com"].append(com)
            G["I"].append(I)
    scale = m_total / sum(sum(G["m"]) for G in groups.values())
    frames = {"drill_mast": PIVOT_MAST, "drill_carriage": CARRIAGE, "drill_auger": CARRIAGE,
              "drill_chute": PIVOT_CHUTE}
    links_xml = []
    written = set()
    for name, G in groups.items():
        ms = np.array(G["m"]) * scale
        M = ms.sum()
        c = (ms[:, None] * np.array(G["com"])).sum(0) / M
        I = np.zeros((3, 3))
        for mi, ci, Ii in zip(ms, G["com"], G["I"]):
            d = ci - c
            I += Ii * scale + mi * (d @ d * np.eye(3) - np.outer(d, d))
        o = frames[name] / 1000.0
        cl = c - o
        s = [f'  <link name="{name}">',
             f'    <inertial><origin xyz="{cl[0]:.6f} {cl[1]:.6f} {cl[2]:.6f}" rpy="0 0 0"/><mass value="{M:.5f}"/>',
             f'      <inertia ixx="{I[0, 0]:.6e}" ixy="{I[0, 1]:.6e}" ixz="{I[0, 2]:.6e}" iyy="{I[1, 1]:.6e}" '
             f'iyz="{I[1, 2]:.6e}" izz="{I[2, 2]:.6e}"/></inertial>']
        for (key, matname, rgba, cmt), comps in G["tris"].items():
            fn = f"{name}__{key}.stl"
            write_stl(HERE / "meshes" / fn, np.concatenate(comps) - frames[name], f"{name} {cmt} (mm, link frame)")
            written.add(fn)
            mesh = f'<geometry><mesh filename="meshes/{fn}" scale="0.001 0.001 0.001"/></geometry>'
            s.append(f'    <visual name="{fn[:-4]}"><origin xyz="0 0 0" rpy="0 0 0"/>{mesh}'
                     f'<material name="{matname}"><color rgba="{rgba}"/></material></visual><!-- {cmt} -->')
            s.append(f'    <collision><origin xyz="0 0 0" rpy="0 0 0"/>{mesh}</collision>')
        s.append("  </link>")
        links_xml.append("\n".join(s))
        print(f"{name:15s} {M:6.3f} kg  com (link) {np.round(cl, 4)}")
    rel = lambda a, b: (a - b) / 1000.0  # noqa: E731
    f = lambda v: " ".join(f"{x:.6f}" for x in v)  # noqa: E731
    joints = f"""  <joint name="mast_fold_joint" type="revolute">
    <parent link="base_link"/><child link="drill_mast"/>
    <origin xyz="{f(PIVOT_MAST / 1000)}" rpy="0 0 0"/><axis xyz="0 1 0"/>
    <limit lower="-1.5708" upper="0" effort="20" velocity="0.2"/>
    <dynamics damping="2.0" friction="0.0"/>
  </joint>
  <joint name="drill_feed_joint" type="prismatic">
    <parent link="drill_mast"/><child link="drill_carriage"/>
    <origin xyz="{f(rel(CARRIAGE, PIVOT_MAST))}" rpy="0 0 0"/><axis xyz="0 0 1"/>
    <limit lower="-{FEED_TRAVEL}" upper="0" effort="74" velocity="0.01"/>
    <dynamics damping="5.0" friction="0.0"/>
  </joint>
  <joint name="drill_auger_joint" type="continuous">
    <parent link="drill_carriage"/><child link="drill_auger"/>
    <origin xyz="0 0 0" rpy="0 0 0"/><axis xyz="0 0 1"/>
    <limit effort="1.0" velocity="31.4"/>
    <dynamics damping="0.002" friction="0.0"/>
  </joint>
  <joint name="chute_joint" type="revolute">
    <parent link="drill_mast"/><child link="drill_chute"/>
    <origin xyz="{f(rel(PIVOT_CHUTE, PIVOT_MAST))}" rpy="0 0 0"/><axis xyz="0 1 0"/>
    <limit lower="-0.872665" upper="0" effort="0.2" velocity="5.0"/>
    <dynamics damping="0.002" friction="0.0"/>
  </joint>"""
    # replace the old link and its fixed joint
    txt = re.sub(r'  <link name="drill_mast">.*?</link>\n', "\n".join(links_xml) + "\n", txt, flags=re.S)
    txt = re.sub(r'  <joint name="drill_mast_joint" type="fixed">.*?</joint>\n', joints + "\n", txt, flags=re.S)
    URDF.write_text(txt)
    for fn, *_ in vis:
        if fn not in written:
            (HERE / "meshes" / fn).unlink()
    print("drill split into mast, carriage, auger and chute")


if __name__ == "__main__":
    main()
