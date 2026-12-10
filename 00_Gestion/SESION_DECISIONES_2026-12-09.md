# Sesión de decisiones y consistencia V7 — 2026-12-09

**Participantes:** Juan Esteban Cañas Gómez (solicitante), Atenea (asistente).
**Alcance:** P0 — decisiones, consistencia documental, BOM, gobernanza y publicación del árbol.
**Fuera de alcance:** ruteo, Gerbers, fabricación, compras, push no autorizado.
**Estado:** P0 documental cerrado. **D-034 (compuerta de fabricación) sigue cerrada: no hay PCB
definitiva.**

## 1. Decisiones tomadas

| ID | Tema | Estado |
|---|---|---|
| D-018 | Una sola PCB P+S+C+X; Mod_MED_V7 y la hoja de potencia son insumos | CERRADA |
| D-019 | Alcance V7-A: hardware + firmware mínimo de bring-up + plan de ensayo | CERRADA |
| D-020 | Prototipo híbrido de banco; V7-B de campo después de las verificaciones | CERRADA CON PENDIENTE |
| D-021 | Ensamble manual en prototipo (100 USD); PCBA en V7-B (140–160 USD) | CERRADA |
| D-022 | 5 PCB (4 JPCC + 1 respaldo); fechas provisionales por desembolso | CERRADA CON PENDIENTE |
| D-023 | Tapas de 100 V en prototipo y V7-B; ensayo práctico a 85 V | CERRADA |
| D-024 | Caída en caliente 0,741 V aceptada (0,6 V objetivo; ≤0,75 V prototipo, ≤0,80 V V7-B) | CERRADA |
| D-025 | Q1 V7-B = IRFP4668PBF 200 V con enclavamiento Vbanco<5 V; riesgo 199,4 V documentado | CERRADA (enmendada) |
| D-026 | G con celda calibrada del laboratorio UAM; dos puntos; revisión 2027-01-15 | CERRADA CON PENDIENTE |
| D-027 | EMC: pre-compliance, no certificación; si JPCC lo exige, fase aparte | CERRADA |
| D-028 | Prototipo con stock LCSC; segundas fuentes para V7-B; revisión 2027-02-28 | CERRADA CON PENDIENTE |
| D-029 | BOM canónico de 49 líneas; 47,07 USD/placa q1 (235,36 USD/5; 0 problemas) | CERRADA |
| D-030 | Test points/net ties manuales; no se inventan PNs; CPL solo con PN | CERRADA |
| D-031 | Matriz de evidencia P1 + riesgos residuales; prohibido “100 % garantizado” | CERRADA |
| D-032 | Criterios del plan de ensayo (22 puntos, GUM, dos puntos, IEC 60904-1); plan en P1/P2 | CERRADA CON PENDIENTE |
| D-033 | ERC: corregir 7 huellas y GND1 al 0 V aislado; revisión 2026-12-31 | CERRADA CON PENDIENTE |
| D-034 | No hay PCB definitiva hasta cerrar arquitectura, BOM, simulaciones y ERC/DRC | CERRADA |
| D-035 | Reemplazo del árbol por el estado local corregido; tag y push | CERRADA |
| D-009 | Variante B aprobada con errata 3; Q2 IRFP250N; prototipo Q1 150 V / V7-B 200 V | CERRADA CON PENDIENTE |

**Enmiendas de la sesión:** D-005 (excepción R1/R2 local/Mouser/DigiKey, C1), D-009 (investigación
D-009 y errata 3), D-010 (confirmada, 6,6 mF), D-013 (protección y segundas fuentes), D-015
(5–200 ms/64 kSPS), D-016 (DS18B20 en GPIO5), D-017 (TLV3201 para OCP), D-025 (200 V con
enclavamiento). **Confirmaciones:** D-010, D-016, D-017 y B8 (aislamiento funcional en V7,
reforzado en V8).

## 2. Archivos modificados o creados

- `00_Gestion/`: `DECISIONES.md`, `ROADMAP.md`, `ESTADO_V7.md`, `INVESTIGACION_D009_2026-12-10.md`,
  `SESION_DECISIONES_2026-12-09.md`, `HANDOFF_P1.md`, `ESTRUCTURA.md`,
  `backup_decisiones_2026-12-09/`.
- `07_Diseno_V7/`: `REQUISITOS_V7.md` (v1.18), `POTENCIA_V7.md`, `POTENCIA_VERIFICACION.md`,
  `ARQUITECTURA_BLOQUES_V7.md`, `ESTIMACION_COSTO_PLACA.md`, `BOM_POTENCIA_V7.csv`,
  `BOM_POTENCIA_V7_verificado.csv`.
- `04_Simulacion/`: `potencia_v7/d009_investigacion/` (7 topologías, apertura, reversa, resultados),
  `potencia_v7/resultados/`, `modelos/IRFP4568PBF/specs.json` (Ciss 10,47 nF).
- `README.md`, `.gitignore`; `08_Informes/2026-11_Informe_V6_V7/RECUENTO_HARDWARE_2026-11-04.md`
  (movido desde la raíz).
- `Mod_MED_V7/README.md` y `Mod_MED_V7/Manufacturing/Assembly/BOM_VERIFICACION.md` (repo local
  independiente; respaldados, no versionados en el árbol raíz).

## 3. Auditoría de consistencia (10 checks)

| # | Check | Resultado | Nota |
|---|---|---|---|
| 1 | REQ-EL-05 único | **PASS** | 25 kSPS: 0 ocurrencias; 130 ms solo como valor histórico rechazado; canónico 5–200 ms/64 kSPS |
| 2 | D-009 coherente | **PASS** | Q2 IRFP250NPBF en DECISIONES, POTENCIA y BOM; Q1 4568/4668; errata 3 y estado aprobado |
| 3 | OCP coherente | **PASS** | TLV3201 en D-017, POTENCIA H-14/P7 y BOM U17 C105188 |
| 4 | BOM y costo | **PASS** | 49 líneas, verificador 0 problemas, 235,36 USD/5 = 47,07/placa; suma exacta LCSC 47,08 (redondeo 0,01) |
| 5 | Cadena de suministro | **PASS con excepción** | 49/49 con LCSC; F1 stock 5; R1/R2 excepción C1; segundas fuentes D-028 para V7-B |
| 6 | Arquitectura | **PASS** | Una sola PCB P+S+C+X; “placa completa” definida; Mod_MED_V7 es insumo |
| 7 | ERC | **PASS con pendiente** | 0 errores, 8 advertencias triadas (D-033); corrección 2026-12-31 |
| 8 | Decisiones | **PASS** | Ninguna ABIERTA sin dueño/fecha; D-009/D-026/D-032/D-033 con dueño y revisión |
| 9 | Costo/ensamble | **PASS** | D-021 manual en prototipo; REQ-COST-01 por etapa; D-034 condiciona la fabricación |
| 10 | Promesas | **PASS** | “100 % garantizado” solo aparece en la regla que lo prohíbe (D-031/ESTADO_V7) |

## 4. Riesgos residuales

| Riesgo | Impacto | Mitigación | Dueño | Revisión |
|---|---|---|---|---|
| D-009 errata 3 e interlock | BOM no congelado; FET a 0 % de margen si falla el interlock | Snubber Q1A, D_G1 en serie, Vbanco<5 V, ensayo | Diseño/ensayo | 2027-01-31 |
| Polaridad inversa + banco cargado (199,4 V) | IRFP4668 200 V al límite; IRFP4568 en avalancha | Enclavamiento duro + ensayo; riesgo aceptado | Diseño/ensayo | 2027-01-31 |
| D-026 celda UAM | Sin G ≤1 % no se verifica U(k=2) ≤3 % | Confirmar celda, certificado y dos puntos | Solicitante | 2027-01-15 |
| ERC 8 advertencias | No se congela el esquemático | Huellas + GND1 al 0 V aislado (D-033) | Layout/P2 | 2026-12-31 |
| Surge del banco | La TVS no es dump | Ensayo a 85/100 V | Ensayo/P2 | 2027-01-31 |
| Apertura de Q1 30 A/5 µH | Avalancha/SOA | Ensayo y cable ≤2 m/1 µH | Ensayo/P2 | 2027-01-31 |
| EMC | Ruido de conmutación | Pre-compliance D-027 | Ensayo/P2 | 2027-02-28 |
| Segundas fuentes | Parada si LCSC se agota | D-028 | Compras | 2027-02-28 |
| PCB definitiva antes de cerrar | Repetir placas “intento” | D-034 | Solicitante | 2027-01-31 |
| JPCC sin desembolso | Cronograma en espera | Replantear fechas | JPCC/solicitante | 2027-01-31 |

## 5. Decisiones diferidas con dueño y fecha

- **D-009:** errata 3 (snubber en Q1A, D_G1 en serie, interlock Vbanco<5 V, Ciss 10,47 nF,
  redacción P2) y ensayos de apertura/polaridad inversa — diseño/ensayo — **2027-01-31**.
- **D-020:** V7-B de campo — después de la validación del prototipo — **2027-06-30**.
- **D-022:** calendario JPCC — solicitante/JPCC — **2027-01-31**.
- **D-026:** celda calibrada UAM — solicitante — **2027-01-15**.
- **D-028:** segundas fuentes — compras/diseño — **2027-02-28**.
- **D-032:** plan de ensayo detallado — Atenea/solicitante — **2027-01-15**.
- **D-033:** corrección de huellas y GND1 — layout/P2 — **2026-12-31**.

## 6. Cierre

- **P0 documental cerrado.** La compuerta de fabricación **D-034** permanece cerrada: no se manda
  ninguna PCB definitiva a fabricar.
- **Commit/tag:** `v7-p0-decisiones` sobre la rama `master` (hash en `git log`); push a `origin`
  verificado.
- **Siguiente fase:** `HANDOFF_P1.md`.
