#!/usr/bin/env python3
"""Build the REV01 component mass-properties workbook from the exported CSVs.

    python make_mass_workbook.py
    python make_mass_workbook.py --out ROVER_REV01_component_mass_properties.xlsx

Reads `solid_to_link.csv`, `link_mass_properties.csv` and `joint_table.csv`
from this folder and writes one formatted Excel workbook with:

    Summary              key figures, mass by link, top components, materials
    Assembly components  all 82 top-level Fusion components, mass/CoM/CoG/bbox
    Solid details        all 179 visible STEP solids with material and mass
    BOM items            the 147 leaf parts-list rows, reconciled to solids
    Links                16 URDF links with CoM, inertia and joint data
    Joints               15 joints with limits, axes, effort and mimic coupling
    Materials            material roll-up with volume and mass share
    Charts               mass by link, heaviest components, material share
    Notes                provenance, frames, mass basis and caveats

Requires openpyxl (pip install openpyxl) and numpy (already in the simulation
requirements). The workbook is generated only from the final CAD export, so it
can be rebuilt whenever the model changes.
"""
import argparse
import csv
import datetime as dt
import math
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import DataBarRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.pagebreak import Break
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
GROUND_Z_OFFSET_MM = 51.620048       # CAD z -> ground z (validation report)
HIDDEN_MASS_G = 152.105              # Fusion-only pipe + 626-ZZ, no STEP geometry
TOTAL_MASS_KG = 21.355633

NAVY = "1F3864"
BLUE = "2F5597"
LIGHT_BLUE = "D9E2F3"
PALE_BLUE = "EEF3FA"
GREY = "F2F2F2"
AMBER = "FFF2CC"
WHITE = "FFFFFF"
GREEN = "E2EFDA"

THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

HEADER_FONT = Font(name="Segoe UI", size=10, bold=True, color=WHITE)
BODY_FONT = Font(name="Segoe UI", size=10)
BOLD = Font(name="Segoe UI", size=10, bold=True)
SMALL = Font(name="Segoe UI", size=9, color="595959")
TITLE_FONT = Font(name="Segoe UI", size=18, bold=True, color=NAVY)
SUB_FONT = Font(name="Segoe UI", size=10, color="595959")

FMT_G = "#,##0.000"
FMT_KG = "0.000000"
FMT_MM = "#,##0.000"
FMT_MM2 = "#,##0.00"
FMT_PCT = "0.00"
FMT_DENS = "#,##0.0"
FMT_VOL = "#,##0.000"
FMT_SCI = "0.000000E+00"
FMT_INT = "#,##0"


def natural_key(value):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(value))]


def clean_component(name):
    m = re.match(r"^(.*):(\d+)$", name)
    if m:
        return m.group(1), int(m.group(2))
    return name, 0


def fnum(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def num(value, default=0):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


# ------------------------------------------------------------------ load data
def load_solids():
    path = HERE / "solid_to_link.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    solids = []
    for r in rows:
        mass_kg = fnum(r["mass_kg"])
        density = fnum(r["density_kg_m3"])
        xmin, xmax = fnum(r["bbox_step_xmin_mm"]), fnum(r["bbox_step_xmax_mm"])
        ymin, ymax = fnum(r["bbox_step_ymin_mm"]), fnum(r["bbox_step_ymax_mm"])
        zmin, zmax = fnum(r["bbox_step_zmin_mm"]), fnum(r["bbox_step_zmax_mm"])
        com = [fnum(r["com_cad_x_mm"]), fnum(r["com_cad_y_mm"]), fnum(r["com_cad_z_mm"])]
        base, inst = clean_component(r["top_component"])
        vol_cm3 = mass_kg / density * 1e6 if density else 0.0
        solids.append({
            "idx": num(r["idx"]),
            "link": r["link"],
            "component_raw": r["top_component"],
            "component": base,
            "instance": inst,
            "solid_index": num(r["solid_index"]),
            "bom_item": r["bom_item"],
            "part_name": r["part_name"],
            "bom_qty": num(r["bom_qty"]),
            "bom_unit_mass_g": fnum(r["bom_unit_mass_g"]),
            "material": r["material"],
            "density": density,
            "mass_kg": mass_kg,
            "mass_g": 1000 * mass_kg,
            "vol_cm3": vol_cm3,
            "com": com,
            "com_ground": [com[0], com[1], com[2] + GROUND_Z_OFFSET_MM],
            "bbox": [xmin, ymin, zmin, xmax, ymax, zmax],
            "size": [xmax - xmin, ymax - ymin, zmax - zmin],
            "triangles": num(r["mesh_triangles"]),
        })
    solids.sort(key=lambda s: s["idx"])
    return solids


def load_links():
    path = HERE / "link_mass_properties.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    links = []
    for r in rows:
        origin = [1000 * fnum(r["joint_origin_x_m"]), 1000 * fnum(r["joint_origin_y_m"]),
                  1000 * fnum(r["joint_origin_z_m"])]
        com_link = [1000 * fnum(r["com_x_m"]), 1000 * fnum(r["com_y_m"]), 1000 * fnum(r["com_z_m"])]
        world = [origin[i] + com_link[i] for i in range(3)]
        inertia = [[fnum(r["ixx"]), fnum(r["ixy"]), fnum(r["ixz"])],
                   [fnum(r["ixy"]), fnum(r["iyy"]), fnum(r["iyz"])],
                   [fnum(r["ixz"]), fnum(r["iyz"]), fnum(r["izz"])]]
        links.append({
            "link": r["link"],
            "mass_kg": fnum(r["mass_kg"]),
            "origin": origin,
            "com_link": com_link,
            "com_world": world,
            "com_cad": [world[0], world[1], world[2] - GROUND_Z_OFFSET_MM],
            "inertia": inertia,
            "principal": np.linalg.eigvalsh(np.array(inertia)),
            "bodies": num(r["bodies"]),
            "triangles": num(r["triangles"]),
        })
    return links


def load_joints():
    rows = list(csv.DictReader((HERE / "joint_table.csv").open(encoding="utf-8")))
    out = []
    for r in rows:
        out.append({
            "joint": r["joint"], "type": r["type"], "parent": r["parent"], "child": r["child"],
            "origin": [1000 * fnum(r["origin_x_m"]), 1000 * fnum(r["origin_y_m"]),
                       1000 * fnum(r["origin_z_m"])],
            "axis": [fnum(r["axis_x"]), fnum(r["axis_y"]), fnum(r["axis_z"])],
            "lower": None if r["lower"] == "" else fnum(r["lower"]),
            "upper": None if r["upper"] == "" else fnum(r["upper"]),
            "effort": fnum(r["effort"]), "velocity": fnum(r["velocity"]),
            "mimic_joint": r["mimic_joint"], "mimic_multiplier": None if r["mimic_multiplier"] == "" else fnum(r["mimic_multiplier"]),
            "mimic_offset": None if r["mimic_offset"] == "" else fnum(r["mimic_offset"]), "fusion_name": r["fusion_name"], "note": r["note"],
        })
    return out


# ------------------------------------------------------------------ aggregate
def aggregate(solids, key):
    groups = defaultdict(list)
    for s in solids:
        groups[key(s)].append(s)
    out = []
    for name, g in groups.items():
        mass = sum(s["mass_kg"] for s in g)
        com = [sum(s["mass_kg"] * s["com"][i] for s in g) / mass for i in range(3)]
        bbox = [min(s["bbox"][i] for s in g) for i in range(3)] + \
               [max(s["bbox"][i + 3] for s in g) for i in range(3)]
        vol = sum(s["vol_cm3"] for s in g)
        out.append({
            "name": name,
            "raw": name,
            "base": clean_component(str(name))[0],
            "instance": clean_component(str(name))[1],
            "solids": len(g),
            "mass_kg": mass,
            "mass_g": 1000 * mass,
            "com": com,
            "com_ground": [com[0], com[1], com[2] + GROUND_Z_OFFSET_MM],
            "bbox": bbox,
            "size": [bbox[i + 3] - bbox[i] for i in range(3)],
            "vol_cm3": vol,
            "density": mass / (vol * 1e-6) if vol else 0,
            "links": sorted({s["link"] for s in g}),
            "materials": sorted({s["material"] for s in g}),
            "bom_items": sorted({s["bom_item"] for s in g}, key=natural_key),
            "parts": sorted({s["part_name"] for s in g}),
        })
    return out


def link_order(links):
    order = ["base_link", "rocker_right", "rocker_left", "bogie_right", "bogie_left",
             "diff_gear", "wheel_front_right", "wheel_mid_right", "wheel_rear_right",
             "wheel_front_left", "wheel_mid_left", "wheel_rear_left",
             "drill_mast", "drill_carriage", "auger", "transfer_chute"]
    rank = {n: i for i, n in enumerate(order)}
    return sorted(links, key=lambda l: rank.get(l["link"], 99))


# ------------------------------------------------------------------ styling
def title_block(ws, title, subtitle, last_col=12):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=last_col)
    c = ws.cell(row=1, column=1, value=title)
    c.font = TITLE_FONT
    c.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 30
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=last_col)
    c = ws.cell(row=2, column=1, value=subtitle)
    c.font = SUB_FONT
    c.alignment = Alignment(vertical="center")
    ws.row_dimensions[2].height = 18


def section(ws, row, title, first_col=1, last_col=3):
    ws.merge_cells(start_row=row, start_column=first_col, end_row=row, end_column=last_col)
    c = ws.cell(row=row, column=first_col, value=title)
    c.font = Font(name="Segoe UI", size=11, bold=True, color=WHITE)
    c.fill = PatternFill("solid", fgColor=BLUE)
    c.alignment = Alignment(vertical="center")
    for col in range(first_col, last_col + 1):
        ws.cell(row=row, column=col).fill = PatternFill("solid", fgColor=BLUE)
    ws.row_dimensions[row].height = 20


def header_row(ws, row, headers, first_col=1, fill=NAVY):
    for i, h in enumerate(headers):
        c = ws.cell(row=row, column=first_col + i, value=h)
        c.font = HEADER_FONT
        c.fill = PatternFill("solid", fgColor=fill)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.row_dimensions[row].height = 40


def body_cell(ws, row, col, value, fmt=None, align=None, bold=False, fill=None, wrap=False):
    c = ws.cell(row=row, column=col, value=value)
    c.font = BOLD if bold else BODY_FONT
    c.border = BORDER
    if fmt:
        c.number_format = fmt
    c.alignment = Alignment(horizontal=align or "left", vertical="center", wrap_text=wrap)
    if fill:
        c.fill = PatternFill("solid", fgColor=fill)
    return c


def add_table(ws, name, header_row_idx, first_col, last_col, last_row, style="TableStyleMedium2"):
    ref = f"{get_column_letter(first_col)}{header_row_idx}:{get_column_letter(last_col)}{last_row}"
    table = Table(displayName=name, ref=ref)
    table.tableStyleInfo = TableStyleInfo(name=style, showFirstColumn=False,
                                          showLastColumn=False, showRowStripes=True, showColumnStripes=False)
    ws.add_table(table)
    ws.freeze_panes = ws.cell(row=header_row_idx + 1, column=first_col)


def set_widths(ws, widths):
    for col, width in widths.items():
        ws.column_dimensions[get_column_letter(col) if isinstance(col, int) else col].width = width


def page_setup(ws, landscape=True, header_row_idx=None, fit_height=0):
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = fit_height
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.horizontalCentered = True
    if header_row_idx:
        ws.print_title_rows = f"{header_row_idx}:{header_row_idx}"


def data_bar(ws, col_letter, first_row, last_row, color="5B9BD5"):
    ws.conditional_formatting.add(
        f"{col_letter}{first_row}:{col_letter}{last_row}",
        DataBarRule(start_type="num", start_value=0, end_type="max", color=color, showValue=True),
    )


# ------------------------------------------------------------------ sheets
def sheet_summary(wb, solids, links, components, materials, totals):
    ws = wb.create_sheet("Summary")
    ws.sheet_view.showGridLines = False
    title_block(ws, "LUNAR REGOLITH ROVER \u2014 REV01 COMPONENT MASS PROPERTIES",
                "Group G-10  \u00b7  final Fusion assembly Rover_Final.f3z / ROVER_final.step  \u00b7  "
                f"generated {dt.date.today().isoformat()}  \u00b7  21.355633 kg visible mass", 11)

    # --- key properties
    section(ws, 4, "KEY MASS PROPERTIES", 1, 3)
    key_rows = [
        ("Total visible mass (kg)", totals["mass_kg"], FMT_KG, "179 STEP solids"),
        ("Total visible mass (g)", totals["mass_g"], FMT_G, "parts-list leaf roll-up"),
        ("Total weight (N, g = 9.80665 m/s²)", totals["mass_kg"] * 9.80665, "#,##0.000", "mass × standard gravity"),
        ("Total CoM / CoG X (mm, CAD)", totals["com"][0], FMT_MM, "X forward"),
        ("Total CoM / CoG Y (mm, CAD)", totals["com"][1], FMT_MM, "Y left"),
        ("Total CoM / CoG Z (mm, CAD)", totals["com"][2], FMT_MM, "CAD frame"),
        ("Total CoG X (mm, ground)", totals["com_ground"][0], FMT_MM, "same X"),
        ("Total CoG Y (mm, ground)", totals["com_ground"][1], FMT_MM, "same Y"),
        ("Total CoG Z (mm, ground)", totals["com_ground"][2], FMT_MM, "ground Z = 0"),
        ("Deployed envelope L \u00d7 W \u00d7 H (mm)", "804.6 \u00d7 543.0 \u00d7 823.3", None, "zero pose"),
        ("Stowed envelope L \u00d7 W \u00d7 H (mm)", "887.1 \u00d7 543.0 \u00d7 463.5", None, "mast -90\u00b0"),
        ("Assembly components", totals["components"], FMT_INT, "top-level Fusion components"),
        ("Visible STEP solids", totals["solids"], FMT_INT, "exported geometry"),
        ("Leaf BOM items", totals["bom_items"], FMT_INT, "parts list"),
        ("Links / joints", "16 / 15", None, "13 driven, 2 mimic"),
        ("Materials", totals["materials"], FMT_INT, "incl. equivalent densities"),
        ("Wheels", "6 \u00d7 0.626564 kg", None, "\u00d8 206.3 mm, 70 mm tread"),
        ("Drill sampler", "3.412103 kg", None, "4 articulated links"),
        ("Total inertia Ixx (kg\u00b7m\u00b2)", totals["inertia"][0][0], FMT_KG, "about total CoG"),
        ("Total inertia Iyy (kg\u00b7m\u00b2)", totals["inertia"][1][1], FMT_KG, ""),
        ("Total inertia Izz (kg\u00b7m\u00b2)", totals["inertia"][2][2], FMT_KG, ""),
        ("Total inertia Ixy (kg\u00b7m\u00b2)", totals["inertia"][0][1], FMT_KG, ""),
        ("Total inertia Ixz (kg\u00b7m\u00b2)", totals["inertia"][0][2], FMT_KG, ""),
        ("Total inertia Iyz (kg\u00b7m\u00b2)", totals["inertia"][1][2], FMT_KG, ""),
        ("Principal moments (kg\u00b7m\u00b2)", ", ".join(f"{v:.4f}" for v in totals["principal"]), None, ""),
        ("Hidden Fusion-only mass (g)", HIDDEN_MASS_G, FMT_G, "pipe + 626-ZZ, no STEP body"),
        ("Mass if hidden pair included (kg)", totals["mass_kg"] + HIDDEN_MASS_G / 1000, FMT_KG, "for reconciliation only"),
        ("Validation", "102 / 102 checks passed", None, "cad_model/validation_report.md"),
    ]
    r = 5
    for label, value, fmt, note in key_rows:
        body_cell(ws, r, 1, label, bold=True, fill=PALE_BLUE)
        body_cell(ws, r, 2, value, fmt=fmt, align="right" if fmt else None)
        body_cell(ws, r, 3, note, fill=WHITE, wrap=True)
        ws.cell(row=r, column=3).font = SMALL
        r += 1

    # --- mass by link
    link_col = 5
    section(ws, 4, "MASS BY LINK", link_col, link_col + 2)
    header_row(ws, 5, ["Link", "Mass (kg)", "Share (%)"], link_col)
    for i, l in enumerate(link_order(links)):
        row = 6 + i
        body_cell(ws, row, link_col, l["link"])
        body_cell(ws, row, link_col + 1, l["mass_kg"], FMT_KG, "right")
        body_cell(ws, row, link_col + 2, 100 * l["mass_kg"] / totals["mass_kg"], FMT_PCT, "right")
    last = 6 + len(links) - 1
    body_cell(ws, last + 1, link_col, "TOTAL", bold=True, fill=AMBER)
    body_cell(ws, last + 1, link_col + 1, f"=SUM({get_column_letter(link_col + 1)}6:{get_column_letter(link_col + 1)}{last})",
              FMT_KG, "right", bold=True, fill=AMBER)
    body_cell(ws, last + 1, link_col + 2, 100.0, FMT_PCT, "right", bold=True, fill=AMBER)

    # --- top components
    comp_col = 9
    section(ws, 4, "HEAVIEST ASSEMBLY COMPONENTS", comp_col, comp_col + 2)
    header_row(ws, 5, ["Component", "Mass (g)", "Link(s)"], comp_col)
    for i, c in enumerate(components[:15]):
        row = 6 + i
        body_cell(ws, row, comp_col, c["name"], wrap=True)
        body_cell(ws, row, comp_col + 1, c["mass_g"], FMT_G, "right")
        links = c["links"]
        short = links[0] + (f"  (+{len(links) - 1})" if len(links) > 1 else "")
        body_cell(ws, row, comp_col + 2, short, wrap=True)
        ws.cell(row=row, column=comp_col + 2).font = SMALL

    # --- material roll-up
    mat_row = 5 + len(key_rows) + 3
    section(ws, mat_row, "MASS BY MATERIAL", 1, 3)
    header_row(ws, mat_row + 1, ["Material", "Mass (g)", "Share (%)"], 1)
    for i, m in enumerate(materials):
        row = mat_row + 2 + i
        body_cell(ws, row, 1, m["name"], wrap=True)
        body_cell(ws, row, 2, m["mass_g"], FMT_G, "right")
        body_cell(ws, row, 3, 100 * m["mass_kg"] / totals["mass_kg"], FMT_PCT, "right")
    last = mat_row + 1 + len(materials)
    body_cell(ws, last + 1, 1, "TOTAL", bold=True, fill=AMBER)
    body_cell(ws, last + 1, 2, f"=SUM(B{mat_row + 2}:B{last})", FMT_G, "right", bold=True, fill=AMBER)
    body_cell(ws, last + 1, 3, 100.0, FMT_PCT, "right", bold=True, fill=AMBER)

    set_widths(ws, {1: 34, 2: 22, 3: 34, 4: 2, 5: 20, 6: 13, 7: 10, 8: 2, 9: 34, 10: 13, 11: 22})
    ws.row_breaks.append(Break(id=mat_row - 1))
    page_setup(ws, landscape=True)
    ws.print_area = f"A1:K{max(last + 2, 40)}"
    return ws


def sheet_components(wb, components):
    ws = wb.create_sheet("Assembly components")
    ws.sheet_view.showGridLines = False
    title_block(ws, "ASSEMBLY COMPONENTS \u2014 82 TOP-LEVEL FUSION COMPONENTS",
                "Mass, volume, centre of mass/gravity and tight STEP bounding box per component. "
                "Sorted by mass; use the filter to search a name.", 30)
    headers = [
        "Rank", "Component (Fusion name)", "Base name", "Instance", "Link(s)", "Solids",
        "BOM items", "Main parts", "Materials", "Mass (g)", "Mass (kg)", "Weight (N)", "Mass share (%)",
        "Volume (cm\u00b3)", "Effective density (kg/m\u00b3)",
        "CoM X (mm, CAD)", "CoM Y (mm, CAD)", "CoM Z (mm, CAD)",
        "CoG X (mm, ground)", "CoG Y (mm, ground)", "CoG Z (mm, ground)",
        "BBox X min (mm)", "BBox X max (mm)", "BBox Y min (mm)", "BBox Y max (mm)",
        "BBox Z min (mm)", "BBox Z max (mm)",
        "Size X (mm)", "Size Y (mm)", "Size Z (mm)",
    ]
    header_row(ws, 4, headers)
    for i, c in enumerate(components):
        r = 5 + i
        parts = [p if len(p) <= 48 else p[:45].rstrip() + "..." for p in c["top_parts"]]
        main_parts = "; ".join(parts) + (f"; +{len(c['parts']) - len(parts)} more" if len(c["parts"]) > len(parts) else "")
        vals = [
            i + 1, c["raw"], c["base"], c["instance"],
            ", ".join(c["links"]), c["solids"], len(c["bom_items"]), main_parts,
            "; ".join(c["materials"]), c["mass_g"], c["mass_kg"], c["mass_kg"] * 9.80665,
            100 * c["mass_kg"] / TOTAL_MASS_KG,
            c["vol_cm3"], c["density"],
            *c["com"], *c["com_ground"],
            *c["bbox"], *c["size"],
        ]
        fmts = [FMT_INT, None, None, FMT_INT, None, FMT_INT, FMT_INT, None, None,
                FMT_G, FMT_KG, "#,##0.000", FMT_PCT,
                FMT_VOL, FMT_DENS, FMT_MM, FMT_MM, FMT_MM, FMT_MM, FMT_MM, FMT_MM,
                FMT_MM2, FMT_MM2, FMT_MM2, FMT_MM2, FMT_MM2, FMT_MM2,
                FMT_MM2, FMT_MM2, FMT_MM2]
        for j, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            body_cell(ws, r, j, val, fmt, "right" if j >= 10 else None,
                      wrap=j in (2, 3, 5, 8, 9))
    add_table(ws, "tblComponents", 4, 1, len(headers), 4 + len(components))
    set_widths(ws, {1: 7, 2: 30, 3: 28, 4: 10, 5: 26, 6: 7, 7: 9, 8: 40, 9: 32,
                    10: 11, 11: 11, 12: 11, 13: 10, 14: 12, 15: 13,
                    16: 13, 17: 13, 18: 13, 19: 14, 20: 14, 21: 14,
                    22: 11, 23: 11, 24: 11, 25: 11, 26: 11, 27: 11,
                    28: 10, 29: 10, 30: 10})
    data_bar(ws, "J", 5, 4 + len(components))
    page_setup(ws, True, 4)
    return ws


def sheet_solids(wb, solids):
    ws = wb.create_sheet("Solid details")
    ws.sheet_view.showGridLines = False
    title_block(ws, "SOLID DETAILS \u2014 179 VISIBLE STEP SOLIDS",
                "One row per exported solid. This is the traceability table behind the URDF masses, "
                "inertias and the mass roll-up.", 30)
    headers = [
        "ID", "Link", "Fusion component name", "Component", "Instance", "Solid index",
        "BOM item", "Part name", "Material", "Density (kg/m\u00b3)", "Volume (cm\u00b3)",
        "Mass (g)", "Mass (kg)", "Mass share (%)",
        "CoM X (mm, CAD)", "CoM Y (mm, CAD)", "CoM Z (mm, CAD)",
        "CoG X (mm, ground)", "CoG Y (mm, ground)", "CoG Z (mm, ground)",
        "BBox X min (mm)", "BBox X max (mm)", "BBox Y min (mm)", "BBox Y max (mm)",
        "BBox Z min (mm)", "BBox Z max (mm)", "Size X (mm)", "Size Y (mm)", "Size Z (mm)",
        "Mesh triangles", "BOM qty", "BOM unit mass (g)",
    ]
    header_row(ws, 4, headers)
    for i, s in enumerate(solids):
        r = 5 + i
        vals = [
            s["idx"], s["link"], s["component_raw"], s["component"], s["instance"], s["solid_index"],
            s["bom_item"], s["part_name"], s["material"], s["density"], s["vol_cm3"],
            s["mass_g"], s["mass_kg"], 100 * s["mass_kg"] / TOTAL_MASS_KG,
            *s["com"], *s["com_ground"], *s["bbox"], *s["size"],
            s["triangles"], s["bom_qty"], s["bom_unit_mass_g"],
        ]
        fmts = [FMT_INT, None, None, None, FMT_INT, FMT_INT, None, None, None, FMT_DENS, FMT_VOL,
                FMT_G, FMT_KG, FMT_PCT,
                FMT_MM, FMT_MM, FMT_MM, FMT_MM, FMT_MM, FMT_MM,
                FMT_MM2, FMT_MM2, FMT_MM2, FMT_MM2, FMT_MM2, FMT_MM2,
                FMT_MM2, FMT_MM2, FMT_MM2, FMT_INT, FMT_INT, FMT_G]
        for j, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            body_cell(ws, r, j, val, fmt, "right" if j >= 10 else None,
                      wrap=j in (3, 4, 8, 9))
    add_table(ws, "tblSolids", 4, 1, len(headers), 4 + len(solids))
    set_widths(ws, {1: 6, 2: 17, 3: 32, 4: 24, 5: 7, 6: 8, 7: 9, 8: 30, 9: 34,
                    10: 12, 11: 11, 12: 10, 13: 11, 14: 10,
                    15: 12, 16: 12, 17: 12, 18: 13, 19: 13, 20: 13,
                    21: 10, 22: 10, 23: 10, 24: 10, 25: 10, 26: 10,
                    27: 9, 28: 9, 29: 9, 30: 9, 31: 8, 32: 11})
    data_bar(ws, "L", 5, 4 + len(solids))
    page_setup(ws, True, 4)
    return ws


def sheet_bom(wb, bom_items):
    ws = wb.create_sheet("BOM items")
    ws.sheet_view.showGridLines = False
    title_block(ws, "BOM ITEMS \u2014 147 LEAF PARTS-LIST ROWS",
                "Each BOM item reconciled to its exported solids. Item 19.1 (housing cover) has one BOM "
                "row but two bodies in the STEP, which is why 178 leaf instances give 179 solids.", 18)
    headers = [
        "BOM item", "Part name (BOM)", "Material", "BOM qty", "Unit mass (g)",
        "Total mass (g)", "Solids", "Links", "Fusion component(s)", "Volume (cm\u00b3)",
        "Effective density (kg/m\u00b3)", "CoM X (mm, CAD)", "CoM Y (mm, CAD)", "CoM Z (mm, CAD)",
        "CoG Z (mm, ground)", "Mass share (%)", "Note",
    ]
    header_row(ws, 4, headers)
    for i, b in enumerate(bom_items):
        r = 5 + i
        note = ""
        if b["qty"] != b["solids"]:
            note = f'{b["qty"]} BOM qty, {b["solids"]} solids (second body in STEP)'
        vals = [
            b["item"], b["part_name"], b["material"], b["qty"], b["unit_mass_g"],
            b["mass_g"], b["solids"], ", ".join(b["links"]), ", ".join(b["components"]),
            b["vol_cm3"], b["density"], *b["com"], b["com_ground"][2],
            100 * b["mass_kg"] / TOTAL_MASS_KG, note,
        ]
        fmts = [None, None, None, FMT_INT, FMT_G, FMT_G, FMT_INT, None, None, FMT_VOL,
                FMT_DENS, FMT_MM, FMT_MM, FMT_MM, FMT_MM, FMT_PCT, None]
        for j, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            body_cell(ws, r, j, val, fmt, "right" if j in (4, 5, 6, 7, 10, 11, 12, 13, 14, 15, 16) else None,
                      wrap=j in (2, 3, 8, 9, 17))
    add_table(ws, "tblBOM", 4, 1, len(headers), 4 + len(bom_items))
    set_widths(ws, {1: 10, 2: 36, 3: 36, 4: 8, 5: 12, 6: 12, 7: 8, 8: 24, 9: 34,
                    10: 11, 11: 13, 12: 12, 13: 12, 14: 12, 15: 13, 16: 10, 17: 38})
    page_setup(ws, True, 4)
    return ws


def sheet_links(wb, links, joints, total_mass):
    ws = wb.create_sheet("Links")
    ws.sheet_view.showGridLines = False
    title_block(ws, "URDF LINKS \u2014 MASS, CoM/CoG AND INERTIA",
                "16 rigid bodies. Frame origins and CoG are in the ground frame at the CAD zero pose; "
                "the inertia tensor is about each link CoG, axes aligned with base_link.", 28)
    parent = {j["child"]: (j["parent"], j["joint"]) for j in joints}
    headers = [
        "Link", "Parent link", "Parent joint", "Solids", "Mass (kg)", "Mass (g)", "Mass share (%)",
        "Weight (N)",
        "Frame origin X (mm, ground)", "Frame origin Y (mm, ground)", "Frame origin Z (mm, ground)",
        "CoM X (mm, link frame)", "CoM Y (mm, link frame)", "CoM Z (mm, link frame)",
        "CoG X (mm, ground)", "CoG Y (mm, ground)", "CoG Z (mm, ground)", "CoG Z (mm, CAD)",
        "Ixx (kg\u00b7m\u00b2)", "Iyy (kg\u00b7m\u00b2)", "Izz (kg\u00b7m\u00b2)",
        "Ixy (kg\u00b7m\u00b2)", "Ixz (kg\u00b7m\u00b2)", "Iyz (kg\u00b7m\u00b2)",
        "Principal I1 (kg\u00b7m\u00b2)", "Principal I2 (kg\u00b7m\u00b2)", "Principal I3 (kg\u00b7m\u00b2)",
        "Mesh triangles",
    ]
    header_row(ws, 4, headers)
    for i, l in enumerate(link_order(links)):
        r = 5 + i
        par, jn = parent.get(l["link"], ("\u2014", "\u2014"))
        I = l["inertia"]
        vals = [
            l["link"], par, jn, l["bodies"], l["mass_kg"], 1000 * l["mass_kg"],
            100 * l["mass_kg"] / total_mass, l["mass_kg"] * 9.80665,
            *l["origin"], *l["com_link"], *l["com_world"], l["com_cad"][2],
            I[0][0], I[1][1], I[2][2], I[0][1], I[0][2], I[1][2],
            *l["principal"], l["triangles"],
        ]
        fmts = [None, None, None, FMT_INT, FMT_KG, FMT_G, FMT_PCT, "#,##0.000",
                FMT_MM, FMT_MM, FMT_MM, FMT_MM, FMT_MM, FMT_MM, FMT_MM, FMT_MM, FMT_MM, FMT_MM,
                FMT_SCI, FMT_SCI, FMT_SCI, FMT_SCI, FMT_SCI, FMT_SCI,
                FMT_SCI, FMT_SCI, FMT_SCI, FMT_INT]
        for j, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            body_cell(ws, r, j, val, fmt, "right" if j >= 4 else None)
    add_table(ws, "tblLinks", 4, 1, len(headers), 4 + len(links))
    set_widths(ws, {1: 19, 2: 18, 3: 22, 4: 8, 5: 11, 6: 10, 7: 10, 8: 11,
                    9: 14, 10: 14, 11: 14, 12: 14, 13: 14, 14: 14, 15: 14, 16: 14, 17: 14, 18: 14,
                    19: 15, 20: 15, 21: 15, 22: 15, 23: 15, 24: 15,
                    25: 17, 26: 17, 27: 17, 28: 10})
    page_setup(ws, True, 4)
    return ws


def sheet_joints(wb, joints):
    ws = wb.create_sheet("Joints")
    ws.sheet_view.showGridLines = False
    title_block(ws, "URDF JOINTS \u2014 LIMITS, AXES AND COUPLING",
                "15 joints at the CAD zero pose. Revolute limits are shown in degrees, the feed joint in mm. "
                "Two joints are exact differential mimics of the right rocker.", 17)
    headers = [
        "Joint", "Type", "Parent", "Child",
        "Origin X (mm)", "Origin Y (mm)", "Origin Z (mm)",
        "Axis X", "Axis Y", "Axis Z",
        "Lower (deg or mm)", "Upper (deg or mm)", "Lower (SI)", "Upper (SI)",
        "Effort (N\u00b7m or N)", "Velocity (rad/s or m/s)",
        "Mimic joint", "Multiplier", "Offset", "Fusion name", "Note",
    ]
    header_row(ws, 4, headers)
    for i, j in enumerate(joints):
        r = 5 + i
        if j["type"] == "revolute":
            lo = None if j["lower"] is None else math.degrees(j["lower"])
            hi = None if j["upper"] is None else math.degrees(j["upper"])
        elif j["type"] == "prismatic":
            lo = None if j["lower"] is None else 1000 * j["lower"]
            hi = None if j["upper"] is None else 1000 * j["upper"]
        else:
            lo = hi = None
        vals = [
            j["joint"], j["type"], j["parent"], j["child"], *j["origin"], *j["axis"],
            lo, hi, j["lower"], j["upper"], j["effort"], j["velocity"],
            j["mimic_joint"], j["mimic_multiplier"], j["mimic_offset"], j["fusion_name"], j["note"],
        ]
        fmts = [None, None, None, None, FMT_MM2, FMT_MM2, FMT_MM2, "0.000", "0.000", "0.000",
                "0.000", "0.000", "0.000000", "0.000000", "0.000", "0.000000",
                None, "0.000", "0.000000", None, None]
        for k, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            body_cell(ws, r, k, val, fmt, "right" if 5 <= k <= 19 else None, wrap=k in (1, 3, 4, 17, 20, 21))
    add_table(ws, "tblJoints", 4, 1, len(headers), 4 + len(joints))
    set_widths(ws, {1: 30, 2: 12, 3: 17, 4: 19, 5: 12, 6: 12, 7: 12,
                    8: 8, 9: 8, 10: 8, 11: 14, 12: 14, 13: 14, 14: 14,
                    15: 12, 16: 15, 17: 22, 18: 10, 19: 10, 20: 18, 21: 34})
    page_setup(ws, True, 4)
    return ws


def sheet_materials(wb, materials, total_mass):
    ws = wb.create_sheet("Materials")
    ws.sheet_view.showGridLines = False
    title_block(ws, "MATERIALS \u2014 MASS AND VOLUME ROLL-UP",
                "Assigned material from the final parts list. Equivalent-density entries carry a lumped "
                "component mass (battery, electronics, gearmotors, extrusion) rather than a solid material.", 12)
    headers = ["Material", "Solids", "Components", "BOM items", "Mass (g)", "Mass (kg)",
               "Weight (N)", "Mass share (%)", "Volume (cm\u00b3)", "Effective density (kg/m\u00b3)",
               "Density range (kg/m\u00b3)", "Heaviest parts"]
    header_row(ws, 4, headers)
    for i, m in enumerate(materials):
        r = 5 + i
        dr = m["densities"]
        vals = [m["name"], m["solids"], m["components"], m["bom_items"], m["mass_g"], m["mass_kg"],
                m["mass_kg"] * 9.80665, 100 * m["mass_kg"] / total_mass, m["vol_cm3"], m["density"],
                f"{min(dr):.1f} \u2013 {max(dr):.1f}", ", ".join(m["examples"])]
        fmts = [None, FMT_INT, FMT_INT, FMT_INT, FMT_G, FMT_KG, "#,##0.000", FMT_PCT, FMT_VOL, FMT_DENS, None, None]
        for j, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            body_cell(ws, r, j, val, fmt, "right" if 2 <= j <= 10 else None, wrap=j in (1, 11, 12))
    last = 4 + len(materials)
    body_cell(ws, last + 1, 1, "TOTAL", bold=True, fill=AMBER)
    body_cell(ws, last + 1, 2, f"=SUM(B5:B{last})", FMT_INT, "right", bold=True, fill=AMBER)
    body_cell(ws, last + 1, 3, f"=SUM(C5:C{last})", FMT_INT, "right", bold=True, fill=AMBER)
    body_cell(ws, last + 1, 4, f"=SUM(D5:D{last})", FMT_INT, "right", bold=True, fill=AMBER)
    body_cell(ws, last + 1, 5, f"=SUM(E5:E{last})", FMT_G, "right", bold=True, fill=AMBER)
    body_cell(ws, last + 1, 6, f"=SUM(F5:F{last})", FMT_KG, "right", bold=True, fill=AMBER)
    body_cell(ws, last + 1, 7, f"=SUM(G5:G{last})", "#,##0.000", "right", bold=True, fill=AMBER)
    body_cell(ws, last + 1, 8, 100.0, FMT_PCT, "right", bold=True, fill=AMBER)
    body_cell(ws, last + 1, 9, f"=SUM(I5:I{last})", FMT_VOL, "right", bold=True, fill=AMBER)
    for j in (10, 11, 12):
        body_cell(ws, last + 1, j, "", None, None, bold=True, fill=AMBER)
    add_table(ws, "tblMaterials", 4, 1, len(headers), last)
    set_widths(ws, {1: 46, 2: 8, 3: 11, 4: 10, 5: 12, 6: 11, 7: 11, 8: 10, 9: 12, 10: 14, 11: 22, 12: 46})
    data_bar(ws, "E", 5, last)
    page_setup(ws, True, 4)
    return ws


def sheet_charts(wb, links, components, materials, summary_ws):
    ws = wb.create_sheet("Charts")
    ws.sheet_view.showGridLines = False
    title_block(ws, "MASS DISTRIBUTION", "Charts are linked to the Summary tables.", 12)

    # helper tables
    r = 4
    ws.cell(row=r, column=1, value="Link").font = BOLD
    ws.cell(row=r, column=2, value="Mass (kg)").font = BOLD
    for i, l in enumerate(link_order(links)):
        ws.cell(row=r + 1 + i, column=1, value=l["link"])
        ws.cell(row=r + 1 + i, column=2, value=l["mass_kg"]).number_format = "0.0"
    nlink = len(links)

    r2 = r + nlink + 4
    ws.cell(row=r2, column=1, value="Component").font = BOLD
    ws.cell(row=r2, column=2, value="Mass (g)").font = BOLD
    for i, c in enumerate(components[:15]):
        ws.cell(row=r2 + 1 + i, column=1, value=c["name"])
        ws.cell(row=r2 + 1 + i, column=2, value=c["mass_g"]).number_format = FMT_INT
    ncomp = min(15, len(components))

    r3 = r2 + ncomp + 4
    ws.cell(row=r3, column=1, value="Material").font = BOLD
    ws.cell(row=r3, column=2, value="Mass (g)").font = BOLD
    for i, m in enumerate(materials):
        ws.cell(row=r3 + 1 + i, column=1, value=m["name"])
        ws.cell(row=r3 + 1 + i, column=2, value=m["mass_g"]).number_format = FMT_INT
    nmat = len(materials)

    def bar(title, data_min_col, data_min_row, data_max_row, cat_min_col, anchor,
            width=18, height=10):
        ch = BarChart()
        ch.type = "bar"
        ch.style = 10
        ch.title = title
        ch.legend = None
        ch.width, ch.height = width, height
        ch.gapWidth = 40
        data = Reference(ws, min_col=data_min_col, min_row=data_min_row, max_row=data_max_row)
        cats = Reference(ws, min_col=cat_min_col, min_row=data_min_row + 1, max_row=data_max_row)
        ch.add_data(data, titles_from_data=True)
        ch.set_categories(cats)
        ch.x_axis.delete = False
        ch.y_axis.delete = False
        ws.add_chart(ch, anchor)

    bar("Mass by link (kg)", 2, r, r + nlink, 1, "D4", width=16.5, height=11)
    bar("Heaviest assembly components (g)", 2, r2, r2 + ncomp, 1, "D27", width=16.5, height=10)
    bar("Mass by material (g)", 2, r3, r3 + nmat, 1, "D50", width=16.5, height=10)

    ws.row_breaks.append(Break(id=26))
    ws.row_breaks.append(Break(id=49))
    ws.print_area = "A1:L70"
    set_widths(ws, {1: 52, 2: 14, 3: 2, 4: 12})
    page_setup(ws, True)
    return ws


def sheet_notes(wb, totals):
    ws = wb.create_sheet("Notes")
    ws.sheet_view.showGridLines = False
    title_block(ws, "NOTES, FRAMES AND MASS BASIS", "Read this before quoting a number from the workbook.", 8)
    blocks = [
        ("Source", [
            "Final Fusion assembly Rover_Final.f3z and its STEP export ROVER_final.step, reconciled against the "
            "authoritative parts list parts-list-final-report.csv.",
            "Geometry: 82 top-level components and 179 visible solids. Masses and inertias are computed from the "
            "STEP solids with OCP BRepGProp; tessellation is only used for the visual meshes.",
            "The workbook is generated from cad_model/solid_to_link.csv, link_mass_properties.csv and "
            "joint_table.csv by cad_model/make_mass_workbook.py.",
        ]),
        ("Frames and conventions", [
            "X forward (drill end), Y left, Z up. Right is negative Y.",
            "CAD frame: the Fusion frame as saved. Ground frame: ground plane at Z = 0; CAD Z = -51.620 mm is "
            "ground, so CoG Z(ground) = CoM Z(CAD) + 51.620 mm. X and Y are unchanged.",
            "Zero pose = CAD saved pose. All link orientations are identity, so link-frame, CAD-frame and "
            "ground-frame axes are parallel.",
            "CoM (centre of mass) and CoG (centre of gravity) coincide in a uniform gravity field. Both are "
            "listed because the report uses both terms.",
        ]),
        ("Mass basis and the 152.105 g caveat", [
            "The simulation and this workbook use the 179 visible STEP solids: 21.355633 kg.",
            "The parts-list Chassis row is 5,999.551 g, but the visible chassis solids sum to 5,847.446 g. The "
            "152.105 g difference is a hidden Fusion-only legacy pipe + 626-ZZ pair with no geometry in the "
            "exported STEP. Including it would give 21.507737 kg.",
            "The 178 leaf part instances give 179 solids because BOM item 19.1 (housing cover) has one BOM row "
            "but two bodies in the STEP.",
        ]),
        ("Material assignments", [
            "Metals and plastics use the parts-list material. The following are lumped components modelled with "
            "an equivalent density: battery pack 1.500 kg, electronics box 0.500 kg, 37 mm drive/auger gearmotors "
            "0.177 kg each, worm fold gearmotors 0.300 kg each, NEMA17 lead-screw stepper 0.267927 kg, MG90S "
            "servo 0.013361 kg, and the unmirrored bogie-link as 6063-T5 2020 extrusion.",
            "Mirrored bogie-link asymmetry is preserved: the unmirrored bogie-link is 64.991 g at 6063-T5 "
            "2020-extrusion equivalent density, while bogie-link(Mirror) is 263.237 g Steel. Confirm whether the "
            "mirrored part should also be aluminium before using the total as a final mass budget.",
        ]),
        ("Inertia", [
            "Each link inertia is the STEP volume moment x density, parallel-axis shifted to the link CoG. The "
            "workbook also gives the total inertia about the complete rover CoG, and the principal moments.",
            "Inertia is valid at the CAD zero pose with the suspension links in their saved positions; it changes "
            "when the rockers, bogies or drill mast move.",
        ]),
        ("Workbook contents", [
            "Assembly components: one row per top-level Fusion component (82), with mass, effective density, "
            "CoM/CoG, tight STEP bounding box and the links it spans.",
            "Solid details: one row per visible solid (179), the traceability table for mass, material and CoM.",
            "BOM items: 147 leaf parts-list rows reconciled to solids; links: 16 URDF bodies with inertia; "
            "joints: 15 joints with limits and mimic coupling; materials: 15 material/effective-density groups.",
        ]),
        ("Validation and caveats", [
            "The independent validator passes 102/102 checks: total mass 21.355633 kg, CoG (46.33, -0.09, 280.07) mm "
            "ground frame, meshes within 0.03 mm of the STEP, six wheels on the ground, drill sampler 3.412103 kg.",
            "Bounding boxes are tight STEP solid boxes, not a collision or swept envelope. Component boxes for "
            "chassis and drill-sampler are unions of their solids and include internal gaps.",
            "Drive ratings in the simulation remain the selected IG32-class values (6.865 N m, 30 rpm); only the "
            "motor mass and geometry are final 177 g parts. Replace the ratings if the final datasheet differs.",
        ]),
    ]
    r = 4
    for heading, paras in blocks:
        section(ws, r, heading, 1, 8)
        r += 1
        for p in paras:
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
            c = ws.cell(row=r, column=1, value="\u2022  " + p)
            c.font = BODY_FONT
            c.alignment = Alignment(wrap_text=True, vertical="top")
            ws.row_dimensions[r].height = max(30, 15 * (len(p) // 105 + 1))
            r += 1
        r += 1
    ws.row_breaks.append(Break(id=19))
    set_widths(ws, {1: 20, 2: 20, 3: 20, 4: 20, 5: 20, 6: 20, 7: 20, 8: 20})
    page_setup(ws, True)
    return ws


# ------------------------------------------------------------------ main
def build(out_path):
    solids = load_solids()
    links = load_links()
    joints = load_joints()

    total_mass = sum(s["mass_kg"] for s in solids)
    com = [sum(s["mass_kg"] * s["com"][i] for s in solids) / total_mass for i in range(3)]

    components = aggregate(solids, lambda s: s["component_raw"])
    for c in components:
        group = [s for s in solids if s["component_raw"] == c["raw"]]
        seen, top = set(), []
        for s in sorted(group, key=lambda s: -s["mass_kg"]):
            if s["part_name"] not in seen:
                seen.add(s["part_name"])
                top.append(s["part_name"])
        c["top_parts"] = top[:3]
    components.sort(key=lambda c: -c["mass_kg"])
    materials = aggregate(solids, lambda s: s["material"])
    materials.sort(key=lambda m: -m["mass_kg"])
    bom = aggregate(solids, lambda s: s["bom_item"])
    bom.sort(key=lambda b: natural_key(b["name"]))

    # enrich materials
    for m in materials:
        group = [s for s in solids if s["material"] == m["name"]]
        m["densities"] = [s["density"] for s in group]
        m["components"] = len({s["component_raw"] for s in group})
        m["bom_items"] = len({s["bom_item"] for s in group})
        m["examples"] = [x["part_name"] for x in sorted(group, key=lambda s: -s["mass_kg"])[:4]]

    # enrich BOM
    for b in bom:
        group = [s for s in solids if s["bom_item"] == b["name"]]
        b["item"] = b["name"]
        b["part_name"] = group[0]["part_name"]
        b["material"] = group[0]["material"]
        b["qty"] = group[0]["bom_qty"]
        b["unit_mass_g"] = group[0]["bom_unit_mass_g"]
        b["components"] = sorted({s["component_raw"] for s in group})

    # total inertia about the total CoG
    ground_com = np.array([com[0] / 1000, com[1] / 1000, (com[2] + GROUND_Z_OFFSET_MM) / 1000])
    total_inertia = np.zeros((3, 3))
    for l in links:
        d = np.array(l["com_world"]) / 1000 - ground_com
        total_inertia += np.array(l["inertia"]) + l["mass_kg"] * ((d @ d) * np.eye(3) - np.outer(d, d))
    principal = np.linalg.eigvalsh(total_inertia)

    totals = {
        "mass_kg": total_mass,
        "mass_g": 1000 * total_mass,
        "com": com,
        "com_ground": [com[0], com[1], com[2] + GROUND_Z_OFFSET_MM],
        "components": len(components),
        "solids": len(solids),
        "bom_items": len(bom),
        "materials": len(materials),
        "inertia": total_inertia,
        "principal": principal,
    }

    wb = Workbook()
    wb.remove(wb.active)
    summary = sheet_summary(wb, solids, links, components, materials, totals)
    sheet_components(wb, components)
    sheet_solids(wb, solids)
    sheet_bom(wb, bom)
    sheet_links(wb, links, joints, total_mass)
    sheet_joints(wb, joints)
    sheet_materials(wb, materials, total_mass)
    sheet_charts(wb, links, components, materials, summary)
    sheet_notes(wb, totals)

    wb.properties.title = "REV01 rover component mass properties"
    wb.properties.subject = "Component names, materials, mass, CoM/CoG, volume, bounding boxes and inertia"
    wb.properties.creator = "RoveR analysis"
    wb.properties.description = ("Generated from cad_model/solid_to_link.csv, link_mass_properties.csv and "
                                 "joint_table.csv (final Fusion Rover_Final.f3z / ROVER_final.step).")
    wb.properties.keywords = "lunar rover, REV01, mass properties, centre of mass, centre of gravity"
    wb.active = 0
    wb.save(out_path)
    return out_path, totals


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(HERE / "ROVER_REV01_component_mass_properties.xlsx"),
                    help="output .xlsx path")
    args = ap.parse_args()
    path, totals = build(Path(args.out))
    print(f"wrote {path}")
    print(f"  mass {totals['mass_kg']:.6f} kg, CoM CAD "
          f"({totals['com'][0]:.3f}, {totals['com'][1]:.3f}, {totals['com'][2]:.3f}) mm")
    print(f"  {totals['components']} components, {totals['solids']} solids, {totals['bom_items']} BOM items, "
          f"{totals['materials']} materials")


if __name__ == "__main__":
    main()
