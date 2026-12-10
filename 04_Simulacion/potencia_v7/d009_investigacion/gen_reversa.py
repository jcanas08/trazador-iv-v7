#!/usr/bin/env python3
"""Bloqueo en apagado en ambos sentidos: banco cargado vs panel, panel invertido.

R1: banco +100 V, panel 0 V  -> el banco intenta alimentar el panel.
R2: panel -100 V, banco +100 V -> 200 V entre extremos del par (polaridad inversa).
R3: panel +100 V, banco 0 V -> el panel intenta cargar el banco.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
NET = HERE / "netlists"
RES = HERE / "resultados"

BASE = """* D009 bloqueo en apagado: {title}
.param Vp={vp} Vb={vb}
.options gmin=1e-12 reltol=1e-6 abstol=1e-12 vntol=1e-9 method=gear
.tran 5u 100m 0 5u UIC

* fuente de panel rigida con 3,3 Ohm (peor caso de inversa) + 1 mOhm de medida
Vp pvs 0 {{Vp}}
Rpv pvs pvt 3.3
Rm pvt pvn 1m
Cpvn pvn 0 100n
Lcab pvn pvp 1u

* banco
Cbank bp 0 6.6m IC={{Vb}}
Rbleed bp 0 25k

* Q1 back-to-back en panel+, apagado (Vgs=0)
S1a pvp src g1 src SW1
S1b bp src g1 src SW1
D1a src pvp DB
D1b src bp DB
Cgs1 g1 src 10.067n
Cgd1 g1 pvp 203p
Cgd1b g1 bp 203p
Cds1 pvp src 774p
Cds1b bp src 774p
Rgs1 g1 src 10k
* fuga equivalente de IDSS (peor caso caliente ~250 uA a 100 V): fija el reparto DC del nodo flotante
Rleak1 pvp src 1Meg
Rleak1b bp src 1Meg
Vg1 g1 src 0

.model SW1 SW(Ron=5.9m Roff=1G Vt=4 Vh=1)
.model DB  D(Is=1e-12 Rs=1m N=1.2 Cjo=100p)

.control
set wr_singlescale
set wr_vecnames
run
wrdata {out} v(bp) v(pvp) v(pvn) v(src) v(pvp,src) v(bp,src) v(pvt,pvn)
.endc
.end
"""

CASES = [
    ("R1", 0, 100, "banco +100 V, panel 0 V"),
    ("R2", -100, 100, "panel -100 V, banco +100 V"),
    ("R3", 100, 0, "panel +100 V, banco 0 V"),
]
for n, vp, vb, desc in CASES:
    (NET / f"reversa_{n}.cir").write_text(
        BASE.format(title=desc, vp=vp, vb=vb, out=str(RES / f"reversa_{n}.csv")))
print("escritos")
