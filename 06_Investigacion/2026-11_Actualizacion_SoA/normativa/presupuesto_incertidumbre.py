#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
presupuesto_incertidumbre.py
Presupuesto de incertidumbre (GUM, JCGM 100:2008) para el Trazador I-V V7-A
(0-100 V / 0-30 A, banco capacitivo 6900 uF, INA228, NTC, irradiancia).

Calcula:
  1) Dimensionamiento del banco capacitivo (t, E, dV/dt, frecuencia de muestreo).
  2) Presupuesto de incertidumbre de Pmax corregido a STC, dos escenarios:
     A) tal como se especifica (G +-2 %, traslado 1,5 %)
     B) G calibrada (+-1 %), traslado 1,0 %
Salida: incertidumbre.txt (y tabla por consola).
"""
import math

# ---------------------------------------------------------------- 1. BANCO
C = 6900e-6      # F  (2200 + 4700 uF)
VOC = 100.0      # V
ISC = 30.0       # A
E = 0.5 * C * VOC**2
t_lower = C * VOC / ISC                 # t = C*Voc/Isc (corriente constante)
t_caceres = C * VOC / (0.55 * ISC)      # C = 0.55*t*Isc/Voc  (Caceres 2020, ec. 1)
dvdt = ISC / C
f200 = 200 / t_lower

# caso del informe: 74 V / 13 A con 6800 uF
C2, V2, I2 = 6800e-6, 74.0, 13.0
t2 = C2 * V2 / I2
t2c = C2 * V2 / (0.55 * I2)

# sesgo del metodo Rs = -dV/dI en Voc (modulo de Ns celulas)
k, q = 1.380649e-23, 1.602176634e-19
T = 298.15
Ns, n, Isc_mod = 60, 1.2, 8.82
rd_mod = Ns * n * k * T / q / Isc_mod
Ns_str, Isc_str = 180, 30.0
rd_str = Ns_str * n * k * T / q / Isc_str

# ---------------------------------------------------------------- 2. GUM
def rect(half):
    """Límite +-half (sin nivel de confianza) -> incertidumbre típica rectangular."""
    return half / math.sqrt(3.0)

def budget(G_half, dT_half, u_trans, label):
    # corriente (a Impp = 25 A, shunt 1 mOhm)
    Impp, Rsh = 25.0, 1e-3
    u_I = {
        "Shunt: tolerancia 0,5 %": rect(0.5),
        "Shunt: tempco 50 ppm/K x 20 K": rect(0.10),
        "INA228: ganancia 0,05 %": rect(0.05),
        "INA228: offset 1 uV (1 mA / 25 A)": 100*1e-6/Rsh/Impp,
        "Cuantizacion 20 bit (0,3125 uV)": 100*(327.68e-3/2**20)/Rsh/Impp,
    }
    u_V = {
        "Divisor: tolerancia 0,1 %": rect(0.1),
        "INA228: ganancia tension 0,05 %": rect(0.05),
        "Cuantizacion tension (85 V / 2^20)": 100*(85.0/2**20)/80.0,
    }
    uI = math.sqrt(sum(v*v for v in u_I.values()))
    uV = math.sqrt(sum(v*v for v in u_V.values()))
    uP_elec = math.hypot(uI, uV)
    # sensibilidad termica: gamma = -0.35 %/C
    u_T = abs(-0.35) * rect(dT_half)
    u_G = rect(G_half)          # Pmax ~ G  -> sensibilidad 1
    u_rep = 0.15                # tipo A (3 barridos, s/sqrt(n))
    u_mpp = rect(0.3)           # interpolacion parabolica del MPP
    comps = {
        "Corriente (shunt+INA228)": uP_elec,
        "Tension (divisor+INA228)": uV,
        "Temperatura NTC (gamma 0,35 %/C)": u_T,
        "Irradiancia": u_G,
        "Traslado IEC 60891 (modelo)": u_trans,
        "Repetibilidad (tipo A)": u_rep,
        "Interpolacion del MPP": u_mpp,
    }
    uc = math.sqrt(sum(v*v for v in comps.values()))
    U = 2*uc
    lines = [f"\n--- {label} ---",
             f"{'Fuente':42s}{'u (%)':>9s}{'varianza (%)':>14s}{'peso':>8s}"]
    tot = sum(v*v for v in comps.values())
    for kk, v in sorted(comps.items(), key=lambda x: -x[1]):
        lines.append(f"{kk:42s}{v:9.3f}{v*v:14.3f}{100*v*v/tot:7.1f}%")
    lines.append(f"{'COMBINADA uc':42s}{uc:9.3f}{tot:14.3f}{100:7.1f}%")
    lines.append(f"{'EXPANDIDA U (k=2, 95 %)':42s}{U:9.3f}")
    return "\n".join(lines), uc, U, comps

out = []
out.append("PRESUPUESTO DE INCERTIDUMBRE - TRAZADOR I-V V7-A (UAM Manizales)")
out.append("="*72)
out.append("1. DIMENSIONAMIENTO DEL BANCO CAPACITIVO")
out.append(f"  C = {C*1e6:.0f} uF, Voc = {VOC:.0f} V, Isc = {ISC:.0f} A")
out.append(f"  t = C*Voc/Isc (corriente constante)      = {t_lower*1e3:.1f} ms")
out.append(f"  t = C*Voc/(0,55*Isc) (Caceres 2020)      = {t_caceres*1e3:.1f} ms")
out.append(f"  Energia almacenada E = 1/2 C V^2          = {E:.2f} J")
out.append(f"  dV/dt = Isc/C                             = {dvdt:.0f} V/s")
out.append(f"  Para 200 puntos en {t_lower*1e3:.1f} ms se requieren {f200:.0f} muestras/s")
out.append(f"  Caso 6800 uF / 74 V / 13 A: t = {t2*1e3:.1f} ms (Caceres: {t2c*1e3:.1f} ms)")
out.append("")
out.append("2. SESGO DEL METODO Rs ~ -dV/dI EN Voc")
out.append(f"  Modulo 60 celulas, n=1,2, Isc=8,82 A: rd = Ns*n*kT/q/Isc = {rd_mod*1e3:.0f} mOhm")
out.append(f"  String 180 celulas, Isc=30 A:          rd = {rd_str*1e3:.0f} mOhm")
out.append("  => Rs calculada por esa pendiente sobreestima Rs en ese valor.")

bA, ucA, UA, cA = budget(2.0, 1.0, 1.5, "ESCENARIO A: tal como se especifica (G +-2 %, traslado 1,5 %)")
bB, ucB, UB, cB = budget(1.0, 0.5, 1.0, "ESCENARIO B: G calibrada (+-1 %), traslado 1,0 %")
out.append(bA); out.append(bB)
out.append("")
out.append("3. VEREDICTO")
out.append(f"  A: U = {UA:.2f} %  -> NO cumple el objetivo < 3 % en Pmax.")
out.append(f"  B: U = {UB:.2f} %  -> cumple < 3 % solo con G calibrada y traslado <= 1 %.")
dom = max(cA.items(), key=lambda x: x[1])
out.append(f"  Contribucion dominante (A): {dom[0]} = {dom[1]:.2f} %")
txt = "\n".join(out)
print(txt)
open("incertidumbre.txt", "w", encoding="utf-8").write(txt + "\n")
