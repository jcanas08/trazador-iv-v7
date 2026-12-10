#!/usr/bin/env python3
"""Figuras de la verificacion de potencia V7."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "resultados")
FIG = os.path.join(BASE, "figuras")
os.makedirs(FIG, exist_ok=True)

CASES = ["5A_60V", "5A_100V", "10A_60V", "10A_100V",
         "15A_60V", "15A_100V", "22V7_8A8", "40V_30A"]

# 1. Secuencia completa
fig, ax = plt.subplots(figsize=(7.4, 4.4))
for name in CASES:
    d = np.loadtxt(os.path.join(RES, f"seq_{name}.csv"))
    t, v = d[:, 0] * 1e3, d[:, 1]
    ax.plot(t, v, lw=1.3, label=name)
ax.axhline(5, color="0.5", ls="--", lw=0.8)
ax.axvline(1000, color="tab:red", ls=":", lw=0.8)
ax.set_xlabel("t (ms)")
ax.set_ylabel("Vbanco (V)")
ax.set_title("Secuencia completa: carga, apertura y descarga (RD = 33 ohm)")
ax.set_xlim(0, 1100)
ax.set_ylim(0, 105)
ax.grid(alpha=0.3)
ax.legend(fontsize=7, ncol=2)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "secuencia_envelope.png"), dpi=180)
plt.close(fig)

# 2. Descarga logaritmica: 100 V y 60 V
fig, ax = plt.subplots(figsize=(7.0, 4.0))
for name, v0 in (("10A_100V", 100.0), ("10A_60V", 60.0)):
    d = np.loadtxt(os.path.join(RES, f"seq_{name}.csv"))
    t, v = d[:, 0], d[:, 1]
    # buscar el inicio de la descarga: primer punto con V cerca de v0 y luego cae
    idx = np.where((v > 0.9 * v0))[0]
    t0 = t[idx[-1]]
    m = t >= t0
    td = (t[m] - t0) * 1e3
    vd = v[m]
    ax.semilogy(td, vd, lw=1.4, label=f"ngspice {v0:.0f} V")
    tau = (33.0 + 0.075) * 6.6e-3
    ax.semilogy(td, v0 * np.exp(-td / 1e3 / tau), "--", lw=1.0,
                label=f"exponencial tau={tau*1e3:.1f} ms")
ax.axhline(5, color="0.5", ls="--", lw=0.8)
ax.set_xlabel("t desde el cierre de Q2 (ms)")
ax.set_ylabel("Vbanco (V)")
ax.set_title("Descarga del banco por RD = 33 ohm")
ax.set_xlim(0, 900)
ax.set_ylim(1, 110)
ax.grid(alpha=0.3, which="both")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "descarga_exponencial.png"), dpi=180)
plt.close(fig)

# 3. Apertura con corriente: Vds para Rg=10 y 100
fig, ax = plt.subplots(figsize=(7.2, 4.0))
for name, lab in (("Rg10_C1e-08", "Rg = 10 ohm, L = 1 uH"),
                  ("Rg100_C1e-08", "Rg = 100 ohm, L = 1 uH")):
    d = np.loadtxt(os.path.join(RES, f"apertura_{name}.csv"))
    t = (d[:, 0] - 1e-3) * 1e6
    vds = d[:, 1] - d[:, 5]
    m = (t > -2) & (t < 20)
    ax.plot(t[m], vds[m], lw=1.5, label=lab)
ax.axhline(150, color="tab:red", ls="--", lw=0.8, label="Vds max IRFP4568")
ax.set_xlabel("t desde la apertura (us)")
ax.set_ylabel("Vds de Q1A (V)")
ax.set_title("Apertura de Q1 con 30 A: efecto de Rg y del cable")
ax.set_xlim(-2, 20)
ax.grid(alpha=0.3)
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "apertura_Q1.png"), dpi=180)
plt.close(fig)
print("Figuras escritas en", FIG)
