# Roadmap — Trazador I-V

**Horizonte:** V7-A (panel individual) → validación publicable → V8 (string 1500 V).

## Fase 0 · Cierre de decisiones y consistencia (2026-12-09) — CERRADO (P0)

**P0 cerrado 2026-12-09:** D-001…D-035 documentadas; BOM canónico del bloque de potencia de **49 líneas (47,07 USD/placa q1, 0 problemas)**; D-009 aprobada con errata 3; D-034 (compuerta de fabricación) cerrada. **Siguiente paso P1:** errata 3 D-009, BOM completo P+S+C+X, D-026 G UAM, D-032 plan de ensayo, D-033 ERC/GND1. **No hay PCB definitiva hasta abrir D-034.**

- [x] Reorganizar el hub y crear la biblioteca única (57 documentos).
- [x] Auditar la consistencia numérica y las citas de la teoría (14 hallazgos corregidos).
- [x] Verificar el estado del arte 2023–2026, proyectos, comerciales y normativa.
- [x] Verificar stock y precio de la cadena de sensado (AMC3301 + ADS131M04 recomendada).
- [x] Verificar capacidades y precios de JLCPCB (4L 100×150 qty5 = 34,30 USD).
- [x] **Alcance decidido: 100 V** con AMC3301 (corriente) + **AMC1311BDWVR** (tensión) + B0303S + ADS131M04 (D-003 cerrada 2026-11-09).
- [x] Banco decidido: fijo de **6,6 mF/100 V (3× C134576) con TVS a 110 V** (D-010; no existe 2200 µF/160 V en LCSC; D-023: 100 V en prototipo y V7-B, ensayo práctico a 85 V).
- [x] MCU decidida: **ESP32-S3FH4R2** (chip, C3013940, 3,45 USD) — D-004 cerrada.
- [x] Conmutación decidida: **3 MOSFET + 2× CA-IS3211VBJ + 2× B1212S** — D-009 aprobada con errata 3 (2026-12-10).
- [x] Normativa colombiana revisada (D-011): no es producto RETIE ni control SIC; sí calibración trazable si hay dictamen.
- [x] Modelo SPICE del panel reescrito y validado; pipeline de modelos de chips (`spice-model-builder`).
- [x] Toolchain ESP32 verificado (PlatformIO + ESP-IDF), compila y depura sin placa.
- [x] **Techo de costo definido (D-012):** 100 USD por placa, sin conectores ni carcaza; el alcance restante se decide según el desarrollo.
- [x] BOM canónico del bloque de potencia: **49 líneas, 0 problemas, 47,07 USD/placa q1** (`BOM_POTENCIA_V7.csv`, D-029). El `BOM_B_V7A_D010.csv` queda histórico.
- [x] Precios revalidados 2026-11-09 (`PRECIOS_VERIFICADOS_2026-11-09.md`): TFT 5,98 en JLCPCB (stock 12) y 0 en LCSC; shunt 2 mΩ 5 W HoSRX en LCSC (C18724174, stock 11.766, 0,66); TLP5702 descartado por exigir 15–30 V, reemplazado por **CA-IS3211VBJ** a 12 V.
- [x] **(histórico)** Lista v2 con TFT, RTC y 3 condensadores; BOM actualizado a precios verificados (**≈63,3 USD**, ISO7741 fuera, ESP32-S3FH4R2, AMC3301 (I) + AMC1311B (V) + B0303S, shunt HoSRX de 5 W, 2× CA-IS3211 y 2× B1212S). Quedan los `EST` de protección y alimentación (D-013).
- [x] D-013 cerrada parcialmente: protección, descarga y fusible; segundas fuentes (D-028) y ensayos de surge/apertura pendientes.
- **Salida (P0):** `DECISIONES.md` con D-001…D-035, BOM canónico verificado, `ESTADO_V7.md`, `SESION_DECISIONES` y `HANDOFF_P1`; **sin PCB definitiva (D-034)**. **Siguiente paso P1:** errata 3 D-009, BOM completo P+S+C+X, D-026 G UAM, D-032 plan de ensayo, D-033 ERC/GND1.

## Fase 1 · Esquemático V7-A (dic 2026)

- [x] **Hoja de potencia creada y auditada (2026-12-07):** `03_Hardware/V7/kicad/`, ERC 0 errores, BOM de potencia de 49 líneas (47,07 USD/placa q1) verificado (0 problemas); layout manual pendiente.
- [ ] Rehacer el esquemático como una sola placa P+S+C+X (D-018), usando Mod_MED_V7 y la hoja de potencia como insumos; no son baseline.
- [ ] Esquemático: banco fijo 6,6 mF, cadena de medida aislada, interruptor MOSFET, alimentación, MCU, TFT/RTC.
- [ ] Firmware mínimo de bring-up (FSM, SPI del ADS131M04, `safetyStop()`) y plan de ensayo de 22 puntos (D-032).
- [ ] ERC 0 errores y revisión con las skills `kicad` + `emc`; triaje D-033 de huellas y GND1.
- [ ] Simulación: barrido capacitivo (`spice/pv_sweep.py`), snubber, inrush, divisores.
- [ ] Presupuesto de incertidumbre con `error-budget` (objetivo U ≤ 3 % k=2).
- **Salida:** esquemático congelado + BOM con LCSC + informe de revisión.

## Fase 2 · PCB y DFM (ene 2027)

- [ ] Layout 4 capas de la placa única P+S+C+X, separación HV/control y ranuras de aislamiento.
- [ ] Implementar la errata 3 de D-009 (snubber en Q1A, D_G1 en serie, enclavamiento Vbanco<5 V) antes del layout.
- [ ] DRC 0 errores y checklist DFM de JLCPCB (`jlcpcb/references/`).
- [ ] Gerbers, CPL y BOM en formato JLCPCB; verificación con `verificar_bom_jlc.py`.
- [ ] **Solo si D-034 está abierta:** pedido de 5 placas + esténcil para ensamble manual del prototipo (D-021).
- **Salida:** placa fabricada y ensamblada.

## Fase 3 · Prototipo y calibración (feb 2027)

- [ ] Plan de ensayo de 22 puntos, presupuesto GUM y calibración de dos puntos (D-032) antes del bring-up.
- [ ] Bring-up: alimentación, I²C/SPI, sensores, banco.
- [ ] Prototipo híbrido de banco (D-020): conectores y envolvente compatibles con campo, sin IP67; sirve de banco de pruebas para la V7-B.
- [ ] Medir el shunt real y corregir la calibración.
- [ ] Ensayo de doble barrido (IEC 60904-1) y descarga segura.
- [ ] Pre-compliance EMC: conducido y radiado según REQ-EMC-01 (D-027).
- [ ] Calibración a 2 puntos contra patrón (celda de referencia calibrada del laboratorio UAM, D-026).
- **Salida:** prototipo que mide y guarda CSV con G/T.

## Fase 4 · Validación publicable (mar–abr 2027)

- [ ] N ≥ 30 curvas en ≥ 3 irradiancias, con panel de referencia.
- [ ] MAPE/RMSE contra modelo de un diodo y contra datasheet.
- [ ] Presupuesto de error documentado término a término.
- [ ] Dossier RREDSI + artículo.
- **Salida:** paper con resultados reproducibles.

## Fase 5 · V8 string 1500 V (2027-2028)

- [ ] Revisar el estudio de factibilidad con el aprendizaje del V7.
- [ ] Cadena aislada reforzada, conmutación HV, banco de 400 µF/1600 V (450 J).
- [ ] Medición en línea sin desconexión (investigación).
- **Salida:** decisión go/no-go con presupuesto real.

## Riesgos vivos

| Riesgo | Mitigación |
|---|---|
| El sensor a 100 V no cierra en costo | Bajar a 72 V con INA228 directo, o aceptar 2 placas (medida + aislamiento) |
| El banco de 6,6 mF/100 V no cabe o cuesta | 2200 µF cubre 22 ms a 100 V/10 A; el barrido sigue siendo válido, pero pierde puntos |
| La irradiancia domina el error | Celda de referencia calibrada del laboratorio UAM (D-026); si no hay, caracterización, no exactitud |
| El firmware del V6 no sirve | Reescribir la FSM con `micros()` y tests en host |
| JLCPCB/LCSC sin stock de una parte | TFT: LCSC 0, JLCPCB 12 (alcanza para 5 placas justas). Shunt 2 mΩ: LCSC 3, DigiKey 21.565. Tener segunda fuente antes de congelar |
| El cronograma JPCC está en espera por el desembolso de la Alcaldía; las fechas D-022 son provisionales | Replantear el calendario con JPCC al confirmarse el desembolso (revisión máxima 2027-01-31) |
