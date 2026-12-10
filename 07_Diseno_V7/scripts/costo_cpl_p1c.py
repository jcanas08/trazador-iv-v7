#!/usr/bin/env python3
"""P1c: costos por escenario, CPL unificado y figuras (tabla + mapa de costo)."""
import csv
from pathlib import Path
from collections import OrderedDict

ROOT = Path("/home/jc/Projects/Trazador")
VER = Path("/tmp/unificado_verificado.csv")
OUTDIR = ROOT / "07_Diseno_V7"
CPL_MED = ROOT / "Mod_MED_V7/Manufacturing/Assembly/CPL_JLCPCB.csv"

def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0

rows = list(csv.DictReader(open(VER, encoding="utf-8-sig")))

# --- costos de componentes en techo, poblados y con precio (qty 5 placas)
sel = [r for r in rows if r["en_techo"] == "si" and not r["dnp"] and f(r.get("subtotal_usd") or 0) > 0]
tot5 = sum(f(r["subtotal_usd"]) for r in sel)
comp_placa = tot5 / 5

# por bloque (P1..P7 del bloque letra + S/C/X/PCB)
por_bloque = OrderedDict()
for r in sel:
    b = r["bloque"]
    por_bloque.setdefault(b, [0.0, 0])
    por_bloque[b][0] += f(r["subtotal_usd"]) / 5
    por_bloque[b][1] += 1

# SMT extended unicas con PN, pobladas y comprables (cota superior de fee: sin exencion preferred)
ext = {r["lcsc_pn"] for r in rows
       if r["montaje"] == "SMT" and r["lcsc_pn"] and not r["dnp"]
       and r["basic_extended"] == "EXTENDED" and r["estado"] == "OK"}
fee5 = 8.18 + 3.07 * len(ext)
fee_placa = fee5 / 5

PCB_REF_5 = 34.30   # JLCPCB 4L 100x150 qty5; contorno nuevo 150x230: re-cotizar
STENCIL_5 = 1.53    # tarifa Economic interna; framed real por cotizar

manual = comp_placa + PCB_REF_5 / 5 + STENCIL_5 / 5
parcial = manual + fee_placa

with open(OUTDIR / "COSTO_P1C_ESCENARIOS.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["escenario", "componentes_usd", "pcb_ref_usd", "stencil_usd",
                "assembly_fee_usd", "total_placa_usd", "techo_usd", "cabe",
                "notas"])
    w.writerow(["manual_completo", f"{comp_placa:.2f}", f"{PCB_REF_5/5:.2f}",
                f"{STENCIL_5/5:.2f}", "0.00", f"{manual:.2f}", "100",
                "si" if manual <= 100 else "no",
                "Sin fee JLCPCB; TQFN/QFN a stencil+reflujo propio (D-038 salvedad)"])
    w.writerow(["pcba_parcial", f"{comp_placa:.2f}", f"{PCB_REF_5/5:.2f}",
                f"{STENCIL_5/5:.2f}", f"{fee_placa:.2f}", f"{parcial:.2f}", "100",
                "si" if parcial <= 100 else "no",
                f"Fee Economic cota superior ({len(ext)} extended unicas, sin exencion preferred); cotizacion real pendiente"])

# --- CPL unificado: solo partes con PN (D-030); P sin XY (pendiente P2a)
cpl_med = {}
with open(CPL_MED, encoding="utf-8-sig", newline="") as fh:
    for r in csv.DictReader(fh):
        ds = [d.strip() for d in r["Designator"].split(",")]
        for d in ds:
            cpl_med[d] = r
with open(OUTDIR / "CPL_V7_P1C.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["Designador", "MPN", "LCSC", "Montaje", "DNP", "X", "Y",
                "Rot", "Layer", "Nota"])
    for r in rows:
        if not r["lcsc_pn"]:
            continue  # D-030: el CPL solo lleva partes con PN
        des_multi = [d.strip() for d in r["designador"].split("+")]
        for dm in des_multi:
            base = dm[2:] if dm.startswith("M:") else dm
            p = cpl_med.get(base, {})
            xy = "" if dm.startswith("P:") else "pendiente P1b: renombrado de designadores"
            w.writerow([dm, r["mpn"] or r["mpn_lcsc"], r["lcsc_pn"], r["montaje"],
                        r["dnp"] or "", p.get("Mid X", ""), p.get("Mid Y", ""),
                        p.get("Rotation", ""), p.get("Layer", ""),
                        xy or ("DNP MED" if r["dnp"] == "si" else "")])

print(f"componentes/placa: {comp_placa:.2f} (73 lineas, qty5)")
print(f"extended SMT unicas: {len(ext)} -> fee/placa: {fee_placa:.2f}")
print(f"manual: {manual:.2f} | parcial: {parcial:.2f} | techo 100")
print("bloques:", {k: [round(v[0], 2), v[1]] for k, v in por_bloque.items()})

# --- figuras
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# 1. mapa de costo: barras apiladas por bloque + linea de techo
fig, ax = plt.subplots(figsize=(10, 5.2))
bloques = list(por_bloque.keys())
vals = [por_bloque[b][0] for b in bloques]
bottom = 0
for b, v in zip(bloques, vals):
    ax.bar(["PCBA parcial", "Manual"], [v, v],
           bottom=[bottom, bottom], label=f"{b} {v:.2f}")
    bottom += v
ax.bar(["PCBA parcial"], [fee_placa], bottom=[bottom], label=f"fee SMT {fee_placa:.2f}")
ax.bar(["PCBA parcial", "Manual"], [PCB_REF_5 / 5 + STENCIL_5 / 5] * 2,
       bottom=[bottom + fee_placa, bottom], label=f"PCB+stencil ref {(PCB_REF_5+STENCIL_5)/5:.2f}")
ax.axhline(100, color="red", linestyle="--", label="techo 100 USD (D-012/D-021)")
ax.set_ylabel("USD / placa (qty 5)")
ax.set_title("V7 P1c: costo por placa y escenario (sin excepciones sin precio, sin envio)")
ax.legend(fontsize=7, loc="upper left", bbox_to_anchor=(1.01, 1.0))
fig.tight_layout()
fig.savefig(OUTDIR / "figuras" / "costo_p1c_escenarios.png", dpi=150)

# 2. tabla BOM por bloque
fig2, ax2 = plt.subplots(figsize=(10, 6.5))
ax2.axis("off")
data = [["Bloque", "Lineas", "USD/placa"]]
for b, (v, n) in por_bloque.items():
    data.append([b, str(n), f"{v:.2f}"])
data += [["Fee SMT (parcial)", f"{len(ext)} ext", f"{fee_placa:.2f}"],
         ["PCB+stencil ref", "qty5", f"{(PCB_REF_5+STENCIL_5)/5:.2f}"],
         ["TOTAL parcial", "", f"{parcial:.2f}"],
         ["TOTAL manual", "", f"{manual:.2f}"]]
t = ax2.table(cellText=data, loc="center", colWidths=[0.45, 0.25, 0.3])
t.auto_set_font_size(False)
t.set_fontsize(8)
ax2.set_title("V7 P1c: BOM unificado por bloque (componentes verificados qty5)")
fig2.tight_layout()
fig2.savefig(OUTDIR / "figuras" / "costo_p1c_tabla.png", dpi=150)
print("OK figuras + CPL + escenarios")
