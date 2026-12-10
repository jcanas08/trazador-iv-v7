# Auditoría integral V7-A — 2026-12-10

**Alcance:** revisión eléctrica, geométrica, térmica y visual de la placa única V7-A (150×230 mm,
4 capas, 1,6 mm) y de sus 9 hojas de esquemático. **No se ordenó, no se pagó, no se fabricó.**
**Veredicto:** **no lista para fabricar**. Dos hallazgos críticos no se resuelven ruteando:
la distribución de potencia está subdimensionada y el fanout de las huellas finas no cierra con
la clase de fabricación actual.

## 1. Verificaciones cerradas

| Verificación | Resultado | Evidencia |
|---|---|---|
| ERC | 0 errores / 0 warnings | `05_Evidencia/ERC_P1E.rpt` |
| `pinpad` | PASS (solo H1–H4 extra) | `kicad-ops pinpad` |
| `netdiff` | 100 % (163/163 nets, 756/756 conexiones) | `kicad-ops netdiff` |
| Netlist | 275 componentes, 163 nets | `netlist_p1b.net` |
| DRC de ruteo | **14 violaciones, 20 no conectados** | `qa_visual/p2b/DRC_P2B_WIP.json` |
| Simulaciones P1d | errata 3, reversa, surge/inrush, térmica, cadena/OCP, GUM 6,62 % | `REPORTE_P1D.md` |

## 2. Hallazgo crítico 1 — potencia subdimensionada

La corriente de panel es 0–30 A. Los anchos actuales son:

| Net | Ancho dominante | Longitud total | Capacidad 1 oz, ΔT 10 °C | Capacidad 2 oz, ΔT 10 °C |
|---|---:|---:|---:|---:|
| PANEL+ | 3,0 mm | 441 mm | **5,3 A** | 8,8 A |
| BANCO+ | 3,0 mm | 470 mm | **5,3 A** | 8,8 A |
| PGND | 1,0 mm | 518 mm | **2,4 A** | 4,0 A |
| RD_Q2 | 3,0 mm | 154 mm | 5,3 A | 8,8 A |
| SHUNT_PWR_N | 3,0 mm | 209 mm | 5,3 A | 8,8 A |

Cálculo IPC-2221 para 30 A (externo, 1 oz):

| ΔT | 1 oz | 2 oz |
|---|---:|---:|
| 10 °C | **32,7 mm** | **16,4 mm** |
| 20 °C | 21,5 mm | 10,7 mm |
| 30 °C | 16,8 mm | 8,4 mm |

Con 3 mm y 1 oz la pista disipa, para 100 mm de recorrido, \(R \approx 16,4\ \text{m}\Omega\),
\(V = 0,49\ \text{V}\) y \(P = 14,7\ \text{W}\) a 30 A. PGND de 1 mm: \(R \approx 49\ \text{m}\Omega\),
\(V = 1,47\ \text{V}\), \(P = 44\ \text{W}\). La longitud real de las ramas es mayor que 100 mm.
No hay planos: las capas internas GND/PWR llevan **755 y 659 pistas** y **0 zonas**.

**Conclusión:** la placa no conduce 30 A de forma continua. No se corrige cambiando el netclass:
hacen falta **pours/planos de 2 oz y 10,7–16,4 mm efectivos** (o reducir la corriente). Un cambio
de ancho a 16 mm en las pistas actuales no cabe sin rehacer la colocación de potencia.

## 3. Hallazgo crítico 2 — fanout de huellas finas

- **U7:** QFN-56, paso **0,4 mm**, pad 0,20×0,88 mm.
- **J4:** USB-C, paso **0,5 mm**, pad 0,30×1,45 mm.
- 46 de 678 pines SMD quedaron sin fanout; 20 objetos no conectados en 10 nets.
- En J4, A7 (USB_DM) y B7 (USB_DM) están separados por A6 (USB_DP); no hay corredor en F.Cu.
- En U7, los pads de 0,4 mm con 0,2 mm de separación no dejan pasar una pista de 0,2 mm con
  clearance 0,2 mm.

Se probó un ruteo A* en B.Cu con **via-in-pad 0,4/0,2 mm** en J4 A7/B7. El DRC devolvió **27
violaciones**: `via_diameter` (mínimo 0,45 mm), `annular_width`, 10 `clearance` y 7
`hole_clearance`. Con 0,45/0,2 y clearances de 0,1 mm hace falta **via-in-pad con relleno
(HDI)**; no es la clase 4 capas/1 oz estándar. Alternativa: mover U7/J4 o cambiar la asignación
de pines para dejar canales de escape.

**Conclusión:** el ruteo no se puede cerrar con la clase de fabricación actual. Se requiere
via-in-pad/HDI (0,45/0,2 mm, relleno) o una revisión de colocación/fanout.

## 4. Esquemático — defectos visuales

La hoja 1 (diagrama de bloques) está limpia. Las **hojas 2–10** tienen texto superpuesto:

- **Hoja 2 (01_Input):** designadores/valores duplicados o encimados en R1/R2/R3.
- **Hoja 3 (02_Sense_I):** etiquetas jerárquicas de U2 (AMC3301) sobre los nombres de pin;
  textos de NT3/F1/NT4/F2 y de la cadena C5–C10 encimados.
- **Hoja 4 (03_Sense_V):** etiquetas de U3 (AMC1311B) sobre el cuerpo; U5/B0303S y la cadena
  C12–C19 con valores sobre los símbolos; conectores W1/W2/W5 apretados.
- **Hoja 5 (04_ADC):** U4 (ADS131M04) con nombres de pin sobre el cuerpo; RC R8–R15/C24–C28
  con valores sobre las pistas; C29–C33 y R21 encimados.
- **Hoja 6 (05_Clock_Power):** bloque OS y LM5160 con etiquetas sobre pines; nota de diseño
  sobre C33; R27/R29/R38/R39 con valores sobre el cuerpo.
- **Hoja 7 (06_MCU):** U7 (ESP32-S3) es el peor caso: nombres de pin, referencia y valor
  encimados; U9 (USB-C), J4, J6, J5 y el cristal con etiquetas sobre el cuerpo.
- **Hoja 8 (07_Power):** R54/R65 (CA-IS3211), U9 (LM324), RV2 y los MOSFET con etiquetas
  giradas sobre el símbolo; bancos de resistencias apretados.
- **Hoja 9 (08_Supplies):** C90 con `PGOOD_12V`/`GND` encimados; U23/U24 con `+3V3_OR` sobre
  la pista; C69/C71 sobre el cable.
- **Hoja 10 (09_TestPoints):** J12/J20 con referencia y valor encimados; C20 con `C20`/`100n`
  superpuestos.

No hay cruces de cables ni cortos; es un problema de **colocación de textos**. Se corrige
reubicando campos/etiquetas y regenerando el PDF, sin cambiar la netlist.

## 5. 3D

- Modelos 3D: **240** en 279 huellas; **39 sin modelo** (TP1–TP25, H1–H4, NT1–NT5, PS2–PS4,
  RS1, U16).
- Render top/isométrico: `00_Gestion/qa_visual/p2b/3d/top.png`, `bottom.png`, `iso.png`.
- Visualmente no hay solapes de componentes en top; el SMA sobresale del contorno (esperado).
  En isométrico se ven TO-220 inclinados y capacitores electrolíticos muy juntos; son modelos
  simplificados, no un render de fabricación.
- El render no demuestra funcionamiento: la placa sigue con 20 nets abiertas.

## 6. Veredicto y acciones

**No lista para Gerber, ensamble ni pedido.** Los bloqueos son de diseño:

1. **Potencia:** pours/planos de 2 oz, 10,7–16,4 mm efectivos; recalcular y rutear de nuevo.
2. **Fanout:** via-in-pad 0,45/0,2 mm con relleno (HDI) o revisar colocación/pinout de U7/J4;
   volver a rutear las 10 nets.
3. **Esquemático:** reubicar textos de las hojas 2–4 y regenerar PDF; ERC de nuevo.
4. **3D:** añadir modelos faltantes o declararlos DNP; repetir render.
5. **Cierre:** DRC 0 errores/0 unconnected, DFM JLCPCB, revisión visual y tag `v7-p2b`.

No se creó `v7-p2b`, no se generaron Gerbers y no se ordenó. El tablero versionado sigue siendo el
ruteo parcial de 3763 pistas/508 vías; los intentos A* y via-in-pad quedaron en `/tmp` como
evidencia y **no se integraron**.
