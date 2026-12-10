#!/usr/bin/env python3
"""P1d errata 3 (D-009): snubber en Q1A, Vds de un solo FET, D_G1 y enclavamiento.

Tres simulaciones ngspice + dos verificaciones analiticas, todas reproducibles:
  E3a  snubber 10 ohm + 10 nF en Q1A (PANEL+<->SRC_COM) vs SRC_COM<->PGND,
       apertura 30 A con L = 1 uH y 5 uH. Criterio: Vds < 150 V con 1 uH.
  E3b  bloqueo en apagado R1/R2/R3 (DC): cada FET ve la diferencia completa.
       Criterio: documentar 99,4 V normal y 199,4 V inversa con banco cargado.
  E3c  D_G1 BAT54WS: en paralelo anula R_G_ON en el apagado; en serie la conserva.
       Verificacion analitica de constantes de tiempo con Ciss corregida (C4).
  E3d  enclavamiento Vbanco < 5 V: el divisor de Vbanco lleva 5 V al AIN3 con
       margen suficiente sobre el ruido del ADC. Verificacion analitica.

Modelos: MOSFET behavioral nivel B (Rds_on + Ciss/Coss/Crss de datasheet, sin
avalancha); diodo de cuerpo externo; TVS como diodo BV=122 V RS=6,5 ohm.
Validez: los picos de Vds comparan configuraciones, no predicen vida del FET.
"""
import json
import os
import subprocess

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "resultados")
os.makedirs(RES, exist_ok=True)

LIB = os.path.expanduser("~/Projects/Trazador/04_Simulacion/modelos/IRFP4568PBF/IRFP4568PBF.lib")
NGSPICE = "ngspice"

TPL_APERTURA = """* E3a snubber {pos} - Rg={rg} L={l} Csn={csn}
.include {lib}
.param Isc=30 Voc=40 N=1.3 Rs=0.0667 Rp=1333 Cbank=6.6m
.param Vt=0.02585
.options gmin=1e-10 reltol=1e-4 abstol=1e-9
.tran 10n 1.03m 0 10n UIC
.ic V(pv)=0 V(bp)=0 V(pneg)=0 V(src)=0 V(pvin)=0 V(pv2)=0
Bpanel pneg pvin I={{Isc-Isc*exp((min(V(pvin,pneg),Voc)-Voc)/(N*Vt))-V(pvin,pneg)/Rp}}
Rspv pvin pv2 {{Rs}}
Cppv pv2 0 1u
Cpneg pneg 0 1u
Lcab pv2 pv {l}
XQ1A pv g src IRFP4568PBF
XQ1B bp g src IRFP4568PBF
D1a src pv DBODY
D1b src bp DBODY
.model DBODY D(Is=1e-12 Rs=1m N=1.2 BV=150)
Vg g1 src PULSE(12 0 1m 100n 100n 1 1)
Rg g1 g {rg}
{snubber}
Cbank bp 0 {{Cbank}} IC=0
Dtvsb 0 bp DTVS
Dtvs pneg pv2 DTVS
.model DTVS D(BV=122 IBV=1m RS=6.5 CJO=1n)
Vsh pneg pneg2 0
Rsh pneg2 pneg3 2m
Rcab pneg3 0 5m
.control
run
wrdata resultados/errata3_{name}.csv v(pv,src) v(pv) i(Lcab)
.endc
.end
"""

TPL_REVERSA = """* E3b reversa {caso}: Vpanel={vp} Vbanco={vb}
.include {lib}
.param Isc=10 Voc=100 N=1.3 Rs=0.5 Rp=10000
.param Vt=0.02585
.options gmin=1e-12 reltol=1e-6 abstol=1e-12
.op
Vpanel pvin pneg DC {vp}
Vbanco bp 0 DC {vb}
Rleak1 pvin pv 1Meg
Rleak2 bp bp2 1Meg
XQ1A pv g src IRFP4568PBF
XQ1B bp2 g src IRFP4568PBF
D1a src pv DBODY
D1b src bp2 DBODY
.model DBODY D(Is=1e-12 Rs=1m N=1.2 BV=150)
Vg g src DC 0
Cbank bp2 0 6.6m IC={vb}
Rsh pneg 0 2m
.control
op
wrdata resultados/errata3_{name}.csv v(pv,src) v(bp2,src) v(pvin,pneg) v(bp2)
.endc
.end
"""

SNUBBER_Q1A = "Rsn pv pvs 10\nCsn pvs src {csn}"
SNUBBER_SRCGND = "Rsn src pvs 10\nCsn pvs 0 {csn}"


def run_ngspice(cir_path, log_path):
    cp = subprocess.run([NGSPICE, "-b", cir_path, "-o", log_path],
                        capture_output=True, text=True, timeout=180)
    return cp.returncode == 0, cp.stderr[-500:] if cp.returncode != 0 else ""


def sim_e3a():
    filas = []
    for pos, snub_tpl in (("Q1A", SNUBBER_Q1A), ("SRCGND", SNUBBER_SRCGND)):
        for l, lab in (("1u", "1uH"), ("5u", "5uH")):
            name = f"snub_{pos}_{lab}"
            snub = snub_tpl.format(csn="10n")
            cir = TPL_APERTURA.format(pos=pos, rg=100, l=l, csn="10n",
                                      lib=LIB, name=name, snubber=snub)
            cp = os.path.join(RES, f"errata3_{name}.cir")
            open(cp, "w").write(cir)
            ok, err = run_ngspice(cp, os.path.join(RES, f"errata3_{name}.log"))
            if not ok:
                filas.append({"caso": name, "ngspice": "FALLO", "error": err})
                continue
            d = np.loadtxt(os.path.join(RES, f"errata3_{name}.csv"))
            # wrdata: t, v(pv,src), t, v(pv), t, i(Lcab)
            vds = d[:, 1]
            ii = d[:, 5]
            m = d[:, 0] >= 1e-3
            filas.append({"caso": name, "ngspice": "ok",
                          "I_antes_A": round(float(abs(ii[m][0])), 3),
                          "Vds_max_Q1A_V": round(float(vds[m].max()), 1),
                          "Vpanel_max_V": None})  # se rellena abajo (columna 2)
    # columnas del csv: 0=t, 1=v(pv,src)=Vds Q1A, 3=v(pv), 5=i(Lcab)
    for f in filas:
        if f.get("ngspice") == "ok":
            d = np.loadtxt(os.path.join(RES, f"errata3_{f['caso']}.csv"))
            m = d[:, 0] >= 1e-3
            f["Vds_max_Q1A_V"] = round(float(d[m, 1].max()), 1)
            f["Vpanel_max_V"] = round(float(d[m, 3].max()), 1)
    return filas


def sim_e3b():
    # Reusa los netlists de bloqueo de la investigacion D009 (transitorio con
    # asentamiento, fuga IDSS equivalente y Ciss corregida C4). Se corren aqui
    # para que el informe P1d cite sus propios resultados reproducidos.
    import shutil
    d009 = os.path.join(BASE, "d009_investigacion")
    casos = {"R1_banco_cargado": ("reversa_R1.cir", 0, 100),
             "R2_inversa_banco_cargado": ("reversa_R2.cir", -100, 100),
             "R3_panel_Voc_banco_0": ("reversa_R3.cir", 100, 0)}
    filas = []
    for name, (cirfile, vp, vb) in casos.items():
        src = os.path.join(d009, "netlists", cirfile)
        dst = os.path.join(RES, f"errata3_{cirfile}")
        shutil.copyfile(src, dst)
        # redirigir la salida al directorio de resultados P1d
        txt = open(dst).read().replace(
            "/d009_investigacion/resultados/reversa_",
            "/resultados/errata3_")
        open(dst, "w").write(txt)
        ok, err = run_ngspice(dst, os.path.join(RES, f"errata3_rev_{name}.log"))
        if not ok:
            filas.append({"caso": name, "ngspice": "FALLO", "error": err})
            continue
        try:
            d = np.loadtxt(os.path.join(RES, f"errata3_{cirfile[8:-4]}.csv"),
                           skiprows=1)
            # columnas (wr_singlescale): t v(bp) v(pvp) v(pvn) v(src)
            #   v(pvp,src)=Vds_Q1A v(bp,src)=Vds_Q1B ...
            row = d[-1]
            filas.append({"caso": name, "ngspice": "ok",
                          "Vpanel_V": vp, "Vbanco_V": vb,
                          "Vds_Q1A_V": round(float(row[5]), 2),
                          "Vds_Q1B_V": round(float(row[6]), 2)})
        except Exception as e:  # noqa: BLE001
            filas.append({"caso": name, "ngspice": "FALLO", "error": str(e)[:200]})
    return filas


def analitico_e3c_e3d():
    # E3c: Ciss corregida C4 = 10,47 nF (Ciss = Cgs + Cgd)
    ciss = 10.47e-9
    e3c = {"Ciss_nF": 10.47,
           "tau_on_Rg10_ns": round(10 * ciss * 1e9, 1),
           "tau_off_Rg110_ns": round(110 * ciss * 1e9, 1),
           "E_off_mJ_evento": 1.7,
           "D_G1_BAT54WS": "en SERIE con R_G_ON 10 ohm (o quitar la R); en paralelo "
                           "anula la limitacion de encendido y el tau_on deja de mandar"}
    # E3d: divisor Vbanco 998k + 18,2k -> AMC1311B G=2 -> atenuador 0,5 -> ADS FSR +-1,2 V
    r_hi, r_lo = 998e3, 18.2e3
    div = (r_hi + r_lo) / r_lo
    v_5v_adc = 5.0 / div  # la cadena neta es 1:1 con el divisor (G=2 x 0,5)
    lsb_24 = 2.4 / 2 ** 24  # V por cuenta, FSR +-1,2 V
    # tolerancia del divisor: 2 x 499k 0,1 % + 18,2k 0,1 % -> ~0,15 % RSS
    tol_div = float(np.sqrt(0.1 ** 2 + 0.1 ** 2 + 0.1 ** 2))
    e3d = {"divisor_Vbanco": round(div, 3),
           "V_en_ADC_a_5V_mV": round(v_5v_adc * 1e3, 2),
           "cuentas_ADC_a_5V": int(v_5v_adc / lsb_24),
           "tolerancia_divisor_pct": round(tol_div, 3),
           "banda_5V_mV": round(v_5v_adc * 1e3 * tol_div / 100, 3),
           "margen_sobre_LSB_cuentas": int(v_5v_adc / lsb_24 / 10),
           "veredicto": "el umbral de 5 V cae a ~625k cuentas con banda de "
                        "tolerancia <0,2 %: el enclavamiento distingue 5 V del "
                        "ruido y del offset con margen de 4 ordenes de magnitud"}
    return e3c, e3d


def main():
    e3a = sim_e3a()
    e3b = sim_e3b()
    e3c, e3d = analitico_e3c_e3d()
    resumen = {"E3a_snubber": e3a, "E3b_reversa": e3b, "E3c_compuerta": e3c,
               "E3d_enclavamiento": e3d,
               "validez": "MOSFET behavioral nivel B sin avalancha; picos de Vds "
                          "comparan configuraciones, no predicen vida del FET"}
    with open(os.path.join(RES, "errata3_resumen.json"), "w") as fh:
        json.dump(resumen, fh, indent=2)
    print("== E3a snubber (apertura 30 A, Rg=100) ==")
    for f in e3a:
        print(" ", f)
    print("== E3b reversa (DC, FET apagados) ==")
    for f in e3b:
        print(" ", f)
    print("== E3c compuerta ==", e3c)
    print("== E3d enclavamiento ==", e3d)


if __name__ == "__main__":
    main()
