#!/usr/bin/env python3
"""Apertura de Q1 con corriente: sobretension vs Rg y snubber.

Modelo behavioral nivel B del IRFP4568 (Rds_on, Ciss/Coss/Crss); no modela
avalancha. La TVS de entrada es un diodo con BV=122 V y RS=6.5 ohm (clamp
aproximado de la SMCJ110A a 8.5 A). El objetivo es comparar Rg=10 vs 100 ohm
y snubber 10 ohm + 10 nF, no predecir el avalancha del FET.
"""
import csv
import os
import subprocess

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "resultados")
LIB = os.path.expanduser("~/Projects/Trazador/04_Simulacion/modelos/IRFP4568PBF/IRFP4568PBF.lib")

TEMPLATE = """* V7 apertura de Q1 con corriente - Rg={rg} Csn={csn}
.include {lib}
.param Isc=30 Voc=40 N=1.3 Rs=0.0667 Rp=1333 Cbank=6.6m
.param Vt=0.02585
.options gmin=1e-10 reltol=1e-4 abstol=1e-9
.tran 10n 1.03m 0 10n UIC
.ic V(pv)=0 V(bp)=0 V(pneg)=0 V(src)=0 V(pvin)=0 V(pv2)=0

Bpanel pneg pvin I={{Isc-Isc*exp((min(V(pvin,pneg),Voc)-Voc)/(N*Vt))-V(pvin,pneg)/Rp}}
Rspv pvin pv2 {{Rs}}
Cppv pv2 0 1u
Cpneg pneg 0 1u
Lcab pv2 pv {l}

* Q1a/Q1b back-to-back con surtidores comunes
XQ1A pv g src IRFP4568PBF
XQ1B bp g src IRFP4568PBF
D1a src pv DBODY
D1b src bp DBODY
.model DBODY D(Is=1e-12 Rs=1m N=1.2 BV=150)

* Compuerta: driver referenciado al surtidor comun
Vg g1 src PULSE(12 0 1m 100n 100n 1 1)
Rg g1 g {rg}

* Snubber RC entre drenador de Q1A y surtidor comun
Rsn pv pvs 10
Csn pvs src {csn}

* Banco y TVS de banco
Cbank bp 0 {{Cbank}} IC=0
Dtvsb 0 bp DTVS

* TVS de entrada entre panel+ y panel-
Dtvs pneg pv2 DTVS
.model DTVS D(BV=122 IBV=1m RS=6.5 CJO=1n)

* Shunt + cable en el retorno
Vsh pneg pneg2 0
Rsh pneg2 pneg3 2m
Rcab pneg3 0 5m

.control
run
wrdata resultados/apertura_{name}.csv v(pv) v(bp) v(src) v(pv,pneg) i(Lcab)
.endc
.end
"""


def run(rg, csn, l=1e-6, csn_label=None):
    name = csn_label or f"Rg{rg}_C{csn}"
    cir = os.path.join(RES, f"apertura_{name}.cir")
    with open(cir, "w") as fh:
        fh.write(TEMPLATE.format(rg=rg, csn=csn, l=l, lib=LIB, name=name))
    log = os.path.join(RES, f"apertura_{name}.log")
    cp = subprocess.run(["ngspice", "-b", cir, "-o", log],
                        capture_output=True, text=True, timeout=120)
    if cp.returncode != 0:
        print(name, "FALLO", cp.stderr[-300:])
        return None
    d = np.loadtxt(os.path.join(RES, f"apertura_{name}.csv"))
    t = d[:, 0]
    vpv, vbp, vsrc, vpanel, il = d[:, 1], d[:, 3], d[:, 5], d[:, 7], d[:, 9]
    vds = vpv - vsrc
    # antes y despues de la apertura
    pre = t < 1e-3
    post = t >= 1e-3
    return {
        "caso": name, "Rg_ohm": rg, "Csn_nF": csn * 1e9,
        "I_antes_A": -il[pre][-1], "Vbp_antes_V": vbp[pre][-1],
        "Vds_max_V": vds[post].max(), "Vpanel_max_V": vpanel[post].max(),
        "Vbp_max_V": vbp[post].max(),
        "t_Vds_max_ms": t[post][np.argmax(vds[post])] * 1e3,
        "Vds_final_V": vds[-1],
    }


def main():
    rows = []
    for rg, csn, l, lab in ((10,10e-9,1e-6,None),(100,10e-9,1e-6,None),(100,10e-9,5e-6,"Rg100_C10n_L5u"),(100,22e-9,5e-6,"Rg100_C22n_L5u")):
            r = run(rg, csn, l, lab)
            if r:
                rows.append(r)
                print(f"{r['caso']:18s} I0={r['I_antes_A']:6.2f} A  "
                      f"Vds_max={r['Vds_max_V']:7.1f} V  "
                      f"Vpanel_max={r['Vpanel_max_V']:7.1f} V  "
                      f"t={r['t_Vds_max_ms']:7.3f} ms")
    out = os.path.join(RES, "apertura_resumen.csv")
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v)
                        for k, v in r.items()})
    print("Escrito", out)


if __name__ == "__main__":
    main()
