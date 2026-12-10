#!/usr/bin/env python3
"""Compara la curva I-V y los tiempos de carga por topologia (Q1 cerrado)."""
import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE / "resultados"
CASES = ["A", "B", "C1", "C2", "D", "F"]


def load(csv):
    f = RES / csv
    with open(f) as fh:
        names = fh.readline().split()
    d = np.loadtxt(f, skiprows=1)
    col = {}
    for i, n in enumerate(names):
        if i >= d.shape[1]:
            break
        col[n] = d[:, i]
        m = re.match(r"^[vi]\((.*)\)$", n)
        if m:
            col[m.group(1)] = d[:, i]
    return col


def t_at(t, v, target, tmax=0.073):
    m = (t < tmax) & (t > 0)
    idx = np.where(v[m] >= target)[0]
    return float(t[m][idx[0]]) if len(idx) else None


out = {}
for c in CASES:
    k = load(f"topo_{c}.csv")
    t = k["time"]
    bp = k["bp"]
    vbank = k["bp,bi"]  # tension real del condensador (energia almacenada)
    ip = -k["sh1"] / 2e-3
    out[c] = {
        "t_40V_ms": None if t_at(t, vbank, 40) is None else round(1000 * t_at(t, vbank, 40), 1),
        "t_80V_ms": None if t_at(t, vbank, 80) is None else round(1000 * t_at(t, vbank, 80), 1),
        "vbank_max": round(float(np.max(vbank[t < 0.073])), 2),
        "ip_at_vbank40": round(float(np.interp(40, vbank[t < 0.073], ip[t < 0.073])), 3) if np.max(vbank[t < 0.073]) > 40 else None,
        "ip_at_vbank80": round(float(np.interp(80, vbank[t < 0.073], ip[t < 0.073])), 3) if np.max(vbank[t < 0.073]) > 80 else None,
        "ip_mean_0_60ms": round(float(np.mean(ip[(t > 0.001) & (t < 0.060)])), 3),
    }
    print(c, json.dumps(out[c]))
(RES / "resumen_curvas.json").write_text(json.dumps(out, indent=2))
