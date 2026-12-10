# Investigación D-009 — corte bidireccional y descarga del banco

Evidencia de la investigación independiente pedida para cerrar D-009. **No modifica** el PCB, los
Gerbers, el esquemático ni los documentos oficiales. El informe está en
`00_Gestion/INVESTIGACION_D009_2026-12-10.md`.

## Contenido

| Archivo | Qué hace |
|---|---|
| `gen_netlists.py` | Genera los 6 netlists de topologías (T1, T2, T3-cerrado, T3-abierto, T4, T5) |
| `run_sims.py` | Corre ngspice y resume Vbanco/Ipanel/Vds/tiempos en `resultados/resumen_topologias.json` |
| `analiza_curvas.py` | Compara tiempos de carga y Voc alcanzado (`resumen_curvas.json`) |
| `gen_apertura.py` / `run_apertura.py` | Apertura de Q1 con 30 A: 7 variantes de snubber/cable (`resumen_apertura.json`) |
| `gen_reversa.py` | Bloqueo en apagado en los tres sentidos (R1/R2/R3) |
| `resume_tablas.py` | Consolida `TABLA_TOPOLOGIAS.csv`, `TABLA_APERTURA.csv`, `TABLA_CURVA.csv` |
| `netlists/` | Netlists generados (ngspice-47) |
| `resultados/` | Resúmenes JSON/CSV y tablas citadas en el informe; los CSV crudos `topo_*`, `apertura_*` y `reversa_*` no se versionan (se regeneran con los scripts) |

## Reproducir

```bash
cd 04_Simulacion/potencia_v7/d009_investigacion
python3 gen_netlists.py && python3 run_sims.py && python3 analiza_curvas.py
python3 gen_apertura.py && python3 run_apertura.py
python3 gen_reversa.py
for c in R1 R2 R3; do (cd netlists && ngspice -b reversa_$c.cir); done
python3 resume_tablas.py
```

## Modelo y límites

- MOSFET nivel B/C: switch con Ron (5,9 mΩ Q1 / 75 mΩ Q2), Roff 1 GΩ, diodo de cuerpo y
  Cgs/Cgd/Cds del datasheet (IRFP4568: Ciss 10,47 nF, Coss 977 pF, Crss 203 pF). **No modela
  avalancha**; los picos de Vds comparan configuraciones, no predicen vida del FET.
- Panel de un diodo (forma estable), 10 A/100 V salvo la apertura (30 A/40 V).
- Banco 6,6 mF + ESR 10 mΩ; shunt 2 mΩ en el retorno; RD 33 Ω.
- Sin modelo del CA-IS3211 ni del B1212S: la compuerta es una fuente 0/12 V referenciada al surtidor.
- `.options method=gear` para la convergencia con nodos flotantes.

## Resultado en una línea

Sólo la variante B (Q1 en `PANEL+`, `BANCO−`=`PGND`, Q2/RD en derivación sobre el banco) descarga el
banco a 0,72 V en 652 ms, deja el panel aislado (0,1 µA) sin flotar `BANCO−` y mantiene válida la
medida de Vbanco. Las otras seis topologías fallan al menos un requisito.
