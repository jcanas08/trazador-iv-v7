#!/usr/bin/env python3
"""P1d termica analitica: Q1 (prototipo + V7-B), Q2, RD, banco y shunt.

Fuentes: RthJC/RthCS de datasheet, disipador supuesto de 2 K/W (Q1) y 10 K/W
(Q2, disipador pequeno), Tamb = 40 C (campo) y 25 C (laboratorio).
Criterio: Tj < 140 C en el peor caso sostenido; RD < 60 % de su nominal.
La termica fina (FEM, termopar) es ensayo del prototipo, no de este informe.
"""
import json
import os

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "resultados")
os.makedirs(RES, exist_ok=True)

T_AMB_CAMPO, T_AMB_LAB = 40.0, 25.0


def tj(p_w, rth_tot, tamb):
    return tamb + p_w * rth_tot


def main():
    # Canonico (POTENCIA_V7.md 9.2): Rds en frio, Tamb 50 C, disipador 2 K/W
    # compartido; el peor caso continuo (falla con Q1 atascado a 30 A).
    q1_canon = [
        {"FET": "Q1A/Q1B IRFP4568 (canonico, Rds frio)",
         "P_por_FET_W": 7.97, "RthJC": 0.35, "RthCS": 0.5, "RthHS": 2.0,
         "Tamb_C": 50.0},
    ]
    filas_q1 = []
    for d in q1_canon:
        tj_c = d["Tamb_C"] + 2 * d["P_por_FET_W"] * d["RthHS"] \
            + d["P_por_FET_W"] * d["RthCS"] + d["P_por_FET_W"] * d["RthJC"]
        filas_q1.append({
            "FET": d["FET"], "P_por_FET_W": d["P_por_FET_W"],
            "Tj_C": round(tj_c, 1),
            "referencia": "POTENCIA_V7.md 9.2 (88,6-88,7 C)",
            "criterio_Tj_menor_140_C": bool(tj_c < 140)})
    # Peor caso en caliente aceptado D-024/D-025 (par back-to-back, 30 A)
    q1_hot = {
        "prototipo_IRFP4568_0V741": (0.741, 0.40),
        "V7B_IRFP4668_0V79": (0.79, 0.29),
    }
    for nombre, (vcaida, rthjc) in q1_hot.items():
        p_fet = vcaida * 30.0 / 2.0
        tj_c = 50.0 + 2 * p_fet * 2.0 + p_fet * 0.5 + p_fet * rthjc
        filas_q1.append({
            "FET": nombre, "P_por_FET_W": round(p_fet, 2),
            "Tj_C": round(tj_c, 1),
            "referencia": "D-024/D-025, Tamb 50 C, HS 2 K/W compartido",
            "criterio_Tj_menor_140_C": bool(tj_c < 140)})

    # Q2 durante la descarga: I(t) = V0/R * exp(-t/tau), P(t) = I^2 * Rds
    rds_q2, rd = 0.075, 33.0
    tau = (rd + rds_q2) * 6.6e-3
    v0 = 100.0
    i0 = v0 / (rd + rds_q2)
    p_q2_pico = i0 ** 2 * rds_q2
    e_q2 = 0.5 * 6.6e-3 * v0 ** 2 * (rds_q2 / (rd + rds_q2))
    q2 = {"I_pico_A": round(i0, 3), "P_pico_W": round(p_q2_pico, 3),
          "E_por_descarga_J": round(e_q2, 4),
          "Tj_pico_sobre_Tamb_C": round(p_q2_pico * (0.9 + 0.5 + 10.0), 2),
          "veredicto": "pulso de ms: la Tj sube <8 C sobre Tamb; Q2 no necesita "
                       "disipador grande"}
    # RD: energia del banco y potencia MEDIA DURANTE LA DESCARGA (canonica:
    # POTENCIA_V7.md: 50,5 W = 25,3 % de 200 W). Con reposo entre barridos baja.
    t5 = -tau * float(np.log(5.0 / v0))
    p_rd_pico = v0 ** 2 / rd
    e_banco = 0.5 * 6.6e-3 * v0 ** 2
    p_rd_media_descarga = e_banco / t5
    p_rd_media_reposo5s = e_banco / (t5 + 5.0)
    rd_row = {"P_pico_W": round(p_rd_pico, 1), "E_banco_J": round(e_banco, 1),
              "P_media_durante_descarga_W": round(p_rd_media_descarga, 1),
              "fraccion_nominal_200W_pct": round(100 * p_rd_media_descarga / 200, 1),
              "P_media_con_reposo_5s_W": round(p_rd_media_reposo5s, 2),
              "referencia": "POTENCIA_V7.md 9.2 (50,5 W; 25,3 %)",
              "criterio_menor_60_pct": bool(p_rd_media_descarga / 200 < 0.60)}
    # Banco: rizado durante el barrido (I ~ Isc hasta el codo)
    # dV/dt = I/C; el rizado de alta frecuencia lo absorbe el ESR (10 mOhm)
    i_riz = 30.0
    banco = {"dVdt_V_s": round(i_riz / 6.6e-3, 0),
             "P_ESR_pico_W": round(i_riz ** 2 * 0.01, 1),
             "veredicto": "el ESR de 10 mOhm disipa <10 W de pico durante ms; "
                          "sin calentamiento sostenido"}
    # Shunt 2 mOhm: deriva termica 25 ppm/C
    p_shunt = 30.0 ** 2 * 0.002
    shunt = {"P_a_30A_W": round(p_shunt, 2),
             "deriva_50C_pct": round(25e-6 * 50 * 100, 3),
             "veredicto": "1,8 W (<5 W nominales); la deriva aporta 0,125 % a la "
                          "cadena de corriente, incluida en el GUM"}
    resumen = {"Q1": filas_q1, "Q2_descarga": q2, "RD": rd_row,
               "banco_rizado": banco, "shunt": shunt,
               "supuestos": "Tamb campo 40 C / lab 25 C; RthHS Q1 2 K/W, Q2 10 K/W; "
                            "RthJC 0,40 (4568) / 0,29 (4668) K/W; sin FEM"}
    with open(os.path.join(RES, "termica_resumen.json"), "w") as fh:
        json.dump(resumen, fh, indent=2)
    print(json.dumps(resumen, indent=2))


if __name__ == "__main__":
    main()
