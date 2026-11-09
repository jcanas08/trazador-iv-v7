# Roadmap — Trazador I-V

**Horizonte:** V7-A (panel individual) → validación publicable → V8 (string 1500 V).

## Fase 0 · Cierre de decisiones (nov 2026) — EN CURSO

- [x] Reorganizar el hub y crear la biblioteca única (57 documentos).
- [x] Auditar la consistencia numérica y las citas de la teoría (14 hallazgos corregidos).
- [x] Verificar el estado del arte 2023–2026, proyectos, comerciales y normativa.
- [x] Verificar stock y precio de la cadena de sensado (AMC3301 + ADS131M04 recomendada).
- [x] Verificar capacidades y precios de JLCPCB (4L 100×150 qty5 = 34,30 USD).
- [ ] **Decidir el alcance: 72 V (INA228, 8,71 USD) vs 100 V (AMC3301+ADS131M04, 13,22 USD).**
- [ ] Reescribir el BOM con las partes verificadas y los sustitutos (HF105F → IRFP4568PBF,
      VS-25TTS16 → TYN1225RG-JSM, HFD4 sin stock).
- [ ] Integrar la lista de piezas confirmadas al BOM y eliminar los 6 `EST`.
- **Salida:** `DECISIONES.md` sin entradas ABIERTAS y BOM con todos los LCSC verificados.

## Fase 1 · Esquemático V7-A (dic 2026)

- [ ] Crear proyecto KiCad V7 (`03_Hardware/V7/`).
- [ ] Esquemático: banco conmutado, cadena de medida, aislamiento, alimentación, MCU, TFT/RTC.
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
| El banco de 6900 µF no cabe o cuesta | 2200 µF cubre 22 ms a 100 V/10 A; el barrido sigue siendo válido |
| La irradiancia domina el error | Celda de referencia calibrada o piranómetro con certificado |
| El firmware del V6 no sirve | Reescribir la FSM con `micros()` y tests en host |
| JLCPCB sin stock de una parte | Segunda fuente en LCSC o cambio de MPN antes de congelar |
