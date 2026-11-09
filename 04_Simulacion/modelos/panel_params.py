#!/usr/bin/env python3
"""panel_params.py — calibra el modelo de un diodo de un panel FV y valida la librería SPICE.

Dados los cuatro puntos del datasheet (Voc, Isc, Vmp, Imp), Ns y el factor de idealidad,
encuentra Rs y Rsh que reproducen el MPP, y devuelve los parámetros listos para
`panel_fv.lib`. Con --validar corre ngspice contra la librería y compara.

Uso:
    python3 panel_params.py --voc 45.0 --isc 8.80 --vmp 37.0 --imp 8.38 --ns 72
    python3 panel_params.py --voc 22.68 --isc 8.82 --vmp 18.54 --imp 8.09 --ns 36 --json
    python3 panel_params.py --validar --voc ... --isc ... --vmp ... --imp ... --ns ...
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

Q = 1.602176634e-19
K = 1.380649e-23
T_STC = 298.15
VT_STC = K * T_STC / Q  # 25.852 mV
EG = 1.12


def corriente(v, iph, isat, rs, rsh, nvt):
    """Corriente del panel por Newton sobre I = Iph - Isat(exp((V+I·Rs)/nVt)-1) - (V+I·Rs)/Rsh."""
    i = min(iph, iph * (1 - v / max(1e-9, nvt * 20)))
    i = max(-iph, min(iph, i))
    for _ in range(25):
        vd = v + i * rs
        x = min(vd / nvt, 700.0)
        ex = math.exp(x)
        f = iph - isat * (ex - 1) - vd / rsh - i
        df = -isat * ex * rs / nvt - rs / rsh - 1
        if abs(df) < 1e-15:
            break
        paso = f / df
        i -= paso
        if i > iph:
            i = iph
        if i < -iph:
            i = -iph
        if abs(paso) < 1e-12:
            break
    return i


def curva(iph, isat, rs, rsh, nvt, voc, puntos=240):
    return [(v, corriente(v, iph, isat, rs, rsh, nvt))
            for v in (voc * 1.02 * k / puntos for k in range(puntos + 1))]


def extraer_mpp(pts):
    return max(pts, key=lambda p: p[0] * p[1])


def _evaluar(voc, isc, vmp, imp, nvt, rs, rsh):
    if rsh <= rs * 2:
        return None
    denom = math.exp(min(voc / nvt, 700)) - 1
    isat = (isc - voc / rsh) / denom
    if isat <= 0:
        return None
    pts = curva(isc, isat, rs, rsh, nvt, voc)
    vm, im = extraer_mpp(pts)
    err = abs(vm - vmp) / vmp + abs(im - imp) / imp
    return err, rs, rsh, vm, im, isat


def calibrar(voc, isc, vmp, imp, ns, n=1.2):
    nvt = n * ns * VT_STC
    mejor = (1e9, 0.25, 1000.0, 0.0, 0.0, 1e-9)
    # malla logarítmica: 36 × 36
    for kr in range(36):
        rs = 10 ** (-2.0 + 2.3 * kr / 35)          # 0.01 .. 2.0 Ω
        for kq in range(36):
            rsh = 10 ** (1.7 + 2.0 * kq / 35)      # 50 .. 5000 Ω
            r = _evaluar(voc, isc, vmp, imp, nvt, rs, rsh)
            if r and r[0] < mejor[0]:
                mejor = r
    # refinamiento local (3 pasadas)
    for _ in range(3):
        _, rs0, rsh0, _, _, _ = mejor
        for kr in range(21):
            rs = rs0 * (0.6 + 0.8 * kr / 20)
            for kq in range(21):
                rsh = rsh0 * (0.6 + 0.8 * kq / 20)
                r = _evaluar(voc, isc, vmp, imp, nvt, rs, rsh)
                if r and r[0] < mejor[0]:
                    mejor = r
    err, rs, rsh, vm, im, isat = mejor
    pts = curva(isc, isat, rs, rsh, nvt, voc, puntos=1600)
    vm, im = extraer_mpp(pts)
    pmax = vm * im
    return {
        "Voc": voc, "Isc": isc, "Vmp_datasheet": vmp, "Imp_datasheet": imp,
        "Ns": ns, "n": n, "Rs": round(rs, 5), "Rsh": round(rsh, 1),
        "Isat": isat, "Vmp_modelo": round(vm, 4), "Imp_modelo": round(im, 4),
        "Pmax_modelo": round(pmax, 4), "FF_modelo": round(pmax / (voc * isc), 4),
        "error_Vmp_pct": round(100 * (vm - vmp) / vmp, 3),
        "error_Imp_pct": round(100 * (im - imp) / imp, 3),
        "error_Pmax_pct": round(100 * (pmax - vmp * imp) / (vmp * imp), 3),
        "nVt": round(nvt, 5), "Eg": 1.12,
    }



def voc_modelo(p, t, eg):
    """Voc del modelo a G=1000 y temperatura t, resolviendo la ecuación implícita."""
    tk = t + 273.15
    vt = K * tk / Q
    iph = p["Isc"] * (1 + 0.05 / 100 * (t - 25))
    isat = p["Isat"] * (tk / 298.15) ** 3 * math.exp((eg / (p["n"] * vt)) * (1 - 298.15 / tk))
    nvt = p["n"] * p["Ns"] * vt
    lo, hi = 0.0, p["Voc"] * 1.6
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        f = iph - isat * (math.exp(min(mid / nvt, 700)) - 1) - mid / p["Rsh"]
        if f > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def calibrar_eg(p, beta_obj=-0.30, t1=25.0, t2=65.0):
    """Ajusta Eg para que β(Voc) coincida con el datasheet (típ. -0.30 %/°C)."""
    def beta(eg):
        return 100 * (voc_modelo(p, t2, eg) - voc_modelo(p, t1, eg)) / voc_modelo(p, t1, eg) / (t2 - t1)
    lo, hi = 0.4, 1.6
    if beta(lo) > beta_obj and beta(hi) > beta_obj:
        return hi, beta(hi)
    if beta(lo) < beta_obj and beta(hi) < beta_obj:
        return lo, beta(lo)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if beta(mid) > beta_obj:
            lo = mid
        else:
            hi = mid
    eg = 0.5 * (lo + hi)
    return eg, beta(eg)


def netlist_validacion(p, g=1000.0, t=25.0):
    return f"""* Validación del modelo de panel — generado por panel_params.py
Xpanel p 0 PanelSolar Voc={p['Voc']} Isc={p['Isc']} Ns={p['Ns']} n={p['n']}
+ Rs={p['Rs']} Rsh={p['Rsh']} Csh=1u G={g} T={t} Eg={p['Eg']}
Vbarrido p 0 0
.dc Vbarrido 0 {p['Voc']*1.02:.6f} {p['Voc']*1.02/400:.8f}
.control
run
set wr_singlescale
set wr_vecnames
wrdata curva_sim.txt i(Vbarrido) v(p)
.endc
.include panel_fv.lib
.end
"""


def main():
    ap = argparse.ArgumentParser(description="Calibra y valida el modelo de panel FV")
    ap.add_argument("--voc", type=float, required=True)
    ap.add_argument("--isc", type=float, required=True)
    ap.add_argument("--vmp", type=float, required=True)
    ap.add_argument("--imp", type=float, required=True)
    ap.add_argument("--ns", type=float, required=True)
    ap.add_argument("--n", default="auto", help="factor de idealidad o 'auto'")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--validar", action="store_true", help="corre ngspice contra panel_fv.lib")
    ap.add_argument("--g", type=float, default=1000.0)
    ap.add_argument("--t", type=float, default=25.0)
    ap.add_argument("--beta", type=float, default=-0.30, help="β(Voc) objetivo en %%/°C")
    args = ap.parse_args()

    if str(args.n).lower() == "auto":
        candidatos = []
        for n in (0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5):
            c = calibrar(args.voc, args.isc, args.vmp, args.imp, args.ns, n)
            score = abs(c["error_Vmp_pct"]) + abs(c["error_Imp_pct"]) + abs(c["error_Pmax_pct"])
            candidatos.append((score, c))
        _, p = min(candidatos, key=lambda x: x[0])
        eg, beta_calc = calibrar_eg(p, args.beta)
        p["Eg"] = round(eg, 4)
        p["beta_Voc_pct_C"] = round(beta_calc, 3)
        p["beta_objetivo"] = args.beta
    else:
        p = calibrar(args.voc, args.isc, args.vmp, args.imp, args.ns, float(args.n))

    eg, beta_calc = calibrar_eg(p, args.beta)
    p["Eg"] = round(eg, 4)
    p["beta_Voc_pct_C"] = round(beta_calc, 3)
    p["beta_objetivo"] = args.beta
    if args.json:
        print(json.dumps(p, indent=2, ensure_ascii=False))
    else:
        print(f"Panel {p['Voc']} V / {p['Isc']} A / {p['Vmp_datasheet']} V / {p['Imp_datasheet']} A, Ns={p['Ns']}, n={p['n']}")
        print(f"  Rs  = {p['Rs']} Ω")
        print(f"  Rsh = {p['Rsh']} Ω")
        print(f"  Isat= {p['Isat']:.4e} A")
        print(f"  MPP modelo: {p['Vmp_modelo']} V × {p['Imp_modelo']} A = {p['Pmax_modelo']} W (FF {p['FF_modelo']})")
        print(f"  Error: Vmp {p['error_Vmp_pct']:+.3f} % · Imp {p['error_Imp_pct']:+.3f} % · Pmax {p['error_Pmax_pct']:+.3f} %")
        print(f"\n  Para panel_fv.lib: Voc={p['Voc']} Isc={p['Isc']} Ns={p['Ns']} n={p['n']} Rs={p['Rs']} Rsh={p['Rsh']}")

    if args.validar:
        lib = Path(__file__).with_name("panel_fv.lib")
        if not lib.exists():
            sys.exit(f"No existe {lib}")
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "validacion.cir").write_text(netlist_validacion(p, args.g, args.t))
            (Path(td) / "panel_fv.lib").write_text(lib.read_text())
            r = subprocess.run(["ngspice", "-b", "validacion.cir"], cwd=td,
                               capture_output=True, text=True, timeout=120)
            out = Path(td) / "curva_sim.txt"
            if not out.exists():
                print("ngspice falló:\n" + (r.stderr or r.stdout)[-2000:])
                return 1
            pts = []
            for linea in out.read_text().splitlines():
                c = linea.split()
                if len(c) == 3:
                    try:
                        pts.append((float(c[2]), float(c[1])))
                    except ValueError:
                        pass
            if pts:
                vm, im = extraer_mpp(pts)
                print(f"\n  ngspice ({len(pts)} puntos, G={args.g} W/m², T={args.t} °C): "
                      f"MPP {vm:.3f} V × {im:.3f} A = {vm*im:.3f} W")
                print(f"  Error vs datasheet STC: Vmp {100*(vm-p['Vmp_datasheet'])/p['Vmp_datasheet']:+.2f} % · "
                      f"Imp {100*(im-p['Imp_datasheet'])/p['Imp_datasheet']:+.2f} %")
    return 0


if __name__ == "__main__":
    sys.exit(main())
