# Estudio de factibilidad V7 — 1500 V / 30 A / <100 USD

**Fecha:** 2026-09-12 · **Método:** 40 cotizaciones qty1 (LCSC/Mouser/DigiKey, USD 2026-09-12) vía 3 agentes A2A + script reproducible `scripts/bom_v7.py`. Sin flete ni impuestos; volumen 100+ uds bajaría ~20–30 %, insuficiente frente al factor ×2,6.
**Archivos:** `BOM_V7.csv` (esqueleto 28 filas) · `fragmentos/precios_{HV,sensado,control}.csv` · `BOM_A_1500V_valorizado.csv` · `VALORIZACION_A_1500V.md`.

## 1. Veredicto económico: NO FACTIBLE (261 USD vs techo 100 USD)

| Bloque (opción económica) | USD |
|---|---|
| HV conmutación: 2× Omron G9EJ 1000 V en serie | 76,12 |
| Banco film 48 µF/1200 V (4× MKP1848) + electrolíticos medios | 97,46 |
| Descarga (R 100 W) + fusible gPV genérico + 2× MOV + MC4 genérico | 24,34 |
| Sensado aislado (AMC3301 + AMC1311 + shunt + ADS131M02 + ISO1540 + ISO7741 + 2× DC-DC + divisor) | 21,42 |
| Control (XIAO C3 + OLED + SD) + metrología (BPW34 + NTC) | 7,45 |
| Mecánica (IP65 + prensas + disipador) + PCB 4L + SMT JLCPCB | 34,36 |
| **TOTAL** | **261,15** |

El 76 % del costo es el bloque HV. Peor: el fusible de marca (84 USD) y un contactor real 1500 V (300+ USD) ni siquiera se incluyeron; se usaron el genérico y relés en serie con derating por documentar.

## 2. Veredicto físico: la barrera no es el método, es la energía

t = C·Voc/Isc con t ≥ 20 ms a 1500 V/30 A exige **400 µF/1600 V que almacenan 450 J** (categoría peligrosa, banco caro y voluminoso). Con el banco cotizable (48 µF) el barrido dura **2,4 ms** → 200 puntos exigen ~83 kS/s, fuera del alcance de la cadena AMC+ADS131 a la exactitud requerida: **conflicto directo con REQ-EL-03/05**. Ningún método barato lo evita: el lineal disiparía 45 kW pico, el resistivo lo mismo en calor durante segundos, el DC-DC igual. A 600 V/13 A la cuenta tampoco cierra (~220 USD estimados).

## 3. Veredicto por requisito

| REQ | Veredicto |
|---|---|
| EL-01/02 (1500 V/30 A) + COST-01 (<100 USD) | **Incompatibles entre sí** |
| EL-03 (<3 %) | Exige celda de referencia calibrada (380 USD ext. / BPW34 + calibración como plan) |
| SEG-01…05 | Técnicamente resolubles, pero cuestan (aislamiento reforzado, envolvente, interlocks) |
| FW/SW/VAL | Factibles sin sobrecosto (software y protocolo) |

## 4. Opciones

- **A (recomendada): re-alcance en dos etapas.** V7-A: módulo/string corto ≤150 V/20 A capacitivo con INA228 directo, <100 USD, validación publicable. V7-B: cabezal HV 1000–1500 V como fase 2 con presupuesto ~300 USD/placa.
- **B: mantener 1500 V y subir el techo a ~300 USD**, aceptando riesgo técnico (barrido corto + ADC rápido, relés en serie con derating documentado).
- **C: descartada.** Ningún método cubre 1500 V/30 A por <100 USD; la física (E, P) no negocia.

**Decisión requerida del solicitante:** A o B (enmienda a REQUISITOS_V7.md v1.1).

## 5. Addendum 2026-09-12 — escenario A2 (conmutación por SCR + segundas fuentes)

Tu duda abarató de verdad: **2× SCR 1600 V (Vishay VS-25TTS16, DigiKey en stock) + MOC3023 + fuente aislada ≈ 10,22 USD** reemplazan los 76,12 USD de relés (ahorro ~66 USD, −87 %). El SCR se auto-apaga al cargarse el banco y sirve igual en descarga; IGBT 1700 V (~37 USD con drivers) queda de plan B y el SiC se descartó por costo. Segundas fuentes autorizadas: film TDK J000 4×10,56 (ahorra 32,20), Ohmite repricing 11,04 (ahorra 3,50), G9EJ con stock confirmado (DigiKey 915 u).

**Nuevo total A2: 159,55 USD** (`BOM_A2_SCR_valorizado.csv`, `FASES_COSTOS_A2.md`). La conmutación cae al 6,4 %; el banco de carga pasa a ser el 40,9 %. Sigue sobre el techo por ~60 USD.

**Caveats que impiden cantar victoria:** (1) el film de 1200 V no cubre 1500 V reales —a 1500 V exige 2S2P y suma ~42–74 USD; (2) el precio qty1 del SCR es estimado (corte verificado 2,32 USD @8k); (3) la pista del G9EJ barato en LCSC murió: era la variante de 400 V y sin stock; (4) la opción "value" Faratronic (2,58 USD) son solo 12 µF totales —cambia la física del barrido (0,6 ms), no es equivalente; (5) el SCR exige validación en banco (dv/dt con snubber, no-latch en descarga, clamp RCD + varistor por rama).

**Re-veredicto:** el techo de 100 USD sigue sin cerrar a 1500 V ni con SCR. La decisión A/B queda en pie, pero A2 acerca la opción B (~200 USD con banco 2S2P real) y abarata cualquier V7-A de menor tensión.

## 6. Veredicto V7-A (panel individual, reqs v1.1) — FACTIBLE: 73,53 USD

`BOM_B_V7A_valorizado.csv` + `FASES_COSTOS_B.md`. El bloque HV de ~196 USD colapsa a ~23 USD (banco conmutado 2200/4700 µF + 3 relés + descarga 10 Ω/100 W + MIDI + TVS); la sensórica vuelve a INA228 directo (5,66 USD). Fabricación pasa a ser el rubro mayor (34 %): a 72 V el diseño final puede bajar a PCB 2L y gabinete menor, con ~10 USD extra de ahorro potencial. Margen bajo techo: 26,47 USD para imprevistos y calibración.

Pendientes de verificación antes de esquemático: variante 12 V del HF105F (el verificado es 5 V), stock y precio de C1/C2 en LCSC, fusible MIDI y TVS (EST), y compra del INA228 por canal alterno (LCSC sin stock; Spirit 218 u @4,46).
