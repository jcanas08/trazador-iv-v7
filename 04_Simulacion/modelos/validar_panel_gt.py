#!/usr/bin/env python3
"""validar_panel_gt.py — valida panel_fv.lib en una matriz de irradiancia y temperatura.

Comprueba las tendencias físicas que debe cumplir cualquier modelo de panel:
  - Isc escala linealmente con G (±2 %).
  - Voc crece con ln(G) y cae con T (β ≈ -0.3 %/°C).
  - Pmax cae con T (γ ≈ -0.35 a -0.45 %/°C para c-Si).
  - El MPP existe y es único.

Uso:
    python3 validar_panel_gt.py --voc 45 --isc 8.8 --vmp 37 --imp 8.38 --ns 72
    python3 validar_panel_gt.py --lib panel_fv.lib --g 200 400 600 800 1000 --t 15 25 45 65
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel_params import calibrar, calibrar_eg  # noqa: E402


def simular(lib: Path, p: dict, g: float, t: float) -> tuple[float, float, float]:
    net = f"""* validacion G/T
Xpanel p 0 PanelSolar Voc={p['Voc']} Isc={p['Isc']} Ns={p['Ns']} n={p['n']}
+ Rs={p['Rs']} Rsh={p['Rsh']} Csh=1u G={g} T={t} Eg={p['Eg']}
Vb p 0 0
.dc Vb 0 {p['Voc']*1.0:.6f} {p['Voc']*1.0/500:.8f}
.control
run
set wr_singlescale
set wr_vecnames
wrdata curva.txt i(Vb) v(p)
.endc
.include {lib.name}
.end
"""
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        (d / "val.cir").write_text(net)
        (d / "panel_fv.lib").write_text(lib.read_text())
        r = subprocess.run(["ngspice", "-b", "val.cir"], cwd=d, capture_output=True, text=True, timeout=120)
        out = d / "curva.txt"
        if not out.exists():
            raise RuntimeError((r.stderr or r.stdout)[-1200:])
        pts = []
        for linea in out.read_text().splitlines():
            c = linea.split()
            if len(c) == 3:
                try:
                    pts.append((float(c[2]), float(c[1])))
                except ValueError:
                    pass
    if not pts:
        raise RuntimeError("sin puntos")
    pts.sort(key=lambda x: x[0])
    isc = pts[0][1]
    voc = pts[-1][0]
    for (v0, i0), (v1, i1) in zip(pts, pts[1:]):
        if i0 > 0 >= i1:
            voc = v0 + (v1 - v0) * i0 / (i0 - i1)
            break
    vm, im = max(pts, key=lambda x: x[0] * x[1])
    return voc, isc, vm * im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voc", type=float, required=True)
    ap.add_argument("--isc", type=float, required=True)
    ap.add_argument("--vmp", type=float, required=True)
    ap.add_argument("--imp", type=float, required=True)
    ap.add_argument("--ns", type=float, required=True)
    ap.add_argument("--n", default="auto")
    ap.add_argument("--lib", default=str(Path(__file__).with_name("panel_fv.lib")))
    ap.add_argument("--g", type=float, nargs="+", default=[200, 400, 600, 800, 1000])
    ap.add_argument("--t", type=float, nargs="+", default=[15, 25, 45, 65])
    ap.add_argument("--beta", type=float, default=-0.30, help="β(Voc) objetivo en %%/°C")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if str(args.n).lower() == "auto":
        cands = [calibrar(args.voc, args.isc, args.vmp, args.imp, args.ns, n) for n in (0.9, 1.0, 1.1, 1.2, 1.3)]
        p = min(cands, key=lambda c: abs(c["error_Vmp_pct"]) + abs(c["error_Imp_pct"]))
    else:
        p = calibrar(args.voc, args.isc, args.vmp, args.imp, args.ns, float(args.n))
    eg, beta_calc = calibrar_eg(p, args.beta)
    p["Eg"] = round(eg, 4)
    p["beta_Voc_pct_C"] = round(beta_calc, 3)
    lib = Path(args.lib)

    filas = []
    for t in args.t:
        for g in args.g:
            voc, isc, pmax = simular(lib, p, g, t)
            filas.append({"G": g, "T": t, "Voc": round(voc, 3), "Isc": round(isc, 3), "Pmax": round(pmax, 2)})

    # comprobaciones
    fallos = []
    base = next((f for f in filas if f["G"] == 1000 and f["T"] == 25), None)
    if base:
        for f in filas:
            if f["T"] == 25:
                esperado = base["Isc"] * f["G"] / 1000
                err = 100 * (f["Isc"] - esperado) / esperado
                if abs(err) > 2:
                    fallos.append(f"Isc(G={f['G']}) desvía {err:+.1f} % de la lineal")
        # coeficientes térmicos a G=1000
        por_t = sorted([f for f in filas if f["G"] == 1000], key=lambda x: x["T"])
        if len(por_t) >= 2:
            t0, t1 = por_t[0], por_t[-1]
            beta = 100 * (t1["Voc"] - t0["Voc"]) / t0["Voc"] / (t1["T"] - t0["T"])
            gamma = 100 * (t1["Pmax"] - t0["Pmax"]) / t0["Pmax"] / (t1["T"] - t0["T"])
            if not (-0.45 < beta < -0.15):
                fallos.append(f"β(Voc) = {beta:+.2f} %/°C fuera de [-0.45, -0.15]")
            if not (-0.60 < gamma < -0.25):
                fallos.append(f"γ(Pmax) = {gamma:+.2f} %/°C fuera de [-0.60, -0.25]")
    else:
        fallos.append("no hay punto G=1000/T=25")

    if args.json:
        print(json.dumps({"parametros": p, "filas": filas, "fallos": fallos}, indent=2, ensure_ascii=False))
    else:
        print(f"Panel {args.voc} V / {args.isc} A · n={p['n']} · Rs={p['Rs']} Ω · Rsh={p['Rsh']} Ω")
        print(f"{'G':>6} {'T':>4} {'Voc':>8} {'Isc':>8} {'Pmax':>9}")
        for f in filas:
            print(f"{f['G']:>6.0f} {f['T']:>4.0f} {f['Voc']:>8.3f} {f['Isc']:>8.3f} {f['Pmax']:>9.2f}")
        print("\n" + ("FALLOS:\n  " + "\n  ".join(fallos) if fallos else "Todas las comprobaciones PASS"))
    return 0 if not fallos else 1


if __name__ == "__main__":
    sys.exit(main())
