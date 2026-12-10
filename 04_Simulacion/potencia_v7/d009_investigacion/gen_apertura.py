#!/usr/bin/env python3
"""Apertura de Q1 con 30 A: pico de Vds segun el snubber y R_G_OFF.

Panel 30 A / 40 V, banco a 4,5 V (se estaba cargando), cable de 1 uH o 5 uH.
Q1 = 2x IRFP4568 modelados con Ciss 10,47 nF / Coss 977 pF / Crss 203 pF del
datasheet. R_G_OFF = 110 Ohm (2x220 en paralelo). Snubber 10 Ohm + 10 nF en
cuatro posiciones distintas, o ausente.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
NET = HERE / "netlists"
RES = HERE / "resultados"
NET.mkdir(exist_ok=True)
RES.mkdir(exist_ok=True)

BASE = """* D009 apertura de Q1: {title}
.param Isc=30 Voc=40 N=1.3 Rs=0.05 Rp=1k Cbank=6.6m Lcab={lcab}
.param Vt=0.025852
.options gmin=1e-10 reltol=1e-5 abstol=1e-9 vntol=1e-6 method=gear
.tran 2n 130u 0 2n UIC

Bpanel pvn pvi I={{Isc - Isc*exp((min(V(pvi,pvn),Voc)-Voc)/(N*Vt)) - V(pvi,pvn)/Rp}}
Rspv pvi pv0 {{Rs}}
Cppv pv0 pvn 100n
Lcab pv0 pvp {{Lcab}}
Rcab pvn sh1 5m
Rsh sh1 0 2m

* banco a 4,5 V al momento de abrir
Cbank bp bi {{Cbank}} IC=4.5
Resr bi 0 10m

* Q1 back-to-back en panel+, surtidores comunes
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
Vg1 g1d src PULSE(12 0 100u 100n 100n 10 20)
Rgoff1 g1d g1 110
Dgon1 g1d gm1 DF
Rgon1 gm1 g1 10

* TVS de entrada SMCJ110A (BV 122 V, RS 6,5 Ohm){tvs}

.model SW1 SW(Ron=5.9m Roff=1G Vt=4 Vh=1)
.model DB  D(Is=1e-12 Rs=1m N=1.2 Cjo=100p)
.model DF  D(Is=1e-9  Rs=0.05 N=1.05 Cjo=10p)
{snubber}

.control
set wr_singlescale
set wr_vecnames
run
wrdata {out} v(pvp) v(src) v(bp) v(pvp,src) v(bp,src) v(pvp,pvn) v(sh1) v(g1,src)
.endc
.end
"""

# (nombre, L, snubber netlist, descripcion)
CASES = [
    ("O1", "1u", "* sin snubber", "sin snubber, L=1uH"),
    ("O2", "1u", "Rsn pvp sn 10\nCsn sn src 10n", "10R+10nF en Q1A (pvp-src), L=1uH"),
    ("O3", "1u", "Rsn src sn 10\nCsn sn 0 10n", "10R+10nF de src a PGND (como la simulacion historica), L=1uH"),
    ("O4", "1u", "Rsn pvp sn 10\nCsn sn bp 10n", "10R+10nF en el par (pvp-bp), L=1uH"),
    ("O5", "5u", "Rsn pvp sn 10\nCsn sn src 10n", "10R+10nF en Q1A (pvp-src), L=5uH"),
    ("O6", "5u", "* sin snubber", "sin snubber, L=5uH"),
    ("O7", "1u", "Rsn pvp sn 10\nCsn sn src 10n", "10R+10nF en Q1A, SIN TVS, L=1uH"),
]

for name, lcab, snub, desc in CASES:
    tvs = "\n.model DTVS D(BV=122 IBV=1m RS=6.5 Cjo=1n)\nDtvs pvp pvn DTVS" if name != "O7" else "\n* sin TVS"
    txt = BASE.format(title=desc, lcab=lcab, snubber=snub, tvs=tvs,
                      out=str(RES / f"apertura_{name}.csv"))
    (NET / f"apertura_{name}.cir").write_text(txt)
print("netlists de apertura escritos")
