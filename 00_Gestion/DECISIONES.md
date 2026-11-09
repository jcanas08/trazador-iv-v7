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

- **Fecha:** abierta desde 2026-09-12 · **Estado:** ABIERTA
- **Opciones:** (a) INA228 directo con divisor y shunt low-side; (b) AMC3301 + ADS131M04 aislado;
  (c) INA239 low-side.
- **Datos que faltan:** stock y precio en LCSC/JLCPCB de cada opción, y el error real de cada
  cadena. Los produce el eje `06_Investigacion/2026-11_Actualizacion_SoA/sensado/`.
- **Restricción dura:** a 100 V el bus del INA228 (85 V) no alcanza; con divisor pierde exactitud
  y aislamiento. Si el alcance baja a 72 V, el INA228 entra directo.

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
