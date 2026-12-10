import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

base = Path("/home/jc/Projects/Trazador/04_Simulacion/ltspice/V7_conmutacion/csv")
A = np.loadtxt(base/"caso_A.csv", delimiter=",", skiprows=1)
tA = A[:,0]*1e3
vbankA = A[:,1]-A[:,2]

cases = {}
for i in range(6):
    d = np.loadtxt(base/f"caso_{i}.csv", delimiter=",", skiprows=1)
    cases[i] = dict(t=d[:,0]*1e3, vbank=d[:,1], vpv=d[:,2], ipanel=d[:,6], ird=d[:,5])

B = cases[3]  # 10 A / 100 V
labels = {0:"5 A / 60 V",1:"5 A / 100 V",2:"10 A / 60 V",3:"10 A / 100 V",4:"15 A / 60 V",5:"15 A / 100 V"}

fig, ax = plt.subplots(2, 2, figsize=(13.5, 8.5))
fig.suptitle("Trazador I-V V7 - simulacion de carga/descarga y conmutacion", fontsize=13, fontweight="bold")

ax[0,0].plot(tA, vbankA, lw=2, color="#c0392b", label="A: Q1 en retorno + Q2/RD a PGND")
ax[0,0].plot(B["t"], B["vbank"], lw=2, color="#1f6f8b", label="B: Q1 en panel+ + Q2/RD en banco")
ax[0,0].axhline(5, ls="--", lw=1, color="#7f8c8d", label="umbral 5 V")
ax[0,0].axvspan(1, 70, color="#f1c40f", alpha=0.12)
ax[0,0].axvspan(80, 480, color="#e67e22", alpha=0.08)
ax[0,0].set_xlim(0, 600); ax[0,0].set_ylim(-5, 125)
ax[0,0].set_xlabel("tiempo (ms)"); ax[0,0].set_ylabel("Vbanco (V)")
ax[0,0].set_title("(a) 10 A / 100 V: la topologia A no descarga el banco", fontsize=10)
ax[0,0].legend(fontsize=7, loc="center right"); ax[0,0].grid(alpha=0.3)

for i in range(6):
    c = cases[i]
    ax[0,1].plot(c["t"], c["vbank"], lw=1.8, label=labels[i])
ax[0,1].axhline(5, ls="--", lw=1, color="#7f8c8d")
ax[0,1].axvspan(1, 150, color="#f1c40f", alpha=0.10)
ax[0,1].axvspan(160, 560, color="#e67e22", alpha=0.08)
ax[0,1].set_xlim(0, 700); ax[0,1].set_ylim(-5, 110)
ax[0,1].set_xlabel("tiempo (ms)"); ax[0,1].set_ylabel("Vbanco (V)")
ax[0,1].set_title("(b) Barrido de paneles: 5/10/15 A y 60/100 V", fontsize=10)
ax[0,1].legend(fontsize=7, ncol=2); ax[0,1].grid(alpha=0.3)

ax[1,0].plot(B["t"], -B["ipanel"], lw=1.8, color="#16a085", label="|Ipanel| (A)")
ax[1,0].plot(B["t"], B["ird"], lw=1.8, color="#8e44ad", label="IRD (A)")
ax[1,0].axvspan(1, 150, color="#f1c40f", alpha=0.10)
ax[1,0].axvspan(160, 560, color="#e67e22", alpha=0.08)
ax[1,0].set_xlim(0, 700); ax[1,0].set_ylim(0, 11)
ax[1,0].set_xlabel("tiempo (ms)"); ax[1,0].set_ylabel("corriente (A)")
ax[1,0].set_title("(c) Corriente del panel y de descarga (B, 10 A / 100 V)", fontsize=10)
ax[1,0].legend(fontsize=8); ax[1,0].grid(alpha=0.3)

vals = [vbankA[-1], B["vbank"][-1]]
ax[1,1].bar(["A\n(Q1 retorno,\nQ2 a PGND)", "B\n(Q1 panel+,\nQ2 en banco)"], vals, color=["#c0392b","#1f6f8b"])
ax[1,1].axhline(5, ls="--", lw=1, color="#7f8c8d", label="umbral 5 V")
ax[1,1].set_yscale("log")
ax[1,1].set_ylim(0.05, 200)
ax[1,1].set_ylabel("Vbanco al final (V, log)")
ax[1,1].set_title("(d) Vbanco a 500 ms: A deja el banco cargado; B lo descarga", fontsize=10)
for i,v in enumerate(vals):
    ax[1,1].text(i, v*1.15, f"{v:.1f} V", ha="center", fontsize=9, fontweight="bold")
ax[1,1].legend(fontsize=8); ax[1,1].grid(alpha=0.3, axis="y")

fig.tight_layout()
out = "/home/jc/Projects/Trazador/04_Simulacion/ltspice/V7_conmutacion/V7_conmutacion_resultados.png"
fig.savefig(out, dpi=160, bbox_inches="tight")
print(out)
print("A final:", vbankA[-1], "B final:", B["vbank"][-1])
