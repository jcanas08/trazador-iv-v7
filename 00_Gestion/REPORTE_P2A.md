# Reporte de fase P2a — colocación de la placa única

**Fecha:** 2026-12-10 · **Rama:** `p2a-colocacion` (desde `v7-p1-cerrado-final`) · **Tag:** `v7-p2a`
**Gate G3a:** courtyards 0, clearance 0, cortos 0; contorno cerrado; QA visual 2D/3D.
**Pendiente de revisión humana:** separación HV/control, Kelvin, guard ring y keepout de antena.

## Entregables

| Entregable | Ruta |
|---|---|
| PCB colocado | `03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_pcb` |
| Script de colocación | `03_Hardware/V7/tools_p2a/place_p2a.py` |
| DRC de colocación | `00_Gestion/qa_visual/p2a/DRC_P2A.rpt` |
| Render 2D top/bottom | `00_Gestion/qa_visual/p2a/top.png`, `bottom.png` |
| Render 3D top | `00_Gestion/qa_visual/p2a/top3d.png` |
| QA visual | `00_Gestion/qa_visual/p2a/QA_P2A.md` |

## Placa

- Contorno **150×230 mm**, 4 capas: `F.Cu`, `In1.Cu` (GND), `In2.Cu` (PWR), `B.Cu`.
- 4 agujeros M3 (NPTH 3,2 mm) en (5,5), (145,5), (5,225), (145,225).
- 279 huellas: 275 componentes + 4 agujeros. Netlist importado con nets asignados por pad.
- Sin componentes en la cara inferior; J5 (SMA edge) sobresale 9,6 mm por diseño.

## Regiones de colocación

| Hoja | Región (mm) | Componentes |
|---|---|---:|
| 07 Power | 5,5–95,125 | 102 |
| 02 Sense_I | 5,130–45,225 | 16 |
| 03 Sense_V | 47,130–80,180 | 13 |
| 01 Input | 47,182–80,205 | 3 |
| 04 ADC | 47,207–80,225 | 25 |
| 06 MCU | 100,5–138,85 | 45 |
| 05 Clock_Power | 100,90–145,125 | 27 |
| 08 Supplies | 100,127–145,165 | 24 |
| 09 TestPoints | 100,167–145,225 | 20 |

Empaquetado en rejilla de 0,5 mm con margen de 1 mm: garantiza que los courtyards no se
solapen. Los conectores de borde J10/J11/F1 y J4/J5 se colocaron a mano; el resto se empacó
por hoja, ordenado por área.

## DRC de colocación

| Chequeo | Resultado |
|---|---|
| `courtyards_overlap` | **0** |
| `clearance` | **0** |
| `shorting_items` | **0** |
| `hole_clearance` / `hole_to_hole` | 0 |
| `silk_over_copper` | 199 warnings (serigrafía recortada por máscara; se limpia en P2b) |
| `unconnected_items` | 499 (esperado: el PCB no está ruteado) |

El DRC se corrió con `kicad-cli pcb drc --severity-all` sobre el PCB sin pistas; los 499
unconnected son la lista de nets por rutear, no un fallo de colocación.

## QA visual

- 2D: contorno cerrado; bloques separados; sin solapes; J10/J11/F1 en el borde izquierdo,
  J4/J5 en el borde superior derecho, test points en la columna derecha. J5 sobresale por ser
  edge-mount.
- 3D: placa completa, 4 agujeros libres, sin colisiones evidentes; los electrolíticos se ven
  "flotando" por la altura del modelo 3D, no por la colocación.
- Verificación programática: de 279 huellas, solo J5 tiene bbox fuera del contorno (por diseño).

## Limitaciones y pendientes para P2b

1. La colocación es scripted y gruesa: no optimiza lazos de potencia, Kelvin, guard ring,
   creepage HV/control ni el keepout de antena. Requiere una revisión humana antes de rutear.
2. La separación de bloques (potencia a la izquierda, control a la derecha) es una primera
   aproximación; las ranuras de aislamiento y la distancia de 8 mm no están dibujadas.
3. La serigrafía tiene 199 warnings de recorte; se corrigen moviendo/ocultando textos en P2b.
4. No hay planos de cobre (GND/PWR) ni vías térmicas; se añaden en P2b.
5. No hay ruteo: 499 unconnected. P2b debe rutear potencia y sensado a mano; el resto puede
   usar un ruteador externo con revisión, nunca en la zona de potencia/sensado.
