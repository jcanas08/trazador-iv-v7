#!/usr/bin/env python3
"""Corre los casos de apertura y resume picos de Vds, dV/dt y energia inductiva."""
import json
import re
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NET = HERE / "netlists"
RES = HERE / "resultados"

CASES = ["O1", "O2", "O3", "O4", "O5", "O6", "O7"]
out = {}
for c in CASES:
    cir = f"apertura_{c}.cir"
    r = subprocess.run(["ngspice", "-b", cir], cwd=NET, capture_output=True, text=True)
    errs = [l for l in (r.stdout + r.stderr).splitlines()
            if re.search(r"(?i)timestep too small|singular|failed", l)]
    f = RES / f"apertura_{c}.csv"
    if not f.exists():
        out[c] = {"error": errs[:3]}
        print(c, "FALLO", errs[:3])
        continue
    with open(f) as fh:
        names = fh.readline().split()
    d = np.loadtxt(f, skiprows=1)
    col = {n: d[:, i] for i, n in enumerate(names) if i < d.shape[1]}
    t = col["time"]
    vd = col["v(pvp,src)"]
    i_l = -col["v(sh1)"] / 2e-3
    m = t > 99e-6
    # dV/dt del nodo src (referencia del driver de Q1) entre 10% y 90%
    vs = col["v(src)"]
    seg = (t > 99e-6) & (t < 115e-6)
    ts, vs_ = t[seg], vs[seg]
    tu, iu = np.unique(ts, return_index=True)
    dv = np.diff(vs_[iu]) / np.diff(tu) if len(tu) > 2 else np.array([0.0])
    out[c] = {
        "ngspice": "ok" if not errs else errs[:2],
        "i_antes_A": round(float(np.max(i_l[(t > 90e-6) & (t < 100e-6)])), 2),
        "vds_q1a_max_V": round(float(np.max(vd[m])), 1),
        "vds_par_max_V": round(float(np.max(col["v(pvp)"][m] - col["v(bp)"][m])), 1),
        "vpvp_max_V": round(float(np.max(col["v(pvp)"][m])), 1),
        "vbp_max_V": round(float(np.max(col["v(bp)"][m])), 1),
        "dvidt_src_V_us": round(float(np.max(np.abs(dv))) / 1e6, 1),
        "E_ind_mJ": round(0.5 * (5e-6 if c in ("O5", "O6") else 1e-6) *
                          float(np.max(i_l[(t > 90e-6) & (t < 100e-6)])) ** 2 * 1e3, 3),
    }
    print(c, json.dumps(out[c]))

(RES / "resumen_apertura.json").write_text(json.dumps(out, indent=2))
print("escrito", RES / "resumen_apertura.json")
