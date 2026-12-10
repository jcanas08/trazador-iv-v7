#!/usr/bin/env python3
"""Figuras del informe P1d (errata 3, termica, surge, cadena, GUM).

Lee resultados/*.json y escribe figuras/p1d_*.png. Sin emojis.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "resultados")
FIG = os.path.join(BASE, "figuras")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, name), dpi=180)
    plt.close(fig)
    print("figura:", name)


# 1. E3a snubber
e3 = json.load(open(os.path.join(RES, "errata3_resumen.json")))
snub = e3["E3a_snubber"]
fig, ax = plt.subplots(figsize=(7.2, 4.0))
labels = {"snub_Q1A_1uH": "Q1A, L=1 uH", "snub_SRCGND_1uH": "SRC-GND, L=1 uH",
          "snub_Q1A_5uH": "Q1A, L=5 uH", "snub_SRCGND_5uH": "SRC-GND, L=5 uH"}
x = [labels[s["caso"]] for s in snub]
y = [s["Vds_max_Q1A_V"] for s in snub]
ax.bar(x, y, color=["tab:green", "tab:olive", "tab:red", "tab:red"])
ax.axhline(150, color="tab:red", ls="--", lw=1, label="Vds max IRFP4568 (150 V)")
for xi, yi in zip(x, y):
    ax.text(xi, yi + 2.5, f"{yi:.1f} V", ha="center", fontsize=8)
ax.set_ylabel("Vds max Q1A (V)")
ax.set_ylim(0, 168)
ax.set_title("E3a: apertura 30 A, Rg=100 ohm — snubber en Q1A vs SRC-GND")
ax.legend(fontsize=8, loc="upper left")
save(fig, "p1d_snubber.png")

# 2. E3b reversa
rev = e3["E3b_reversa"]
fig, ax = plt.subplots(figsize=(7.2, 4.0))
casos = [r["caso"].replace("_banco_cargado", "").replace("_", " ") for r in rev]
xa = np.arange(len(casos))
va = [abs(r["Vds_Q1A_V"]) for r in rev]
vb = [abs(r["Vds_Q1B_V"]) for r in rev]
w = 0.36
ax.bar(xa - w / 2, va, w, label="|Vds| Q1A")
ax.bar(xa + w / 2, vb, w, label="|Vds| Q1B")
ax.axhline(150, color="tab:red", ls="--", lw=1, label="150 V (prototipo)")
ax.axhline(200, color="tab:red", ls=":", lw=1, label="200 V (V7-B)")
ax.set_xticks(xa, ["R1\nbanco 100 V", "R2\ninversa + banco", "R3\npanel 100 V"])
ax.set_ylabel("|Vds| (V)")
ax.set_ylim(0, 215)
ax.set_title("E3b: bloqueo en apagado — un FET ve la diferencia completa")
ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1.0))
save(fig, "p1d_reversa.png")

# 3. Termica
ter = json.load(open(os.path.join(RES, "termica_resumen.json")))
filas = ter["Q1"]
fig, ax = plt.subplots(figsize=(7.2, 4.0))
nombres = ["Canonico\n7,97 W", "Prototipo hot\n11,1 W", "V7-B hot\n11,9 W"]
tj = [f["Tj_C"] for f in filas]
ax.bar(nombres, tj, color=["tab:blue", "tab:orange", "tab:orange"])
ax.axhline(140, color="tab:red", ls="--", lw=1, label="criterio 140 C")
for n, v in zip(nombres, tj):
    ax.text(n, v + 1.5, f"{v:.1f} C", ha="center", fontsize=8)
ax.set_ylabel("Tj a Tamb=50 C (C)")
ax.set_ylim(0, 152)
ax.set_title("Termica Q1: disipador compartido 2 K/W, peor caso continuo 30 A")
ax.legend(fontsize=8, loc="lower left")
save(fig, "p1d_termica.png")

# 4. Cadena: headroom + OCP (unidades separadas por panel)
cad = json.load(open(os.path.join(RES, "cadena_resumen.json")))
fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(10.5, 3.8))
m2 = cad["M2_headroom"]
a1.bar(["ADC a 100 V", "FSR ADC"], [m2["V_en_ADC_a_100V_V"], 1.2])
a1.set_ylabel("Tension (V)")
a1.set_title("En el ADC")
a1.text(0, m2["V_en_ADC_a_100V_V"] + 0.03, f"{m2['V_en_ADC_a_100V_V']:.2f} V",
        ha="center", fontsize=8)
a2.bar(["OV", "AMC satura"], [100.0, m2["Vpanel_satura_AMC_V"]])
a2.set_ylabel("Tension de panel (V)")
a2.set_title("En el panel")
a2.set_ylim(0, 125)
a2.text(1, m2["Vpanel_satura_AMC_V"] + 3, f"{m2['Vpanel_satura_AMC_V']:.1f} V",
        ha="center", fontsize=8)
m3 = cad["M3_OCP"]
a3.axvspan(m3["banda_trip_A"][0], m3["banda_trip_A"][1], color="tab:orange",
           alpha=0.5, label="banda trip")
a3.axvline(30, color="tab:blue", ls="--", label="Isc max 30 A")
a3.axvline(m3["I_trip_A"], color="k", label=f"trip {m3['I_trip_A']} A")
a3.set_xlim(28, 36)
a3.set_xlabel("Corriente (A)")
a3.set_yticks([])
a3.set_ylabel("ventana de disparo")
a3.set_title("OCP: umbral y banda")
a3.legend(fontsize=7)
fig.suptitle("Cadena de medida: headroom y OCP")
save(fig, "p1d_cadena.png")

# 5. GUM (desde gum_resultado.json)
gum = json.load(open(os.path.join(RES, "gum_resultado.json")))
ent = gum["entradas"]
u2 = [e["u_pct"] ** 2 for e in ent]
tot = sum(u2)
nombres_g = [e["nombre"].split(" (")[0] for e in ent]
pesos = [100 * x / tot for x in u2]
fig, ax = plt.subplots(figsize=(7.4, 4.2))
orden = np.argsort(pesos)[::-1]
ax.barh([nombres_g[i] for i in orden], [pesos[i] for i in orden])
ax.set_xlabel("aporte a la varianza (%)")
ax.set_xlim(0, max(pesos) * 1.35)
ax.set_title(f"GUM con UT381PV: U(k=2) = {gum['U_k2_pct']:.2f} %\n"
             "caracterizacion, no exactitud", fontsize=10)
for i in orden:
    if pesos[i] > 1:
        ax.text(pesos[i] + 0.8, list(orden).index(i), f"{pesos[i]:.1f} %",
                va="center", fontsize=8)
save(fig, "p1d_gum.png")

# 6. Surge/inrush
sur = json.load(open(os.path.join(RES, "surge_resumen.json")))
fig, (b1, b2) = plt.subplots(1, 2, figsize=(7.4, 3.8))
s1 = sur["S1_inrush"]
cas = [s["caso"].replace("inrush_", "").replace("_", " ") for s in s1]
isc_map = {"40V 30A": 30.0, "100V 5A": 5.0, "100V 15A": 15.0}
esper = [isc_map[c] for c in cas]
med = [s["I_pico_A"] for s in s1]
xb = np.arange(len(cas))
b1.bar(xb - 0.2, esper, 0.4, label="Isc (esperado)")
b1.bar(xb + 0.2, med, 0.4, label="I pico sim.")
b1.set_xticks(xb, cas)
b1.set_ylabel("I (A)")
b1.set_title("Inrush: pico limitado por el panel")
b1.legend(fontsize=8)
dv = [s["dVdt_max_V_s"] / 1000 for s in s1]
dv_esp = [e / 6.6e-3 / 1000 for e in esper]
b2.bar(xb - 0.2, dv_esp, 0.4, label="Isc/C (exacto)")
b2.bar(xb + 0.2, dv, 0.4, label="dV/dt sim.")
b2.set_xticks(xb, cas)
b2.set_ylabel("kV/s")
b2.set_title("Inrush: dV/dt inicial")
b2.legend(fontsize=8)
fig.suptitle("Conexion a banco descargado 6,6 mF (simulacion ngspice)")
fig.text(0.5, 0.005, "E_banco: 5,3 J a 40 V y 33 J a 100 V; TVS SMCJ110A 1500 W",
         ha="center", fontsize=8)
save(fig, "p1d_surge.png")
print("listo")
