#!/usr/bin/env python3
"""Genera los netlists de la investigacion D-009 (topologias de corte y descarga).

Cada caso es autocontenido: panel de un diodo (forma estable), banco de 6,6 mF con
ESR, shunt Kelvin de 2 mOhm en el retorno, MOSFET modelados como switch + diodo de
cuerpo + Cgs/Cgd/Cds del datasheet, y red de compuerta asimetrica real
(R_G_ON 10 Ohm con diodo, R_G_OFF 110 Ohm, pull-down 10 k).

Uso:  python3 gen_netlists.py
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
NET = HERE / "netlists"
RES = HERE / "resultados"
NET.mkdir(exist_ok=True)
RES.mkdir(exist_ok=True)

# --- Datasheet capacitances (Infineon Rev 2.1 / 2.2) -------------------------
# Ciss = Cgs + Cgd ; Coss = Cds + Cgd ; Crss = Cgd
DEFS = """
* --- modelos (nivel B: Ron, bloqueo, diodo de cuerpo y capacidades del datasheet) ---
.model SW1 SW(Ron={Ron1} Roff=1G Vt=4 Vh=1)
.model SW2 SW(Ron={Ron2} Roff=1G Vt=4 Vh=1)
.model DB  D(Is=1e-12 Rs=1m N=1.2 Cjo=100p)
.model DF  D(Is=1e-9  Rs=0.05 N=1.05 Cjo=10p)
"""


def head(title, tstop="1.2", tmax="20u", extra_ic=""):
    return f"""* {title}
.param Isc=10 Voc=100 N=1.3 Rs=0.2 Rp=100k Cbank=6.6m Rd=33
.param Vt=0.025852
.options gmin=1e-10 reltol=1e-5 abstol=1e-9 vntol=1e-6
.tran {tmax} {tstop} 0 {tmax} UIC
.ic V(pv0)=0 V(pvp)=0 V(bp)=0 V(src)=0 V(pvn)=0 {extra_ic}

* --- panel FV de un diodo (forma estable, sin underflow) ---
Bpanel pvn pvi I={{Isc - Isc*exp((min(V(pvi,pvn),Voc)-Voc)/(N*Vt)) - V(pvi,pvn)/Rp}}
Rspv pvi pv0 {{Rs}}
Cppv pv0 pvn 100n
Lcab pv0 pvp 1u
Rcab pvn sh1 5m

* --- shunt Kelvin 2 mOhm en el retorno del panel ---
Vsh sh1 sh2 0
Rsh sh2 0 2m
"""


def q1_block(src="src", a="pvp", b="bpi", ron="5.9m", ciss=10.27e-9, cgd=203e-12, cds=774e-12):
    """Par back-to-back con surtidores comunes en `src`, drenadores en a y b."""
    cgs = ciss - cgd
    return f"""
* --- Q1a/Q1b back-to-back, surtidores comunes en {src} ---
S1a {a} {src} g1 {src} SW1
S1b {b} {src} g1 {src} SW1
D1a {src} {a} DB
D1b {src} {b} DB
Vq1 {b} bp 0
Cgs1 g1 {src} {cgs:.6g}
Cgd1 g1 {a} {cgd:.6g}
Cgd1b g1 {b} {cgd:.6g}
Cds1 {a} {src} {cds:.6g}
Cds1b {b} {src} {cds:.6g}
Rgs1 g1 {src} 10k
Vg1 g1d {src} PULSE(0 12 1m 200n 200n 72m 1)
Rgoff1 g1d g1 110
Dgon1 g1d gm1 DF
Rgon1 gm1 g1 10
"""


def q2_block(ref="0", d="d2", ron="75m", ciss=2.076e-9, cgd=83e-12, cds=232e-12,
             t_on="74m", t_off="900m"):
    cgs = ciss - cgd
    return f"""
* --- Q2 de descarga, surtidor en {ref} ---
S2 {d} {ref} g2 {ref} SW2
D2 {ref} {d} DB
Cgs2 g2 {ref} {cgs:.6g}
Cgd2 g2 {d} {cgd:.6g}
Cds2 {d} {ref} {cds:.6g}
Rgs2 g2 {ref} 10k
Vg2 g2d {ref} PULSE(0 12 {t_on} 200n 200n {t_off} 1)
Rg2 g2d g2 10
"""


WR = """
.control
set wr_singlescale
set wr_vecnames
run
wrdata {out} v(bp) v(pvn) v(pvp) i(Vsh) i(Vq1) v(pvp,src) v(bpi,src) v(d2) v(g1,src) v(g2) v(bp,bi)
.endc
.end
"""


def write(name, body, out):
    txt = body + (DEFS if ".model SW1" not in body else "") + WR.format(out=out)
    (NET / name).write_text(txt)
    return NET / name


# =========================== A) original =====================================
# Q1 back-to-back en el retorno del banco (banco- -> Q1 -> shunt -> PGND);
# panel+ atado a banco+; Q2/RD de banco+ a PGND.
A = head("D009 A: original, Q1 en el retorno del banco, Q2/RD de banco+ a PGND") + """
* banco entre bp y bn; bn pasa por Q1 al shunt
Cbank bp bi {Cbank} IC=0
Resr bi bn 10m
Rbleed bp 0 25k
""" + q1_block(src="src", a="bn", b="sh1") + """
* Q2/RD desde banco+ (= panel+) a PGND
Rd bp d2 {Rd}
""" + q2_block(t_on="74m") + """
.save all
"""
A = A.replace("Vq1 bpi bp 0", "* sin amperimetro: Q1b va directo al shunt")
A = A.replace("Vq1 sh1 bp 0", "* sin amperimetro")
write("topo_A_original.cir", A, str(RES / "topo_A.csv"))

# =========================== B) variante B ==================================
# Q1 back-to-back en panel+ (panel+ -> Q1 -> banco+); banco- atado a PGND.
B = head("D009 B: Q1 en panel+, banco- a PGND, Q2/RD a traves del banco") + """
Cbank bp bi {Cbank} IC=0
Resr bi 0 10m
Rbleed bp 0 25k
""" + q1_block() + """
Rd bp d2 {Rd}
""" + q2_block(t_on="74m")
write("topo_B_varianteB.cir", B, str(RES / "topo_B.csv"))

# ====================== C1) Q1 panel+, Q2 en retorno, RD permanente ==========
# Q1 en panel+, Q2 low-side en el retorno del banco, RD de banco+ a PGND fija.
# C1: Q2 cerrado todo el tiempo (unica forma de que el barrido cierre).
C1 = head("D009 C1: Q1 panel+, Q2 en retorno del banco, RD banco+->PGND permanente, Q2 cerrado") + """
Cbank bp bi {Cbank} IC=0
Resr bi bn 10m
Rbleed bp 0 25k
""" + q1_block() + """
Rd bp 0 {Rd}
* Q2 en el retorno del banco, cerrado desde t=0
S2 bn 0 g2 0 SW2
D2 0 bn DB
Vg2 g2 0 12
""" + """
.save all
"""
# reemplazar el bloque q2 por el switch fijo
C1 = C1.replace(".model SW2 SW(Ron=75m", ".model SW2 SW(Ron=75m")
write("topo_C1_q2_cerrado.cir", C1, str(RES / "topo_C1.csv"))

# C2: Q2 abierto (estado normal de medida: el banco no tiene retorno)
C2 = head("D009 C2: Q1 panel+, Q2 en retorno ABIERTO, RD banco+->PGND permanente") + """
Cbank bp bi {Cbank} IC=0
Resr bi bn 10m
Rbleed bp 0 25k
""" + q1_block() + """
Rd bp 0 {Rd}
S2 bn 0 g2 0 SW2
D2 0 bn DB
Vg2 g2 0 0
.save all
"""
write("topo_C2_q2_abierto.cir", C2, str(RES / "topo_C2.csv"))

# ====================== D) Q1 retorno + Q3/RD en el banco ===================
# Q1 en el retorno del banco; Q3/RD conectados directamente a los bornes del banco
# (Q3 con surtidor en banco-), es decir, descarga local sin PGND.
D = head("D009 D: Q1 en el retorno + Q3/RD directamente en bornes del banco") + """
Cbank bp bi {Cbank} IC=0
Resr bi bn 10m
Rbleed bp 0 25k
""" + q1_block(src="src", a="bn", b="sh1") + """
* Q3 de descarga referenciado a banco- (driver flotante adicional)
Rd bp d3 {Rd}
S3 d3 bn g3 bn SW2
D3 bn d3 DB
Cgs3 g3 bn 2.076n
Cds3 d3 bn 232p
Rgs3 g3 bn 10k
Vg3 g3d bn PULSE(0 12 74m 200n 200n 900m 1)
Rg3 g3d g3 10
.save all
"""
write("topo_D_q1_retorno_q3_banco.cir", D, str(RES / "topo_D.csv"))

# ====================== F) Q1 en retorno del panel + Q3/RD banco ============
# Q1 en panel- (retorno del panel); banco- a PGND; Q3/RD en el banco.
F = head("D009 F: Q1 en el retorno del panel, banco- a PGND, Q3/RD en el banco") + """
Cbank bp bi {Cbank} IC=0
Resr bi 0 10m
Rbleed bp 0 25k
* panel+ atado al banco+ (Q1 no corta el lado alto)
Lcab pv0 bp 1u
""" + q1_block(src="src", a="pvn", b="sh1") + """
Rd bp d3 {Rd}
S3 d3 0 g3 0 SW2
D3 0 d3 DB
Vg3 g3d 0 PULSE(0 12 74m 200n 200n 900m 1)
Rg3 g3d g3 10
.save all
"""
write("topo_F_q1_retorno_panel.cir", F, str(RES / "topo_F.csv"))

print("netlists escritos en", NET)
