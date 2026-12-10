# Roadmap — Trazador I-V

**Horizonte:** V7-A (panel individual) → validación publicable → V8 (string 1500 V).

**Actualización 2026-12-10:** P0 y P1 cerrados (tags `v7-p1b`…`v7-p1-cerrado-final`); P2a cerrado
(`v7-p2a`); P2b **bloqueado por rediseño** (netclasses, `.kicad_dru`, pinpad/netdiff y ruteo
parcial; la auditoría integral detectó potencia y fanout fuera de la clase de fabricación).
P2c preparado (`tools_p2c/gen_fab.py`), no ejecutado. No se ordenó, no se pagó, no se
fabricó.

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

## Fase 1 · Esquemático V7-A (dic 2026) — CERRADA (P1, tag `v7-p1-cerrado-final`)

- [x] **Hoja de potencia creada y auditada (2026-12-07):** `03_Hardware/V7/kicad/`, ERC 0 errores, BOM de potencia de 49 líneas (47,07 USD/placa q1) verificado (0 problemas); layout manual pendiente.
- [x] Esquemático único P+S+C+X (D-018): `03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_pro`, 9 hojas, 275 componentes, 163 redes; ERC 0/0 (P1b).
- [x] Banco 6,6 mF, cadena aislada AMC3301 + 2× AMC1311B, interruptor MOSFET con errata 3, buck LM5169, MCU y TFT/RTC (P1b; BOM 136 líneas, 96,18 USD/placa manual, P1c).
- [x] Plan de ensayo de 22 puntos (D-032) en `07_Diseno_V7/PLAN_ENSAYO_V7.md` (P1e). El firmware mínimo de bring-up sigue pendiente (REQ-HW-04).
- [x] ERC 0 errores y revisión con `kicad` + `emc`; D-033 implementada (GND1_HV) (P1b).
- [x] Simulación: errata 3, reversa, surge, térmica y cadena (P1d; `04_Simulacion/potencia_v7/`).
- [x] GUM: U(k=2) = 6,62 % con UT381PV (caracterización); 2,97 % con celda calibrada (P1d/P1e).
- **Salida:** esquemático congelado + BOM con LCSC + informe de revisión. Tags `v7-p1b`…`v7-p1e`.

## Fase 2 · PCB y DFM (ene 2027) — R2: PLANO DE PLANTA/POTENCIA; RUTEO PENDIENTE

- [x] **R2:** tablero 170×240 mm, 4 capas, 2 oz exterior, esquinas biseladas, bloques
  etiquetados y 12 zonas de potencia; DRC 0 errores, 39 warnings, 499 no conectados de señal.
- [ ] Rutear señales y unir buses de potencia; DRC 0/0; DFM; Gerbers/CPL/STEP; tag `v7-p2b`.

- [x] Layout 4 capas de la placa única P+S+C+X, 150×230 mm, 275 componentes y 4 agujeros M3; colocación con 0 solapes de courtyard y 0 clearance HV/ISO tras las correcciones (P2a, tag `v7-p2a`).
- [x] Errata 3 de D-009 implementada en el esquemático y el layout (P1b/P2a).
- [ ] DRC 0 errores y checklist DFM de JLCPCB (`jlcpcb/references/`): el mejor tablero tiene **14 violaciones (8 errores) y 20 unconnected (10 nets)**; faltan el ruteo manual de esas 10 nets y los 3 cruces con NT2/NT4/NT5 (P2b).
- [ ] Gerbers, CPL y BOM en formato JLCPCB: `tools_p2c/gen_fab.py` preparado, sin ejecutar; verificación con `verificar_bom_jlc.py` al cerrar P2c.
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
