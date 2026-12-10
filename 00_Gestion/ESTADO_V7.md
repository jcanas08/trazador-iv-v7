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
- Pendiente: P1b (esquemático único), P1c (BOM unificado), P1d (simulaciones/DFMEA/error budget),
  P1e (ERC final, plan de ensayo, handoff P2).

## 1. Matriz de evidencia P1

| Requisito | Evidencia disponible | Estado | Qué falta / dueño / fecha |
|---|---|---|---|
| REQ-EL-01 | Diseño 0–100 V/30 A; atenuador 0,5 en BOM; ERC 0 errores; simulación de conmutación | Parcial | Ensayo a 85 V y 30 A, layout; ensayo/P2; 2027-01-31 |
| REQ-EL-02 | Simulación de 8 casos; 428–8030 puntos a 64 kSPS | Simulación | Panel real y IEC 60904-1 al doble de velocidad; P2; 2027-02-28 |
| REQ-EL-05 | D-015: 5–200 ms, ≥200 puntos, 64 kSPS, timeout 200 ms | Simulación | Verificación en prototipo; P2; 2027-02-28 |
| REQ-MET-01 | DS18B20 C9753 (±0,5 °C); el equipo comprado hallado es UNI-T UT381PV (±5 % rdg), no un patrón calibrado | Parcial | Confirmar patrón calibrado o declarar caracterización; solicitante; 2027-01-15 |
| REQ-MET-03 | Descarga simulada 330–654 ms; RD 33 Ω/200 W; SAFE5 | Simulación | Ensayo de descarga y banco <5 V; P2; 2027-01-31 |
| REQ-MET-04 | Presupuesto GUM: con G ±2 % da 3,88 %; el UT381PV ±5 % no permite U(k=2) ≤3 % | Abierto | Fallback: caracterización, no exactitud (D-026); solicitante; 2027-01-15 |
| REQ-SEG-01 | AMC3301/AMC1311 + CA-IS3211; GND1 al 0 V aislado (D-033); ERC 0 errores, 8 warnings por triar | Diseño | Layout, creepage y ensayo de aislamiento; P2; 2027-01-31 |
| REQ-SEG-02 | RD, Q2 IRFP250N, bleed 4×100 kΩ, testigo; simulación | Simulación | Ensayo de descarga y testigo; P2; 2027-01-31 |
| REQ-SEG-03 | KLKD030 30 A/600 VDC; OV 100,0 V; TVS SMCJ110A | Diseño/BOM | Ensayo de surge a 85 V y 100 V; P2; 2027-01-31 |
| REQ-SEG-08 | V7-B: IRFP4668 200 V con enclavamiento Vbanco<5 V (D-009/D-025); prototipo 150 V | Datasheet + simulación | Ensayo de apertura y polaridad inversa; P2; 2027-01-31 |
| REQ-HW-01 | D-010: 3× C134576 2200 µF/100 V; 33 J a 100 V | Diseño/BOM | Surge del banco; P2; 2027-01-31 |
| REQ-HW-02 | AMC3301, AMC1311B, ADS131M04, B0303S; BOM 49/49 | Diseño/BOM | Layout y EMC; P2; 2027-02-28 |
| REQ-HW-03 | ESP32-S3FH4R2 C3013940 | Diseño | Bring-up; P2; 2027-02-28 |
| REQ-HW-04 | Firmware mínimo de bring-up (D-019) | Pendiente | CSV crudo y metadatos; P2; 2027-02-28 |
| REQ-COST-01 | BOM 49 líneas, 47,07 USD/placa q1, 0 problemas (D-029) | Verificado | PCB, esténcil y envío por cotizar; P2; 2027-01-31 |
| REQ-EMC-01 | D-027: pre-compliance, no certificación | Pendiente | Plan conducido/radiado y ensayo; P2; 2027-02-28 |
| REQ-SEG-04 | D-020: IP67 solo en V7-B; prototipo sin sellado | Diferido | V7-B; P3; 2027-06-30 |
| REQ-SEG-06 | Calibración trazable solo si hay dictamen RETIE | Diferido | Laboratorio ONAC; P3; según dictamen |
| REQ-COST-01 V7-B | D-021: PCBA 140–160 USD | Diferido | V7-B; P3; 2027-06-30 |

## 2. Riesgos residuales

| Riesgo | Impacto | Mitigación | Dueño | Revisión |
|---|---|---|---|---|
| D-009: errata 3 e interlock pendientes | El BOM no se congela; el FET de V7-B queda a 0 % de margen si el interlock falla | Implementar snubber en Q1A, D_G1 en serie, enclavamiento Vbanco<5 V y ensayo de polaridad inversa | Diseño/ensayo | 2027-01-31 |
| Polaridad inversa + banco cargado: 199,4 V en un FET | IRFP4668 200 V a 0 % de margen; IRFP4568 150 V en avalancha | Enclavamiento duro Vbanco<5 V + ensayo; riesgo aceptado y documentado (D-009) | Diseño/ensayo | 2027-01-31 |
| Plan de ensayo de 22 puntos sin escribir | No hay criterio operativo para el prototipo | Criterios en POTENCIA_VERIFICACION; plan en P1/P2 (D-032) | Atenea/solicitante | 2027-01-15 |
| D-026: referencia de G sin confirmar | El UT381PV hallado es ±5 %, no un patrón calibrado; sin G ≤1 % no se declara exactitud | Confirmar celda/piranómetro con certificado o declarar caracterización | Solicitante | 2027-01-15 |
| ERC: 8 advertencias (huellas y GND1) | No se congela el esquemático | Corregir bibliotecas y GND1 al 0 V aislado (D-033); re-correr ERC | Layout/P2 | 2026-12-31 |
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
