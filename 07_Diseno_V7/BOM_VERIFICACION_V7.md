# BOM unificado V7 P+S+C+X — verificación P1c (2026-12-10)

Archivos: `BOM_V7_UNIFICADO.csv` (109 líneas), `BOM_V7_UNIFICADO_verificado_2026-12-10.csv`
(salida congelada del verificador), `CPL_V7_P1C.csv`, `COSTO_P1C_ESCENARIOS.csv`,
`BOM_UNIFICADO_MERGE_LOG.md`, scripts `bom_unificado_p1c.py` + `costo_cpl_p1c.py`.
Figuras: `figuras/costo_p1c_escenarios.png`, `figuras/costo_p1c_tabla.png` (QA visión pasado).

## 1. Método y fuentes

- Fuente A (congelada): `07_Diseno_V7/BOM_POTENCIA_V7.csv`, 49 líneas, canónico D-029.
- Fuente B (congelada): `Mod_MED_V7/Manufacturing/Assembly/BOM_JLCPCB.csv`, 74 líneas,
  commit 9f58650 (rama `dev` de Mod_MED_V7, repo anidado; no se tocó).
- Regla: una línea por MPN; sin PN inventados (D-030); designadores con prefijo de origen
  (`P:`/`M:`) porque el renombrado de P1b corre en sesión concurrente (`placa_unica/`).
- Verificación en vivo: `verificar_bom_jlc.py --qty 5` (2026-12-10), reproducible:
  **109 filas, 33 problemas, 350,90 USD/5 placas, 57 extended únicas, setup 174,99 USD**.
- Desviación de la tarjeta: no existe tag `v7-p1b` ni esquemático único (P1b en curso en
  sesión concurrente); la unificación es a nivel BOM desde las dos fuentes congeladas.
  La integración netlist/CPL con XY de potencia queda para P1b/P2a.

## 2. Decisiones de merge

- Absorbidas en líneas P (mismo MPN): C15849 (16), C15850 (11), C25744 (13), C25900 (4),
  C11702 (9), B0303S (2), AMC1311B (2, Vpanel+Vbanco). 100 nF 0402 sin código de MED
  asignado a C307331 (19, mismo MPN verificado); 1 uF 0603 sin código asignado a C15849.
- DROP con trazabilidad: M:D1 (DNP, cubierta por P:D1,D2), M:F1 (DNP, cubierta por P:F1 KLKD030).
- SUPERSEDED cantidad 0: M:J1/J2 (Phoenix 3,81 mm) por borneras P de 30 A; confirmar en P1b.
- FB1 → C1002 (GZ1608D601TF, ferrita 600R 0603, stock 1011286, 0,0116 USD).
- Shunt único HoSRX3920 (D-036); el de retorno de `07_Power` se elimina en P1b.
- Distinto MPN mismo valor se mantiene separado (C1525 vs C307331, C1546 vs C472445,
  C1523 vs C437434): optimización P2, no recorte silencioso en P1c.

## 3. Resultado del verificador (33 problemas, todos clasificados)

- **OK con stock: 76 líneas.**
- **SIN_STOCK (2):** M:C2 (C53084448, 10 nF 0603) y M:C33 (C3151888, 100 nF 100 V 0805);
  tenían stock el 2026-11-18. Sin alternativa SMD aceptable verificada:
  C129397 es Y5V (rechazado para filtro de sensado) y C75414 es 50 V (inaceptable en
  C33, que va al bus de hasta 100 V). Vía: re-chequear al comprar; si siguen en 0,
  canal C1 (Mouser/DigiKey) con la especificación cerrada (C0G/X7R 10 nF 0603;
  X7R 100 nF 100 V 0805). No se baja tensión ni dieléctrico.
- **Excepciones documentadas sin LCSC (11, D-030/D-005/D-013):** M:U5 (LM5164, solo existe
  variante Q1 C2072225 stock 1 a 14,24 USD: inviable), M:L1 (150 uH), M:C31/M:C32
  (4,7 uF 100 V 1210, posible grupo buck D-013), M:R26 (49,9 k), M:R29 (39,2 k),
  M:C42 (1,2 pF), M:C43 (1,8 pF), M:R1/M:R2 (excepción C1, compra local), M:SW1/M:SW2
  (botones, compra local). Ninguna tiene precio verificado: el total verificado es parcial.
- **DNP (7+2):** M:D3 (USBLC6 con C3029034), M:J3/M:J5–M:J9 (headers/SMA sin código),
  fuera del techo; M:J1/M:J2 superseded cantidad 0.
- **Cobre del PCB (12, D-030):** M:NT1–NT4, M:TP1–TP11; sin PN, sin colocación, fuera del CPL.
- Stock justo: P:F1 (KLKD030, stock 5 = exacto para 5 placas, sin margen), P:RD (stock 37).

## 4. Costo por placa (qty 5, verificado 2026-12-10)

- Componentes verificados en techo: **68,48 USD/placa** (73 líneas).
- PCB 4L + esténcil: **7,17 USD/placa de referencia** (34,30 + 1,53 por 5; contorno
  100×150: el provisional 150×230 se re-cotiza; envío por cotizar).
- Fee PCBA Economic: **26,20 USD/placa** (setup 8,18 + 3,07 × 40 extended SMT
  comprables; cota superior, sin exención de preferred; cotización real pendiente).
- **Manual completo: 75,65 USD/placa → cabe en 100** (con salvedad TQFN/QFN de D-038).
- **PCBA parcial: 101,84 USD/placa → NO cabe en 100**, antes de sumar las 11 excepciones
  sin precio (grupo buck U5+L1+C31/C32 incluido), el re-cotizado del PCB 150×230 y el envío.
- Veredicto: el techo de 100 USD no se sostiene en PCBA parcial con este BOM sin recortar
  (pasar extended→basic) o sin subir el techo. **STOP P1c: decisión del solicitante
  pendiente (ver bloqueo de la tarea).** REQ-COST-01 no se toca hasta esa decisión.

## 5. CPL

`CPL_V7_P1C.csv` (90 líneas): solo partes con PN (D-030); coordenadas de `Mod_MED_V7`
para partes M (designadores pendientes del renombrado P1b); partes P con X/Y vacíos
(pendiente P2a); columna DNP y montaje SMT/MANUAL por línea. No es subible a JLCPCB
hasta P2a: es la base coherente, no el archivo de fabricación.
