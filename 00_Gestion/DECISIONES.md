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
- **Decisión final (2026-11-09):** **AMC3301DWER** (corriente, shunt de 2 mΩ **HoSRX3920-5W-2mR-0.5 %**,
  C18724174, 5 W, ±0,5 %, 25 ppm) + **AMC1311BDWVR** (tensión, grado B, 1 GΩ) +
  **B0303S-1WR3** (3,3 V aislados para el lado alto del AMC1311B) + **ADS131M04IPWR** + oscilador
  de **8,192 MHz**. Costo de la cadena ≈**13,7 USD**; RSS de tensión ≈0,28 % sin calibrar y
  ≈0,12–0,15 % tras calibración de dos puntos; 200 puntos en 6,25 ms; aislamiento 5 kVrms (señal) y
  1,5 kV (DC-DC); muestreo simultáneo de 4 canales.
- **Descartado:** INA228 directo a 72 V (8,71 USD). Era un cost-down válido solo con tierra común
  y 72 V; el usuario priorizó cubrir cualquier panel y el aislamiento.
- **Razón técnica:** el INA228 convierte V e I en secuencia (50 µs); con `dV/dt = I/C` eso
  sobreestima P en 2,3 % a 30 V, del orden del presupuesto de 3 %. El ADS131M04 muestrea 4 canales
  a la vez y elimina el desfase. A 100 V el bus de 85 V del INA228 obliga a divisor y no aísla.
- **Confirmación del solicitante (2026-11-09):** **AMC3301DWER**, **AMC1311BDWVR**,
  **B0303S-1WR3**, el oscilador **3N08192G33YC**, el **ESP32-S3FH4R2**, el **ADS131M04IPWR** y el
  shunt **HoSRX3920-5W-2mR-0.5 %** (C18724174) quedan confirmados pieza por pieza. **Toda la
  cadena de medida está confirmada.**
- **Documento:** `07_Diseno_V7/DECISION_SENSOR_2026-11-09.md`.
- **Enmienda 2026-11-09:** el AMC3301 entrega su salida en el **lado de control**; el ADS131M04
  va en ese mismo lado y su SPI se conecta directo al MCU. El **ISO7741 es innecesario** y se
  elimina del BOM. El ADC necesita un reloj externo de **8,192 MHz** en `CLKIN` (oscilador
  C252332 o MCLK del ESP32-S3). El shunt va en el **retorno** (lado bajo) porque el común del
  AMC3301 admite −2…+3,4 V respecto a `HGND`. Detalle: `NOTA_MEDIDA_AMC3301_ADS131M04.md`.
- **Decisión cerrada 2026-11-09 (canal de tensión):** el AMC3301 **no sirve para el divisor**: su
  corriente de polarización de −30 µA y su entrada de 22 kΩ introducen decenas de mV de error. Se
  usa **AMC1311BDWVR** (grado B: 1 GΩ, ±15 nA, 0–2 V, ganancia 1, ±0,2 % de ganancia, ±2,5 mV de
  offset a 3,3 V) + **B0303S-1WR3** (3,3 V aislados, 1 W, 1,5 kV). El divisor pasa de 400:1 (mal
  escrito en el BOM como 1 MΩ/39 kΩ = 26,6:1) a **55:1** (1 MΩ/18,2 kΩ, 0,1 %). El AMC3301 se
  queda solo en corriente. **Con esto quedan decididos los sensores de corriente y tensión.**

## D-004 · MCU: ESP32-S3FH4R2

- **Fecha:** 2026-11-09 · **Estado:** **CERRADA** (decisión del solicitante: seguir con ESP32 y
  usar el chip, no el board)
- **Decisión:** **ESP32-S3FH4R2** (C3013940, 3,4519 USD, 4 MB flash + 2 MB PSRAM en el mismo
  chip, QFN-56, 36 GPIO, doble núcleo 240 MHz, USB-OTG, WiFi/BLE, −40…+85 °C).
- **Descartados:** XIAO ESP32-S3 (11 GPIO, 10 USD), ESP32-S3R8 (solo −40…+65 °C), ESP32-S3FN8
  (sin PSRAM; es la alternativa si no se quiere PSRAM), ESP32-C6/C3 (23/22 GPIO, single-core),
  ESP32-S2 (sin BLE) y STM32 (sin WiFi/BLE y reescritura de firmware).
- **Consecuencia:** el chip pelado exige cristal de 40 MHz, red π, antena, desacople y una fuente
  de 3,3 V a ≥500 mA; el módulo ESP32-S3-WROOM sería la alternativa si no se quiere diseñar el RF.
- **Documento:** `07_Diseno_V7/SELECCION_MCU_ESP32.md`.
- **Confirmación del solicitante (2026-11-09):** el ESP32-S3FH4R2 queda confirmado pieza por pieza.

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

## D-009 · Conmutación del banco: 3 MOSFET + 2 drivers CA-IS3211

- **Fecha:** 2026-11-09 · **Estado:** **CERRADA CON PENDIENTE DE APROBACIÓN** (aprobación diferida a investigación, 2026-12-09; variante B, Q2 de 200 V y red de compuerta lenta pendientes de confirmación del solicitante)
- **Enmienda 2026-12-09 (investigación):** el solicitante deja la aprobación pendiente y encarga una investigación independiente (teoría + simulaciones propias) para confirmar la configuración ideal del corte y la descarga; dueño: Atenea; revisión: 2026-12-10. El BOM no se congela hasta el veredicto.
- **Decisión:** Q1a/Q1b = **2× IRFP4568PBF** en back-to-back (surtidores comunes, 150 V, 171 A,
  5,9 mΩ) para corte bidireccional; Q2 = **IRF540NPBF** (100 V, 33 A, 44 mΩ) en la rama de
  descarga; **2× CA-IS3211VBJ** (5,7 kVrms, 5/6 A, UVLO 8 V, 12 V) + **2× B1212S-1WR3** (uno por
  referencia: Q1 flota en el surtidor común, Q2 está en PGND).
- **Descartado:** TLP5702H (exige VCC 15–30 V; el BOM proponía 12 V), AM1SS-1215S-1WR3 (3,23 USD),
  HF105F/HF49FD (no conmutan 100 VDC), VS-25TTS16 (sin stock).
- **Razón:** el HF105F declara 28 VDC/20 A y su variante LCSC es de bobina 5 V; el HF49FD a 100 VDC
  solo corta 0,3 A. El MOSFET no tiene arco DC y el CA-IS3211 trabaja a 12 V con 5,7 kVrms.
- **Costo:** 3 MOSFET + 2 drivers + 2 módulos ≈ **8,9 USD** (+1,89 sobre la propuesta anterior).
- **Errata 2026-11-09 (simulación):** la topología original (Q1 en el retorno + Q2/RD de banco+ a
  PGND) **no descarga el banco**: al abrir Q1, el banco− queda flotante y Q2/RD descarga el panel.
  Vbanco se queda en **64 V** a 500 ms (no baja de 5 V). La corrección es **Q1a/Q1b en el panel+**
  y **Q2/RD en el banco**; Vbanco baja a **0,21 V**. Los 3 MOSFET, 2 drivers y 2 B1212S no cambian;
  cambia el layout y la referencia del driver de Q1 (flota en panel+/banco+). Ver
  `04_Simulacion/ltspice/V7_conmutacion/`. **Pendiente de aprobación del solicitante.**
- **Errata 2 (2026-12-07, bloque de potencia):** Q2 pasa de **IRF540NPBF (100 V)** a
  **IRFP250NPBF (200 V, 30 A, 75 mΩ, C2580)** porque el banco trabaja a 100 V y la TVS de 110 V
  deja al IRF540N sin margen de Vds. La red de compuerta de Q1 pasa de 10 Ω + BAT54 de apagado
  rápido a **10 Ω de encendido + 110 Ω de apagado** (2×220 Ω en paralelo) con snubber de
  10 Ω + 10 nF: abrir 30 A con 10 Ω produce 150,3 V de Vds; con 110 Ω baja a 123,0 V. Q1, los
  2 drivers y los 2 B1212S no cambian. Evidencia: `07_Diseno_V7/POTENCIA_VERIFICACION.md` §6.
  **La variante B y estos cambios siguen pendientes de aprobación del solicitante; no se congela
  el BOM de fabricación hasta esa confirmación.**
- **Documento:** `07_Diseno_V7/NOTA_CONMUTACION_MOSFET.md`; `07_Diseno_V7/POTENCIA_V7.md` §5.
- **Enmienda 2026-12-09 (D-025):** para la **V7-B**, Q1 pasa a **2× IRFP4668PBF** (200 V, 9,7 mΩ, C2921); el prototipo mantiene **2× IRFP4568PBF** (150 V, 5,9 mΩ) con cable ≤2 m/1 µH.

## D-010 · Banco capacitivo fijo de 6,6 mF / 100 V

- **Fecha:** 2026-11-09 · **Confirmada:** 2026-12-09 · **Estado:** **CERRADA** (confirmada por el solicitante)
- **Decisión:** 3×2200 µF/**100 V** en paralelo (6,6 mF), sin conmutación de valores. Se evaluó
  160 V, pero no existe en LCSC; el techo lo fija la TVS a 110 V.
- **Razón:** a 30 A/40 V un banco de 2200 µF da 2,8 ms (178 puntos a 64 kSPS) y uno de 4700 µF
  6,0 ms (381 puntos): el de 2200 µF no llega a 200 y el de 4700 µF sí. El banco de 6,6 mF da
  535 puntos y se mantiene porque además reduce el error de desfase I–V (de 2,3 % a 0,13–0,3 %) y
  el de capacidad del módulo. Derating 1,6× sobre 100 V, como PVTrace.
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
- **Enmienda 2026-12-09 (B1):** se recalcula el racional a 64 kSPS con la integral exacta: 2200 µF → 178 puntos y 4700 µF → 381 en el caso 40 V/30 A. D-010 se mantiene por margen de puntos (535) y precisión (desfase I–V y capacidad del módulo), y por decisión del solicitante.
- **Confirmación 2026-12-09 (B2):** el solicitante confirma el banco fijo de **6,6 mF (3× C134576)**; se descartan el banco conmutado 2200/4700 µF y la reducción a 4,4 mF.
- **Enmienda 2026-12-09 (D-023):** tapas de **100 V** en prototipo y V7-B; no se compran 160 V. El rango de diseño es 0–100 V y la condición de ensayo práctica es **85 V máximo** (1,18× de margen sobre la tapa).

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
- **Consecuencia:** el BOM de placa estimado es ≈87 USD con ensamble manual y ≈137-158 USD con PCBA de JLCPCB. El techo se sostiene solo si el ensamble es manual o parcial; si se terceriza, hay que subir el techo o recortar partes.
- **Enmienda 2026-12-09 (D-021):** el techo de 100 USD aplica al **prototipo V7-A con ensamble manual**; la **V7-B de campo** se fabrica con PCBA JLCPCB y techo de **140–160 USD**. El escenario de ensamble queda cerrado por etapa.
- **Documento:** `07_Diseno_V7/ESTIMACION_COSTO_PLACA.md`.

## D-013 · Protección y alimentación de control

- **Fecha:** 2026-11-09 · **Estado:** **CERRADA PARCIALMENTE (2026-12-09)** — protección, descarga y
  fusible cerradas; quedan abiertos las segundas fuentes y dos ensayos.
- **Alcance:** fusible de entrada, TVS de techo, resistencia de descarga RD y su interruptor Q2,
  bleed permanente, batería/autonomía, buck de control de 3,3 V, fuel gauge y la barrera de 1,5 kV
  frente a 3 kV del DC-DC del driver.
- **Hallazgos que la motivan:** (1) el BOM D-010 no tenía interruptor para RD; ya se añadió Q2
  (IRF540NPBF); (2) la energía del banco a 100 V es 33 J, no 26 J, así que RD de 100 W es marginal;
  (3) el problema del TLP5702 a 12 V **quedó resuelto** con el CA-IS3211VBJ, que trabaja a 12 V;
  (4) el fusible de 30 A debe verificarse contra Isc sostenida; (5) falta definir la fuente de
  3,3 V y la autonomía (batería, buck, fuel gauge).
- **Documento:** `07_Diseno_V7/NOTA_CONMUTACION_MOSFET.md` y `NOTA_MEDIDA_AMC3301_ADS131M04.md`.
- **Cierre 2026-12-07 (bloque de potencia):**
  - **Fusible:** KLKD030.T, 30 A, 600 VAC/VDC, 10×38, I²t 1409 A²s (C142957, stock 5). A 30 A
    queda al 100 % de Isc; la producción debe pasar a 35 A/300 VDC clase J. Portafusible de panel
    externo.
  - **Enmienda 2026-12-09 (B4):** se adopta **KLKD030.T 30 A/600 VDC** (C142957, stock 5,
    6,27 USD) en prototipo **y V7-B**; se descarta el fusible de 35 A/300 V clase J. La protección
    primaria es el OCP; el fusible es respaldo de cableado/banco. Portafusible de panel externo.
  - **TVS:** SMCJ110A (C2990111, stock 2855), dos: entrada y banco. Es clamp transitorio, no dump;
    el OV hardware de 105,4 V es la protección primaria.
  - **RD:** RXLG-200W-33R-J, 33 Ω/200 W (C47278851, stock 37): 50,5 W medios (25,3 %), 303 W pico,
    t5 = 653 ms a 100 V.
  - **Q2:** IRFP250NPBF, 200 V/30 A/75 mΩ (C2580), con R_G2 10 Ω y pull-down 10 kΩ.
  - **Bleed:** 4×100 kΩ 1206 1 % en paralelo (25 kΩ, 0,4 W total).
  - **Vbanco:** segundo AMC1311BDWVR (C783598) + B0303S-1WR3 (C7465185) + divisor 998 k/18,2 k
    0,1 %, al AIN3 del ADS131M04.
  - **OCP:** INA132 (C38199) + **TLV3201 (C105188)** a 33,8 A, que abre Q1 en ~8 µs; los TLV3012B quedan en U9/U15 para SAFE5/OV. El fusible queda como respaldo de cableado/banco.
  - **Sigue abierto:** segunda fuente de B1212S/banco/RD/Q1, ensayo de surge del C134576 a 122 V
    y la caída en caliente de 0,741 V, aceptada en B5 (D-024).
- **Regla:** no se congela el BOM de fabricación mientras la variante B de D-009 no esté aprobada.
- **Enmienda 2026-12-09 (D-023):** se mantienen TVS SMCJ110A y OV 100,0 V; la tapa de 160 V queda
  descartada. El ensayo práctico es a **85 V máximo** y el de surge cubre 85 V y 100 V.

## D-014 · RTC: FRTC1337S, no DS3231SN

- **Fecha:** 2026-11-09 · **Estado:** **CERRADA** (decisión del solicitante)
- **Decisión:** mantener **FRTC1337S** (C42413383, 0,46 USD q1 LCSC) con cristal externo de
  32,768 kHz.
- **Razón:** el DS3231SN es objetivamente más exacto (±2 ppm de 0 a +40 °C y ±3,5 ppm de −40 a
  +85 °C, con TCXO integrado) frente a un RTC sin TCXO que depende del cristal (típ. ±20 ppm ⇒
  ±1,7 s/día), pero cuesta 8,94–11,12 USD contra 0,46 USD. El sello de tiempo es metadato, no una
  magnitud de medida; 20× de costo no se justifica. Si se exige tiempo trazable, el punto medio es
  el DS3231MZ (±5 ppm, MEMS, SOIC-8, 3,205 USD, stock 19.147).
- **Consecuencia:** añadir al BOM un cristal de 32,768 kHz ±20 ppm, 12,5 pF, y dos condensadores de
  carga; sincronizar la hora al inicio de cada sesión de medida.

## D-015 · Enmienda de REQ-EL-05: ventana de barrido 5–200 ms y 64 kSPS

- **Fecha:** 2026-12-07 · **Estado:** **CERRADA** (aprobada por el solicitante)
- **Decisión:** REQ-EL-05 pasa de “20–45 ms” a **5–200 ms** con **≥200 puntos a 64 kSPS** y
  verificación IEC 60904-1 al doble de velocidad. Se mantiene el banco fijo de 6,6 mF (D-010).
- **Razón:** la integral exacta del diodo da 8,4 ms (40 V/30 A) a 151,5 ms (5 A/100 V) para 95 %
  de Voc; con C +20 % el máximo es 150,6 ms, así que una ventana de 130 ms no lo cubre. La regla
  `t ≈ C·Voc/(0,55·Isc)` sobreestima 1,8–1,9×. Un banco conmutado 2,2/6,6/15,7 mF acercaría los
  extremos pero rompe D-010 y añade conmutación y lógica.
- **Consecuencia:** la tasa de adquisición es **64 kSPS** (8,192 MHz, OSR 64; el ADS131M04 solo
  ofrece 64/32/16 kSPS). A 64 kSPS el peor caso (40 V/30 A) da 535 puntos y 428 con C −20 %. La
  ventana útil es 0–95 % Voc; el timeout se fija en 200 ms. El ensayo IEC 60904-1 al doble de
  velocidad queda como verificación de prototipo.
- **Enmienda 2026-12-09:** el valor vigente y único es **64 kSPS**. Archivos afectados: `REQUISITOS_V7.md` v1.9, `POTENCIA_V7.md` H-01/H-12, `POTENCIA_VERIFICACION.md` §3 y §12, `ARQUITECTURA_BLOQUES_V7.md` P.
- **Evidencia:** `04_Simulacion/potencia_v7/resultados/envelope.csv`;
  `07_Diseno_V7/POTENCIA_V7.md` §2.

## D-016 · Asignación de canales del ADS131M04: Vbanco entra en AIN3

- **Fecha:** 2026-12-07 · **Enmendada:** 2026-12-09 · **Estado:** **CERRADA** (enmendada en B7)
- **Decisión:** AIN0 = Vpanel (AMC1311B de S); AIN1 = I (AMC3301 de S); AIN2 = G (celda de
  referencia, diferencial); **AIN3 = Vbanco** (segundo AMC1311B en la hoja de potencia). La
  temperatura T pasa a un **DS18B20 digital** en GPIO5 (1-Wire), **no** al ADC interno del ESP32-S3.
- **Razón:** los cuatro canales del ADS estaban ocupados por Vpanel, I, G y T; sin un canal propio
  de Vbanco no se puede verificar “Vbanco < 5 V” ni enclavar la secuencia (P7 estaba abierto por
  esto). Un divisor directo al ADS rompería la barrera funcional; el segundo AMC1311B (1 GΩ,
  5 kVrms) la mantiene. La temperatura es lenta y no requiere simultaneidad con V/I; la
  simultaneidad V–I–Vbanco se conserva. El ADC interno del ESP32-S3 no garantiza ±1 °C; el
  DS18B20 tiene ±0,5 °C de −10 a +85 °C y calibración de fábrica.
- **Consecuencia:** +1 AMC1311B (2,73 USD), +1 B0303S (1,06 USD), +divisor 0,1 %, +filtro; AIN2
  queda para G. **+1 DS18B20+ (C9753, TO-92, 1,16 USD LCSC q1 / 1,23 USD JLC, stock JLC 79.284),
  +pull-up 4,7 kΩ y conector 3P**; el firmware pasa a 1-Wire. REQ-MET-01 (±1 °C) se cumple en el
  rango útil.
- **Enmienda 2026-12-09 (B7):** se sustituye el ADC interno del ESP32-S3 por el DS18B20 en GPIO5.
  No cambia la asignación de los cuatro canales del ADS.
- **Evidencia:** `07_Diseno_V7/POTENCIA_V7.md` §10.1; hoja KiCad `Trazador_V7.kicad_sch`; LCSC
  C9753 (`--details`: stock 79.284, 1,231 USD); datasheet Maxim DS18B20 (±0,5 °C de −10 a +85 °C).

## D-017 · OCP hardware a 33,8 A en la hoja de potencia

- **Fecha:** 2026-12-07 · **Enmendada:** 2026-12-09 · **Estado:** **CERRADA** (enmendada en B6)
- **Decisión:** INA132 (U18) sobre la salida del AMC3301 + **TLV3201 (U17)** con umbral de 33,8 A;
  la salida `OCP_OK` entra al AND de habilitación de Q1. Los **TLV3012B (U9/U15)** quedan para
  SAFE5 y OV. El fusible KLKD030 queda como respaldo de cableado/banco, no como protección del MOSFET.
- **Razón:** un cortocircuito franco con el banco cargado ve ~20 mΩ de lazo (~5000 A); el fusible
  tarda ~1 ms y su I²t (1409 A²s) es mayor que la que soporta Q1. El OCP con TLV3201 abre en
  **~8 µs**, limita a **~846 A** y **0,38 J**, dentro de la SOA de Q1 (10 µs). Con TLV3012B serían
  ~15 µs, 1490 A y 1,21 J, fuera de SOA. Sin OCP, el fusible no protege al semiconductor.
- **Consecuencia:** +1 INA132 (1,77 USD), +1 TLV3201 (0,98 USD), +divisores 0,1 %; el umbral de
  33,8 A deja 12,7 % sobre Isc (30 A). El OCP es independiente del firmware.
- **Enmienda 2026-12-09 (B6):** se sustituye TLV3012B por TLV3201 en U17; el BOM y el esquemático
  ya usan TLV3201. No se crea una decisión nueva.
- **Evidencia:** `07_Diseno_V7/POTENCIA_V7.md` §4.5; `POTENCIA_VERIFICACION.md` §11 y §12.2.

## D-018 · Arquitectura física: una sola PCB P+S+C+X

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA — aceptada por el solicitante con riesgo documentado**
- **Decisión:** el V7 se fabrica como **una sola PCB** que integra potencia, sensado, control y periféricos (P+S+C+X). `Mod_MED_V7` y la hoja de potencia actual se consideran **intentos/insumos**, no baseline; se rediseña una placa única corregida que cubre todas las funciones y test points relevantes.
- **Razón:** decisión del solicitante (2026-12-09). Un solo ensamble, un solo techo de costo y una sola verdad de layout. La recomendación técnica de esta sesión era dos placas (conservar la colocación de Mod_MED y separar térmica/aislamiento); el solicitante priorizó la integración y asumió el rework. Se registra con riesgo documentado.
- **Consecuencia:** se pierde la colocación de `Mod_MED_V7` como baseline; el layout se rehace. El techo de 100 USD de D-012 aplica al PCB único. Los BOM de Mod_MED y del bloque de potencia pasan a insumos históricos hasta regenerar el BOM único. La térmica, el aislamiento y la EMC se resuelven en una sola placa. No se rutea en esta sesión (P1/P2).
- **Evidencia:** respuesta del solicitante 2026-12-09; `ARQUITECTURA_BLOQUES_V7.md` §1.1; este acta.
- **Archivos afectados:** `DECISIONES.md`, `07_Diseno_V7/ARQUITECTURA_BLOQUES_V7.md`, `README.md`, `07_Diseno_V7/REQUISITOS_V7.md`, `00_Gestion/ROADMAP.md`, `07_Diseno_V7/ESTIMACION_COSTO_PLACA.md`, `07_Diseno_V7/POTENCIA_V7.md` (nota de numeración), `Mod_MED_V7/README.md`.

## D-019 · Alcance de la fase V7-A: hardware + firmware mínimo de bring-up + plan de ensayo

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA** (decisión del solicitante)
- **Decisión:** la fase V7-A entrega **hardware** (esquemático, PCB, BOM, DFM y Gerbers), **firmware mínimo de bring-up** (FSM, adquisición SPI del ADS131M04, `safetyStop()`, verificación de banco descargado) y **plan de ensayo** con los 22 puntos de prueba. Carcasa, MC4, IP65/67, batería y calibración trazable quedan como integración de sistema en una segunda iteración.
- **Razón:** decisión del solicitante. El objetivo es una placa energizable y medible con evidencia, no solo un layout; es coherente con REQ-FW-01 a REQ-FW-03 y con la matriz de evidencia P1.
- **Consecuencia:** añade del orden de 3–4 semanas de firmware y ensayo; el cierre de la fase exige evidencia de bring-up; el alcance de campo se difiere y no bloquea el diseño del PCB.
- **Evidencia:** respuesta del solicitante 2026-12-09; `REQUISITOS_V7.md` §1 y §6; `ROADMAP.md`.
- **Archivos afectados:** `DECISIONES.md`, `07_Diseno_V7/REQUISITOS_V7.md`, `00_Gestion/ROADMAP.md`.

## D-020 · Primera fabricación: prototipo híbrido de banco; unidad de campo V7-B después

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA CON PENDIENTE** (la V7-B de campo queda condicionada a las verificaciones del prototipo)
- **Decisión:** la primera fabricación es un **prototipo híbrido de banco**: conectores y envolvente compatibles con campo, pero **sin sellado IP67 ni MC4 definitivo**. Después del bring-up, la calibración y los 22 puntos de prueba, se fabrica la **versión final V7-B como unidad de campo** (opción B: IP65/67, MC4, batería y ensayos ambientales), reutilizando el diseño, los ensayos y los resultados del prototipo.
- **Razón:** decisión del solicitante. Permite validar la electrónica sin comprometer la mecánica de campo y usa el prototipo como banco de pruebas del diseño final.
- **Consecuencia:** REQ-SEG-04 se cumple en la V7-B final; en el prototipo queda como P3/diferido. El prototipo debe dejar preparadas las interfaces (conectores, anclajes y huecos) para no rehacer el PCB. La V7-B no se cierra hasta completar las verificaciones.
- **Evidencia:** respuesta del solicitante 2026-12-09; `REQUISITOS_V7.md` §4; `ROADMAP.md` fases 3–4.
- **Archivos afectados:** `DECISIONES.md`, `07_Diseno_V7/REQUISITOS_V7.md`, `00_Gestion/ROADMAP.md`, `README.md`.

## D-021 · Ensamble y techo de costo por etapa

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA** (decisión del solicitante)
- **Decisión:** **prototipo V7-A**: ensamble manual con esténcil y reflujo para QFN/TQFN, resto a mano, techo de **100 USD/placa** (D-012). **V7-B de campo**: PCBA de JLCPCB, techo de **140–160 USD/placa**.
- **Razón:** decisión del solicitante. El prototipo debe sostener el techo de 100 USD; la V7-B prioriza repetibilidad y calidad de ensamble.
- **Consecuencia:** el prototipo exige capacidad de reflujo, inspección y retrabajo; la V7-B sube el techo a 140–160 USD; el BOM único se cotiza en ambos escenarios (manual y PCBA) antes de fabricar.
- **Evidencia:** respuesta del solicitante 2026-12-09; `BOM_POTENCIA_V7_verificado.csv` (48 líneas, 0 problemas); `ESTIMACION_COSTO_PLACA.md`; D-012.
- **Archivos afectados:** `DECISIONES.md`, D-012 (enmienda), `07_Diseno_V7/REQUISITOS_V7.md`, `07_Diseno_V7/ESTIMACION_COSTO_PLACA.md`, `00_Gestion/ROADMAP.md`, `README.md`.

## D-022 · Cantidad y fecha de la primera fabricación: 5 PCB, 4 ensambladas

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA CON PENDIENTE** (calendario JPCC por definir tras el desembolso)
- **Decisión:** comprar **5 PCB** (mínimo de JLCPCB) y ensamblar **4 unidades para JPCC + 1 de respaldo**. Fechas provisionales: **pedido 2027-01-31** y **bring-up en febrero de 2027**.
- **Razón:** decisión del solicitante (opción A). El ANEXO-B radicado de JPCC fija Act 2 en nov-1/2, Act 3 de nov-3 a ene-2 (4 unidades ensambladas), Act 4 de ene-3 a feb-1 (validación UAM) e informe de avance el 15-feb-2027. Al 2026-12-09 la Act 2 está vencida y **la Alcaldía aún no ha desembolsado**, por lo que el cronograma JPCC queda en espera y se replanteará cuando ocurra el desembolso.
- **Consecuencia:** las fechas 2027-01-31 y febrero de 2027 son **provisionales**; no se comprometen los hitos del ANEXO-B hasta tener el nuevo calendario. Dueño: usuario/JPCC; revisión al confirmarse el desembolso, con fecha límite de replanteo el **2027-01-31**.
- **Evidencia:** ANEXO-B radicado (tabla de actividades); `04_Seguimiento_Ejecucion/CHECKLIST_ARRANQUE.md`; respuesta del solicitante 2026-12-09.
- **Archivos afectados:** `DECISIONES.md`, `00_Gestion/ROADMAP.md`, `07_Diseno_V7/ESTIMACION_COSTO_PLACA.md`, BOM (cantidad).

## D-023 · Tapas del banco a 100 V en prototipo y V7-B; ensayo práctico a 85 V

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA** (decisión del solicitante)
- **Decisión:** se usan tapas de **100 V (C134576)** en el prototipo y en la V7-B; **no se compran 160 V**. El rango de diseño sigue siendo **0–100 V / 0–30 A**; la **condición de ensayo práctica es 85 V máximo**, con 15 V de margen sobre la tapa. Se mantienen el OV a **100,0 V** y la TVS **SMCJ110A**; el ensayo de surge cubre 85 V y 100 V.
- **Razón:** decisión del solicitante. A 85 V la tapa de 100 V tiene **1,18× de margen**; se conserva LCSC y el costo. La protección primaria es el OV; la TVS es transitoria.
- **Consecuencia:** no se compran tapas de 160 V; el BOM y el costo no cambian. El plan de ensayo debe declarar **85 V como máximo práctico** y 100 V como límite de diseño. La energía del banco a 85 V es **23,8 J** (vs 33 J a 100 V). Dueño: ensayo; verificación en prototipo.
- **Evidencia:** respuesta del solicitante 2026-12-09; D-010; D-013; `POTENCIA_V7.md` §4.3 y §6; `POTENCIA_VERIFICACION.md` §12.3.
- **Archivos afectados:** `DECISIONES.md`, D-010 (enmienda), D-013 (enmienda), `07_Diseno_V7/REQUISITOS_V7.md`, `07_Diseno_V7/POTENCIA_V7.md`, `07_Diseno_V7/POTENCIA_VERIFICACION.md`, `07_Diseno_V7/ARQUITECTURA_BLOQUES_V7.md`, `07_Diseno_V7/ESTIMACION_COSTO_PLACA.md`.

## D-024 · Caída en caliente de Q1: se acepta 0,741 V

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA** (decisión del solicitante)
- **Decisión:** se acepta la caída de **0,741 V** a 30 A y 125 °C en el prototipo y **≈0,79 V** en la V7-B con IRFP4668; se mantiene **2× IRFP4568PBF** (150 V, 5,9 mΩ) en el prototipo y se usa **2× IRFP4668PBF** (200 V, 9,7 mΩ) en la V7-B. El criterio P6 pasa a **0,6 V objetivo, ≤0,75 V en prototipo y ≤0,80 V en V7-B**. No afecta la medición porque la tensión se mide en los bornes del panel.
- **Razón:** decisión del solicitante. Q1 disipa 22 W a 30 A con Tj 88,6 °C (disipador 2 K/W), por debajo de 140 °C; la caída está fuera del lazo de medida.
- **Consecuencia:** no hay cambio de BOM ni rework; se documenta el criterio. La tensión de avalancha de Q1 en V7-B se decide por separado (B5b).
- **Evidencia:** `POTENCIA_V7.md` §9 y H-05; `POTENCIA_VERIFICACION.md` §11 criterio 6; respuesta del solicitante 2026-12-09.
- **Archivos afectados:** `DECISIONES.md`, `07_Diseno_V7/POTENCIA_V7.md`, `07_Diseno_V7/POTENCIA_VERIFICACION.md`, `07_Diseno_V7/ARQUITECTURA_BLOQUES_V7.md`.

## D-025 · Q1 de la V7-B: IRFP4668PBF de 200 V

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA** (decisión del solicitante; verificación PASS)
- **Decisión:** la **V7-B** usa **2× IRFP4668PBF** (200 V, 9,7 mΩ, C2921) para Q1; el **prototipo** mantiene **2× IRFP4568PBF** (150 V, 5,9 mΩ) con cable ≤2 m/1 µH. La caída en V7-B sube a ≈0,79 V y se acepta (≤0,80 V), sin afectar la medición.
- **Razón:** verificación con el datasheet Infineon Rev. 2.2 (2024-10-30): **VDSS 200 V**, Id 130 A (92 A a 100 °C), **EAS 760 mJ**, Tj 175 °C, RthJC 0,29 °C/W; la aplicación es 30 A, 150,3 V pico con 5 µH, **E = 2,25 mJ**, muy por debajo de EAS; Tj estimada ≈110 °C con disipador 2 K/W. Ciss 10,72 nF (1,9× el IRFP4568), por lo que el apagado con 110 Ω es más lento; revisar R_G_OFF en P2/P3.
- **Consecuencia:** BOM de V7-B: Q1 = **C2921** (2,14 USD, stock 7072); el prototipo mantiene **C2920**. El criterio P6 se extiende a **≤0,80 V en V7-B**. No hay cambio en la medición. D-009 queda enmendada para V7-B.
- **Evidencia:** datasheet IRFP4668 Rev. 2.2, absolute maximum ratings (VDSS 200 V, Id 130 A, EAS 760 mJ, Tj 175 °C, RthJC 0,29 °C/W, Ciss 10,72 nF); cálculo 0,5·L·I² = 2,25 mJ; respuesta del solicitante 2026-12-09.
- **Archivos afectados:** `DECISIONES.md`, D-009 (enmienda), D-024 (criterio), `07_Diseno_V7/REQUISITOS_V7.md`, `07_Diseno_V7/POTENCIA_V7.md`, `07_Diseno_V7/POTENCIA_VERIFICACION.md`, `07_Diseno_V7/ARQUITECTURA_BLOQUES_V7.md`, BOM de V7-B.
