#!/usr/bin/env python3
"""Calculo exacto del barrido capacitivo y de la descarga del banco V7.

Modelo de un diodo con Rs y Rp, integracion de dV/dt = I(V)/C.
No usa la regla aproximada t = C*Voc/(0.55*Isc); la reporta solo para comparar.
Salidas: resultados/envelope.csv, resultados/descarga_RD.csv, figuras/*.png
"""
import csv
import math
import os

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

C_BANK = 6.6e-3          # F, 3 x 2200 uF
FS_ADC = 64000.0         # muestras/s, ADS131M04 a 8,192 MHz (OSR 64)
VT = 0.02585             # V, kT/q a 27 C
N_IDEAL = 1.3
RP_FACTOR = 1000.0       # Rp = RP_FACTOR * Voc/Isc
RS_FACTOR = 0.05         # Rs = RS_FACTOR * Voc/Isc

OUT = os.path.join(os.path.dirname(__file__), "resultados")
FIG = os.path.join(os.path.dirname(__file__), "figuras")
os.makedirs(OUT, exist_ok=True)
os.makedirs(FIG, exist_ok=True)

CASES = [
    ("5A_60V", 5.0, 60.0),
    ("5A_100V", 5.0, 100.0),
    ("10A_60V", 10.0, 60.0),
    ("10A_100V", 10.0, 100.0),
    ("15A_60V", 15.0, 60.0),
    ("15A_100V", 15.0, 100.0),
    ("22V7_8A8", 8.8, 22.7),
    ("40V_30A", 30.0, 40.0),
]


def panel_current(v, isc, voc, rs, rp):
    """Corriente del panel (A) para tension v, modelo de un diodo estable.

    I = Isc - Isc*exp((V + I*Rs - Voc)/(N*Vt)) - (V + I*Rs)/Rp
    Se resuelve implicitamente por brentq. La forma exponencial usa
    (V - Voc) <= 0 para no desbordar con Voc=100 V.
    """
    if v <= 0:
        return isc
    nvt = N_IDEAL * VT

    def f(i):
        vj = v + i * rs
        return i - isc + isc * math.exp((vj - voc) / nvt) + vj / rp

    # En v=Voc la corriente es negativa (diodo); el limite superior Isc
    # siempre da f>0 si v<Voc. Para v>=Voc devolvemos 0.
    if v >= voc:
        return 0.0
    return brentq(f, -isc, isc, xtol=1e-12, rtol=1e-14)


def sweep_time(isc, voc, frac=0.95, tmax=2.0):
    """Tiempo hasta frac*Voc integrando dV/dt = I(V)/C."""
    rs = RS_FACTOR * voc / isc
    rp = RP_FACTOR * voc / isc
    vtarget = frac * voc

    def rhs(_t, y):
        return [panel_current(float(y[0]), isc, voc, rs, rp) / C_BANK]

    def event(_t, y):
        return y[0] - vtarget
    event.terminal = True
    event.direction = 1

    sol = solve_ivp(rhs, (0.0, tmax), [0.0], method="LSODA",
                    rtol=1e-9, atol=1e-10, events=event,
                    dense_output=True, max_step=1e-4)
    if sol.t_events[0].size == 0:
        return float("nan"), sol
    return float(sol.t_events[0][0]), sol


def main():
    rows = []
    curves = {}
    for name, isc, voc in CASES:
        t95, sol = sweep_time(isc, voc, 0.95)
        t99, _ = sweep_time(isc, voc, 0.99)
        t999, _ = sweep_time(isc, voc, 0.999)
        t_rule = C_BANK * voc / (0.55 * isc)
        t_is = C_BANK * voc / isc
        # Puntos a 64 kSPS en la ventana 0-95 % Voc
        npts = t95 * FS_ADC
        # Energia almacenada al llegar a Voc
        e_voc = 0.5 * C_BANK * voc ** 2
        # Tension alcanzada a 45 ms
        if t95 > 0.045:
            v45 = float(sol.sol(0.045)[0])
        else:
            v45 = voc * 0.95
        rows.append({
            "caso": name, "Isc_A": isc, "Voc_V": voc,
            "Rs_ohm": RS_FACTOR * voc / isc, "Rp_ohm": RP_FACTOR * voc / isc,
            "t95_ms": t95 * 1e3, "t99_ms": t99 * 1e3, "t999_ms": t999 * 1e3,
            "t_regla_055_ms": t_rule * 1e3, "t_CVoc_Isc_ms": t_is * 1e3,
            "puntos_64kSPS": npts, "E_Voc_J": e_voc,
            "V_a_45ms_V": v45, "V_a_45ms_pct": 100 * v45 / voc,
        })
        # Curva normalizada para figura (0-99 %)
        tt = np.linspace(0, t99, 400)
        vv = sol.sol(tt)[0] if t99 <= sol.t.max() else np.interp(tt, sol.t, sol.y[0])
        curves[name] = (tt * 1e3, np.array(vv) / voc)

    with open(os.path.join(OUT, "envelope.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v)
                        for k, v in r.items()})

    # Descarga: RD + Rds_on(Q2). Se evalua RD de 10 a 47 ohm.
    disc = []
    for rd in (10.0, 15.0, 22.0, 33.0, 47.0):
        for v0 in (60.0, 100.0):
            rds = 0.044  # IRF540N; se reemplaza si cambia Q2
            tau = (rd + rds) * C_BANK
            t5 = tau * math.log(v0 / 5.0)
            e = 0.5 * C_BANK * v0 ** 2
            disc.append({
                "RD_ohm": rd, "V0_V": v0, "tau_ms": tau * 1e3,
                "t5_ms": t5 * 1e3, "E_J": e,
                "P_pico_W": v0 ** 2 / (rd + rds),
                "P_media_t5_W": e / t5,
                "I_pico_A": v0 / (rd + rds),
                "Pnom_min_60pct_W": (e / t5) / 0.60,
            })
    with open(os.path.join(OUT, "descarga_RD.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(disc[0].keys()))
        w.writeheader()
        for r in disc:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v)
                        for k, v in r.items()})

    # Figura 1: curvas de carga normalizadas
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for name, (tt, vv) in curves.items():
        ax.plot(tt, 100 * vv, lw=1.6, label=name)
    ax.axhline(95, color="0.6", ls="--", lw=0.8)
    ax.axvspan(5, 200, color="tab:green", alpha=0.08, label="ventana 5-200 ms (REQ-EL-05)")
    ax.set_xlabel("t (ms)")
    ax.set_ylabel("Vbanco / Voc (%)")
    ax.set_title("Carga del banco 6,6 mF - modelo de un diodo exacto")
    ax.set_xlim(0, 210)
    ax.set_ylim(0, 102)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7, ncol=2)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "carga_envelope.png"), dpi=180)
    plt.close(fig)

    # Figura 2: tiempo a 95 % y regla 0.55
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    x = np.arange(len(rows))
    ax.bar(x - 0.2, [r["t95_ms"] for r in rows], 0.4, label="integral exacta a 95 %")
    ax.bar(x + 0.2, [r["t_regla_055_ms"] for r in rows], 0.4, label="regla 0,55")
    ax.axhspan(5, 200, color="tab:green", alpha=0.10, label="ventana 5-200 ms")
    ax.set_xticks(x)
    ax.set_xticklabels([r["caso"] for r in rows], rotation=35, ha="right", fontsize=8)
    ax.set_ylabel("t (ms)")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "tiempos_barrido.png"), dpi=180)
    plt.close(fig)

    print(f"{'caso':10s} {'t95(ms)':>8s} {'t99(ms)':>8s} {'regla':>8s} "
          f"{'puntos':>8s} {'E(J)':>6s} {'V@45ms':>7s}")
    for r in rows:
        print(f"{r['caso']:10s} {r['t95_ms']:8.2f} {r['t99_ms']:8.2f} "
              f"{r['t_regla_055_ms']:8.2f} {r['puntos_64kSPS']:8.0f} "
              f"{r['E_Voc_J']:6.1f} {r['V_a_45ms_pct']:6.1f}%")
    print("\nDescarga (V0=100 V):")
    for r in disc:
        if r["V0_V"] == 100.0:
            print(f"RD={r['RD_ohm']:4.0f} ohm  t5={r['t5_ms']:7.1f} ms  "
                  f"Ppico={r['P_pico_W']:6.0f} W  Pmedia={r['P_media_t5_W']:5.1f} W  "
                  f"Pnom_min={r['Pnom_min_60pct_W']:5.0f} W")


if __name__ == "__main__":
    main()
