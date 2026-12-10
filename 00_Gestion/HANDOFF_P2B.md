# Handoff P2b — ruteo de la placa única V7-A

**Fecha:** 2026-12-10 · **Rama:** `p2a-colocacion` · **Tag de partida:** `v7-p2a`
**Estado:** P1 cerrado; P2a (colocación) cerrado. **P2b (ruteo) y P2c (fabricación) no
ejecutados.** No se ordenó, no se pagó, no se fabricó.

## 1. Punto de partida

| Recurso | Ruta |
|---|---|
| PCB colocado (4 capas, 150×230) | `03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_pcb` |
| Esquemático y netlist | `Trazador_V7A_Unica.kicad_sch`, `netlist_p1b.net` (163 nets) |
| BOM/CPL de P1c | `07_Diseno_V7/BOM_V7_UNIFICADO.csv`, `CPL_V7_P1C.csv` |
| DRC de colocación | `00_Gestion/qa_visual/p2a/DRC_P2A.rpt` |
| Renders | `00_Gestion/qa_visual/p2a/top.png`, `top3d.png` |
| Script de colocación | `03_Hardware/V7/tools_p2a/place_p2a.py` |

El PCB tiene 279 huellas (275 componentes + 4 agujeros M3), 0 courtyards solapados, 0
clearance/shorting y **499 objetos no conectados**: esa es la lista de nets por rutear.

## 2. Por qué no se ruteó en esta sesión

- No hay autorouter instalado (`freerouting` no está) y el prompt prohíbe autorouter en
  potencia/sensado.
- Rutear 163 nets a mano con 275 huellas, Kelvin, guard ring, creepage y 4 capas es una tarea de
  CAD interactiva; un router scriptado ingenuo violaría clearance/DFM y produciría un DRC
  falso. No se declara un gate que no se puede verificar.
- La colocación scripted es una primera aproximación: antes de rutear hay que revisar a mano
  los lazos de potencia, la isla de aislamiento, el keepout de antena y la serigrafía (199
  warnings).

## 3. Plan de ruteo P2b

### Capas y anchos
- `F.Cu`: potencia y señales; `In1.Cu`: GND sólido; `In2.Cu`: PWR (PANEL+, BANCO+, +12V_SYS,
  +3V3); `B.Cu`: señales de control y retornos.
- Potencia 30 A: pistas de 3–4 mm o polígonos; vías múltiples en cada transición.
- Sensado Kelvin: 0,5 mm, par diferencial, guard ring a HGND_I.
- Señales: 0,2–0,25 mm; SPI corto (<30 mm); USB 90 Ω diferencial; RF 50 Ω.
- Creepage HV/control ≥8 mm y ranura de 2 mm bajo los AMC; `GND1_HV` isla separada, unida a
  PGND solo en NT1.

### Orden
1. Colocar planos GND/PWR y vías térmicas de Q5/Q6, shunt y banco.
2. Rutear potencia: PANEL+ → F1 → RS1 → Q5/Q6 → SHUNT_PWR_N → BANCO+; descarga BANCO+ → RD1 →
   Q2 → PGND; retornos de potencia.
3. Rutear sensado: Kelvin del shunt a U2, divisor de Vpanel a U3, divisor de Vbanco a U19,
   guard rings y filtros al ADS131M04.
4. Rutear control: SPI del ADS, I2C/1-Wire del RTC/DS18B20, USB-C, reset/boot, JTAG, TFT/SD.
5. RF: π network del ESP32 al SMA, 50 Ω, keepout de antena.
6. Rellenar zonas, refill y DRC 0 errores/0 unconnected; DFM JLCPCB.
7. Render 2D/3D y auditoría independiente read-only.

### Reglas que no se pueden violar
- Kelvin en RS1; guard ring a HGND_I; no pasar la descarga por el shunt.
- `GND1_HV` no se une a GND; única unión NT1 a PGND.
- Q5/Q6 con snubber R53/C73 junto al drenador; lazo de compuerta corto.
- C72 100 nF junto a U2; C61-C68 junto a U22; 22 µF+10 µF junto a U5.
- Antena: zona libre y línea 50 Ω; no rutear debajo del SMA.

## 4. P2c — paquete de fabricación (después del ruteo)

- Gerbers de las 4 capas + máscaras + serigrafía + Edge.Cuts; drill; mapa de taladros.
- CPL con X/Y/rotación/lado, BOM con LCSC y DNP, STEP.
- `PEDIDO_LISTO.md`: 5 placas, 4 capas, 1,6 mm, 2 oz exterior, ENIG, máscara verde, serigrafía
  blanca, ensamble manual (D-041), partes extended, costo estimado y enlaces.
- Verificación semántica: netlist vs Gerber, CPL vs BOM, pads sin red, holes dentro del
  contorno, outline cerrado.
- **No ordenar, no pagar, no subir a JLCPCB para comprar.** Detenerse para aprobación.

## 5. Decisiones/insumos que el usuario debe aprobar antes de P2c

1. Lista de excepciones del BOM (R1, R26, C42, C43, C31/C32/C61/C62, L1, L3, SW1/SW2, J3,
   J5-J9) y alternativas de C2, C33/C63, R29.
2. Compra de 10 LM5169 (stock 19) y del fusible KLKD030 (stock 5).
3. Cotización real del PCB 150×230 y del ensamble; el escenario manual es 96,18 USD/placa, el
   PCBA parcial 122,38 (no cabe en 100).
4. Confirmación de la mecánica de 150×230 y de la altura máxima de 50 mm.

## 6. Prompt corto para retomar

> Retoma en `p2b-ruteo` desde `v7-p2a`. No reabras P1. Usa el PCB colocado
> `03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_pcb`, el netlist de 163 nets y el BOM de
> P1c. Rutea potencia y sensado a mano, respeta Kelvin, guard ring, GND1_HV, creepage y antena;
> DRC 0 errores/0 unconnected; render 2D/3D con visión; auditoría independiente. Luego P2c:
> Gerbers, CPL, BOM, STEP y PEDIDO_LISTO, sin ordenar ni pagar.
