# Pliego de requisitos — Trazador I-V V7

**Versión:** 1.2 (2026-09-12) · **Estado:** congelado para diseño · **Enmienda v1.2:** rango máximo 100 V/30 A (mide cualquier panel + margen; el bus de 85 V del INA228 queda insuficiente → sensor nuevo obligatorio). V7 = panel individual refinado; string pasa a V8. · **Enmienda v1.3 (2026-10-25):** se añaden IEC 61829:2015 e IEC 60904-1:2020 a las referencias normativas (§2) por ser las normas que rigen un trazador de campo; no cambia ningún requisito eléctrico.
**Decisiones del solicitante:** calidad de medición + refinamiento + banco compacto conmutado; <100 USD/placa; validación publicable + RREDSI.
**Base:** `10_Investigacion_Literatura/analisis/ESTADO_DEL_ARTE_V7.md` y sus 3 informes.

> Regla de lectura: cada requisito tiene ID, prioridad (P1 = obligatorio, P2 = esperado, P3 = deseable) y método de verificación (E = ensayo, A = análisis, I = inspección). Todo P1 debe verificarse antes del cierre V7.

## 1. Objeto y alcance

Trazador portátil de curva I-V para comisionado y auditoría de strings fotovoltaicos a nivel industrial, de bajo costo, con informe STC y veredicto pasa/falla. Fuera de alcance: medición en línea sin desconexión (→ V8), certificación formal de laboratorio, monitoreo continuo tipo SCADA.

## 2. Referencias normativas

IEC 60904 (medición I-V, STC 1000 W/m² · 25 °C · AM1.5) · IEC 60904-1:2020 (procedimiento de medida: error capacitivo de barrido ≤ 0,5 %, verificado al doble de velocidad) · IEC 61829:2015 (medición en campo de curvas I-V de arrays; exactitud ±1 % de Voc e Isc con 4 hilos e irradiancia suficiente para STC) · IEC 60891:2021 Proc. 1 (corrección T/G) · IEC 62446-1 (comisionado; la I-V documenta el acta) · IEC 61724-1 (monitorización, clases de exactitud) · IEC 61010-1 (seguridad equipo de medida, requisito guía para el diseño HV).

## 3. Requisitos eléctricos y de medida (P1 salvo nota)

| ID | Requisito | Verif. |
|---|---|---|
| REQ-EL-01 | Voc medible 0–100 V (cubre cualquier panel + margen) | E |
| REQ-EL-02 | Isc medible 0–30 A | E |
| REQ-EL-03 | Error en Pmax (corregida a STC) < 3 % contra referencia trazable, en 200–1000 W/m² | E |
| REQ-EL-04 | MPP localizado con interpolación (error de cuantización < 0,5 %) | A+E |
| REQ-EL-05 | ≥ 200 puntos útiles por barrido; barrido 20–45 ms según panel (regla conservadora `t ≈ C·Voc/(0,55·Isc)`, no la simple `C·Voc/Isc`), tasa ≥ 5 kSPS en el peor caso | E |
| REQ-EL-06 | Extrae Isc, Voc, Vmpp, Impp, Pmax, FF por barrido; Rs/Rsh por pendientes en PC | E |
| REQ-MET-01 | Registra G (celda de referencia o piranómetro, ±2 % o mejor) y Tc backsheet (±1 °C) sincronizados a cada curva | E |
| REQ-MET-02 | Corrección a STC por IEC 60891 Proc. 1 (simplificada si no hay Rs; documentar) | A+E |
| REQ-MET-03 | Verifica descarga completa del banco (Vcap≈0) antes de cada barrido; aborta si hay carga residual | E |
| REQ-MET-04 | Presupuesto de incertidumbre GUM con U(k=2) ≤ 3 % en Pmax; exige G ≤ 1 % y traslado a STC ≤ 1,0 % (con G ±2 % el presupuesto da 3,88 % y no cumple) | A+E |

## 4. Seguridad (P1; el salto a 1500 V lo exige todo)

| ID | Requisito | Verif. |
|---|---|---|
| REQ-SEG-01 | Aislamiento funcional entre etapa de potencia (≤100 V diseño) y control (optos + ISO1540 como V6; distancias según IEC 61010-1 para 100 V); reforzado queda para V8 | A+I |
| REQ-SEG-02 | Descarga automática del banco al terminar/abortar/apagar + bleed permanente + testigo de "banco cargado" (E máx. ≈ 34,5 J a 100 V con 6900 µF) | E |
| REQ-SEG-03 | Fusible serie, protección de polaridad inversa y TVS/sobretensión en entrada HV | I+E |
| REQ-SEG-04 | Conectores MC4, envolvente IP67 (P3: IP65 mínimo aceptable en prototipo), sin partes HV accesibles | I |
| REQ-SEG-05 | Estudio de energía del banco (E=½CV²) y dimensionado C por rango: t ≈ C·Voc/(0,55·Isc) ≥ 20 ms con E acotada y descarga segura | A |
| REQ-SEG-06 | Si el instrumento se usa para evaluar conformidad (dictamen RETIE), calibración trazable a patrones nacionales (INM) con laboratorio acreditado ONAC y certificado con U y k=2 | I |
| REQ-SEG-07 | Procedimiento escrito de trabajo con tensión (Res. 5018/2019, ≥25 V) y de trabajo en alturas >2 m (Res. 4272/2021), con EPP dieléctrico y permiso | I |

## 5. Hardware (P1 salvo nota)

REQ-HW-01: banco capacitivo **fijo de 6,6 mF (3×2200 µF) a 160 V** (derating 1,6× sobre 100 V), para t ≈ 10–67 ms según panel. Se descarta el banco conmutado 2200/4700 µF: a 30 A/40 V daría 3,4–7,2 ms (84–180 puntos a 25 kSPS), insuficiente para 200 puntos, y el banco grande reduce el error de desfase I–V y el de capacidad del módulo (P1) (A+E). REQ-HW-02: cadena aislada 2× AMC3301 (I por shunt 2 mΩ, V por divisor) + ADS131M04 por SPI aislado (ISO7741); alternativa low-side INA239 solo si el costo aprieta; INA228 descartado a 100 V (bus 85 V) (P1) (E). REQ-HW-03: XIAO ESP32-S3 (dual-core + GDMA para muestreo SPI + cálculo en paralelo); TFT IPS 2,4" SPI como pantalla principal, OLED 0,96" secundario/opcional (P1) (E). REQ-HW-04: almacenamiento local CSV crudo (V,I,G,T,timestamp) + transmisión a PC (P1) (E). REQ-HW-05: alimentación portátil por batería con autonomía ≥ 50 barridos (P2) (E). REQ-HW-06: telemetría MQTT ligera (P3).

## 6. Firmware (P1 salvo nota)

REQ-FW-01: FSM con diagnóstico de arranque (sensores, SD, banco descargado), barrido, descarga segura y modo error con `safetyStop()` (E). REQ-FW-02: a bordo solo Isc/Voc/MPP/FF por interpolación + flags de validez (monotonicidad V, saturación ADC, nº muestras); prohibido ajustar modelo un diodo o IEC 60891 completa en el MCU (I+A). REQ-FW-03: corrige bugs heredados V6 (`temp_C` real, etiqueta de fase, verificación de descarga) (E). REQ-FW-04: comandos UART/JSON + OTA tras inactividad (P2) (E).

## 7. Software PC y UX (P1 salvo nota)

REQ-SW-01: curvas I-V/P-V, parámetros STC, informe exportable con veredicto (sano / sombreado / Rs alta / Rsh baja / PID sospechoso) estilo flujo Fluke SMFT-1000: 1 barrido → veredicto + guardado (E). REQ-SW-02: remuestreo a V uniforme, filtrado, Rs/Rsh, ajuste un diodo opcional, comparativa contra datasheet e histórico (P2) (E).

## 8. Costo, validación y entrega

REQ-COST-01 (P1): BOM < 100 USD/placa sin gabinete (I). **Conflicto documentado (2026-11-09):** con 100 V/30 A, IP65/67 y MC4, el BOM de partes no baja de ~110–180 USD según el alcance (PVTrace 2026: 161 USD sin PCB con un instrumento de 20 A; ver `06_Investigacion/2026-11_Actualizacion_SoA/pvtrace/`). El techo de 100 USD exige recortar alcance (sin batería, sin seccionador DC, caja IP20) o subirlo. Decisión pendiente del solicitante. REQ-VAL-01 (P1): protocolo publicable — calibración contra patrón, N ≥ 30 curvas en ≥ 3 irradiancias, MAPE/RMSE vs modelo un diodo y vs datasheet, budget de error documentado término a término (E). REQ-VAL-02 (P1): dossier RREDSI con resultados. REQ-DOC-01 (P2): guía de usuario + BOM + PCB abiertos estilo IV Swinger.

## 9. Riesgos asumidos

R1: 1500 V/30 A a <100 USD es retador (relés/contactores HV, aislamiento reforzado y envolvente mandan en el costo). R2: la topología V6 (80 V) no escala directa a 1500 V: el diseño debe revalidar método y banco de carga primero. R3: sin celda de referencia calibrada no hay <3 % creíble (el sensor G domina el error).
