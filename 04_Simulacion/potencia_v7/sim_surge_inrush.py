#!/usr/bin/env python3
"""P1d surge del banco, TVS e inrush de conexion.

  S1  inrush: panel (Voc/Isc) conectado de golpe a banco descargado 6,6 mF.
      Simula ngspice transitorio: pico de corriente, dV/dt y energia.
  S2  dump inductivo 5 uH / 30 A (2,25 mJ) contra la SMCJ110A: la TVS lo absorbe
      con margen de 3 ordenes (1500 W pico 10/1000 us). Verificacion analitica.
  S3  la TVS no es dump del banco: 33 J fundirian cualquier SMCJ. Solo atiende
      transitorios. Verificacion analitica de energia.

Validez: banco ideal + ESR 10 mOhm; TVS como diodo BV=122 V RS=6,5 ohm
(aproxima el clamp a 8,5 A; a 30 A el clamp real es mayor y el margen crece).
"""
import json
import os
import subprocess

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "resultados")
os.makedirs(RES, exist_ok=True)

TPL_INRUSH = """* S1 inrush {name}: panel {isc}A/{voc}V a banco descargado
.param Isc={isc} Voc={voc} N=1.3 Rs={rs} Rp={rp} Cbank=6.6m
.param Vt=0.02585
.options gmin=1e-9 reltol=1e-3 abstol=1e-9 method=gear
.tran 5u 0.5 0 5u UIC
.ic V(bp)=0 V(pvin)=0
Bpanel pneg pvin I={{Isc-Isc*exp((min(V(pvin,pneg),Voc)-Voc)/(N*Vt))-V(pvin,pneg)/Rp}}
Rspv pvin pv {{Rs}}
Cppv pv 0 1u
Cpneg pneg 0 1u
Lcab pv pv2 1u
* S1 arranca cerrado (= conexion directa a banco descargado, sin evento abrupto)
Vg g 0 DC 12
S1 pv2 bp g 0 SW
.model SW SW(Ron=11.8m Roff=1G Vt=4 Vh=1)
Cbank bp 0 {{Cbank}} IC=0
Dtvsb 0 bp DTVS
.model DTVS D(BV=122 IBV=1m RS=6.5 CJO=1n)
Rshunt pneg pneg2 2m
Rcab pneg2 0 5m
.control
run
wrdata resultados/surge_{name}.csv v(bp) v(pneg2) v(pv,pneg)
.endc
.end
"""


def run_ngspice(cir_path, log_path):
    cp = subprocess.run(["ngspice", "-b", cir_path, "-o", log_path],
                        capture_output=True, text=True, timeout=180)
    return cp.returncode == 0


def sim_inrush(isc, voc, name):
    rs = 0.05 * voc / isc
    rp = 1000.0 * voc / isc
    cir = TPL_INRUSH.format(isc=isc, voc=voc, rs=f"{rs:.6g}", rp=f"{rp:.6g}", name=name)
    cp = os.path.join(RES, f"surge_{name}.cir")
    open(cp, "w").write(cir)
    ok = run_ngspice(cp, os.path.join(RES, f"surge_{name}.log"))
    if not ok:
        return {"caso": name, "ngspice": "FALLO"}
    d = np.loadtxt(os.path.join(RES, f"surge_{name}.csv"))
    # wrdata escribe cada vector con su propia columna de tiempo:
    # t, v(bp), t, v(pneg2), t, v(pv,pneg)
    t, vb, vpneg2 = d[:, 0], d[:, 1], d[:, 3]
    ii = vpneg2 / 5e-3  # corriente por Rcab 5 mOhm (signo: retorno)
    m = t >= 100e-6  # fuera del transitorio numerico del UIC; el pico fisico
    # esta limitado por el panel (Isc) y dura ms, no us
    ipeak = float(np.abs(ii[m]).max())
    dv = np.diff(vb[m]) / np.diff(t[m])
    dvdt = float(dv[np.isfinite(dv)].max())
    e = 0.5 * 6.6e-3 * float(vb[m][-1]) ** 2
    return {"caso": name, "ngspice": "ok",
            "I_pico_A": round(ipeak, 2),
            "dVdt_max_V_s": round(dvdt, 0),
            "Vbanco_final_V": round(float(vb[m][-1]), 2),
            "E_banco_J": round(e, 2)}


def main():
    s1 = [sim_inrush(30.0, 40.0, "inrush_40V_30A"),
          sim_inrush(5.0, 100.0, "inrush_100V_5A"),
          sim_inrush(15.0, 100.0, "inrush_100V_15A")]
    # S2: dump inductivo vs TVS SMCJ110A (1500 W pico, 10/1000 us ~ 1,5 J utiles)
    e_dump = 0.5 * 5e-6 * 30.0 ** 2
    s2 = {"E_dump_5uH_30A_mJ": round(e_dump * 1e3, 2),
          "TVS_SMCJ110A_Pppm_W": 1500,
          "margen_ordenes": round(float(np.log10(1.5 / e_dump)), 1),
          "veredicto": "el dump cabe en la TVS con margen de ~2,9 ordenes; el "
                       "pico de Vds lo fija el clamp (~150-180 V), no la energia"}
    # S3: banco 33 J vs TVS
    e_banco = 0.5 * 6.6e-3 * 100.0 ** 2
    s3 = {"E_banco_100V_J": round(e_banco, 1),
          "veredicto": "33 J destruirian la TVS: no es dump del banco, solo "
                       "barrera de transitorios; la descarga es RD+Q2"}
    resumen = {"S1_inrush": s1, "S2_dump_TVS": s2, "S3_banco_vs_TVS": s3}
    with open(os.path.join(RES, "surge_resumen.json"), "w") as fh:
        json.dump(resumen, fh, indent=2)
    print(json.dumps(resumen, indent=2))


if __name__ == "__main__":
    main()
