# Reporte P2b — reglas, netclasses y DRC previo al ruteo

**Fecha:** 2026-12-10 · **Rama:** `p2b-ruteo` (desde `v7-p2a`) · **Tag:** no (el ruteo no está hecho)
**Estado:** preparación de P2b; **499 nets sin conectar**, sin pistas ni zonas. Gate P2b no pasado.

## Qué se hizo

1. **Netclasses V7-A** asignadas con `kicad-ops netclass` (YAML en
   `07_Diseno_V7/netclasses_trazador_v7a.yaml`):

| Clase | Nets | Pads | Uso |
|---|---:|---:|---|
| HV | 25 | 25 | PANEL+, SHUNT_PWR_N, BANCO+, SRC_COM, SW/BST de los buck, divisores de panel |
| ISO | 16 | 16 | GND1_HV, HGND_I, +3V3_ISO_V/B, V_OUT, V2_OUT, I_OUT |
| PWR | 20 | 20 | +3V3, +12V_SYS, +12V_Q1/Q2, VBUS, PGND, GND, PGOOD |
| CLK | 18 | 18 | SPI del ADS, CLK_*, XTAL_*, JTAG_TCK |
| DIFF | 10 | 10 | AIN[0-3], V_OUT, I_OUT, V2_OUT, USB_D |
| RF | 2 | 2 | RF_ANT, RF_IO |
| Default | 51 | 72 | resto |

La clearance de clase se dejó en **0,2 mm** (fabricable). Las distancias de aislamiento viven
en `.kicad_dru`, no en la clase, para no contar pad-contra-pad dentro de la misma huella.

2. **`.kicad_dru` reparado.** Tenía 7 reglas y **3 condiciones multilínea que KiCad no
   cargaba**: todas las reglas HV/ISO estaban inertes. `kicad-ops dru --apply` las colapsó;
   ahora hay 0 multilínea y las reglas disparan. Respaldo:
   `Trazador_V7A_Unica.kicad_dru.bak-20261210_030526`.

3. **Tres solapes de courtyard que `kicad-cli` no reportó.** `kicad-ops board` encontró
   D23/D24, Q2/U16 y C58/H1; `kicad-cli pcb drc` daba 0. Se corrigieron con posiciones
   manuales y separación de 2 mm; `kicad-ops board` ahora da **0**. Esto corrige el registro de
   P2a: su DRC de `kicad-cli` era incompleto.

4. **Violaciones HV reales corregidas.** Con las reglas cargadas aparecieron 3 violaciones
   (0,94–0,96 mm contra 1,0 mm): R41/C64, R49/R52 y R31/C42. Se separaron C64, R51/R52, R31,
   R86/R87 y C86/C87; el DRC queda en **0 violaciones HV/ISO**.

5. **DRC final del PCB colocado:**
   - `courtyards_overlap`: 0
   - `clearance` de reglas HV/ISO: 0
   - `shorting_items`: 0
   - `silk_over_copper`: 199 warnings (se limpian al rutear)
   - `unconnected_items`: 499 (lista de trabajo del ruteo; el PCB no tiene pistas)

6. **QA visual 2D/3D:** contorno cerrado, 4 agujeros libres, solo J5 (SMA edge) sobresale por
   diseño. Las imágenes están en `00_Gestion/qa_visual/p2b/`.

## Lo que falta (bloqueo real)

- **Ruteo de 163 nets**: potencia, sensado, control, RF y planos. No hay autorouter instalado y
  el prompt prohíbe autorouter en potencia/sensado. Es una sesión CAD interactiva; un router
  scriptado ingenuo violaría clearance/DFM y daría un DRC falso.
- Guard rings, Kelvin, creepage/ranuras de 8 mm, vías térmicas y keepout de antena: revisión
  humana antes/durante el ruteo.
- Los 199 warnings de serigrafía se corrigen moviendo/ocultando textos al rutear.
- No se creó el tag `v7-p2b`; el gate G3b (DRC/DFM PASS, QA, auditoría) no se declara.

## Archivos

- PCB: `03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_pcb`
- Reglas: `Trazador_V7A_Unica.kicad_dru`, `Trazador_V7A_Unica.kicad_pro`
- Script de colocación: `03_Hardware/V7/tools_p2a/place_p2a.py`
- Netclasses: `07_Diseno_V7/netclasses_trazador_v7a.yaml`
- QA: `00_Gestion/qa_visual/p2b/`

## Actualización 2026-12-10 10:40 — ruteo parcial

Se intentó el ruteo con Freerouting 2.6 (DSN KiCad, 4 capas, pasadas incrementales). El mejor
tablero tiene **3763 pistas, 508 vías, 20 objetos no conectados (10 nets) y 14 violaciones DRC**
(8 errores: 5 clearance, 3 hole; 6 warnings: 4 silk, 2 dangling). Las brechas de 6–170 mm son
ramas completas; 46 pines QFN/TQFN de 0,5 mm quedaron sin fanout. No se creó `v7-p2b` ni se
generaron Gerbers. Worklist y causa en `REPORTE_P2B_RUTEO.md`.

## Próximo paso

Rutear a mano, en este orden: planos GND/PWR y vías térmicas; potencia (PANEL+ → F1 → RS1 →
Q5/Q6 → BANCO+; descarga BANCO+ → RD1 → Q2 → PGND); sensado Kelvin/guard ring; control; RF.
Después: DRC 0/0, DFM JLCPCB, render 2D/3D, auditoría independiente y tag `v7-p2b`.
