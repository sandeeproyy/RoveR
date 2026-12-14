"""Fusion script: export ROVER_MASTER_REV00 for the simulation (read-only).

For every visible occurrence it records which URDF link it belongs to, its
mass properties (Fusion, actual materials, about the world origin) and a
world-coordinate triangle mesh of its visible bodies (nested occurrences
included). Nothing in the design is changed; the document is not saved.

Output (OUT): parts.json and world/*.bin (int32 nv, int32 ni, float32 xyz[nv], int32 idx[ni], mm).
Then run fusion_export_build_links.py in OUT.
"""
import array
import json
import os
import re
import struct

import adsk.core
import adsk.fusion

OUT = r'C:\Users\sande\OneDrive\Desktop\project\rover_analysis_package\export_v2'

# top-level occurrences -> link (as-built rigid groups of ROVER_MASTER_REV00)
ASSIGN = {
    'rocker_right': ['rocker:1', 'rocker-link:1', 'front-motor:1', 'clamp-rocker:1', 'clamp-rocker-top:1', 'bogie-link:1',
                     'M5 Dome nut:2', 'Stainless steel-Shoulder screw ISO 7379-6-M5-50-N:2',
                     'L Bolt M4 x 15 Stainless Steel:2', 'L Bolt M4 x 15 Stainless Steel:3',
                     'L Bolt M4 x 15 Stainless Steel:4', 'L Bolt M4 x 15 Stainless Steel:5',
                     'right-rocker-pivot-extension:1', 'motor-axle-bracket-right-front:1', 'bearing-61805:1'],
    'rocker_left': ['rocker(Mirror):1', 'rocker-link(Mirror):1', 'front-motor(Mirror):1', 'clamp-rocker(Mirror):1',
                    'clamp-rocker-top(Mirror):1', 'bogie-link(Mirror):1', 'M5 Dome nut(Mirror) 2:1',
                    'Stainless steel-Shoulder screw ISO 7379-6-M5-50-N(Mirror) 2:1',
                    'L Bolt M4 x 15 Stainless Steel(Mirror) 2:1', 'L Bolt M4 x 15 Stainless Steel(Mirror) 3:1',
                    'left-rocker-pivot-extension:1', 'motor-axle-bracket-left-front:1', 'bearing-61805:7', 'bearing-61805:8'],
    'bogie_right': ['bogie:1', 'bogie-rear-leg:1', 'bogie-corner-bracket:1', 'L Bolt M4 x 15 Stainless Steel:1',
                    'L Bolt M4 x 15 Stainless Steel:6', 'rear-motor:1', 'mid-motor:1',
                    'Stainless steel-Shoulder screw ISO 7379-6-M5-50-N:1', 'M5 Dome nut:1',
                    'motor-axle-bracket-right-mid:1', 'motor-axle-bracket-right-rear:1',
                    'bearing-61805:3', 'bearing-61805:4', 'bearing-61805:5', 'bearing-61805:6'],
    'bogie_left': ['bogie(Mirror):1', 'bogie-rear-leg(Mirror):1', 'bogie-corner-bracket(Mirror):1',
                   'L Bolt M4 x 15 Stainless Steel(Mirror):1', 'rear-motor(Mirror):1', 'mid-motor(Mirror):1',
                   'Stainless steel-Shoulder screw ISO 7379-6-M5-50-N(Mirror):1', 'M5 Dome nut(Mirror):1',
                   'motor-axle-bracket-left-mid:1', 'motor-axle-bracket-left-rear:1',
                   'bearing-61805:9', 'bearing-61805:10', 'bearing-61805:11', 'bearing-61805:12'],
    'wheel_front_right': ['front-wheel:1', 'wheel-drive-hub:1'],
    'wheel_mid_right': ['mid-wheel:1', 'wheel-drive-hub:2'],
    'wheel_rear_right': ['rear-wheel:1', 'wheel-drive-hub:3'],
    'wheel_front_left': ['wheel-lunar-v2-left-front:1', 'wheel-drive-hub:4'],
    'wheel_mid_left': ['wheel-lunar-v2-left-mid:1', 'wheel-drive-hub:5'],
    'wheel_rear_left': ['wheel-lunar-v2-left-rear:1', 'wheel-drive-hub:6'],
    'drill_mast': ['drill-sampler:1'],
    'base_link': ['chassis-covers:1', 'sample-store:1', 'mast-hinge-bracket-left:1', 'mast-hinge-bracket-right:1',
                  'fold-gearmotor-left:1', 'fold-gearmotor-right:1', 'mast-rest:1'],
}
EXCLUDE = {'bearing-61805:2': 'misplaced (x 580, y -410)', 'Motor:1': 'empty'}


def props(o):
    pp = o.getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy)
    _, xx, yy, zz, xy, yz, xz = pp.getXYZMomentsOfInertia()     # kg cm^2, about the world origin
    c = pp.centerOfMass
    return dict(mass=pp.mass, com=[c.x / 100, c.y / 100, c.z / 100],
                I_origin=[v * 1e-4 for v in (xx, yy, zz, xy, yz, xz)])


def bodies(o):
    out = [b for b in o.bRepBodies if b.isVisible]
    for c in o.childOccurrences:
        if c.isLightBulbOn:
            out += bodies(c)
    return out


def run(_context: str):
    app = adsk.core.Application.get()
    master = [d for d in app.documents if d.name.startswith('ROVER_MASTER')][0]
    des = adsk.fusion.Design.cast(master.products.itemByProductType('DesignProductType'))
    root = des.rootComponent
    occ_link = {n: ln for ln, names in ASSIGN.items() for n in names}
    items, unassigned = [], []
    for o in root.occurrences:
        if not o.isLightBulbOn or o.name in EXCLUDE:
            continue
        if o.name == 'chassis:1':          # frame sub-assembly: split out the differential parts
            for c in o.childOccurrences:
                if not c.isLightBulbOn:
                    continue
                if c.name.startswith('Assembly'):
                    for g in c.childOccurrences:
                        if not g.isLightBulbOn:
                            continue
                        bb = g.boundingBox
                        yc = (bb.minPoint.y + bb.maxPoint.y) / 2
                        if 'bevel gear' in g.name:
                            ln = 'diff_gear'
                        elif 'pinion' in g.name or g.name.startswith('diff pipe'):
                            ln = 'rocker_right' if yc < 0 else 'rocker_left'
                        else:
                            ln = 'base_link'
                        items.append((ln, g))
                else:
                    items.append(('base_link', c))
            continue
        if o.name in occ_link:
            items.append((occ_link[o.name], o))
        else:
            unassigned.append(o.name)
    os.makedirs(os.path.join(OUT, 'world'), exist_ok=True)
    rec = []
    for k, (ln, o) in enumerate(items):
        safe = re.sub(r'[^A-Za-z0-9_-]+', '_', o.name)[:60]
        buf, idxs, base = array.array('f'), array.array('i'), 0
        nb = 0
        for b in bodies(o):
            mc = b.meshManager.createMeshCalculator()
            mc.setQuality(adsk.fusion.TriangleMeshQualityOptions.NormalQualityTriangleMesh)
            m = mc.calculate()
            c = m.nodeCoordinatesAsDouble
            buf.extend([v * 10 for v in c])                         # cm -> mm
            idxs.extend([i + base for i in m.nodeIndices])
            base += len(c) // 3
            nb += 1
        fn = f'{ln}__{k:03d}_{safe}.bin'
        with open(os.path.join(OUT, 'world', fn), 'wb') as f:
            f.write(struct.pack('<ii', len(buf) // 3, len(idxs)))
            buf.tofile(f)
            idxs.tofile(f)
        r = dict(link=ln, occ=o.name, world_file=fn, n_bodies=nb)
        r.update(props(o))
        rec.append(r)
    with open(os.path.join(OUT, 'parts.json'), 'w') as fh:
        json.dump(dict(parts=rec, unassigned=unassigned, excluded=EXCLUDE), fh, indent=1)
    print('exported', len(rec), 'occurrences; unassigned:', unassigned)
