#!/usr/bin/env python3
"""Genera y corre la secuencia completa (carga, apertura, descarga) en ngspice
para los 8 casos del envelope. Compara contra la integral exacta y la exponencial.
"""
import csv
import math
import os
import subprocess
import sys

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "resultados")
C_BANK = 6.6e-3
RD = 33.0
RDS_Q2 = 0.075
TAU = (RD + RDS_Q2) * C_BANK

TEMPLATE = """* V7 potencia - secuencia completa {name}
.param Isc={isc} Voc={voc} N=1.3 Rs={rs:.6g} Rp={rp:.6g} Cbank=6.6m
.param Vt=0.02585
.options gmin=1e-10 reltol=1e-4 abstol=1e-9
.tran 20u 1.2 0 20u UIC
.ic V(pv)=0 V(bp)=0 V(pneg)=0 V(src)=0 V(pvin)=0 V(bp2)=0

Bpanel pneg pvin I={{Isc-Isc*exp((min(V(pvin,pneg),Voc)-Voc)/(N*Vt))-V(pvin,pneg)/Rp}}
Rspv pvin pv {{Rs}}
Cppv pv 0 1u
Cpneg pneg 0 1u
Cpvin pvin pneg 10n

* Q1a/Q1b back-to-back: cada FET 5.9 mOhm
S1a pv src g1 0 SW1
S1b bp src g1 0 SW1
.model SW1 SW(Ron=5.9m Roff=1G Vt=4 Vh=1)
Vg1 g1 0 PULSE(12 0 {t_open:.6g} 100n 100n 1 1)

* Banco
Cbank bp 0 {{Cbank}} IC=0

* Descarga: RD desde banco+ a bp2, Q2 a PGND
RD bp bp2 {rd}
S2 bp2 0 g2 0 SW2
.model SW2 SW(Ron={rds} Roff=1G Vt=4 Vh=1)
Vg2 g2 0 PULSE(0 12 {t_close:.6g} 1u 1u 800m 1)

* Shunt + cable en el retorno
Vsh pneg pneg2 0
Rsh pneg2 pneg3 2m
Rcab pneg3 0 5m

.control
run
wrdata resultados/seq_{name}.csv v(bp) i(Vsh) v(pv,pneg)
.endc
.end
"""


def t99_from_csv(name):
    with open(os.path.join(RES, "envelope.csv")) as fh:
        for row in csv.DictReader(fh):
            if row["caso"] == name:
                return float(row["t99_ms"]) / 1e3
    raise KeyError(name)


def main():
    cases = []
    with open(os.path.join(RES, "envelope.csv")) as fh:
        for row in csv.DictReader(fh):
            cases.append(row)

    summary = []
    for row in cases:
        name = row["caso"]
        isc = float(row["Isc_A"])
        voc = float(row["Voc_V"])
        rs = float(row["Rs_ohm"])
        rp = float(row["Rp_ohm"])
        t_open = t99_from_csv(name) + 5e-3
        t_close = t_open + 2e-3
        cir = os.path.join(RES, f"seq_{name}.cir")
        with open(cir, "w") as fh:
            fh.write(TEMPLATE.format(
                name=name, isc=isc, voc=voc, rs=rs, rp=rp,
                t_open=t_open, t_close=t_close, rd=RD, rds=RDS_Q2))
        log = os.path.join(RES, f"seq_{name}.log")
        cp = subprocess.run(["ngspice", "-b", cir, "-o", log],
                            capture_output=True, text=True, timeout=120)
        if cp.returncode != 0:
            print(f"{name}: ngspice fallo, ver {log}")
            continue
        d = np.loadtxt(os.path.join(RES, f"seq_{name}.csv"))
        t, vbp = d[:, 0], d[:, 1]
        ipanel = -d[:, 3]
        vpanel = d[:, 5]
        # ventana de carga: 0 .. t_open
        mask_c = t <= t_open
        t95 = None
        idx95 = np.where(vbp[mask_c] >= 0.95 * voc)[0]
        if len(idx95):
            t95 = t[idx95[0]]
        # ventana de descarga: t >= t_close
        mask_d = t >= t_close
        td = t[mask_d] - t_close
        vd = vbp[mask_d]
        idx5 = np.where(vd < 5.0)[0]
        t5 = td[idx5[0]] if len(idx5) else float("nan")
        # comparacion exponencial en la descarga, solo en la zona util V>5 V
        v0 = vd[0]
        pred = v0 * np.exp(-td / TAU)
        util = vd > 5.0
        if util.any():
            err_rel = np.max(np.abs(vd[util] - pred[util]) / vd[util])
        else:
            err_rel = float("nan")
        summary.append({
            "caso": name, "Isc_A": isc, "Voc_V": voc,
            "t_open_ms": t_open * 1e3, "t95_ms": t95 * 1e3 if t95 else float("nan"),
            "V0_descarga_V": v0, "t5_ms": t5 * 1e3,
            "err_exp_max_pct": err_rel * 100,
            "Vpanel_final_V": vpanel[-1], "Ipanel_final_A": ipanel[-1],
        })
        print(f"{name:10s} t95={t95*1e3 if t95 else float('nan'):7.2f} ms  "
              f"V0={v0:6.2f} V  t5={t5*1e3:7.1f} ms  err_exp={err_rel*100:5.2f}%")

    out = os.path.join(RES, "verificacion_secuencia.csv")
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summary[0].keys()))
        w.writeheader()
        for r in summary:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v)
                        for k, v in r.items()})
    print(f"\nEscrito {out}")


if __name__ == "__main__":
    main()
