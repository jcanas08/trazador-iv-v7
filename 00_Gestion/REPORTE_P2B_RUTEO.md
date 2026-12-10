# Reporte de ruteo P2b — V7-A

**Fecha:** 2026-12-10 · **Estado:** ruteo parcial, **gate NO pasado** · **Tag:** no existe `v7-p2b`

## 1. Método

No hay sesión CAD manual en esta máquina. Se usó **Freerouting 2.6** sobre el DSN exportado
por `pcbnew` (4 capas, clases HV/ISO/PWR/CLK/DIFF/RF). Se hicieron pasadas incrementales:
exportar DSN del tablero parcial → rutear una pasada → importar SES → DRC.

Los intentos de reparación directa de los pares `unconnected_items` (`repair_unconnected.py`,
`repair_signals.py`, `repair_final.py`) se descartaron: cierran la conectividad pero crean
decenas de cortos y cruces (p. ej. 72 `shorting_items` con 15 tracks directos). No se usan.

## 2. Resultado del mejor tablero

| Métrica | Valor |
|---|---:|
| Pistas | 3763 |
| Vías | 508 |
| Objetos no conectados | **20** (10 nets) |
| Violaciones DRC | **14** (8 errores, 6 warnings) |
| Errores | 5 `clearance`, 3 `hole_clearance` |
| Warnings | 4 `silk_over_copper`, 2 `track_dangling` |
| Fanout de pines SMD | 632/678 (93,2 %) |

Nota de conteo: Freerouting reporta **5 “connection(s) open”** en las pasadas incrementales
inc3/inc4, pero el DRC reporta **20 `unconnected_items` en 10 nets**. La cifra válida es la del
DRC; el contador del router es a nivel de net y no ve los ítems duplicados por extremo. Las
pasadas inc1–inc4 quedan como evidencia en `/tmp/v7_inc*.ses`; el tablero importado es el de
inc5.

### Nets no conectadas (brecha entre ítems)

| Net | Brecha | Ítems |
|---|---:|---|
| +12V_SYS | 27,15 mm | C77.1 ↔ pista en GND |
| USB_DP | 40,32 mm | pista F.Cu ↔ U7.26 |
| USB_DM | 1,00 / 16,59 mm | J4.A7 ↔ J4.B7 y pista ↔ J4.A7 |
| ADC_SYNC | 161,80 mm | U7.11 ↔ pista |
| PGOOD_12V | 74,71 mm | U7.41 ↔ pista |
| TFT_MOSI | 3,46 mm | J7.2 ↔ U7.13 |
| AMC_VIN | 17,91 mm | pista ↔ U3.2 |
| PGOOD_3V3 | 6,91 / 40,66 mm | U5.6 ↔ R27.2 ↔ U7.40 |
| ADC_SCLK | 169,59 mm | R18.1 ↔ U7.6 |
| CMD_Q2 | 58,76 mm | pista GND ↔ U7.52 |
| DS18B20 | 112,91 mm | U7.10 ↔ pista PWR |
| ADC_CS | 166,51 mm | R17.1 ↔ U7.9 |
| DBG_TX | 5,84 mm | U7.49 ↔ pista GND |
| SD_SCK | 43,80 mm | J8.1 ↔ U7.17 |
| SD_MISO | 38,74 mm | J8.3 ↔ U7.19 |
| SD_CD | 29,77 mm | J8.5 ↔ U7.38 |
| I2C_SCL | 6,65 mm | J9.2 ↔ U7.24 |
| RTC_INT | 6,20 mm | U7.44 ↔ pista PWR |

Las brechas de 40–170 mm no son “huecos” de 2 mm: son **ramas completas sin rutear**. El
fanout dejó 46 pines finos sin escapar; el router no encontró salida en QFN/TQFN de 0,5 mm.
El DRC completo está en `00_Gestion/qa_visual/p2b/DRC_P2B_WIP.json`.

### Errores DRC

- **BST_3V3 vs NT2:** 3 pistas de 4,1/3,1/2,15 mm cruzan el polígono del net tie NT2.
- **THOV vs REF_1242:** dos pistas a 0,17 mm (mínimo 0,2).
- **NT5/NT4/NT2:** 3 vías de SHUNT_PWR_N/PGND a 0–0,238 mm de los polígonos de los net ties
  (mínimo 0,254).

## 3. Por qué no se genera el paquete

`03_Hardware/V7/tools_p2c/gen_fab.py` se niega a generar si hay violaciones o no conectados.
Un Gerber con 20 nets abiertas no es fabricable. No se creó `v7-p2b`, no se generaron Gerbers
definitivos, no se ordenó, no se pagó y no se subió nada a JLCPCB (D-039).

## 4. Camino para cerrarlo

1. Abrir `Trazador_V7A_Unica.kicad_pcb` en KiCad y rutear a mano las 10 nets listadas; las
   largas (ADC_CS/SCLK/SYNC, SD, USB, PGOOD) necesitan fanout desde los pines finos de U7.
2. Alternativa de diseño: via-in-pad 0,2/0,4 mm en los 46 pines sin fanout (HDI, más costo) o
   revisar la colocación de U7/U4 para dejar canales de escape.
3. Corregir los 3 cruces con NT2 y las 3 vías junto a NT4/NT5; separar THOV/REF_1242 0,1 mm.
4. Volver a correr `kicad-cli pcb drc` y `kicad-ops board`; cuando DRC sea 0 errores/0
   unconnected, ejecutar `tools_p2c/gen_fab.py` (sin `--force`).
5. Solo entonces crear `v7-p2b` y pasar a P2c.

## 5. Lo que sí está cerrado

- Esquemático ERC 0/0, netlist 275/163, `pinpad` PASS, `netdiff` 100 %.
- D-042 (D23/D24 y J4) corregido.
- Reglas DRC con neckdown (`D-044`) y mínimo 0,1 mm; JLC soporta 0,09 mm.
- BOM 136 líneas; LM5169 sin stock LCSC pero 128 en DigiKey a 2,85 USD.
- `gen_fab.py`, `fix_silk_p2b.py`, `repair_*` y la auditoría integral documentados.

## 6. Veredicto

**No listo para Gerber ni para fabricar.** El diseño eléctrico y el BOM están verificados; el
ruteo está al 93 % de pines y necesita una sesión manual para las 10 nets restantes. No se
declara el gate P2b.

**Auditoría integral 2026-12-10:** además del ruteo, la potencia y el fanout están fuera de la
clase de fabricación; ver `AUDITORIA_INTEGRAL_V7A_2026-12-10.md`.
