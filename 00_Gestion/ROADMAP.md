# Roadmap — Trazador I-V

**Horizonte:** V7-A (panel individual) → validación publicable → V8 (string 1500 V).

## Fase 0 · Cierre de decisiones (nov 2026) — EN CURSO

- [x] Reorganizar el hub y crear la biblioteca única (57 documentos).
- [x] Auditar la consistencia numérica y las citas de la teoría (14 hallazgos corregidos).
- [x] Verificar el estado del arte 2023–2026, proyectos, comerciales y normativa.
- [x] Verificar stock y precio de la cadena de sensado (AMC3301 + ADS131M04 recomendada).
- [x] Verificar capacidades y precios de JLCPCB (4L 100×150 qty5 = 34,30 USD).
- [x] **Alcance decidido: 100 V** con 2× AMC3301 + ADS131M04 (D-003).
- [x] Banco decidido: fijo de 6,6 mF/160 V, sin conmutación (D-010).
- [x] MCU recomendada: XIAO ESP32-S3 (D-004).
- [x] Normativa colombiana revisada (D-011): no es producto RETIE ni control SIC; sí calibración trazable si hay dictamen.
- [x] Modelo SPICE del panel reescrito y validado; pipeline de modelos de chips (`spice-model-builder`).
- [x] Toolchain ESP32 verificado (PlatformIO + ESP-IDF), compila y depura sin placa.
- [x] **Techo de costo definido (D-012):** 100 USD por placa, sin conectores ni carcaza; el alcance restante se decide según el desarrollo.
- [x] BOM D-010 generado con el banco fijo y el MOSFET de seguridad (`BOM_B_V7A_D010.csv`).
- [ ] Verificar stock y precio de los 3 condensadores de 2200 µF/160 V y del gate driver TLP5702.
- [ ] Integrar la lista de piezas confirmadas al BOM y eliminar los 6 `EST`.
- **Salida:** `DECISIONES.md` sin entradas ABIERTAS y BOM con todos los LCSC verificados.

## Fase 1 · Esquemático V7-A (dic 2026)

- [ ] Crear proyecto KiCad V7 (`03_Hardware/V7/`).
- [ ] Esquemático: banco fijo 6,6 mF, cadena de medida aislada, interruptor MOSFET, alimentación, MCU, TFT/RTC.
- [ ] ERC 0 errores y revisión con las skills `kicad` + `emc`.
- [ ] Simulación: barrido capacitivo (`spice/pv_sweep.py`), snubber, inrush, divisores.
- [ ] Presupuesto de incertidumbre con `error-budget` (objetivo U ≤ 3 % k=2).
- **Salida:** esquemático congelado + BOM con LCSC + informe de revisión.

## Fase 2 · PCB y DFM (ene 2027)

- [ ] Layout 4 capas, separación HV/control, ranuras de aislamiento.
- [ ] DRC 0 errores y checklist DFM de JLCPCB (`jlcpcb/references/`).
- [ ] Gerbers, CPL y BOM en formato JLCPCB; verificación con `verificar_bom_jlc.py`.
- [ ] Pedido de 5 placas + stencil.
- **Salida:** placa fabricada y ensamblada.

## Fase 3 · Prototipo y calibración (feb 2027)

- [ ] Bring-up: alimentación, I²C/SPI, sensores, banco.
- [ ] Medir el shunt real y corregir la calibración.
- [ ] Ensayo de doble barrido (IEC 60904-1) y descarga segura.
- [ ] Calibración a 2 puntos contra patrón.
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
| El banco de 6,6 mF/160 V no cabe o cuesta | 2200 µF cubre 22 ms a 100 V/10 A; el barrido sigue siendo válido, pero pierde puntos |
| La irradiancia domina el error | Celda de referencia calibrada o piranómetro con certificado |
| El firmware del V6 no sirve | Reescribir la FSM con `micros()` y tests en host |
| JLCPCB sin stock de una parte | Segunda fuente en LCSC o cambio de MPN antes de congelar |
