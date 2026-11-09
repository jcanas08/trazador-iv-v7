import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

tareas = [
    ("Cierre de arquitectura (sensor, MCU)", 1, 2, "#2f6f9f"),
    ("Esquemático V7 en KiCad", 2, 4, "#2f6f9f"),
    ("Layout PCB 4 capas y DRC", 4, 6, "#2f6f9f"),
    ("Simulación del banco conmutado", 3, 5, "#7fa9c9"),
    ("Fabricación y compra de componentes", 6, 7, "#c98b2f"),
    ("Ensamble y puesta en marcha", 7, 9, "#c98b2f"),
    ("Calibración y validación", 9, 11, "#4f8f5f"),
    ("Documentación y cierre", 11, 12, "#4f8f5f"),
]
hitos = [(2, "H1 Arquitectura"), (4, "H2 Esquemático"), (6, "H3 Layout"),
         (9, "H4 Prototipo"), (12, "H5 Validación")]

fig, ax = plt.subplots(figsize=(7.2, 3.3), dpi=200)
for i, (nombre, ini, fin, color) in enumerate(tareas):
    ax.barh(i, fin - ini, left=ini, height=0.55, color=color,
            edgecolor="white", linewidth=0.6)
ax.set_yticks(range(len(tareas)))
ax.set_yticklabels([t[0] for t in tareas], fontsize=8)
ax.invert_yaxis()
ax.set_xlim(0.5, 12.6)
ax.set_xticks(range(1, 13))
ax.set_xticklabels([f"S{i}" for i in range(1, 13)], fontsize=8)
ax.set_xlabel("Semana", fontsize=8)
ax.grid(axis="x", linestyle=":", color="#b0b0b0", linewidth=0.6)
ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
for x, txt in hitos:
    ax.plot([x], [-0.9], marker="D", color="#b03a2e", markersize=5, clip_on=False)
    ax.annotate(txt, (x, -0.9), xytext=(x, -1.55), fontsize=6.5,
                ha="center", color="#7b241c")
ax.set_ylim(len(tareas) - 0.4, -1.9)
plt.tight_layout()
plt.savefig("/home/jc/Projects/Trazador/08_Informes/2026-11_Informe_V6_V7/figuras/fig_gantt.pdf", bbox_inches="tight")
plt.savefig("/home/jc/Projects/Trazador/08_Informes/2026-11_Informe_V6_V7/figuras/fig_gantt.png", bbox_inches="tight")
print("ok")
