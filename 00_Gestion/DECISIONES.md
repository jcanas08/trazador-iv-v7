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

- **Fecha:** cerrada el 2026-11-09 · **Estado:** CERRADA — alcance 100 V confirmado por el usuario
- **Decisión:** 2× AMC3301DWER + ADS131M04IPWR con shunt 2 mΩ (13,22 USD q1 / 10,19 q100;
  ≤0,2 % tras calibración, 200 pts en 6,25 ms, aislamiento 4,25 kVrms, muestreo simultáneo).
- **Descartado:** INA228 directo a 72 V (8,71 USD). Era un cost-down válido solo con tierra común
  y 72 V; el usuario priorizó cubrir cualquier panel y el aislamiento.
- **Razón técnica:** el INA228 convierte V e I en secuencia (50 µs); con `dV/dt = I/C` eso
  sobreestima P en 2,3 % a 30 V, del orden del presupuesto de 3 %. El ADS131M04 muestrea 4 canales
  a la vez y elimina el desfase. A 100 V el bus de 85 V del INA228 obliga a divisor y no aísla.
- **Documento:** `07_Diseno_V7/DECISION_SENSOR_2026-11-09.md`.

## D-004 · MCU: ESP32-C3 o ESP32-S3

- **Fecha:** 2026-11-09 · **Estado:** RECOMENDADA — S3
- **Decisión:** XIAO ESP32-S3 (doble núcleo, 512 KB SRAM + 8 MB PSRAM, USB-OTG, GDMA) por +3 USD.
- **Razón:** el barrido de 6,25 ms con ADS131M04 exige GDMA y doble buffer; el C3 se queda corto
  de pines y de RAM para TFT + SD + SPI del ADC. El footprint XIAO es común, así que el PCB puede
  admitir ambos como plan B.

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

## D-010 · Banco capacitivo fijo de 6,6 mF / 160 V

- **Fecha:** 2026-11-09 · **Estado:** RECOMENDADA
- **Decisión:** 3×2200 µF/160 V en paralelo (6,6 mF), sin conmutación de valores.
- **Razón:** a 30 A/40 V un banco de 2200 µF da 3,4 ms (84 puntos a 25 kSPS) y uno de 4700 µF
  7,2 ms (180 puntos): ninguno llega a 200. El banco grande da 10–67 ms en 22–100 V y reduce el
  error de desfase I–V (de 2,3 % a 0,13–0,3 %) y el de capacidad del módulo. Derating 1,6× sobre
  100 V, como PVTrace.
- **Consecuencia:** el BOM cambia (3 condensadores de 2200 µF en vez de 2200+4700 y 3 relés). Se
  elimina la conmutación de banco y su lógica.
- **Restricción verificada (2026-11-09):** **no hay 2200 µF/160 V en LCSC**; el máximo de esa
  capacidad en el catálogo es 100 V.
- **DECISIÓN DEL SOLICITANTE (2026-11-09):** **3× C134576 (2200 µF/100 V, stock 370, 2,04 USD)**
  + TVS a 110 V. Proveedor único LCSC, 6,12 USD, derating 1,0×. Se descarta el 160 V por
  Mouser/TME (rompe el proveedor único) y los 2×4700 µF (más energía de la necesaria).
- **Consecuencia eléctrica:** la TVS fija el techo en 110 V y el banco trabaja a 100 V nominales;
  el diseño debe garantizar que la tensión de entrada no supere 100 V antes de conectar el banco
  (protección de polaridad y secuencia de conexión).

## D-011 · Cumplimiento normativo colombiano

- **Fecha:** 2026-11-09 · **Estado:** CERRADA (informativa)
- **Decisión:** el V7 no es producto RETIE (no está en la tabla de 56 productos) ni está sujeto a
  control metrológico legal de la SIC. Pero si sus curvas se usan para un dictamen RETIE, la
  calibración trazable es exigible; y medir un arreglo energizado es trabajo con tensión
  (Res. 5018/2019, ≥25 V).
- **Consecuencia:** añadir REQ-SEG-06 y REQ-SEG-07; citar las NTC vigentes (NTC 5513:2010,
  NTC 5678:2025, NTC 5679:2011), no las IEC genéricas, en los documentos para Colombia.
- **Documento:** `06_Investigacion/2026-11_Actualizacion_SoA/normativa_colombia/`.

## D-012 · Techo de costo: 100 USD por placa, sin conectores ni carcaza

- **Fecha:** 2026-11-09 · **Estado:** CERRADA (solicitante)
- **Decisión:** se mantienen 100 V/30 A y el techo de 100 USD. Los 100 USD cuentan **por placa** y
  **no incluyen conectores ni carcaza**. El resto del alcance se decide según el desarrollo.
- **Consecuencia:** el BOM de placa estimado es ≈87 USD con ensamble manual y ≈137-158 USD con
  PCBA de JLCPCB. El techo se sostiene solo si el ensamble es manual o parcial; si se terceriza,
  hay que subir el techo o recortar partes.
- **Documento:** `07_Diseno_V7/ESTIMACION_COSTO_PLACA.md`.
