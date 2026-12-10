# Estado V7 — matriz de evidencia P1 y riesgos residuales

**Fecha:** 2026-12-09 · **Cierre:** P0 (decisiones y consistencia) · **Regla:** no se declara
“100 % garantizado” ni “funcionalidad garantizada”. Cada requisito P1 tiene evidencia o una tarea
pendiente con dueño y fecha.

## 0. Estado P1a (2026-12-10)

- Arquitectura de la placa única P+S+C+X cerrada para captura: `ARQUITECTURA_P1.md`,
  `MAPA_NETS_P1.md`, `MECANICA_PROVISIONAL.md`.
- D-036 (shunt en PANEL+, un AMC3301, OCP sobre su salida), D-037 (contorno provisional 150×230 mm),
  D-038 (PCBA parcial) y D-039 (autonomía/visión) registradas; D-003 y D-017 enmendadas.
- B11 verificado contra datasheet: común operativo del AMC3301 −0,16…+1 V respecto a HGND; los
  100 V quedan sobre la barrera de 5 kVrms; la descarga del banco no pasa por el shunt.
- Área: 27.384 mm² necesarios; 100×150 no cabe (−50,6 %), 150×230 deja +17,8 %.
- QA visual: diagrama de bloques y plano de planta revisados en dos pasadas; sin defectos
  bloqueantes. Evidencia en `00_Gestion/qa_visual/p1a/`.
- Pendiente: P1d (simulaciones/DFMEA/error budget), P1e (ERC final, plan de ensayo, handoff P2).

## 0b. Estado P1b (2026-12-10)

- Esquemático único `03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_pro` con 9 hojas,
  275 componentes y 163 redes. ERC **0 errores / 0 warnings**; netlist exportado sin aviso de
  anotación; PDF de 10 páginas revisado con visión.
- B11 implementado y verificado en netlist: shunt 2 mΩ en PANEL+, Q5 drena SHUNT_PWR_N, NT5 une
  HGND_I al terminal del shunt, la descarga BANCO+→RD1→Q2→PGND no pasa por el shunt.
- Errata 3 de D-009 implementada: D22 en serie, snubber R53/C73 en SHUNT_PWR_N↔SRC_COM,
  R51/R52 110 Ω de apagado, R49 10 kΩ de pull-down y SAFE5 en el AND.
- D-033 implementada: GND1_HV para U19.3/4 y el divisor de Vbanco; atenuador de salida a GND.
- Correcciones de integración en D-040: entrada única, dos rieles aislados con nombre propio,
  LDO_OUT→DCDC_IN del AMC3301, AIN3=Vbanco, GPIO5 para DS18B20 (ADC_DRDY a GPIO37) y
  CMD_Q1/CMD_Q2/REV_FLAG/RTC en GPIOs reales.
- Evidencia: `ERC_P1B.rpt`, `netlist_p1b.net`, `PDF/Trazador_V7A_Unica.pdf`,
  `00_Gestion/qa_visual/p1b/`, `REVISION_ESQUEMATICO.md`, `00_Gestion/REPORTE_P1B.md`.
- Pendiente para P1c: LCSC/stock/precio de las partes nuevas y CPL; huella real de la bornera
  7,62 mm (placeholder Wuerth). Para P1d: térmica del shunt, DFMEA y GUM. Para P2a: creepage de
  HGND_I/SRC_COM/GND1_HV y colocación de C72 junto a U2.

## 0b-bis. Estado P1c (2026-12-10)

- BOM unificado de **136 líneas**: 88 OK con LCSC/stock, 30 de cobre (TP/NT), 15 excepciones
  heredadas/mecánicas y 3 con stock 0 y alternativa propuesta (C2, C33/C63, R29).
- Costo: componentes **80,09 USD/placa**; manual (PCB 150×230 estimado + stencil) **96,18
  USD/placa**, cabe en 100; PCBA parcial 122,38, no cabe. CPL de 106 líneas (86 SMT, 20 MANUAL)
  sin X/Y hasta P2a.
- Decisión D-041: U5/U22 pasan de LM5164 a **LM5169FNGUR** (C43351170, 5,0319 USD, stock 19,
  120 V/0,65 A, pinout LM5164, conserva PGOOD); carga de 3,3 V ≈215 mA media / 470 mA pico.
  C73/R53 corregidos a 10 nF 630 V film y 10 Ω 2 W 2512; L3 con huella de inductor; D3/J3/J5-J9
  poblados.
- Evidencia: `BOM_V7_UNIFICADO.csv`, `BOM_V7_UNIFICADO_verificado_final.csv`, `CPL_V7_P1C.csv`,
  `COSTO_P1C_ESCENARIOS.csv`, `00_Gestion/REPORTE_P1C.md`, `BOM_VERIFICACION_V7.md`.
- Pendiente: aprobación de la lista de excepciones; P1d debe medir la carga de 3,3 V y cerrar
  C2/C33/C63/R29 e inductores.

## 0b-ter. Estado P1d (2026-12-10)

- Simulaciones: errata 3 (Vds 89,5 V a 1 µH y 150,3 V a 5 µH), reversa (199 V en R2), surge
  (33 J a 100 V), térmica Q1 (88,7/104,5/106,8 °C, todas <140 °C), cadena (OCP 33,8 A, respuesta
  8,04 µs, headroom 25,5 %).
- GUM: **U(k=2) = 6,62 %** con UT381PV; la cadena sola da 0,94 %. Se declara caracterización, no
  exactitud (D-026); U≤3 % queda pendiente de un patrón calibrado.
- DFMEA de 14 modos en `07_Diseno_V7/DFMEA_V7.md`; RPN ≥80: F-04 ringing (96), F-09 térmica (96),
  F-07 firmware (84), F-02 OVP (81). Banderas rojas: Vds 150,3 V vs FET de 150 V, RD 50,5 W,
  LM5169 0,65 A.
- Figuras: 6, regeneradas y revisadas con visión; se corrigieron recortes, leyendas y la
  desincronización del GUM.
- Evidencia: `00_Gestion/REPORTE_P1D.md`, `07_Diseno_V7/DFMEA_V7.md`,
  `04_Simulacion/potencia_v7/resultados/*.json`, `04_Simulacion/potencia_v7/figuras/p1d_*.png`,
  `00_Gestion/qa_visual/p1d/`.
- Pendiente P1e: plan de ensayo de 22 puntos, calibración de dos puntos, IEC 60904-1 y handoff P2.

## 0c. Estado P1e (2026-12-10) — cierre P1

- P1b/P1c/P1d cerrados con evidencia: tags `v7-p1b`, `v7-p1c`, `v7-p1d`. El esquemático único
  tiene 275 componentes, 163 redes y **ERC 0 errores / 0 warnings**; el netlist no tiene avisos
  de anotación; el PDF de 10 páginas fue revisado con visión.
- BOM unificado de 136 líneas: 88 OK, 30 cobre, 15 excepciones heredadas/mecánicas y 3 con
  stock 0 y alternativa. Costo manual **96,18 USD/placa**; PCBA parcial 122,38 (no cabe en 100).
- Simulaciones y DFMEA: errata 3 (150,3 V a 5 µH), reversa (199 V), surge (33 J), térmica Q1
  (88,7/104,5/106,8 °C), OCP 33,8 A, 8,04 µs; 14 modos de fallo. Banderas rojas explicadas.
- GUM final: **U(k=2) = 6,62 %** con UT381PV (caracterización); con celda calibrada U_G≤1 % y
  traslado 1,0 % da **2,97 %**, en el límite de REQ-MET-04. La cadena sola da 0,94 %.
- Plan de ensayo de 22 puntos en `07_Diseno_V7/PLAN_ENSAYO_V7.md`; handoff en
  `00_Gestion/HANDOFF_P2.md`; ERC/PDF/tabla en `00_Gestion/qa_visual/p1e/`.
- Pendiente: aprobación de la lista de excepciones del BOM; P2b (ruteo) y P2c (paquete).
  P2a quedó cerrado el 2026-12-10. No se ordenó, no se pagó, no se fabricó.

## 0d. Estado P2a/P2b (2026-12-10)

- **P2a cerrado:** PCB `Trazador_V7A_Unica.kicad_pcb` de 150×230 mm, 4 capas, 275 componentes
  y 4 agujeros M3; colocación por hojas con empaquetado en rejilla de 0,5 mm; 0 solapes de
  courtyard y 0 violaciones de clearance HV/ISO tras las correcciones (R51/J11, R52/R49,
  R31/C42, R86/C86, R87/C87). Tag `v7-p2a`.
- **P2b en curso (gate no pasado):** netclasses HV 25 / ISO 16 / PWR 20 / CLK 18 / DIFF 10 /
  RF 2 / Default 51; `.kicad_dru` reparado y ampliado con reglas de neckdown (D-044). `kicad-ops
  board` detectó 3 solapes que `kicad-cli` no veía (D23/D24, Q2/U16, C58/H1) y se corrigieron.
  Ruteo asistido con Freerouting 2.6: **3763 pistas, 508 vías, 20 objetos no conectados (10
  nets) y 14 violaciones DRC** (8 errores: 5 clearance, 3 hole; 6 warnings). Sin tag `v7-p2b`.
- **D-042 (pin/pad):** `kicad-ops pinpad` 0.2.0 encontró el shield J4 (`S1` vs pads `SH`) y el
  pinout invertido de D23/D24 (MBR30200CT: 1=A1, 2=K, 3=A2). Se creó `Trazador_D_DualCC`,
  A1/A2→PGND y K→BANCO+, y se renumeraron los pads de J4 a `S1`. Verificación: ERC 0/0,
  `pinpad` PASS, `netdiff` 100 % (163/163 nets, 756/756 conexiones).
- **Auditoría integral P2b/P2c (2026-12-10):** `AUDITORIA_INTEGRAL_P2B.md` cierra `pinpad`,
  `netdiff`, lint (0 crítico / 0 error; 2 warnings por 154 componentes sin campo MPN/LCSC) y
  el DRC de colocación: 199 `silk_over_copper`, 0 clearance/cortos/courtyards. Del analizador
  de esquemático, 132 hallazgos: PP-001, RS-001 y VM-001 son falsos positivos demostrados;
  PU-001 (pull-up externo de `ADC_DRDY_F` en GPIO37) se verifica en bring-up. Suministro:
  U5/U22 LM5169FNGUR sin stock LCSC; DigiKey 296-LM5169FNGURCT-ND tiene 128 a 2,85 USD
  (costo manual ≈91,82 USD/placa con DigiKey). Ruteo asistido con Freerouting 2.6 sobre DSN,
  documentado como desviación de la regla manual (no hay GUI en la sesión); el mejor tablero
  queda con 20 no conectados y 8 errores DRC, por lo que el gate no se declara. Detalle en
  `REPORTE_P2B_RUTEO.md`.
- **Mod_MED_V7 (insumo D-018):** cerrado como caso de nivel 3 el 2026-12-10: ERC 0, DRC 0
  (306 unconnected), lint 0 crítico / 0 error, BOM 110/133 con LCSC verificado + 9 gaps,
  H1-H4/FID1-3 `board_only`, `pinpad` PASS. Evidencia en `Mod_MED_V7/05_Evidencia/` y
  `Mod_MED_V7/HANDOFF_RUTEO.md`; no se rutea como placa definitiva.
- **Auditoría integral 2026-12-10 (tarde):** **no lista para fabricar**. Potencia: 3,0 mm/1 oz
  ≈5,3 A y PGND 1,0 mm ≈2,4 A para 30 A; sin planos (capas internas con 755/659 pistas y 0
  zonas). Fanout: U7 QFN-56 P0,4 y J4 P0,5; 20 no conectados; via-in-pad 0,4/0,2 probado en J4
  da 27 violaciones; requiere 2 oz + pours de 10,7–16,4 mm y via-in-pad 0,45/0,2 (HDI) o revisar
  colocación. Esquemático: textos encimados en hojas 2–10. 3D: 39 huellas sin modelo. Detalle en
  `AUDITORIA_INTEGRAL_V7A_2026-12-10.md`.
- **R2 2026-12-10:** `Trazador_V7A_R2.kicad_pcb` 170×240, 4 capas, 2 oz exterior, bloques
  etiquetados y 12 zonas de potencia (GND In1, PGND In2, PANEL/BANCO/SHUNT/SRC F/B). DRC **0
  errores**, 39 warnings de serigrafía, **499 no conectados** de señal. Es plano de planta y
  potencia, no ruteo final. Ver `REPORTE_R2_2026-12-10.md`.
- **Pendiente:** rediseñar potencia y fanout, corregir textos del esquemático, rutear las 10
  nets restantes y DRC 0/0; luego P2c (Gerbers/CPL/STEP/PEDIDO_LISTO). No se ordenó, no se pagó,
  no se fabricó.
- **Evidencia:** `00_Gestion/REPORTE_PINPAD_2026-12-10.md`, `REPORTE_P2B_REGLAS.md`,
  `AUDITORIA_INTEGRAL_P2B.md`, `00_Gestion/qa_visual/p2b/`, `00_Gestion/DECISIONES.md` D-042.

## 1. Matriz de evidencia P1

| Requisito | Evidencia disponible | Estado | Qué falta / dueño / fecha |
|---|---|---|---|
| REQ-EL-01 | Diseño 0–100 V/30 A; esquemático único 275 comps/163 nets, ERC 0/0; simulación de conmutación y PDF de 10 páginas | Diseño verificado en ERC | Ensayo a 85 V/30 A y layout; P2; 2027-01-31 |
| REQ-EL-02 | Simulación de 8 casos; 428–8030 puntos a 64 kSPS | Simulación | Panel real y IEC 60904-1 al doble de velocidad; P2; 2027-02-28 |
| REQ-EL-05 | D-015: 5–200 ms, ≥200 puntos, 64 kSPS, timeout 200 ms | Simulación | Verificación en prototipo; P2; 2027-02-28 |
| REQ-MET-01 | DS18B20 C9753 (±0,5 °C); G pendiente de celda UAM (D-026) | Parcial | Certificado y dos puntos de G; solicitante; 2027-01-15 |
| REQ-MET-03 | Descarga simulada 330–654 ms; RD 33 Ω/200 W; SAFE5 | Simulación | Ensayo de descarga y banco <5 V; P2; 2027-01-31 |
| REQ-MET-04 | GUM: caracterización con UT381PV U(k=2) = 6,62 %; con celda U_G≤1 % y traslado 1,0 % da 2,97 % (PLAN_ENSAYO_V7.md, gum_resultado.json) | Parcial (caracterización) | Confirmar patrón calibrado o declarar caracterización; solicitante; 2027-01-15 |
| REQ-SEG-01 | AMC3301/AMC1311 + CA-IS3211; GND1_HV implementado (D-033); NT1 única unión a PGND; ERC 0/0 | Diseño verificado en ERC | Layout, creepage y hipot; P2; 2027-01-31 |
| REQ-SEG-02 | RD, Q2 IRFP250N, bleed 4×100 kΩ, testigo; simulación | Simulación | Ensayo de descarga y testigo; P2; 2027-01-31 |
| REQ-SEG-03 | KLKD030 30 A/600 VDC; OV 100,0 V; TVS SMCJ110A | Diseño/BOM | Ensayo de surge a 85 V y 100 V; P2; 2027-01-31 |
| REQ-SEG-08 | V7-B: IRFP4668 200 V con enclavamiento Vbanco<5 V (D-009/D-025); prototipo 150 V | Datasheet + simulación | Ensayo de apertura y polaridad inversa; P2; 2027-01-31 |
| REQ-HW-01 | D-010: 3× C134576 2200 µF/100 V; 33 J a 100 V | Diseño/BOM | Surge del banco; P2; 2027-01-31 |
| REQ-HW-02 | AMC3301, AMC1311B, ADS131M04, LM5169, B0303S; BOM 136 líneas (88 OK); netlist 275/163 | Diseño/BOM verificado | Layout y EMC; P2; 2027-02-28 |
| REQ-HW-03 | ESP32-S3FH4R2 C3013940 | Diseño | Bring-up; P2; 2027-02-28 |
| REQ-HW-04 | Firmware mínimo de bring-up (D-019) | Pendiente | CSV crudo y metadatos; P2; 2027-02-28 |
| REQ-COST-01 | BOM 136 líneas, componentes 80,09 USD/placa; manual 96,18 con PCB 150×230 estimado (D-041) | Verificado (manual) | Cotización real de PCB/ensamble y envío; P2c; 2027-01-31 |
| REQ-EMC-01 | D-027: pre-compliance, no certificación | Pendiente | Plan conducido/radiado y ensayo; P2; 2027-02-28 |
| REQ-SEG-04 | D-020: IP67 solo en V7-B; prototipo sin sellado | Diferido | V7-B; P3; 2027-06-30 |
| REQ-SEG-06 | Calibración trazable solo si hay dictamen RETIE | Diferido | Laboratorio ONAC; P3; según dictamen |
| REQ-COST-01 V7-B | D-021: PCBA 140–160 USD | Diferido | V7-B; P3; 2027-06-30 |

## 2. Riesgos residuales

| Riesgo | Impacto | Mitigación | Dueño | Revisión |
|---|---|---|---|---|
| D-009: errata 3 e interlock pendientes | El BOM no se congela; el FET de V7-B queda a 0 % de margen si el interlock falla | Implementar snubber en Q1A, D_G1 en serie, enclavamiento Vbanco<5 V y ensayo de polaridad inversa | Diseño/ensayo | 2027-01-31 |
| Polaridad inversa + banco cargado: 199,4 V en un FET | IRFP4668 200 V a 0 % de margen; IRFP4568 150 V en avalancha | Enclavamiento duro Vbanco<5 V + ensayo; riesgo aceptado y documentado (D-009) | Diseño/ensayo | 2027-01-31 |
| Plan de ensayo de 22 puntos escrito (P1e) | Criterio operativo en PLAN_ENSAYO_V7.md; ejecución en prototipo | Plan listo, ensayo pendiente | Ensayo/P2; dueño Atenea/solicitante; 2027-01-15 |
| D-026: celda de referencia UAM sin confirmar | Sin G ≤1 % no se verifica U(k=2) ≤3 % | Confirmar celda, certificado y dos puntos; si no, caracterización | Solicitante | 2027-01-15 |
| ERC final 0/0; 20 unconnected y 14 violaciones DRC en el ruteo parcial | El esquemático no se congela hasta cerrar P2b; la serigrafía no es eléctrica | Rutear las 10 nets restantes y corregir NT2/NT4/NT5; evidencia en `REPORTE_P2B_RUTEO.md` | Layout/P2 | 2027-01-31 |
| PCB definitiva antes de cerrar arquitectura/precios/simulaciones | Repetir el ciclo de placas “intento” | D-034: no fabricar hasta cerrar D-009/errata 3, BOM P+S+C+X verificado, simulaciones y ERC/DRC | Solicitante | 2027-01-31 |
| Surge del banco C134576 a 85/100 V | La TVS no es dump; riesgo de sobretensión | Ensayo de surge y secuencia estricta | Ensayo/P2 | 2027-01-31 |
| Apertura de Q1 a 30 A con 5 µH | Avalancha/SOA en V7-B | Ensayo de apertura y cable ≤2 m/1 µH en prototipo | Ensayo/P2 | 2027-01-31 |
| EMC pre-compliance | Ruido de conmutación en la medida | Plan conducido/radiado y layout | Ensayo/P2 | 2027-02-28 |
| Segundas fuentes B1212S/RD/Q1/fusible | Parada de producción si LCSC se agota | Calificar alternativas antes de V7-B | Compras | 2027-02-28 |
| Desembolso JPCC | Cronograma en espera | Replantear fechas al confirmar desembolso | JPCC/solicitante | 2027-01-31 |

## 3. Regla de comunicación

- Prohibido: “100 % garantizado”, “funcionalidad garantizada”.
- Usar: “verificado por datasheet”, “verificado en simulación”, “verificado en BOM/ERC”,
  “pendiente de ensayo” o “diseñado para”.
- Este archivo se actualiza al cerrar cada ensayo o al cambiar un riesgo.
