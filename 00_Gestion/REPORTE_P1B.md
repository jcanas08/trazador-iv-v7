# Reporte de fase P1b — esquemático de la placa única

**Fecha:** 2026-12-10 · **Rama:** `p1b-esquematico` (desde `v7-p1a`) · **Tag:** `v7-p1b`
**Gate:** G2a — ERC 0 errores, warnings triados, sin pines flotantes, B11 y errata 3
implementados, QA visual pasado.

## Entregables

| Entregable | Ruta | Estado |
|---|---|---|
| Proyecto KiCad 10 | `03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_pro` | Abre, exporta netlist y PDF |
| Hojas | `01_Input`, `02_Sense_I`, `03_Sense_V`, `04_ADC`, `05_Clock_Power`, `06_MCU`, `07_Power`, `08_Supplies`, `09_TestPoints` | 9 hojas + root |
| ERC | `03_Hardware/V7/placa_unica/ERC_P1B.rpt` | 0 errores / 0 warnings |
| Netlist | `03_Hardware/V7/placa_unica/netlist_p1b.net` | 163 redes, 275 componentes, sin aviso de anotación |
| PDF | `03_Hardware/V7/placa_unica/PDF/Trazador_V7A_Unica.pdf` | 10 páginas A1 |
| QA visual | `00_Gestion/qa_visual/p1b/` | 10 páginas + 4 recortes |
| Revisión | `03_Hardware/V7/placa_unica/REVISION_ESQUEMATICO.md` | Correcciones, triaje y pendientes |
| Generadores | `03_Hardware/V7/tools_p1b/{kgen,gen_sheets_p1b,edit_p1b}.py` | Reproducibles |

## Qué se construyó

- Integración de `Mod_MED_V7` (medida/control) con la hoja de potencia en una sola placa:
  entrada única J_PANEL/F1/D1, shunt 2 mΩ en PANEL+ con AMC3301, corte Q5/Q6, banco 6,6 mF,
  descarga Q2/RD1, drivers CA-IS3211, comparadores SAFE5/OV/OCP y lógica de enclavamiento.
- Buck de 12 V con LM5164 (UVLO 15 V, FB 100k/11k, L3 100 µH, PGOOD dividido) y LDO USB
  AP2112K-3.3 + OR ideal LM66100.
- 16 test points nuevos (TP4-TP6, TP12-TP25) y conector DS18B20 con pull-up.
- Correcciones de integración de §2 de `REVISION_ESQUEMATICO.md`: 20 puntos, entre ellos la
  unión HGND_I-SHUNT_PWR_N, GND1_HV, D22 en serie, snubber en Q5, LDO_OUT→DCDC_IN del AMC3301,
  AIN3→Vbanco, GPIO5 para DS18B20 y CMD/REV/RTC en GPIOs reales.

## Evidencia del gate

- ERC: 0 errores, 0 warnings (reporte 2026-12-10 01:53).
- Netlist: `PANEL+` (18 nodos), `SHUNT_PWR_N` (5), `SHUNT_HI`/`SHUNT_LO_S` (Kelvin), `HGND_I`
  unido por NT5, descarga fuera del shunt; `GND1_HV` con 21 nodos y sin unión a GND.
- Anotación: sin aviso tras normalizar designadores (Q5/Q6, R47-R89, C73-C98, PS3/PS4, J10-J12).
- QA visual: 10 páginas revisadas; sin defectos bloqueantes. Observaciones menores en 04/08
  documentadas en §10 de la revisión.

## Pendientes (no bloquean G2a)

- P1c: LCSC/stock/precio de las partes nuevas y CPL; huella real de la bornera 7,62 mm.
- P1d: térmica del shunt, DFMEA de las señales nuevas, GUM con UT381PV.
- P2a: colocar C72 junto a U2 y R53/C73 junto a Q5; creepage de las islas.

## Decisión de integración relevante

El handoff proponía re-anotar C1/C2/C3 → C50/C51/C52; esas referencias ya existen en `06_MCU`.
Se usaron C58/C59/C60 (siguientes libres tras C57) y se normalizaron todos los designadores.
Queda registrado en D-040 y en `REVISION_ESQUEMATICO.md`.
