# Handoff P2 — del cierre P1 al layout de la placa única V7-A

**Fecha:** 2026-12-10 · **Rama:** `p1e-cierre` (desde `v7-p1d`) · **Tag:** `v7-p1-cerrado-final`
**Estado (2026-12-10):** P1 cerrado; P2a cerrado (`v7-p2a`); P2b en curso (netclasses, `.kicad_dru`,
`pinpad`/`netdiff`, DRC de colocación y ruteo parcial con 3763 pistas/508 vías; quedan 20
unconnected y 14 violaciones). Este documento conserva el punto de partida de P2; el estado
vigente está en `00_Gestion/ESTADO_V7.md`, `00_Gestion/REPORTE_P2B_RUTEO.md` y
`00_Gestion/AUDITORIA_INTEGRAL_P2B.md`. **No se ordenó, no se pagó, no se fabricó.**

## 1. Qué entrega P1

| Fase | Entregable | Ruta | Evidencia |
|---|---|---|---|
| P1b | Esquemático único 9 hojas | `03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_sch` | ERC 0/0; netlist 275 comps/163 nets; PDF 10 páginas |
| P1b | QA visual | `00_Gestion/qa_visual/p1b/` | 10 páginas + recortes revisados |
| P1c | BOM unificado 136 líneas | `07_Diseno_V7/BOM_V7_UNIFICADO.csv` | 88 OK, 30 cobre, 18 excepciones/stock 0 |
| P1c | CPL | `07_Diseno_V7/CPL_V7_P1C.csv` | 106 líneas SMT/MANUAL; X/Y en P2a |
| P1c | Costo | `07_Diseno_V7/COSTO_P1C_ESCENARIOS.csv` | Manual LM5169 96,18 USD/placa |
| P1d | Simulaciones | `04_Simulacion/potencia_v7/` | Errata 3, reversa, surge, térmica, cadena |
| P1d | GUM | `04_Simulacion/potencia_v7/resultados/gum_resultado.json` | U(k=2) = 6,62 % con UT381PV |
| P1d | DFMEA | `07_Diseno_V7/DFMEA_V7.md` | 14 modos, RPN y ensayos |
| P1e | Plan de ensayo 22 puntos | `07_Diseno_V7/PLAN_ENSAYO_V7.md` | A1–A5, B1–B7, C1–C5, D1–D3, E1–E2 |
| P1e | QA visual | `00_Gestion/qa_visual/p1e/` | ERC, PDF y tabla del plan |

## 2. Números del diseño que P2 debe respetar

- Contorno **150×230 mm**, 4 capas, FR4 1,6 mm, cobre exterior 2 oz, 4 agujeros M3, altura
  máxima 50 mm (D-037). Área necesaria 27.384 mm²; el contorno deja +17,8 %.
- **275 componentes, 163 redes**, ERC 0/0. Las hojas: 01 Input, 02 Sense_I, 03 Sense_V, 04 ADC,
  05 Clock_Power, 06 MCU, 07 Power, 08 Supplies, 09 TestPoints.
- Potencia: shunt `RS1` 2 mΩ en PANEL+, Q5/Q6 IRFP4568 (150 V), Q2 IRFP250N, RD1 33 Ω/200 W,
  banco 3×2200 µF/100 V, TVS SMCJ110A, fusible KLKD030 externo.
- Aislamiento: AMC3301 (I) + 2× AMC1311B (Vpanel, Vbanco); `GND1_HV` es el 0 V aislado y solo se
  une a PGND en NT1; `HGND_I` se une a SHUNT_PWR_N en NT5. Creepage/clearance a verificar en P2a.
- Control: ESP32-S3FH4R2 (QFN-56), ADS131M04 (TSSOP-20), oscilador 8,192 MHz, buck 3,3 V y 12 V
  con **LM5169FNGUR** (WSON-8 4×4, 0,65 A, pinout LM5164, PGOOD conservado), LDO USB AP2112K-3.3
  + OR LM66100.
- Costo: componentes 80,09 USD/placa; manual 96,18; PCBA parcial 122,38 (no cabe en 100).
- GUM: 6,62 % con UT381PV (caracterización); cadena sola 0,94 %.

## 3. Decisiones que P2 no puede reabrir

D-009 variante B + errata 3 (snubber, D22 en serie, R_G_OFF 110 Ω, Vbanco<5 V); D-018 una sola
PCB; D-019 alcance; D-020 prototipo híbrido; D-021 5 PCB; D-023 tapas 100 V y ensayo a 85 V;
D-024 caída de Q1 aceptada; D-025 V7-B IRFP4668 200 V; D-026 caracterización, no exactitud;
D-027 pre-compliance; D-033 GND1_HV; D-034 no fabricar hasta cerrar P1+P2; D-036 shunt en
PANEL+; D-037 contorno; D-038 PCBA parcial (revisada por D-041 a manual); D-039 autonomía y
visión; D-040 correcciones de integración; D-041 LM5169 y costo.

## 4. Riesgos abiertos que P2 debe vigilar

1. **Vds 150,3 V a 5 µH** contra el FET de 150 V: el prototipo no tiene margen. En P2a dejar
   el lazo de potencia corto, snubber junto a Q5 y pads para cable ≤1 µH. El V7-B de 200 V es
   obligatorio para campo.
2. **LM5169 0,65 A**: el pico de WiFi se estima en 470 mA. En P2a colocar 22 µF + 10 µF junto a
   U5 y medir el ripple; si el pico supera 0,6 A, volver al LM5164 (1 A) o añadir supervisor.
3. **Stock**: LM5169 19 unidades (necesitan 10); C723512 0; C3151888 0; KLKD030 5. Antes de
   ordenar, aprobar la lista de excepciones y comprar los faltantes.
4. **Costo**: el PCB 150×230 se estimó escalando 100×150; la cotización real puede subir. El
   escenario PCBA parcial no cabe en 100; el manual sí.
5. **Aislamiento**: la separación HV/control y las ranuras son críticas; DRC no las mide.

## 5. Plan P2

### P2a — Colocación
- Crear `Trazador_V7A_Unica.kicad_pcb` de 4 capas con el stackup y el contorno 150×230.
- Importar el netlist; colocar por bloques: entrada/protección, potencia, banco, drivers,
  sensado, ADC, MCU/RF, conectores y test points.
- Separar HV y control; ranuras; lazos cortos; Kelvin; vías térmicas; zona de antena libre.
- DRC de colocación: 0 courtyards, 0 solapes. Renders 2D/3D y QA visual.

### P2b — Ruteo
- Potencia y sensado a mano; prohibido autorouter en esa zona.
- Kelvin, guard rings, lazos, vías térmicas, RF 50 Ω, pares diferenciales.
- DRC 0 errores/0 unconnected; DFM JLCPCB; auditoría independiente read-only.

### P2c — Fabricación
- Gerbers, drill, CPL con X/Y/rotación, BOM, STEP; verificación semántica.
- `PEDIDO_LISTO.md` con cantidad, stackup, acabado, ensamble y costo.
- **No ordenar, no pagar, no fabricar.** Detenerse para aprobación.

## 6. Primer paso concreto de P2a

```bash
cd 03_Hardware/V7/placa_unica
# crear el PCB y el contorno; importar el netlist; colocar los bloques
# script reproducible en 03_Hardware/V7/tools_p2a/
```

El netlist de partida es `netlist_p1b.net`; el BOM/CPL de P1c dan los designadores y la
población. Cualquier cambio de net debe registrarse contra `MAPA_NETS_P1.md` y actualizar el
tag de fase.
