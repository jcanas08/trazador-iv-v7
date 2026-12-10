#!/usr/bin/env python3
"""Consolida los numeros que cita el informe en una sola tabla verificable."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "resultados"
topo = json.loads((RES / "resumen_topologias.json").read_text())
cur = json.loads((RES / "resumen_curvas.json").read_text())
ap = json.loads((RES / "resumen_apertura.json").read_text())

rows = [
    # topologia, descarga, t_desc_ms, vbank_final, ipanel_final_A, panel_aislado, vds_q1_max, vds_q2_off, nota
    ("T1 original (Q1 retorno)", "NO", "", topo["A"]["vbank_final"], topo["A"]["ipanel_final"],
     "NO", "0,62 (par)", "100", "banco atrapado; RD descarga el panel"),
    ("T2 variante B (Q1 panel+)", "SI", topo["B"]["t_desc_ms"], topo["B"]["vbank_final"],
     topo["B"]["ipanel_final"], "SI", topo["B"]["vds_a_off_max"], "100", "cumple todo"),
    ("T3 Q1 panel+ / Q2 retorno / RD fija (Q2 cerrado)", "parcial", "", topo["C1"]["vbank_max"],
     topo["C1"]["ipanel_final"], "SI", 99.08, "100", "Voc truncado a 93,7 V; carga +15%"),
    ("T3b idem, Q2 abierto", "NO", "", topo["C2"]["vcap_final"], topo["C2"]["ipanel_final"],
     "SI", topo["C2"]["vds_a_off_max"], "99,3", "el banco no se carga; RD hace de carga"),
    ("T4 Q1 retorno + Q3/RD en el banco", "SI", topo["D"]["t_desc_ms"], topo["D"]["vcap_final"],
     topo["D"]["ipanel_final"], "NO", "99,3 (par)", "99,4", "banco- termina en +99,3 V"),
    ("T5 Q1 en retorno del panel + Q3/RD", "SI", topo["F"]["t_desc_ms"], topo["F"]["vcap_final"],
     topo["F"]["ipanel_final"], "NO", "99,3 (par)", "100", "panel- termina en -99,3 V"),
]
head = "topologia;descarga;t_desc_ms;vbank_final_V;ipanel_final_A;panel_aislado;vds_q1_max_V;vds_q2_off_V;nota"
lines = [head] + [";".join(str(x) for x in r) for r in rows]
(RES / "TABLA_TOPOLOGIAS.csv").write_text("\n".join(lines) + "\n")

ap_rows = ["caso;snubber;L_uH;vds_q1a_max_V;vpvp_max_V;E_ind_mJ"]
for k, v in ap.items():
    L = 5 if k in ("O5", "O6") else 1
    ap_rows.append(f"{k};{v.get('i_antes_A','')};{L};{v['vds_q1a_max_V']};{v['vpvp_max_V']};{v['E_ind_mJ']}")
(RES / "TABLA_APERTURA.csv").write_text("\n".join(ap_rows) + "\n")

cur_rows = ["topologia;t_40V_ms;t_80V_ms;vcap_max_V;ip_medio_A"]
for k, v in cur.items():
    cur_rows.append(f"{k};{v['t_40V_ms']};{v['t_80V_ms']};{v['vbank_max']};{v['ip_mean_0_60ms']}")
(RES / "TABLA_CURVA.csv").write_text("\n".join(cur_rows) + "\n")

print(open(RES / "TABLA_TOPOLOGIAS.csv").read())
print(open(RES / "TABLA_APERTURA.csv").read())
print(open(RES / "TABLA_CURVA.csv").read())
