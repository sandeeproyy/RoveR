"""Fusion export (parts.json + world/*.bin) -> one STL per URDF link in its link frame,
plus mass / CoM / inertia per link from Fusion's physical properties."""
import numpy as np, json, struct, os, collections
d = json.load(open('parts.json'))
J = {  # joint origins (m) parent->child, same frames as cad_model/lunar_rover.urdf
 'rocker_right': ('base_link', (0.010698, -0.134247, 0.242081)),
 'rocker_left': ('base_link', (0.010894, 0.124859, 0.242195)),
 'diff_gear': ('base_link', (0.013821, -0.003427, 0.211021)),
 'drill_mast': ('base_link', (0.0, 0.0, 0.0)),
 'bogie_right': ('rocker_right', (-0.166049, -0.009752, -0.090478)),
 'bogie_left': ('rocker_left', (-0.166246, 0.073240, -0.090592)),
 'wheel_front_right': ('rocker_right', (0.288430, -0.089763, -0.190554)),
 'wheel_mid_right': ('bogie_right', (0.151350, -0.080011, -0.100008)),
 'wheel_rear_right': ('bogie_right', (-0.143962, -0.080011, -0.100160)),
 'wheel_front_left': ('rocker_left', (0.288233, 0.099151, -0.190668)),
 'wheel_mid_left': ('bogie_left', (0.151350, 0.025911, -0.100008)),
 'wheel_rear_left': ('bogie_left', (-0.143962, 0.025911, -0.100160)),
}
org = {'base_link': np.zeros(3)}
while len(org) < len(J) + 1:
    for c, (p, o) in J.items():
        if p in org: org[c] = org[p] + np.array(o)
def loadw(f):
    b = open('world/' + f, 'rb').read(); nv, ni = struct.unpack('<ii', b[:8])
    v = np.frombuffer(b[8:8 + nv * 12], '<f4').reshape(-1, 3).astype(float)
    i = np.frombuffer(b[8 + nv * 12:8 + nv * 12 + ni * 4], '<i4').reshape(-1, 3)
    return v[i]
def tensor(I):  # Fusion xx,yy,zz,xy,yz,xz (tensor elements) -> 3x3
    xx, yy, zz, xy, yz, xz = I
    return np.array([[xx, xy, xz], [xy, yy, yz], [xz, yz, zz]])
os.makedirs('links', exist_ok=True)
tri = collections.defaultdict(list); M = collections.defaultdict(float)
S = collections.defaultdict(lambda: np.zeros(3)); IO = collections.defaultdict(lambda: np.zeros((3, 3)))
for p in d['parts']:
    ln = p['link']; tri[ln].append(loadw(p['world_file']) / 1000.0)
    m = p['mass']; M[ln] += m; S[ln] += m * np.array(p['com']); IO[ln] += tensor(p['I_origin'])
out = {}
for ln in tri:
    o = org[ln]; m = M[ln]; c = S[ln] / m
    Ic = IO[ln] - m * (c @ c * np.eye(3) - np.outer(c, c))       # about CoM
    ev = np.linalg.eigvalsh(Ic)
    T = np.concatenate(tri[ln]) - o                                 # link frame, metres
    with open(f'links/{ln}.stl', 'wb') as f:
        f.write(b'Fusion ROVER_MASTER_REV00 export, link frame, mm'.ljust(80, b' '))
        f.write(struct.pack('<I', len(T)))
        rec = np.zeros(len(T), dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
        rec['v'] = (T * 1000).reshape(-1, 9); f.write(rec.tobytes())
    out[ln] = dict(mass=m, com=list(c - o), inertia=[Ic[0, 0], Ic[1, 1], Ic[2, 2], Ic[0, 1], Ic[0, 2], Ic[1, 2]],
                   origin_world=list(o), parent=J.get(ln, (None,))[0], joint_origin=list(J[ln][1]) if ln in J else [0, 0, 0],
                   tris=len(T), parts=[p['occ'] for p in d['parts'] if p['link'] == ln])
    print(f"{ln:18s} m {m:6.3f}  com {np.round(c-o,4)}  Ieig {np.round(ev,5)}  tris {len(T)}")
json.dump(dict(links=out, excluded=d['excluded']), open('links/links.json', 'w'), indent=1)
tot = sum(M.values()); cg = sum(S.values()) / tot
print('TOTAL %.3f kg  CoG world %s' % (tot, np.round(cg, 4)))

# ---- visual meshes split by material (bodies.json from the material export)
if os.path.exists('bodies.json'):
    import re
    B = json.load(open('bodies.json'))
    os.makedirs('links/vis', exist_ok=True)
    groups = collections.defaultdict(list)
    for b in B:
        mat = b['material']
        if mat == 'Generic' and 'Stainless' in b['occ']:
            mat = 'Stainless Steel'          # two mirrored L bolts have no material in the CAD
        groups[(b['link'], mat)].append(b['file'])
    vis = collections.defaultdict(list)
    for (ln, mat), files in groups.items():
        tri = []
        for f in files:
            bb = open('bodies/' + f, 'rb').read(); nv, ni = struct.unpack('<ii', bb[:8])
            v = np.frombuffer(bb[8:8 + nv * 12], '<f4').reshape(-1, 3).astype(float)
            ii = np.frombuffer(bb[8 + nv * 12:8 + nv * 12 + ni * 4], '<i4').reshape(-1, 3)
            tri.append(v[ii])
        T = np.concatenate(tri) / 1000.0 - org[ln]
        key = re.sub(r'[^a-z0-9]+', '_', mat.lower()).strip('_')[:40]
        fn = f'{ln}__{key}.stl'
        with open('links/vis/' + fn, 'wb') as f:
            f.write(mat.encode()[:80].ljust(80, b' ')); f.write(struct.pack('<I', len(T)))
            rec = np.zeros(len(T), dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
            rec['v'] = (T * 1000).reshape(-1, 9); f.write(rec.tobytes())
        vis[ln].append(dict(file=fn, material=mat, bodies=len(files)))
    J2 = json.load(open('links/links.json'))
    for ln in J2['links']:
        J2['links'][ln]['visuals'] = vis[ln]
    json.dump(J2, open('links/links.json', 'w'), indent=1)
    print('visual meshes:', sum(len(v) for v in vis.values()))
