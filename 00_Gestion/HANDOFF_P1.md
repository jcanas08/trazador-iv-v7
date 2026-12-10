# Handoff P1 — Trazador I-V V7

**Fecha:** 2026-12-09 · **Origen:** sesión P0 (decisiones y consistencia) · **Estado:** P0
documental cerrado; **D-034 cerrada: no hay PCB definitiva ni fabricación**.

## 1. Estado de entrada

- Arquitectura: **una sola PCB P+S+C+X** (D-018); `Mod_MED_V7` y la hoja de potencia son insumos.
- Prototipo V7-A: banco fijo 6,6 mF/100 V (D-010), cadena AMC3301/AMC1311B/ADS131M04, ESP32-S3,
  ensamble manual (D-021), techo 100 USD.
- **D-009 aprobada con errata 3**: variante B (Q1 en panel+, BANCO−=PGND, Q2/RD en banco), Q2
  IRFP250N 200 V, Q1 2× IRFP4568 150 V en prototipo / 2× IRFP4668 200 V en V7-B con enclavamiento
  Vbanco<5 V. Riesgo residual 199,4 V documentado.
- BOM canónico del bloque de potencia: **49 líneas, 0 problemas, 47,07 USD/placa q1** (235,36 USD/5).
  **No** es aún el BOM de la placa completa P+S+C+X.
- ERC de potencia: **0 errores, 8 advertencias** (7 de huellas + GND1); triaje D-033, corrección
  pendiente.
- G: celda calibrada del laboratorio UAM por confirmar (D-026); sin ella no se declara exactitud.

## 2. Qué está decidido y no se reabre sin causa

D-018 (una PCB), D-019 (alcance V7-A), D-020 (prototipo híbrido), D-021 (ensamble manual/PCBA),
D-023 (tapas 100 V, ensayo 85 V), D-024 (caída 0,741 V aceptada), D-025 (Q1 V7-B 200 V con
enclavamiento), D-026 (G UAM), D-027 (EMC pre-compliance), D-028 (segundas fuentes para V7-B),
D-029 (BOM canónico), D-030 (excepciones manuales), D-031 (matriz de evidencia), D-032 (criterios
del plan de ensayo), D-033 (ERC/GND1), D-034 (compuerta de fabricación), D-035 (publicación P0).

## 3. Tareas P1

1. **Errata 3 de D-009 en el esquemático:** snubber 10 Ω + 10 nF en **Q1A (PANEL+↔SRC_COM)**;
   `D_G1` BAT54 en **serie** con `R_G_ON` 10 Ω; enclavamiento duro **Vbanco<5 V** antes de conectar
   el panel; Ciss 10,47 nF en modelo/notas; corregir la redacción de P2. Re-correr ERC/DRC. No rutear
   ni fabricar.
2. **BOM completo P+S+C+X:** unificar el BOM de potencia (49 líneas) con el de medida/control
   (AMC3301, AMC1311B, ADS131M04, ESP32-S3, etc.); verificar LCSC/JLC, stock y precios; actualizar
   `ESTIMACION_COSTO_PLACA.md` y REQ-COST-01. La cifra del bloque de potencia no es la de la placa
   completa.
3. **D-026:** confirmar celda de referencia calibrada de la UAM (modelo, certificado vigente, fecha),
   calibración de dos puntos; si no hay celda, declarar caracterización y no exactitud.
4. **D-032:** escribir el plan de ensayo de 22 puntos, presupuesto GUM, calibración de dos puntos e
   IEC 60904-1 al doble de velocidad.
5. **D-033:** agregar `ModP_Local`, corregir huellas `TerminalBlock_bornier-*`, referenciar GND1 al
   0 V aislado (B0303S/HGND), no a GND; re-correr ERC hasta 0 errores y warnings triados.
6. **DFMEA/riesgos:** actualizar `ESTADO_V7.md` con la errata 3, el caso 199,4 V, el surge y la EMC.
7. **Simulaciones de arquitectura:** D-009 ya está; faltan térmica, surge y EMC pre-compliance.
8. **Segundas fuentes D-028:** B1212S Mornsun/DigiKey, RD 33 Ω/200 W, Q1 IRFP4668, fusible
   KLKD030 DigiKey; R1/R2 por compra local/Mouser/DigiKey (C1).

## 4. Puertas de aceptación

- **D-034:** no se fabrica hasta que (a) todas las decisiones de arquitectura estén cerradas o con
  pendiente aprobado; (b) el BOM P+S+C+X esté unificado y verificado con precios/stock; (c) las
  simulaciones de arquitectura estén completas; (d) ERC/DRC no tengan warnings sin explicar.
- **Costo:** prototipo V7-A <100 USD con ensamble manual; V7-B 140–160 USD con PCBA.
- **Metrología:** G con certificado y dos puntos; U(k=2) ≤3 % en Pmax.
- **Seguridad:** D-009 errata 3 implementada; ensayo de apertura 30 A/5 µH y polaridad inversa;
  GND1 aislada; OCP TLV3201.

## 5. Archivos que debe leer la próxima sesión

1. `00_Gestion/DECISIONES.md` — registro D-001…D-035.
2. `00_Gestion/ESTADO_V7.md` — matriz de evidencia P1 y riesgos.
3. `00_Gestion/INVESTIGACION_D009_2026-12-10.md` — veredicto y 5 correcciones.
4. `07_Diseno_V7/REQUISITOS_V7.md` v1.18 — pliego vigente.
5. `07_Diseno_V7/POTENCIA_V7.md` y `POTENCIA_VERIFICACION.md` — diseño y verificación.
6. `07_Diseno_V7/BOM_POTENCIA_V7.csv` — BOM canónico del bloque de potencia.
7. `03_Hardware/V7/kicad/ERC_POTENCIA.rpt` — 0 errores, 8 advertencias.
8. `04_Simulacion/potencia_v7/d009_investigacion/README.md` — reproducibilidad de D-009.
9. `00_Gestion/ROADMAP.md`, `ESTRUCTURA.md`, `README.md`.

## 6. Reglas de la siguiente fase

- **No fabricar** sin abrir D-034.
- **No inventar** PNs, precios, stock ni páginas de datasheet.
- **Una sola verdad por tema**; enmendar la entrada existente, no duplicar.
- Los cambios de esquemático/layout de una decisión se implementan en P2/P3, no en la sesión de
  decisiones.
- No push ni compras sin autorización del solicitante.
