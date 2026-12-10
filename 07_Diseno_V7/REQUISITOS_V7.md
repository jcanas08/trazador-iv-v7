# Pliego de requisitos — Trazador I-V V7

**Versión:** 1.18 (2026-12-09) · **Estado:** congelado para diseño · **Enmienda v1.2:** rango máximo 100 V/30 A (mide cualquier panel + margen; el bus de 85 V del INA228 queda insuficiente → sensor nuevo obligatorio). V7 = panel individual refinado; string pasa a V8. · **Enmienda v1.3 (2026-10-25):** se añaden IEC 61829:2015 e IEC 60904-1:2020 a las referencias normativas (§2) por ser las normas que rigen un trazador de campo; no cambia ningún requisito eléctrico. · **Enmienda v1.4 (2026-12-07):** REQ-EL-05 pasa de 20–45 ms a **5–200 ms** con **≥200 puntos a 64 kSPS** y verificación IEC 60904-1 al doble de velocidad; se mantiene el banco fijo de 6,6 mF (D-010, D-015). · **Enmienda v1.5 (2026-12-07, auditoría):** REQ-EL-01 exige **atenuador 0,5** en Vpanel/Vbanco (ADS131M04 ±1,2 V); REQ-SEG-03 fija el **OVP en 100 V**; se añade **REQ-SEG-08** (la TVS no es clamp de falla; Q1 de 200 V o riesgo aceptado); REQ-COST-01 se actualiza a **41,21 USD/placa** a qty 5. · **Enmienda v1.6 (2026-12-09):** arquitectura física de **una sola PCB P+S+C+X** (D-018); Mod_MED_V7 y la hoja de potencia son intentos/insumos, no baseline. No cambia los rangos eléctricos. · **Enmienda v1.7 (2026-12-09):** alcance de la fase V7-A: **hardware + firmware mínimo de bring-up + plan de ensayo** (D-019); carcasa, MC4, IP65/67, batería y calibración trazable se difieren a integración de sistema. · **Enmienda v1.8 (2026-12-09):** primera fabricación = **prototipo híbrido de banco** (D-020): conectores y envolvente compatibles con campo, sin IP67; la **V7-B de campo** (IP65/67, MC4, batería) se fabrica tras las verificaciones. REQ-SEG-04 es P1 en V7-B y P3 en el prototipo. · **Enmienda v1.9 (2026-12-09):** REQ-COST-01 se parte por etapa (D-021): prototipo V7-A con ensamble manual y techo 100 USD; V7-B de campo con PCBA y techo 140–160 USD. · **Enmienda v1.10 (2026-12-09):** tapas de **100 V** en prototipo y V7-B (D-023); se descarta la compra de 160 V. Rango de diseño 0–100 V; **condición de ensayo práctica: 85 V máximo**. OV 100,0 V y TVS 110 V como protección. · **Enmienda v1.11 (2026-12-09):** fusible **KLKD030 30 A/600 VDC** en prototipo y V7-B (B4); se descarta el fusible de 35 A clase J. · **Enmienda v1.12 (2026-12-09):** Q1 de la V7-B = **IRFP4668PBF 200 V** (D-025); el prototipo mantiene IRFP4568PBF 150 V con cable ≤2 m/1 µH. REQ-SEG-08 queda satisfecho en producción. · **Enmienda v1.13 (2026-12-09):** G se mide con una celda de referencia calibrada del laboratorio de energía solar de la UAM (D-026); REQ-MET-01/04 exigen certificado vigente y calibración de dos puntos. · **Enmienda v1.14 (2026-12-09):** se añade REQ-EMC-01 (pre-compliance, no certificación, D-027). · **Enmienda v1.15 (2026-12-09):** BOM canónico de 49 líneas y costo único **47,07 USD/placa de componentes a q1** (235,36 USD/5; D-029); 41,21/42,96/45,91 quedan históricas. · **Enmienda v1.16 (2026-12-09):** regla de comunicación sin garantía absoluta; matriz de evidencia y riesgos residuales en `00_Gestion/ESTADO_V7.md` (D-031). · **Enmienda v1.17 (2026-12-09):** D-009 aprobada con errata 3; V7-B IRFP4668 200 V con enclavamiento duro Vbanco<5 V y riesgo residual 199,4 V documentado. · **Enmienda v1.18 (2026-12-09):** REQ-SEG-01 exige GND1 al 0 V aislado (D-033); se añade la compuerta de fabricación D-034 (no hay PCB definitiva hasta cerrar arquitectura, BOM completo y simulaciones).
**Decisiones del solicitante:** calidad de medición + refinamiento + banco compacto conmutado; <100 USD/placa; validación publicable + RREDSI.
**Base:** `10_Investigacion_Literatura/analisis/ESTADO_DEL_ARTE_V7.md` y sus 3 informes.

> Regla de lectura: cada requisito tiene ID, prioridad (P1 = obligatorio, P2 = esperado, P3 = deseable) y método de verificación (E = ensayo, A = análisis, I = inspección). Todo P1 debe verificarse antes del cierre V7.

## 1. Objeto y alcance

Trazador portátil de curva I-V para comisionado y auditoría de strings fotovoltaicos a nivel industrial, de bajo costo, con informe STC y veredicto pasa/falla. Fuera de alcance: medición en línea sin desconexión (→ V8), certificación formal de laboratorio, monitoreo continuo tipo SCADA.

Alcance de la fase V7-A (D-019): hardware + firmware mínimo de bring-up + plan de ensayo. Carcasa, MC4, IP65/67, batería y calibración trazable quedan como integración de sistema; no son requisito de cierre de esta fase.

## 2. Referencias normativas

IEC 60904 (medición I-V, STC 1000 W/m² · 25 °C · AM1.5) · IEC 60904-1:2020 (procedimiento de medida: error capacitivo de barrido ≤ 0,5 %, verificado al doble de velocidad) · IEC 61829:2015 (medición en campo de curvas I-V de arrays; exactitud ±1 % de Voc e Isc con 4 hilos e irradiancia suficiente para STC) · IEC 60891:2021 Proc. 1 (corrección T/G) · IEC 62446-1 (comisionado; la I-V documenta el acta) · IEC 61724-1 (monitorización, clases de exactitud) · IEC 61010-1 (seguridad equipo de medida, requisito guía para el diseño HV).

## 3. Requisitos eléctricos y de medida (P1 salvo nota)

| ID | Requisito | Verif. |
|---|---|---|
| REQ-EL-01 | Voc medible 0–100 V con AMC1311B y **atenuador 0,5** a la entrada del ADS131M04 (±1,2 V); condición de ensayo práctica: **85 V máximo** (D-023) | E |
| REQ-EL-02 | Isc medible 0–30 A | E |
| REQ-EL-03 | Error en Pmax (corregida a STC) < 3 % contra referencia trazable, en 200–1000 W/m² | E |
| REQ-EL-04 | MPP localizado con interpolación (error de cuantización < 0,5 %) | A+E |
| REQ-EL-05 | ≥ 200 puntos útiles por barrido; barrido **5–200 ms** según panel (integral exacta del diodo, no la regla simple ni la 0,55), tasa **64 kSPS** (8,192 MHz, OSR 64; el ADS131M04 solo ofrece 64/32/16 kSPS) con ≥200 puntos incluso con C −20 % (428 en el peor caso); verificación IEC 60904-1 al doble de velocidad | E |
| REQ-EL-06 | Extrae Isc, Voc, Vmpp, Impp, Pmax, FF por barrido; Rs/Rsh por pendientes en PC | E |
| REQ-MET-01 | Registra G (celda de referencia calibrada del laboratorio UAM o piranómetro calibrado, ±2 % o mejor, con certificado vigente) y Tc backsheet (±1 °C, DS18B20) sincronizados a cada curva | E |
| REQ-MET-02 | Corrección a STC por IEC 60891 Proc. 1 (simplificada si no hay Rs; documentar) | A+E |
| REQ-MET-03 | Verifica descarga completa del banco (Vbanco < 5 V con canal propio y SAFE5) antes de cada barrido; aborta si hay carga residual | E |
| REQ-MET-04 | Presupuesto de incertidumbre GUM con U(k=2) ≤ 3 % en Pmax; exige G ≤ 1 %, certificado de calibración de G vigente y traslado a STC ≤ 1,0 % (con G ±2 % el presupuesto da 3,88 % y no cumple; sin certificado, D-026 se reabre) | A+E |

## 4. Seguridad (P1; el salto a 1500 V lo exige todo)

| ID | Requisito | Verif. |
|---|---|---|
| REQ-SEG-01 | Aislamiento funcional entre etapa de potencia (≤100 V diseño) y control (optos + ISO1540 como V6; distancias según IEC 61010-1 para 100 V); **GND1 del AMC1311B al 0 V aislado, no a GND** (D-033); reforzado queda para V8 | A+I |
| REQ-SEG-02 | Descarga automática del banco al terminar/abortar/apagar + bleed permanente + testigo de "banco cargado" (E máx. ≈ 34,5 J a 100 V; 23,8 J a 85 V, condición de ensayo D-023) | E |
| REQ-SEG-03 | Fusible serie **30 A/600 VDC (KLKD030)** en prototipo y V7-B, protección de polaridad inversa y TVS/sobretensión en entrada HV; OVP hardware a 100 V | I+E |
| REQ-SEG-08 | La TVS no puede clampar la falla (800 A) ni la apertura de 30 A; el Q1 es el clamp por avalancha. Para producción se exige Q1 de 200 V: la V7-B usa **IRFP4668PBF** (D-025) con **enclavamiento duro Vbanco<5 V** antes de conectar el panel; el caso 199,4 V (panel invertido + banco cargado) queda como riesgo residual documentado (D-009). El prototipo usa 150 V con cable ≤2 m/1 µH y ensayo de apertura/polaridad inversa | I+E |
| REQ-SEG-04 | Conectores MC4 y envolvente IP67 en la **V7-B de campo**; en el prototipo de banco (D-020) basta envolvente y conectores compatibles, sin sellado (P3). Sin partes HV accesibles | I |
| REQ-SEG-05 | Estudio de energía del banco (E=½CV²) y dimensionado C por rango: t ≈ C·Voc/(0,55·Isc) ≥ 20 ms con E acotada y descarga segura | A |
| REQ-SEG-06 | Si el instrumento se usa para evaluar conformidad (dictamen RETIE), calibración trazable a patrones nacionales (INM) con laboratorio acreditado ONAC y certificado con U y k=2 | I |
| REQ-SEG-07 | Procedimiento escrito de trabajo con tensión (Res. 5018/2019, ≥25 V) y de trabajo en alturas >2 m (Res. 4272/2021), con EPP dieléctrico y permiso | I |

## 5. Hardware (P1 salvo nota)

Arquitectura física (D-018): una sola PCB integra P+S+C+X; "placa completa" = ese PCB único.

REQ-HW-01: banco capacitivo **fijo de 6,6 mF (3×2200 µF/100 V, LCSC C134576)**, con TVS a 110 V que fija el techo, para t ≈ 10–67 ms según panel. Se descarta el banco conmutado 2200/4700 µF: a 30 A/40 V daría 2,8–6,0 ms (178–381 puntos a 64 kSPS); el de 2200 µF no llega a 200 y el de 4700 µF sí, pero el banco de 6,6 mF da 535 puntos y reduce el error de desfase I–V y el de capacidad del módulo (P1) (A+E). REQ-HW-02: cadena aislada 2× AMC3301 (I por shunt 2 mΩ, V por divisor) + ADS131M04 por SPI aislado (ISO7741); alternativa low-side INA239 solo si el costo aprieta; INA228 descartado a 100 V (bus 85 V) (P1) (E). REQ-HW-03: XIAO ESP32-S3 (dual-core + GDMA para muestreo SPI + cálculo en paralelo); TFT IPS 2,4" SPI como pantalla principal, OLED 0,96" secundario/opcional (P1) (E). REQ-HW-04: almacenamiento local CSV crudo (V,I,G,T,timestamp) + transmisión a PC (P1) (E). REQ-HW-05: alimentación portátil por batería con autonomía ≥ 50 barridos (P2) (E). REQ-HW-06: telemetría MQTT ligera (P3).

## 6. Firmware (P1 salvo nota)

REQ-FW-01: FSM con diagnóstico de arranque (sensores, SD, banco descargado), barrido, descarga segura y modo error con `safetyStop()` (E). REQ-FW-02: a bordo solo Isc/Voc/MPP/FF por interpolación + flags de validez (monotonicidad V, saturación ADC, nº muestras); prohibido ajustar modelo un diodo o IEC 60891 completa en el MCU (I+A). REQ-FW-03: corrige bugs heredados V6 (`temp_C` real, etiqueta de fase, verificación de descarga) (E). REQ-FW-04: comandos UART/JSON + OTA tras inactividad (P2) (E).

## 7. Software PC y UX (P1 salvo nota)

REQ-SW-01: curvas I-V/P-V, parámetros STC, informe exportable con veredicto (sano / sombreado / Rs alta / Rsh baja / PID sospechoso) estilo flujo Fluke SMFT-1000: 1 barrido → veredicto + guardado (E). REQ-SW-02: remuestreo a V uniforme, filtrado, Rs/Rsh, ajuste un diodo opcional, comparativa contra datasheet e histórico (P2) (E).

## 8. Costo, validación y entrega

REQ-COST-01 (P1): **prototipo V7-A**: BOM de placa < 100 USD, **sin conectores ni carcaza**, con ensamble manual (D-021). **V7-B de campo**: PCBA JLCPCB con techo de **140–160 USD**. BOM del bloque de potencia (D-029): **49 líneas, 0 problemas, 47,07 USD/placa de componentes a q1** (235,36 USD/5); el techo de 100 USD incluye PCB, esténcil y envío. La tapa de 160 V queda descartada (D-023); el Q1 de 200 V para V7-B es IRFP4668 (D-025).

**Regla de comunicación (D-031):** no se declara “100 % garantizado” ni “funcionalidad garantizada”; la evidencia P1 y los riesgos residuales están en `00_Gestion/ESTADO_V7.md`.

**Compuerta de fabricación (D-034):** no se manda a fabricar la PCB definitiva hasta cerrar todas las decisiones de arquitectura, unificar y verificar el BOM P+S+C+X con precios/stock, completar las simulaciones de arquitectura y triar ERC/DRC. El pedido de 5 placas de D-021 queda condicionado a esta compuerta.

- **R2:** la topología V6 (80 V) no escala directa a 1500 V: el diseño debe revalidar método y banco de carga primero.
- **R3:** sin celda de referencia calibrada no hay <3 % creíble (el sensor G domina el error).

## 9. Compatibilidad electromagnética (P2)

REQ-EMC-01 (P2): **pre-compliance EMC**, no certificación. Plan de ensayo **conducido 150 kHz–30 MHz** y **radiado 30 MHz–1 GHz**, con LISN/antenas y analizador de espectro si están disponibles; layout con lazos pequeños, filtros de entrada/salida y apantallamiento del ADC. No se declara conformidad CE/IEC 61326-1; si JPCC o una venta futura la exigen, se añade como fase con presupuesto (D-027).
