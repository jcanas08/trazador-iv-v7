#!/usr/bin/env python3
"""Genera los netlists de la investigacion D-009 (topologias de corte y descarga).

Cada caso es autocontenido: panel de un diodo (forma estable), banco de 6,6 mF con
ESR de 10 mOhm, shunt Kelvin de 2 mOhm en el retorno del panel (medido como
v(sh1)/2m para evitar ramas singulares de 0 V), MOSFET modelados como switch +
diodo de cuerpo + Cgs/Cgd/Cds del datasheet, y red de compuerta asimetrica real
(R_G_ON 10 Ohm con diodo, R_G_OFF 110 Ohm, pull-down 10 k).

Uso:  python3 gen_netlists.py
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
NET = HERE / "netlists"
RES = HERE / "resultados"
NET.mkdir(exist_ok=True)
RES.mkdir(exist_ok=True)

DEFS = """
* --- modelos (nivel B: Ron, bloqueo, diodo de cuerpo y capacidades del datasheet) ---
.model SW1 SW(Ron=5.9m Roff=1G Vt=4 Vh=1)
.model SW2 SW(Ron=75m  Roff=1G Vt=4 Vh=1)
.model DB  D(Is=1e-12 Rs=1m N=1.2 Cjo=100p)
.model DF  D(Is=1e-9  Rs=0.05 N=1.05 Cjo=10p)
"""


def head(title, tstop="1.2", tmax="20u", cab_b="sh1"):
    return f"""* {title}
.param Isc=10 Voc=100 N=1.3 Rs=0.2 Rp=100k Cbank=6.6m Rd=33
.param Vt=0.025852
.options gmin=1e-10 reltol=1e-4 abstol=1e-9 vntol=1e-6 method=gear
.tran {tmax} {tstop} 0 {tmax} UIC

* --- panel FV de un diodo (forma estable, sin underflow) ---
Bpanel pvn pvi I={{Isc - Isc*exp((min(V(pvi,pvn),Voc)-Voc)/(N*Vt)) - V(pvi,pvn)/Rp}}
Rspv pvi pv0 {{Rs}}
Cppv pv0 pvn 100n
Rcab pvn {cab_b} 5m

* --- shunt Kelvin 2 mOhm en el retorno del panel: I = v(sh1)/2m ---
Rsh sh1 0 2m
"""


def q1_block(a, b, src="src"):
    """Par back-to-back con surtidores comunes en `src`, drenadores en a y b."""
    return f"""
* --- Q1a/Q1b back-to-back, surtidores comunes en {src} ---
S1a {a} {src} g1 {src} SW1
S1b {b} {src} g1 {src} SW1
D1a {src} {a} DB
D1b {src} {b} DB
Cgs1 g1 {src} 10.067n
Cgd1 g1 {a} 203p
Cgd1b g1 {b} 203p
Cds1 {a} {src} 774p
Cds1b {b} {src} 774p
Rgs1 g1 {src} 10k
Vg1 g1d {src} PULSE(12 0 73m 200n 200n 10 20)
Rgoff1 g1d g1 110
Dgon1 g1d gm1 DF
Rgon1 gm1 g1 10
"""


def q2_block(d="d2", ref="0", t_on="74m", t_off="1.5"):
    return f"""
* --- Q2 de descarga, surtidor en {ref} ---
S2 {d} {ref} g2 {ref} SW2
D2 {ref} {d} DB
Cgs2 g2 {ref} 1.993n
Cgd2 g2 {d} 83p
Cds2 {d} {ref} 232p
Rgs2 g2 {ref} 10k
Vg2 g2d {ref} PULSE(0 12 {t_on} 200n 200n {t_off} 20)
Rg2 g2d g2 10
"""


def wr(out, signals):
    return f"""
.control
set wr_singlescale
set wr_vecnames
run
wrdata {out} {' '.join(signals)}
.endc
.end
"""


def write(name, body, out, signals):
    (NET / name).write_text(body + DEFS + wr(out, signals))
    return NET / name


# =========================== A) original =====================================
# Q1 back-to-back en el retorno del banco (banco- -> Q1 -> PGND);
# panel+ atado a banco+; Q2/RD de banco+ a PGND.
A = head("D009 A: original, Q1 en el retorno del banco, Q2/RD de banco+ a PGND")
A += "Lcab pv0 bp 1u\n"
A += """
* banco entre bp y bn; bn pasa por Q1 a PGND
Cbank bp bi {Cbank} IC=0
Resr bi bn 10m
Rbleed bp 0 25k
"""
A += q1_block(a="bn", b="0")
A += "Csn bn 0 10n\n"
A += "Rd bp d2 {Rd}\n" + q2_block(t_on="74m")
write("topo_A_original.cir", A, str(RES / "topo_A.csv"),
      ["v(bp)", "v(bn)", "v(pvn)", "v(sh1)", "v(bn,src)", "v(src)", "v(d2)", "v(g1,src)", "v(g2)", "v(bp,bi)"])

# =========================== B) variante B ==================================
B = head("D009 B: Q1 en panel+, banco- a PGND, Q2/RD a traves del banco")
B += "Lcab pv0 pvp 1u\n"
B += """
Cbank bp bi {Cbank} IC=0
Resr bi 0 10m
Rbleed bp 0 25k
Rbn bn 0 1G
"""
B += q1_block(a="pvp", b="bp")
B += "Csn pvp bp 10n\n"
B += "Rd bp d2 {Rd}\n" + q2_block(t_on="74m")
write("topo_B_varianteB.cir", B, str(RES / "topo_B.csv"),
      ["v(bp)", "v(bn)", "v(pvn)", "v(pvp)", "v(sh1)", "v(pvp,src)", "v(bp,src)", "v(d2)", "v(g1,src)", "v(g2)", "v(bp,bi)"])

# ====================== C1) Q1 panel+, Q2 en retorno, RD permanente =========
C1 = head("D009 C1: Q1 panel+, Q2 en retorno del banco cerrado, RD banco+->PGND fija", tstop="1.2", tmax="10u")
C1 += "Lcab pv0 pvp 1u\n"
C1 += """
Cbank bp bi {Cbank} IC=0
Resr bi bn 10m
Rbleed bp 0 25k
"""
C1 += q1_block(a="pvp", b="bp")
C1 += "Csn pvp bp 10n\n"
C1 += """
Rd bp 0 {Rd}
* Q2 en el retorno del banco, cerrado desde t=0
S2 bn 0 g2 0 SW2
D2 0 bn DB
Vg2 g2 0 12
"""
write("topo_C1_q2_cerrado.cir", C1, str(RES / "topo_C1.csv"),
      ["v(bp)", "v(bn)", "v(pvn)", "v(pvp)", "v(sh1)", "v(pvp,src)", "v(bp,src)", "v(g1,src)", "v(g2)", "v(bp,bi)"])

# C2: Q2 abierto (estado normal de medida: el banco no tiene retorno)
C2 = head("D009 C2: Q1 panel+, Q2 en retorno ABIERTO, RD banco+->PGND fija", tstop="1.2", tmax="10u")
C2 += "Lcab pv0 pvp 1u\n"
C2 += """
Cbank bp bi {Cbank} IC=0
Resr bi bn 10m
Rbleed bp 0 25k
"""
C2 += q1_block(a="pvp", b="bp")
C2 += "Csn pvp bp 10n\n"
C2 += """
Rd bp 0 {Rd}
S2 bn 0 g2 0 SW2
D2 0 bn DB
Vg2 g2 0 0
"""
write("topo_C2_q2_abierto.cir", C2, str(RES / "topo_C2.csv"),
      ["v(bp)", "v(bn)", "v(pvn)", "v(pvp)", "v(sh1)", "v(pvp,src)", "v(bp,src)", "v(g1,src)", "v(g2)", "v(bp,bi)"])

# ====================== D) Q1 retorno + Q3/RD en el banco ===================
D = head("D009 D: Q1 en el retorno del banco + Q3/RD directamente en bornes del banco")
D += "Lcab pv0 bp 1u\n"
D += """
Cbank bp bi {Cbank} IC=0
Resr bi bn 10m
Rbleed bp 0 25k
"""
D += q1_block(a="bn", b="0")
D += "Csn bn 0 10n\n"
D += """
* Q3 de descarga referenciado a banco- (driver flotante adicional)
Rd bp d3 {Rd}
S3 d3 bn g3 bn SW2
D3 bn d3 DB
Cgs3 g3 bn 1.993n
Cds3 d3 bn 232p
Rgs3 g3 bn 10k
Vg3 g3d bn PULSE(0 12 74m 200n 200n 10 20)
Rg3 g3d g3 10
"""
write("topo_D_q1_retorno_q3_banco.cir", D, str(RES / "topo_D.csv"),
      ["v(bp)", "v(bn)", "v(pvn)", "v(sh1)", "v(bn,src)", "v(src)", "v(d3)", "v(g1,src)", "v(g3)", "v(bp,bi)"])

# ====================== F) Q1 en retorno del panel + Q3/RD banco ============
F = head("D009 F: Q1 en el retorno del panel, banco- a PGND, Q3/RD en el banco", cab_b="pvt")
F += "Lcab pv0 bp 1u\n"
F += """
Cbank bp bi {Cbank} IC=0
Resr bi 0 10m
Rbleed bp 0 25k
"""
F += q1_block(a="pvt", b="sh1")
F += "Csn pvt bp 10n\n"
F += """
Rd bp d3 {Rd}
S3 d3 0 g3 0 SW2
D3 0 d3 DB
Vg3 g3d 0 PULSE(0 12 74m 200n 200n 10 20)
Rg3 g3d g3 10
"""
write("topo_F_q1_retorno_panel.cir", F, str(RES / "topo_F.csv"),
      ["v(bp)", "v(pvn)", "v(sh1)", "v(pvt,src)", "v(sh1,src)", "v(d3)", "v(g1,src)", "v(g3)", "v(bp,bi)"])

print("netlists escritos en", NET)
