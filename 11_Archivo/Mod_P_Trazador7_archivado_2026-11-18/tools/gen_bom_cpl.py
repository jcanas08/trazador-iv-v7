#!/usr/bin/python3
"""Genera BOM y CPL en formato JLCPCB desde el PCB + components.json."""
import csv, json
from pathlib import Path
import pcbnew

BASE = Path.home()/"Projects/Trazador/Mod_P_Trazador7"
K = BASE/"kicad"; MFG = BASE/"Manufacturing"
COMPS = {c["ref"]: c for c in json.loads((K/"components.json").read_text())}
board = pcbnew.LoadBoard(str(K/"Mod_P_Trazador7.kicad_pcb"))

rows = []
for fp in board.GetFootprints():
    ref = fp.GetReference()
    if ref.startswith(("FID", "#")):  # no se ensamblan
        continue
    c = COMPS.get(ref)
    if not c:
        continue
    pos = fp.GetPosition()
    rows.append({
        "Designator": ref,
        "Comment": c["value"],
        "Footprint": c["fp"].split(":")[-1],
        "LCSC": c["lcsc"],
        "MPN": c["mpn"],
        "Mid X": f"{pcbnew.ToMM(pos.x):.4f}",
        "Mid Y": f"{pcbnew.ToMM(pos.y):.4f}",
        "Rotation": f"{fp.GetOrientationDegrees():.1f}",
        "Layer": "Top" if fp.GetLayer() == pcbnew.F_Cu else "Bottom",
        "Type": "SMD" if any(p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD for p in fp.Pads()) else "THT",
    })

# BOM agrupado por Comment+Footprint+LCSC
MFG.mkdir(parents=True, exist_ok=True)
groups = {}
for r in rows:
    key = (r["Comment"], r["Footprint"], r["LCSC"])
    groups.setdefault(key, []).append(r["Designator"])

with (MFG/"BOM_JLCPCB.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "MPN", "Quantity"])
    for (comment, fpname, lcsc), refs in sorted(groups.items(), key=lambda x: x[1][0]):
        w.writerow([comment, ",".join(sorted(refs)), fpname, lcsc, COMPS[refs[0]]["mpn"], len(refs)])

with (MFG/"CPL_JLCPCB.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Rotation", "Layer"])
    for r in sorted(rows, key=lambda x: x["Designator"]):
        w.writerow([r["Designator"], r["Mid X"], r["Mid Y"], r["Rotation"], r["Layer"]])

# CPL de ensamble: solo SMD con LCSC (JLCPCB Economic, una cara).
# Los THT (banco, MOSFET, conectores, TPs) se sueldan a mano y no entran al CPL.
asm = [r for r in rows if r["Type"] == "SMD" and r["LCSC"] not in ("-", "", " - ")]
with (MFG/"CPL_ENSAMBLE_JLCPCB.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Rotation", "Layer"])
    for r in sorted(asm, key=lambda x: x["Designator"]):
        w.writerow([r["Designator"], r["Mid X"], r["Mid Y"], r["Rotation"], r["Layer"]])
print(f"CPL ensamble: {len(asm)} SMD con LCSC")

# resumen por tipo
smd = sum(1 for r in rows if r["Type"] == "SMD")
tht = len(rows) - smd
sin_pn = [r["Designator"] for r in rows if r["LCSC"] in ("-", "")]
print(f"BOM: {len(groups)} lineas / {len(rows)} componentes ({smd} SMD, {tht} THT)")
print("sin LCSC:", len(sin_pn), sin_pn[:12])
