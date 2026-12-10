# Reporte de pin/pad y netdiff — V7-A (P2b)

**Fecha:** 2026-12-10 · **Herramienta:** `kicad-ops` 0.2.0 · **Alcance:** verificación
automática de pines del netlist contra pads del PCB y diff de conectividad.

## 1. Qué se agregó

`kicad-ops` incorpora dos verbos:

| Verbo | Qué verifica |
|---|---|
| `pinpad` | Cada pin del netlist tiene un pad del mismo número en la huella; el net del pad coincide con el netlist; reporta pads sin net, pads extra y footprints faltantes/extra. |
| `netdiff` | Compara dos netlists por conectividad `(ref, pin)`, no por nombre de net; calcula fidelidad de conexiones y nets, y lista nets renombradas, parciales y faltantes. |

Ambos salen con código 1 si fallan, y aceptan `--json` para automatización.

## 2. Defectos encontrados en la V7-A

### 2.1 J4 (USB-C): shield flotante

El símbolo usa el pin `S1` para el shield; el footprint estándar
`Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` tiene 4 pads `SH`. El netlist ponía
`J4-S1` en GND, pero ningún pad `SH` recibía ese net: el shield quedaba flotante.

**Corrección:** los 4 pads `SH` se renumeraron a `S1` y se ataron a GND
(`fix_pinpad_p2b.py`). El footprint físico no cambia; solo el número interno del pad.

### 2.2 D23/D24 (MBR30200CT): pinout invertido y segunda mitad flotante

El datasheet Diodes Inc. del MBR30200CT (TO-220-3) dice:

| Pin | Función |
|---|---|
| 1 | A1 (ánodo 1) |
| 2 | K (cátodo común, también el tab) |
| 3 | A2 (ánodo 2) |

El símbolo anterior `Trazador_D` tenía pin 1 = K y pin 2 = A, y el netlist ponía
`D23-1 → BANCO+`, `D23-2 → PGND`. En el cobre, el pad 1 es el pin físico 1 (A1), así que el
ánodo quedaba en BANCO+ y el cátodo en PGND: el diodo habría conducido en directo al energizar
el banco. Además, el pad 3 (A2) quedaba sin net: solo se usaba una de las dos mitades.

**Corrección:** símbolo `V7A:Trazador_D_DualCC` con A1/K/A2; D23/D24 con A1 y A2 a `PGND`, K a
`BANCO+`. Ahora las dos mitades de cada empaque están en paralelo y la orientación coincide con
el datasheet.

**Capacidad real:** 15 A por mitad, 30 A por empaque; D23 + D24 con las 4 mitades = 60 A.
La afirmación anterior de «30 A por mitad (60 A)» era incorrecta y se corrigió en
`POTENCIA_V7.md` §4.2 y §4.6.

## 3. Verificación

```text
$ kicad-ops pinpad 03_Hardware/V7/placa_unica
Pines sin pad       : 0
Footprints faltantes: 0
Nets PCB != netlist : 0
Pads sin net        : 0
Pads extra          : 0
Footprints extra    : 4   (H1-H4, agujeros M3)
RESULTADO: PASS

$ kicad-ops netdiff 03_Hardware/V7/placa_unica --reference /tmp/v7_p1b.net
Fidelidad de nodos  : 100.00 %
Fidelidad de nets   : 100.00 %
Nets emparejados    : 163 de 163
Conexiones          : 756 de 756
RESULTADO: PASS
```

Pruebas sintéticas de `netdiff` (mutando el netlist en memoria):

| Caso | Resultado |
|---|---|
| Net renombrada, misma conectividad | 100 %, `renamed_nets = 1`, PASS |
| Un nodo menos en GND | 83,84 %, diferencia parcial, FAIL |
| Net GND completa eliminada | 83,73 %, FAIL |

## 4. Estado del proyecto

- ERC: **0 violaciones** (`ERC_P1B.rpt`).
- `pinpad`: **PASS**.
- `netdiff`: **100 %** contra el netlist exportado.
- BOM/CPL: sin cambios (mismo MPN y huella).
- Ruteo: **parcial**; mejor tablero con 3763 pistas, 508 vías, 20 objetos no conectados y 14
  violaciones DRC (8 errores). Detalle y worklist en `REPORTE_P2B_RUTEO.md`.
- Serigrafía: quedan 4 warnings `silk_over_copper` en el tablero parcial; los 199 de la
  colocación se redujeron ocultando referencias/valores. No bloquean el pin/pad.

## 5. Reproducibilidad

```bash
# 1. Regenerar la hoja de potencia con el simbolo DualCC
cd 03_Hardware/V7/tools_p1b && python3 gen_sheets_p1b.py

# 2. ERC y netlist
kicad-cli sch erc 03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_sch \
  -o 03_Hardware/V7/placa_unica/ERC_P1B.rpt --severity-all
kicad-cli sch export netlist --format kicadsexpr \
  -o /tmp/v7_p1b.net 03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_sch

# 3. Corregir pads del PCB y verificar
/home/jc/.venvs/kicad/bin/python 03_Hardware/V7/tools_p2b/fix_pinpad_p2b.py
kicad-ops pinpad 03_Hardware/V7/placa_unica
kicad-ops netdiff 03_Hardware/V7/placa_unica --reference /tmp/v7_p1b.net
```

## 6. Referencia

Diodes Incorporated, *MBR30200CT: 200 V, 30 A Schottky barrier rectifier*, datasheet,
pinout TO-220-3L: 1 = anode, 2 = cathode, 3 = anode.
