# Auditoría integral V7-A — P2b/P2c

**Fecha:** 2026-12-10 · **Alcance:** esquemático, PCB, BOM, mecánica, DFM y paquete de
fabricación. **Herramientas:** `kicad-cli` 10.0.8, `kicad-ops` 0.2.0, analizadores del skill
`kicad`, `pinpad`, `netdiff`, Freerouting 2.6 (ruteo asistido), visión.

## 1. Verificaciones cerradas

| Prueba | Resultado | Evidencia |
|---|---|---|
| ERC | 0 errores / 0 warnings | `ERC_P1B.rpt` |
| Netlist | 275 componentes, 163 redes | `netlist_p1b.net` |
| `pinpad` | PASS: 0 pines sin pad, 0 nets PCB≠netlist, 0 pads sin net | `kicad-ops pinpad` |
| `netdiff` | 100 %: 163/163 nets, 756/756 conexiones | `kicad-ops netdiff` |
| D-042 | D23/D24 y shield J4 corregidos | `DECISIONES.md` D-042 |
| Lint | 5 hallazgos: 0 críticos/0 errores; 2 warnings de campos MPN/LCSC | `kicad-ops lint` |
| DRC de colocación | 199 `silk_over_copper`; 0 clearance, 0 cortos, 0 courtyards | `kicad-cli pcb drc` |

## 2. Triaje del analizador de esquemático

El analizador emitió 132 hallazgos: 115 info, 10 warning y 7 error. Los 17 no-info se
revisaron contra el netlist y el datasheet:

### PP-001 (4 errores) — falso positivo

`U2` es el AMC3301 (amplificador aislado con DC/DC integrado). Los pines `LDO_OUT` (U2.13),
`DCDC_OUT` (U2.1), `DCDC_IN` (U2.16), `HLDO_IN` (U2.3) y `HGND`/`DCDC_HGND` (U2.2/8) son el
lazo interno del DC/DC aislado. El analizador no modela el convertidor interno y ve un
`power_in` sin `power_out` a menos de 2 saltos. Las conexiones son las recomendadas por el
datasheet (LDO_OUT→DCDC_IN, DCDC_OUT→HLDO_IN) y el ERC da 0/0. No se cambia.

### PU-001 (1 warning) — verificar en bring-up

`U4` ADS131M04, pin `DRDY`, net `ADC_DRDY_F` (serie R21 → GPIO37). El símbolo lo marca como
`open_drain_or_input`; el ESP32-S3 tiene pull-up interno en GPIO37. Para producción se
recomienda un pull-up externo de 10 kΩ a +3V3; no es un bloqueo de fabricación y se verifica
en el bring-up. Si el datasheet confirma push-pull, el pull-up no es necesario.

### RS-001 (8 warnings) — falso positivo

`AMC_VIN`, `U19_VIN`, `V2_ATTP/N`, `V2_OUTP/N` y `VOUT_I/VDIV` son nets de señal que entran a
pines de alta impedancia (AMC1311/INA132); el símbolo los tipifica como `power_in`. No son
rieles de alimentación; el ERC 0/0 lo confirma. No se agregan PWR_FLAG.

### SS-001 (1 error) — brecha de campos, no eléctrica

52 de 112 líneas únicas del esquemático tienen MPN en el campo del símbolo; el BOM de
fabricación sí tiene MPN/LCSC en sus 136 líneas. Para ensamble manual el BOM es la autoridad.
Si se migra a PCBA, hay que poblar los campos MPN/LCSC en las hojas 02–06 (154 componentes).

### VM-001 (2 errores) — falso positivo

- `PANEL+` conecta los `VIN` de U5/U22 (LM5169, 120 V absolutos), no entradas de 3,6 V. El
  analizador infiere el dominio 3,3 V/12 V del nombre del riel, no del pin.
- `PGOOD_12V` es la salida open-drain de U22 con divisor R45 100 kΩ a `+12V_SYS` y R46 22 kΩ a
  GND: 12 × 22/122 = **2,16 V** en el GPIO36, dentro de 3,3 V. No hay nivel de 12 V en el GPIO.

## 3. Mecánica

- Contorno 150 × 230 mm, 4 agujeros M3, 4 capas, 1,6 mm.
- **J5 (SMA edge):** el cuerpo sobresale del contorno (bbox 141,3–159,6 mm), pero los pads
  están en x = 145,085 mm, dentro del borde de 150 mm; es el montaje edge-mount previsto. El
  sobreancho del cuerpo debe tenerse en cuenta en el gabinete, no en el Gerber.
- D23/D24: TO-220-3 con A1/A2 a PGND y K a BANCO+ (D-042).

## 4. BOM y suministro

- 136 líneas; 88 OK, 30 cobre, 15 excepciones, 3 sin stock en la foto de P1c.
- Actualización 2026-12-10 08:51: **U5/U22 LM5169FNGUR sin stock en LCSC**; DigiKey
  296-LM5169FNGURCT-ND tiene 128 a 2,85 USD. No se cambia el diseño.
- C2, C33/C63, R29 con alternativa; C31/C32/C61/C62 y el resto de excepciones requieren
  selección final.
- Costo manual 96,18 USD/placa con LCSC; ≈91,82 USD/placa si U5/U22 van por DigiKey.

## 5. Ruteo y fabricación

- Ruteo asistido con Freerouting 2.6 sobre el DSN de KiCad, 4 capas, en pasadas incrementales.
  No hay sesión CAD manual; el ruteo manual de potencia/sensado que pedía la tarjeta no es
  viable en esta sesión. Se documenta la desviación.
- Mejor tablero: **3763 pistas, 508 vías, 20 objetos no conectados (10 nets) y 14 violaciones
  DRC** (8 errores: 5 clearance, 3 hole; 6 warnings: 4 silk, 2 dangling). Las brechas de las
  nets restantes son de 6 a 170 mm: son ramas completas, no huecos de 2 mm.
- El paquete de fabricación se genera con `tools_p2c/gen_fab.py`, pero se niega a producir
  Gerbers mientras haya violaciones o no conectados. No se creó `v7-p2b`, no se ordenó y no se
  pagó.

## 6. Veredicto

**No listo para ordenar.** Las verificaciones eléctricas de esquemático, pin/pad, netlist y BOM
están cerradas; el ruteo está al 93 % de los pines y faltan 10 nets que requieren una sesión
manual (o via-in-pad para los 46 pines finos sin fanout). El gate P2b no se declara.

**Actualización 2026-12-10 (auditoría integral):** además del ruteo, la potencia está
subdimensionada (3,0 mm/1 oz ≈5,3 A; PGND 1,0 mm ≈2,4 A para 30 A) y no hay planos; el fanout
de U7 (P0,4) y J4 (P0,5) no cierra con 4 capas/1 oz. Ver `AUDITORIA_INTEGRAL_V7A_2026-12-10.md`.
