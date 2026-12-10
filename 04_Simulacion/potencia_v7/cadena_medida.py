#!/usr/bin/env python3
"""P1d cadena de medida: divisores, atenuador 0,5, AMC3301/1311B, OCP y ADS131M04.

Verificaciones analiticas con tolerancias RSS (todo 0,1 % salvo shunt 0,5 %):
  M1  divisores Vpanel (1M/18,2k) y Vbanco (998k/18,2k): relacion y banda.
  M2  headroom hasta el ADC: AMC1311B G=2 satura a 2 V de entrada (111,7 V en
      panel); con atenuador 0,5 el ADS (FSR +-1,2 V) no satura antes de 100 V.
  M3  cadena de corriente: shunt 2 mOhm -> AMC3301 G=8,2 -> INA132 G=1;
      umbral OCP 33,8 A = 0,554 V con banda de tolerancia.
  M4  tiempo de respuesta OCP ~8 us (3 + 5 + 0,04 + 1) y su consecuencia
      (846 A / 0,38 J, dentro de SOA: verificado en auditoria 2026-12-07).
  M5  error RSS de lectura V e I a 10/60/100 V y 30 A (sin G ni STC: eso va en
      el GUM, que incluye la referencia UT381PV).
"""
import json
import os

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "resultados")
os.makedirs(RES, exist_ok=True)


def main():
    # M1
    div_v = (1e6 + 18.2e3) / 18.2e3
    div_b = (998e3 + 18.2e3) / 18.2e3
    tol_div = float(np.sqrt(3 * 0.1 ** 2))  # 2x serie + shunt del divisor
    m1 = {"divisor_Vpanel": round(div_v, 3), "divisor_Vbanco": round(div_b, 3),
          "tolerancia_RSS_pct": round(tol_div, 3)}
    # M2: headroom. Cadena: divisor -> AMC1311B (G=1, salida diferencial
    # igual a la entrada, satura a 2 V) -> atenuador 0,5 -> ADS (FSR +-1,2 V).
    adc_fsr = 1.2
    v_sat_amc = 2.0 * div_v      # tension de panel que satura el AMC1311B
    v_sat_adc = adc_fsr * 2 * div_v  # la que saturaria el ADC (no se alcanza)
    v_adc_100v = (100.0 / div_v) * 0.5  # divisor -> AMC G=1 -> atenuador 0,5
    m2 = {"Vpanel_satura_AMC_V": round(v_sat_amc, 1),
          "Vpanel_saturaria_ADC_V": round(v_sat_adc, 1),
          "V_en_ADC_a_100V_V": round(v_adc_100v, 3),
          "margen_ADC_a_100V_pct": round(100 * (1 - v_adc_100v / adc_fsr), 1),
          "veredicto": "a 100 V el ADC ve ~0,9 V: margen ~25 % sobre FSR; el "
                       "AMC satura a ~111,7 V, por encima del OV de 100,0 V; "
                       "el ADC nunca satura primero"}
    # M3: OCP
    i_trip = 33.8
    v_shunt = i_trip * 0.002
    v_ocp = v_shunt * 8.2  # AMC3301 G=8,2, INA132 G=1
    tol_ocp = float(np.sqrt(0.5 ** 2 + 0.2 ** 2 + 0.1 ** 2 + 0.1 ** 2))
    m3 = {"I_trip_A": i_trip, "V_shunt_mV": round(v_shunt * 1e3, 2),
          "V_umbral_OCP_V": round(v_ocp, 3),
          "banda_tolerancia_pct": round(tol_ocp, 2),
          "banda_trip_A": [round(i_trip * (1 - tol_ocp / 100), 2),
                           round(i_trip * (1 + tol_ocp / 100), 2)],
          "margen_sobre_Isc_30A_pct": round(100 * (i_trip - 30) / 30, 1)}
    # M4
    m4 = {"t_AMC3301_us": 3.0, "t_INA132_us": 5.0, "t_TLV3201_us": 0.04,
          "t_driver_us": 1.0, "t_total_us": 8.04,
          "consecuencia": "falla franca a 100 V: 846 A / 0,38 J, dentro de SOA "
                          "(auditoria 2026-12-07); con TLV3012 seria FAIL"}
    # M5: RSS de lectura (solo cadena electrica)
    # V: divisor 0,173 % + AMC1311B ganancia 0,2 % + ADC 0,05 %
    u_v = float(np.sqrt(0.173 ** 2 + 0.2 ** 2 + 0.05 ** 2))
    # I: shunt 0,5 % (incluye deriva) + AMC3301 ganancia 0,3 % + ADC 0,05 %
    u_i = float(np.sqrt(0.5 ** 2 + 0.3 ** 2 + 0.05 ** 2))
    u_p = float(np.sqrt(u_v ** 2 + u_i ** 2))
    m5 = {"u_lectura_V_pct": round(u_v, 3), "u_lectura_I_pct": round(u_i, 3),
          "u_lectura_P_pct": round(u_p, 3),
          "nota": "es solo la cadena electrica (k=1, sin G ni STC); el numero "
                  "declarable sale del GUM con la referencia real (UT381PV)"}
    resumen = {"M1_divisores": m1, "M2_headroom": m2, "M3_OCP": m3,
               "M4_tiempo_OCP": m4, "M5_RSS_cadena": m5}
    with open(os.path.join(RES, "cadena_resumen.json"), "w") as fh:
        json.dump(resumen, fh, indent=2)
    print(json.dumps(resumen, indent=2))


if __name__ == "__main__":
    main()
