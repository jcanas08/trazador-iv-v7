#!/usr/bin/env python3
"""Corre los netlists D-009 con ngspice, extrae metricas y escribe resumen JSON."""
import json
import re
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NET = HERE / "netlists"
RES = HERE / "resultados"
RSH = 2e-3
T_OPEN = 0.0731
T_Q2 = 0.0751

CASES = [
    ("A", "topo_A_original.cir", "topo_A.csv"),
    ("B", "topo_B_varianteB.cir", "topo_B.csv"),
    ("C1", "topo_C1_q2_cerrado.cir", "topo_C1.csv"),
    ("C2", "topo_C2_q2_abierto.cir", "topo_C2.csv"),
    ("D", "topo_D_q1_retorno_q3_banco.cir", "topo_D.csv"),
    ("F", "topo_F_q1_retorno_panel.cir", "topo_F.csv"),
]
KEEP = ("A", "D")


def load(path):
    with open(path) as f:
        names = f.readline().split()
    d = np.loadtxt(path, skiprows=1)
    col = {}
    for i, n in enumerate(names):
        if i >= d.shape[1]:
            break
        col[n] = d[:, i]
        m = re.match(r"^[vi]\((.*)\)$", n)
        if m:
            col[m.group(1)] = d[:, i]
    return col


def t5(t, v, t0=0.0):
    m = (t > t0) & (v < 5.0)
    if not m.any():
        return None
    for i in np.where(m)[0]:
        if np.all(v[i:] < 5.0):
            return float(t[i])
    return None


def val(t, v, tc):
    return float(v[np.argmin(abs(t - tc))])


out = {}
for name, cir, csv in CASES:
    r = subprocess.run(["ngspice", "-b", cir], cwd=NET, capture_output=True, text=True)
    errs = [l for l in (r.stdout + r.stderr).splitlines()
            if re.search(r"(?i)timestep too small|singular|failed|error", l)]
    f = RES / csv
    if not f.exists():
        out[name] = {"error": errs[:5]}
        print(name, "FALLO", errs[:5])
        continue
    c = load(f)
    t = c["time"]
    bp = c["bp"]
    bn = c.get("bn", np.zeros_like(bp))
    vbank = bp - bn if name in KEEP else bp
    ip = -c["sh1"] / RSH  # positivo = corriente del panel hacia el banco
    if name in KEEP:
        vds_a, vds_b = c["bn,src"], np.abs(c["src"])
    elif name == "F":
        vds_a, vds_b = c["pvt,src"], np.abs(c["sh1,src"])
    else:
        vds_a, vds_b = c["pvp,src"], np.abs(c["bp,src"])
    off = (t > T_Q2) & (t < 1.19)

    rec = {
        "ngspice": "ok" if not errs else errs[:3],
        "t_end_s": round(float(t[-1]), 4),
        "vbank_30ms": round(val(t, vbank, 0.030), 3),
        "vbank_60ms": round(val(t, vbank, 0.060), 3),
        "vbank_max": round(float(np.max(vbank)), 3),
        "vbank_final": round(val(t, vbank, 1.15), 4),
        "ipanel_30ms": round(val(t, ip, 0.030), 4),
        "ipanel_60ms": round(val(t, ip, 0.060), 4),
        "ipanel_final": round(val(t, ip, 1.15), 7),
        "vds_a_settled_300ms": round(val(t, vds_a, 0.300), 2),
        "vds_b_settled_300ms": round(val(t, vds_b, 0.300), 2),
        "vds_a_off_max": round(float(np.max(np.abs(vds_a[off]))), 2) if off.any() else None,
        "vbn_300ms": round(val(t, bn, 0.300), 2),
        "vbn_final": round(val(t, bn, 1.15), 2),
        "vbp_300ms": round(val(t, bp, 0.300), 2),
        "vbp_final": round(val(t, bp, 1.15), 2),
        "vpvn_final": round(val(t, c["pvn"], 1.15), 2),
        "t5_abs_ms": None if t5(t, vbank, T_Q2) is None else round(1000 * t5(t, vbank, T_Q2), 1),
        "t_desc_ms": None if t5(t, vbank, T_Q2) is None else round(1000 * t5(t, vbank, T_Q2) - 75.1, 1),
        "vgs1_off": round(val(t, c["g1,src"], 0.300), 2),
        "vcap_300ms": round(val(t, c["bp,bi"], 0.300), 2),
        "vcap_final": round(val(t, c["bp,bi"], min(1.15, float(t[-1]) - 1e-3)), 2),
        "vpanel_final": round(val(t, (c["pvp"] if "pvp" in c else bp) - c["pvn"], min(1.15, float(t[-1]) - 1e-3)), 2),
        "csv": str(f),
    }
    if "d2" in c:
        rec["vds_q2_sweep_60ms"] = round(val(t, c["d2"], 0.060), 1)
        rec["vds_q2_sweep_max"] = round(float(np.max(np.abs(c["d2"][t < 0.073]))), 1)
    if "d3" in c:
        rec["vds_q3_sweep_60ms"] = round(val(t, c["d3"], 0.060), 1)
    if "d2" in c and off.any():
        rec["vds_q2_off_max"] = round(float(np.max(np.abs(c["d2"][off]))), 2)
    if "d3" in c and off.any():
        rec["vds_q3_off_max"] = round(float(np.max(np.abs(c["d3"][off]))), 2)
    out[name] = rec
    print(name, json.dumps(rec, ensure_ascii=False))

(RES / "resumen_topologias.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
print("\nescrito", RES / "resumen_topologias.json")
