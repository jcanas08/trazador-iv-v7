# Registro de decisiones — Trazador I-V

Formato: una entrada por decisión, con fecha, estado y la razón. Las decisiones abiertas llevan
`ABIERTA` y la pregunta exacta que hay que responder.

## D-001 · Alcance del V7: panel individual, no string

- **Fecha:** 2026-09-12 (v1.2) · **Estado:** CERRADA
- **Decisión:** V7 mide 0–100 V / 0–30 A, un panel (o dos en serie). El string de 1500 V pasa a V8.
- **Razón:** el estudio de factibilidad demuestra que 1500 V/30 A no cierra ni a 261 USD ni a
  159 USD con SCR; el banco de 400 µF/1600 V almacena 450 J y exige 83 kSPS. La física no negocia.
- **Consecuencia:** el techo de 100 USD es alcanzable solo en este alcance.

## D-002 · Método de carga: capacitiva conmutada

- **Fecha:** 2026-09-12 · **Estado:** CERRADA
- **Decisión:** banco 2200 + 4700 µF (≈6900 µF) a 100 V, conmutado por relés, descarga resistiva.
- **Razón:** es el método más barato y rápido; la revisión de Morales-Aragonés 2021 y Xiao 2025
  muestran que el convertidor introduce rizado y el MOSFET lineal disipa toda la potencia.
- **Verificación:** simulación propia en `04_Simulacion/ngspice/v7_banco_capacitivo/` (t 67–69 ms,
  Pmax 764 W para 100 V/10 A, E 34,5 J). La regla `t ≈ C·Voc/Isc` se cumple con +0,6 % a +6,1 %.

## D-003 · Sensor de tensión/corriente

- **Fecha:** abierta desde 2026-09-12 · **Estado:** RECOMENDADA (2026-11-09), pendiente de confirmar el alcance
- **Recomendación a 100 V:** 2× AMC3301DWER + ADS131M04IPWR con shunt 2 mΩ (13,22 USD, ≤0,2 % tras
  calibración, 200 pts en 6,25 ms, aislamiento 4,25 kVrms, muestreo simultáneo).
- **Recomendación a 72 V:** INA228 directo con shunt 1 mΩ (8,71 USD), sin divisor y con tierra
  común. Es un cost-down legítimo solo si el operador no toca USB/debug con el panel conectado.
- **Razón técnica:** el INA228 convierte V e I en secuencia (50 µs); con `dV/dt = I/C` eso
  sobreestima P en 2,3 % a 30 V, del orden del presupuesto de 3 %. El ADS131M04 muestrea 4 canales
  a la vez y elimina el desfase. A 100 V el bus de 85 V del INA228 obliga a divisor y no aísla.
- **Documento:** `07_Diseno_V7/DECISION_SENSOR_2026-11-09.md`.

## D-004 · MCU: ESP32-C3 o ESP32-S3

- **Fecha:** abierta desde 2026-09-12 · **Estado:** ABIERTA
- **Recomendación vigente:** S3 (doble núcleo, PSRAM, USB-OTG, GDMA) por +3 USD.
- **Restricción:** el footprint XIAO es compatible entre C3 y S3; el PCB puede admitir ambos.

## D-005 · Proveedor de fabricación y partes

- **Fecha:** 2026-11-09 · **Estado:** CERRADA
- **Decisión:** JLCPCB para PCB y PCBA; LCSC como catálogo de partes.
- **Consecuencia:** todo el BOM debe tener LCSC Part Number y pasar el verificador
  `~/.hermes/skills/jlcpcb/scripts/verificar_bom_jlc.py` antes de congelar.

## D-006 · Corrección a STC en el PC, no en el MCU

- **Fecha:** 2026-09-12 · **Estado:** CERRADA
- **Decisión:** el MCU calcula Isc/Voc/MPP/FF por interpolación; el ajuste de un diodo, IEC 60891
  y el diagnóstico corren en el PC.
- **Razón:** RAM y determinismo del MCU; la corrección no es tiempo real.

## D-007 · El V6 no es evidencia de calibración

- **Fecha:** 2026-11-04 · **Estado:** CERRADA
- **Decisión:** el ensayo de 150 W se acepta como demostración de concepto, no como validación
  metrológica. Antes de RREDSI/YCAF hay que regenerar el CSV con metadatos G/T y shunt corregido.
- **Razón:** el reporte no tiene CSV crudo, el firmware archivado no es el del ensayo y el shunt
  del BOM (10 mΩ) no coincide con el de la teoría (1 mΩ).

## D-008 · Base bibliográfica única

- **Fecha:** 2026-11-09 · **Estado:** CERRADA
- **Decisión:** `05_Biblioteca/` es la única fuente de papers, datasheets y normas. Los informes
  citan desde `BIBLIOGRAFIA.bib`; no se admiten citas sin ficha.

## D-009 · Conmutación del banco: MOSFET, no relé HF105F

- **Fecha:** 2026-11-09 · **Estado:** RECOMENDADA
- **Decisión:** sustituir el HF105F por IRFP4568PBF (150 V, 171 A, 5,9 mΩ) + TLP5702 +
  B1212S-1WR3 (4,47 USD).
- **Razón:** el HF105F declara 28 VDC máximo y 20 A; no conmuta 100 VDC. La variante de LCSC
  (C2976768) es además de bobina 5 V, no 12 V. El HF49FD a 100 VDC solo corta 0,3 A. El
  VS-25TTS16 está sin stock en las 6 variantes.
- **Documento:** `07_Diseno_V7/DECISION_SENSOR_2026-11-09.md` §3.
