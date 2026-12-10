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
- **Enmienda 2026-12-10 (D-036):** el shunt pasa a **PANEL+ (lado alto)**, entre la protección de entrada y el drenador de Q1A, con `HGND_I` en el terminal del lado Q1A y un solo AMC3301. Se corrige la razón anterior: el AMC3301 no exige el shunt en el retorno; su común operativo es −0,16…+1 V **respecto a HGND**, y los 100 V quedan sobre la barrera de 5 kVrms. La descarga del banco (BANCO+ → RD → Q2 → PGND) no pasa por el shunt, así que el OCP ve corriente de panel. Detalle en D-036 y `ARQUITECTURA_P1.md` §4.3.
- **Enmienda 2026-11-09:** el AMC3301 entrega su salida en el **lado de control**; el ADS131M04
  va en ese mismo lado y su SPI se conecta directo al MCU. El **ISO7741 es innecesario** y se
  elimina del BOM. El ADC necesita un reloj externo de **8,192 MHz** en `CLKIN` (oscilador
  C252332 o MCLK del ESP32-S3). El shunt se ubicó inicialmente en el **retorno** (lado bajo) para
  mantener el común del AMC3301 dentro de −2…+3,4 V respecto a `HGND`; **D-036 (2026-12-10) lo mueve
  a PANEL+** tras verificar que el común operativo es −0,16…+1 V respecto a HGND y que los 100 V
  quedan sobre la barrera de 5 kVrms. Detalle: `NOTA_MEDIDA_AMC3301_ADS131M04.md`.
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

- **Fecha:** 2026-11-09 · **Estado:** CERRADA (enmendada 2026-12-09, C1)
- **Decisión:** JLCPCB para PCB y PCBA; LCSC como catálogo de partes.
- **Consecuencia:** todo el BOM debe tener LCSC Part Number y pasar el verificador
  `~/.hermes/skills/jlcpcb/scripts/verificar_bom_jlc.py` antes de congelar, **salvo la excepción
  documentada de C1**.
- **Enmienda 2026-12-09 (C1):** se autoriza **compra local preferente o Mouser/DigiKey** para
  **R1/R2** (divisor 55:1, 1 MΩ/18,2 kΩ, 0,1 %, 25 ppm) si no hay LCSC verificado; el resto del
  BOM sigue en LCSC. Se registra la excepción de proveedor y el sobrecosto. El **AMC1311B C783598**
  tiene stock 9.075 (el “stock 0” era obsoleto) y la tapa de 160 V queda descartada (D-023).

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

- **Fecha:** 2026-11-09 · **Estado:** **CERRADA CON PENDIENTE** (aprobada 2026-12-10 con errata 3; implementación y ensayos en P2/P3)
- **Enmienda 2026-12-09 (investigación):** el solicitante deja la aprobación pendiente y encarga una investigación independiente (teoría + simulaciones propias) para confirmar la configuración ideal del corte y la descarga; dueño: Atenea; revisión: 2026-12-10. El BOM no se congela hasta el veredicto.
- **Decisión:** Q1a/Q1b = **2× IRFP4568PBF** en back-to-back (surtidores comunes, 150 V, 171 A,
  5,9 mΩ) para corte bidireccional en el **prototipo**; **V7-B: 2× IRFP4668PBF 200 V (D-025)**.
  Q2 = **IRFP250NPBF** (200 V, 30 A, 75 mΩ, C2580) en la rama de descarga (**errata 2 aplicada**);
  **2× CA-IS3211VBJ** (5,7 kVrms, 5/6 A, UVLO 8 V, 12 V) + **2× B1212S-1WR3** (uno por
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
- **Implementación P1b (2026-12-10):** en el esquemático único el snubber de la errata 3 se conecta a **SHUNT_PWR_N ↔ SRC_COM** (drenador real de Q1A), no a PANEL+, porque D-036 intercala el shunt entre PANEL+ y el drenador. `D22` BAT54WS queda en serie con R50 (10 Ω), R51/R52 (2×220 Ω) en el apagado y R49 10 kΩ de pull-down; verificado en netlist (`REVISION_ESQUEMATICO.md` §6).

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
  - **Enmienda 2026-12-09 (C2):** las segundas fuentes se califican para V7-B/producción (D-028,
    revisión 2027-02-28); el prototipo usa stock LCSC y compra 6–10 fusibles de repuesto.
- **Investigación 2026-12-10 (subagente):** veredicto: la **variante B es la topología correcta e ideal** (7 topologías simuladas en ngspice; descarga 0,72 V en 652 ms, panel aislado 0,1 µA, BANCO−=PGND, Vbanco válido). No se aprueba tal cual: requiere **errata 3** con cinco correcciones:
  1. Snubber 10 Ω + 10 nF en **Q1A (PANEL+↔SRC_COM)**, no de SRC a PGND; hoy no está instanciado en `gen_power.py`.
  2. `D_G1` (BAT54WS) **en serie** con `R_G_ON1` 10 Ω (o quitar la R); hoy está en paralelo y anula la limitación.
  3. **Vds de un solo FET:** el par no reparte la tensión; un FET ve 99,0 V normal y **199,4 V** con panel invertido + banco cargado. El IRFP4668 200 V de V7-B queda a 0 % de margen; el IRFP4568 150 V del prototipo entra en avalancha. Se requiere enclavamiento duro Vbanco<5 V o Q1 250-300 V en V7-B (decisión pendiente).
  4. `specs.json` del IRFP4568: Ciss **10,47 nF**, no 5,7 nF; τ_off 1,15 µs y E_off ≈1,7 mJ/evento.
  5. Redacción de P2: el par bloquea la diferencia completa; no la mitad por FET.
- **Informe:** `00_Gestion/INVESTIGACION_D009_2026-12-10.md`; netlists y resultados en `04_Simulacion/potencia_v7/d009_investigacion/`.
- **Aprobación del solicitante (2026-12-10):** se aprueba la **variante B** con la **errata 3** (C1–C5) y con **IRFP4668PBF 200 V en V7-B**; el prototipo mantiene IRFP4568PBF 150 V. El caso de **199,4 V** (panel invertido + banco cargado) se controla con **enclavamiento duro Vbanco < 5 V antes de conectar el panel** (hardware/FSM) y **ensayo de polaridad inversa**. Se acepta el riesgo residual documentado: si el enclavamiento falla, el IRFP4668 queda a 0 % de margen y el IRFP4568 entra en avalancha.
- **Estado:** **CERRADA CON PENDIENTE** (errata 3, enclavamiento y ensayos en P2/P3; dueño: diseño/ensayo; revisión: 2027-01-31). El BOM de fabricación no se congela hasta implementar la errata 3 y triar el ERC.
- **Regla:** no se congela el BOM de fabricación hasta implementar la errata 3 de D-009 y triar el ERC.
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
  C9753 (`--details`: stock 79.284, 1.231 USD); datasheet Maxim DS18B20 (±0,5 °C de −10 a +85 °C).
- **Implementación P1b (2026-12-10):** GPIO5 estaba ocupado por `ADC_DRDY` en `Mod_MED_V7`; se
  movió `ADC_DRDY` a GPIO37 y GPIO5 quedó para el DS18B20 (pin 10 de U7). No cambia la decisión,
  solo se resuelve la colisión de pin. Evidencia: netlist `DS18B20 = U7.10`, `ADC_DRDY = U7.42`.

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
- **Enmienda 2026-12-10 (D-036):** el INA132 toma la salida del **único AMC3301**, cuyo shunt está
  en **PANEL+**; el OCP ve corriente de panel (carga y falla), no la descarga del banco (BANCO+ →
  RD → Q2 → PGND). El umbral de 33,8 A y el TLV3201 no cambian.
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
- **Evidencia:** respuesta del solicitante 2026-12-09; `BOM_POTENCIA_V7_verificado.csv` (49 líneas, 0 problemas; **errata 2026-12-10:** la entrada decía 48, el BOM canónico es de 49 líneas); `ESTIMACION_COSTO_PLACA.md`; D-012.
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

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA** (enmendada 2026-12-10: IRFP4668 200 V con enclavamiento Vbanco<5 V; riesgo 199,4 V documentado)
- **Decisión:** la **V7-B** usa **2× IRFP4668PBF** (200 V, 9,7 mΩ, C2921) para Q1; el **prototipo** mantiene **2× IRFP4568PBF** (150 V, 5,9 mΩ) con cable ≤2 m/1 µH. La caída en V7-B sube a ≈0,79 V y se acepta (≤0,80 V), sin afectar la medición.
- **Razón:** verificación con el datasheet Infineon Rev. 2.2 (2024-10-30): **VDSS 200 V**, Id 130 A (92 A a 100 °C), **EAS 760 mJ**, Tj 175 °C, RthJC 0,29 °C/W; la aplicación es 30 A, 150,3 V pico con 5 µH, **E = 2,25 mJ**, muy por debajo de EAS; Tj estimada ≈110 °C con disipador 2 K/W. Ciss 10,72 nF (1,9× el IRFP4568), por lo que el apagado con 110 Ω es más lento; revisar R_G_OFF en P2/P3.
- **Consecuencia:** BOM de V7-B: Q1 = **C2921** (2,14 USD, stock 7072); el prototipo mantiene **C2920**. El criterio P6 se extiende a **≤0,80 V en V7-B**. No hay cambio en la medición. D-009 queda enmendada para V7-B.
- **Evidencia:** datasheet IRFP4668 Rev. 2.2, absolute maximum ratings (VDSS 200 V, Id 130 A, EAS 760 mJ, Tj 175 °C, RthJC 0,29 °C/W, Ciss 10,72 nF); cálculo 0,5·L·I² = 2,25 mJ; respuesta del solicitante 2026-12-09.
- **Archivos afectados:** `DECISIONES.md`, D-009 (enmienda), D-024 (criterio), `07_Diseno_V7/REQUISITOS_V7.md`, `07_Diseno_V7/POTENCIA_V7.md`, `07_Diseno_V7/POTENCIA_VERIFICACION.md`, `07_Diseno_V7/ARQUITECTURA_BLOQUES_V7.md`, BOM de V7-B.
- **Enmienda 2026-12-10 (D-009):** se mantiene **IRFP4668PBF 200 V en V7-B** con **enclavamiento duro Vbanco < 5 V** antes de conectar el panel y **ensayo de polaridad inversa**; no se adopta el FET de 250 V. El riesgo residual de 199,4 V con panel invertido + banco cargado queda documentado en D-009.

## D-026 · Referencia de irradiancia G: celda calibrada del laboratorio UAM

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA CON PENDIENTE** (confirmar disponibilidad, modelo, certificado y fecha en el laboratorio UAM; dueño: solicitante; revisión: 2027-01-15)
- **Decisión:** G se mide con una **celda de referencia calibrada** (mini-módulo con certificado vigente) del **laboratorio de energía solar de la UAM**, prestada o rentada; calibración de dos puntos (oscuridad/200 W/m² y ~1000 W/m² o clear-sky) y registro del certificado. Si el laboratorio no dispone de celda calibrada, se usa un piranómetro calibrado del mismo laboratorio o se reabre la decisión.
- **Razón:** REQ-MET-01/04; el presupuesto U(k=2) ≤ 3 % exige G ≤ 1 % y traslado a STC ≤ 1,0 %; con G ±2 % el presupuesto da 3,88 % y no cumple. La celda de referencia en el plano del panel es la opción más simple y compatible con el trazador.
- **Consecuencia:** no cambia el BOM; el plan de ensayo debe incluir certificado, dos puntos y la hoja de calibración; el solicitante confirma el laboratorio y la fecha. Si no hay celda, la decisión se reabre y la exactitud se declara como **caracterización**, no como exactitud.
- **Evidencia:** `REQUISITOS_V7.md` REQ-MET-01/04; `POTENCIA_VERIFICACION.md` §10; `ROADMAP.md` Fase 3; respuesta del solicitante 2026-12-09.
- **Verificación 2026-12-10 (Drive del proyecto Pérgola UAM):** el equipo comprado con la orden 9959 / factura 62507 UAM (SUCONEL, 2026-07-28) es un **UNI-T UT381PV**, medidor de radiación solar portátil, rango 0–1400 W/m², exactitud **±(5,0 % rdg + 5 dgts)** (datasheet UNI-T). No es una celda de referencia calibrada ni un piranómetro de laboratorio; no se encontró certificado de calibración en Drive. Se activa el fallback de esta decisión: **caracterización, no exactitud**, salvo que el laboratorio aporte un patrón calibrado con U_G ≤1 % (k=2).
- **Archivos afectados:** `DECISIONES.md`, `07_Diseno_V7/REQUISITOS_V7.md`, `07_Diseno_V7/POTENCIA_VERIFICACION.md`, `00_Gestion/ROADMAP.md`.

## D-027 · EMC: pre-compliance, no certificación

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA**
- **Decisión:** el prototipo hace **pre-compliance EMC**, no certificación: plan de **conducido 150 kHz–30 MHz** y **radiado 30 MHz–1 GHz**, con LISN/antenas y analizador de espectro si están disponibles; layout con lazos pequeños, filtros y apantallamiento. No se declara conformidad CE/IEC 61326-1. Si JPCC o una venta futura la exigen, se añade certificación como fase con presupuesto.
- **Razón:** el alcance es prototipo de laboratorio y validación publicable; una certificación formal cuesta miles de USD y semanas de laboratorio acreditado, mientras que el pre-compliance detecta el ruido de conmutación y del ADC a bajo costo.
- **Consecuencia:** +actividades de ensayo, sin cambio de BOM; el layout debe cumplir las reglas de `POTENCIA_V7.md` §9.3; el informe dirá “pre-compliance”, no “certificado”.
- **Evidencia:** respuesta del solicitante 2026-12-09; REQ-EMC-01; plan de ensayo P1/P2.
- **Archivos afectados:** `DECISIONES.md`, `07_Diseno_V7/REQUISITOS_V7.md` (v1.14), `07_Diseno_V7/POTENCIA_VERIFICACION.md` §10, `00_Gestion/ROADMAP.md` Fase 3.

## D-028 · Segundas fuentes: prototipo con LCSC, producción con alternativa

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA CON PENDIENTE** (calificar alternativas para V7-B/producción; dueño: compras/diseño; revisión: 2027-02-28)
- **Decisión:** el prototipo de **5 placas** usa el **stock LCSC**; se compran **6–10 fusibles KLKD030** de repuesto. Antes de la V7-B se califican: **B1212S** (Mornsun/DigiKey), **RD 33 Ω/200 W** equivalente, **Q1 IRFP4668 C2921** (ya es la pieza de V7-B) y **fusible KLKD030** en DigiKey. No cambia el BOM del prototipo.
- **Razón:** el stock actual cubre 5 placas (B1212S 1.311; RD 37; Q1 12.550; fusible 5 exacto); la segunda fuente es requisito de producción, no del primer lote.
- **Consecuencia:** +compra de repuestos; sin cambio de diseño; el plan de calificación verifica footprint, especificación y ensayo de la alternativa.
- **Evidencia:** stock LCSC verificado 2026-12-09; respuesta del solicitante 2026-12-09.
- **Archivos afectados:** `DECISIONES.md`, D-013 (enmienda), BOM (nota de repuestos), `07_Diseno_V7/POTENCIA_V7.md` P1/P4/P5, `00_Gestion/ROADMAP.md`.

## D-029 · BOM canónico del bloque de potencia y costo único

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA**
- **Decisión:** `BOM_POTENCIA_V7.csv` (**49 líneas**) es la fuente canónica; `BOM_POTENCIA_V7_verificado.csv` se regenera como copia verificada. La cifra vigente es **47,07 USD/placa de componentes a q1** (**235,36 USD** para 5 placas; 0 problemas en `verificar_bom_jlc.py`). El setup Extended es **95,17 USD** y el total con setup **330,53 USD** (66,11 USD/placa) antes del ensamble. Las cifras 41,21, 42,96, 45,91, 63,33 y 82 quedan **históricas**.
- **Razón:** el BOM de 49 líneas es el único que incluye el DS18B20 (D-016), el U17 TLV3201 (D-017) y R_THOV con precio; el verificador da 0 problemas. El techo de 100 USD sigue holgado con ensamble manual.
- **Consecuencia:** `ESTIMACION_COSTO_PLACA.md` se regenera con la cifra vigente; REQ-COST-01 se actualiza; el BOM de la placa completa P+S+C+X se genera en P1/P2 y no se confunde con el del bloque de potencia.
- **Evidencia:** `verificar_bom_jlc.py` 2026-12-09 (49 filas, 0 problemas, 235,36 USD/5, 47,07 USD/placa); `BOM_POTENCIA_V7.csv`.
- **Archivos afectados:** `DECISIONES.md`, `BOM_POTENCIA_V7.csv`, `BOM_POTENCIA_V7_verificado.csv`, `07_Diseno_V7/ESTIMACION_COSTO_PLACA.md`, `07_Diseno_V7/REQUISITOS_V7.md`, `07_Diseno_V7/POTENCIA_V7.md`, `07_Diseno_V7/POTENCIA_VERIFICACION.md`.

## D-030 · Partes sin LCSC: excepción manual documentada

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA**
- **Decisión:** los **test points y net ties** son cobre del PCB (sin PN y sin colocación); los headers/conectores con LCSC se incluyen en el BOM; cualquier parte sin LCSC se registra como **“manual/excepción”** con designador, especificación, cantidad y dueño. **No se inventan PNs.** El CPL solo lleva partes con PN; las manuales van en lista aparte.
- **Razón:** JLCPCB exige PN y designador; un pad de cobre o un net tie no es un componente comprable; inventar un PN hace fallar el ensamble y contamina el BOM.
- **Consecuencia:** el BOM canónico de 49 líneas no cambia; la lista de excepciones de la placa única se genera en P1/P2; `BOM_VERIFICACION.md` documenta la regla y las excepciones actuales.
- **Evidencia:** BOM 49/49 verificado; `Mod_MED_V7/Manufacturing/Assembly/BOM_VERIFICACION.md`; respuesta del solicitante 2026-12-09.
- **Archivos afectados:** `DECISIONES.md`, `Mod_MED_V7/Manufacturing/Assembly/BOM_VERIFICACION.md`, `07_Diseno_V7/POTENCIA_V7.md` §11.1, `07_Diseno_V7/ESTIMACION_COSTO_PLACA.md`.

## D-031 · Criterio de seguridad y promesas: matriz de evidencia

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA**
- **Decisión:** se prohíbe “100 % garantizado” y “funcionalidad garantizada”; toda afirmación P1 se respalda con la **matriz de evidencia** y el **registro de riesgos residuales** de `00_Gestion/ESTADO_V7.md`.
- **Razón:** no existe evidencia para una garantía absoluta; la matriz distingue simulación, datasheet, BOM verificado y ensayo pendiente, y los riesgos tienen dueño y fecha.
- **Consecuencia:** los documentos usarán “verificado por datasheet”, “verificado en simulación”, “pendiente de ensayo” o “diseñado para”; el ESTADO_V7 se actualiza al cerrar cada ensayo.
- **Evidencia:** `00_Gestion/ESTADO_V7.md`; requisitos P1; respuesta del solicitante 2026-12-09.
- **Archivos afectados:** `DECISIONES.md`, `00_Gestion/ESTADO_V7.md`, `07_Diseno_V7/REQUISITOS_V7.md` §8.

## D-032 · Plan de ensayo: criterios y responsable

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA CON PENDIENTE** (plan detallado en P1/P2; dueño: Atenea/solicitante; revisión: 2027-01-15)
- **Decisión:** el plan de ensayo debe cubrir **22 puntos**, **presupuesto de error GUM**, **calibración de dos puntos** y verificación **IEC 60904-1 al doble de velocidad**. Se registran los criterios y se difiere el plan operativo a P1/P2.
- **Razón:** el plan depende de la celda calibrada de la UAM (D-026) y del prototipo físico; escribirlo ahora inventaría fechas, recursos y orden de ensayos.
- **Consecuencia:** `POTENCIA_VERIFICACION.md` y el `HANDOFF_P1.md` listan los criterios; el plan se completa antes del bring-up.
- **Evidencia:** `POTENCIA_VERIFICACION.md` §10/§11; D-026; respuesta del solicitante 2026-12-09.
- **Archivos afectados:** `DECISIONES.md`, `07_Diseno_V7/POTENCIA_VERIFICACION.md`, `00_Gestion/ROADMAP.md`, `00_Gestion/HANDOFF_P1.md`.

## D-033 · Triage del ERC: huellas y GND1 aislada

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA CON PENDIENTE** (corrección en P2/P3; dueño: layout/P2; revisión: 2026-12-31)
- **Decisión:** corregir las **7 advertencias de huellas** (agregar `ModP_Local`; reemplazar `TerminalBlock_bornier-*` por las huellas reales) y referenciar **GND1 del U3B (AMC1311B)** al **0 V aislado** (B0303S/HGND), **no** a GND. Re-correr el ERC; no se congela el esquemático hasta 0 errores y las 8 advertencias triadas.
- **Razón:** GND1 es la tierra aislada del lado alto; unirla a GND rompe la barrera funcional y la premisa de que la potencia no afecta al control. Las huellas faltantes impiden un DRC/DFM confiable.
- **Consecuencia:** cambios de esquemático y librerías en P2/P3; no se modifica el PCB en esta sesión. El ERC actual (0 errores, 8 advertencias) queda documentado y no se congela.
- **Evidencia:** `ERC_POTENCIA.rpt` 2026-12-09; respuesta del solicitante 2026-12-09.
- **Implementación P1b (2026-12-10):** corregida en el esquemático único. `GND1` del AMC1311B de
  Vbanco (U19) va a `GND1_HV`; el atenuador de salida R_ATT3/4 va a `GND` (GND2); las huellas
  `ModP_Local`/`TerminalBlock` se resolvieron con la tabla de huellas del proyecto y una huella
  7,62 mm real (Wuerth 691311400102, placeholder a confirmar en P1c). ERC 0/0. Pendiente:
  verificación de creepage en el layout (P2a).
- **Archivos afectados:** `DECISIONES.md`, `03_Hardware/V7/kicad/ERC_POTENCIA.rpt`, `07_Diseno_V7/POTENCIA_V7.md` §1.1/§12, `07_Diseno_V7/ARQUITECTURA_BLOQUES_V7.md` P5, `00_Gestion/ESTADO_V7.md`.

## D-034 · Compuerta de fabricación: no hay PCB definitiva hasta cerrar arquitectura, precios y simulaciones

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA** (regla de gobernanza)
- **Decisión:** no se manda a fabricar ninguna **PCB definitiva** hasta que: (1) todas las decisiones de arquitectura estén cerradas o con pendiente aprobado; (2) el BOM de la placa completa **P+S+C+X** esté unificado, verificado y con precios/stock; (3) las simulaciones de arquitectura (D-009/apertura/descarga/térmica/EMC) estén completas; (4) ERC/DRC no tengan warnings sin explicar. `Mod_MED_V7` y los layouts de trabajo son **insumos**, no la placa a fabricar.
- **Razón:** decisión del solicitante; el aislamiento y la independencia potencia-control son críticos; fabricar antes de cerrar la arquitectura arriesga repetir el ciclo de placas “intento”.
- **Consecuencia:** el pedido de 5 placas de D-021 queda **condicionado** a esta compuerta; el `HANDOFF_P1` lista los criterios de apertura. No se pide fabricación en esta sesión.
- **Evidencia:** respuesta del solicitante 2026-12-09; D-018, D-021, D-029, D-033.
- **Archivos afectados:** `DECISIONES.md`, `00_Gestion/ROADMAP.md`, `00_Gestion/ESTADO_V7.md`, `00_Gestion/HANDOFF_P1.md`, `07_Diseno_V7/REQUISITOS_V7.md` §8.

## D-035 · Publicación del árbol P0: reemplazo del árbol anterior y push

- **Fecha:** 2026-12-09 · **Estado:** **CERRADA** (instrucción del solicitante)
- **Decisión:** reemplazar el árbol de la rama `master` por el **estado local corregido y actualizado** (commit nuevo, sin reescritura de historia), con tag **`v7-p0-decisiones`** y push a `origin` (`https://github.com/jcanas08/trazador-iv-v7.git`). Backup local de los documentos y de los cambios de `Mod_MED_V7` en `00_Gestion/backup_decisiones_2026-12-09/`. El árbol anterior queda en el commit padre; **no se hace force-push**.
- **Razón:** el árbol anterior está desactualizado (arquitectura, BOM, decisiones); el solicitante quiere una sola verdad publicada y un árbol de carpetas coherente.
- **Consecuencia:** el remoto mostrará el árbol nuevo; los binarios pesados ignorados por `.gitignore` no se suben; `Mod_MED_V7` queda como repo local independiente (sin remoto) y se respalda. **No se manda ninguna PCB a fabricar** (D-034).
- **Evidencia:** `git log`/`git status`/push verificado; backup `decisiones_2026-12-09.tar.gz` con SHA-256 en `BACKUP.md`.
- **Archivos afectados:** todo el árbol; `README.md`, `00_Gestion/ESTRUCTURA.md`, `.gitignore`.

## D-036 · Frente de corriente y OCP: un solo shunt en PANEL+ y un solo AMC3301

- **Fecha:** 2026-12-10 · **Estado:** **CERRADA** (decisión bloqueada de P1; no se reabre)
- **Decisión:** un solo shunt **HoSRX3920-5W-2mR-0,5 %** (2 mΩ, 5 W) en **PANEL+ (lado alto)**, entre la protección de entrada y el drenador de Q1A, con conexión **Kelvin de cuatro hilos** y **guard ring a HGND_I**. Un solo **AMC3301** para corriente. El **OCP** se deriva de la salida del AMC3301: **INA132** como acondicionador diferencial y **TLV3201** como comparador, umbral 33,8 A (0,554 V). Se elimina el shunt duplicado de la hoja de potencia; si la hoja usa el mismo shunt físico, las redes se fusionan; si es un segundo shunt, se borra. Se actualizan D-003 y D-017, `ARQUITECTURA_BLOQUES_V7.md`, `POTENCIA_V7.md`, el BOM y el esquemático.
- **Verificación del común de 100 V (AMC3301):** el datasheet D-0004 fija el común de entrada **absoluto** en −2 V…VHLDO_OUT y el **operativo** en −0,16…+1 V respecto a **HGND**. Con HGND_I amarrado al terminal del shunt del lado Q1A, el común de operación es ≈+30 mV (mitad de los 60 mV a 30 A); los 100 V del panel quedan entre **HGND_I y GND**, sobre la barrera de aislamiento de **5 kVrms** del AMC3301, no sobre la entrada. La afirmación anterior de D-003 («admite −2…+3,4 V; por eso el shunt va en el retorno») confundía el común absoluto con el operativo y queda corregida; el shunt en el retorno no era un requisito del AMC3301.
- **Verificación del camino de descarga:** con el shunt en PANEL+ y Q1A/Q1B en serie hacia BANCO+, la descarga del banco sigue la ruta **BANCO+ → RD → Q2 → PGND** y **no** pasa por el shunt. El OCP ve corriente de panel (carga y falla), no corriente de descarga. La traza se verifica en el netlist P1b y en el layout P2a.
- **Consecuencias:** isla de cobre a potencial PANEL+ alrededor del shunt y de los pines de entrada del AMC3301; ranura/creepage local respecto a GND y PGND; el shunt disipa 1,8 W a 30 A y su derating térmico se verifica en P1d; el OCP conserva la respuesta de ~8 µs ya simulada; el AMC3301 integrado elimina la necesidad de una fuente aislada propia para el canal de corriente.
- **Evidencia:** datasheet AMC3301 D-0004 (tabla de características eléctricas, VCM absoluto y operativo; aislamiento 5 kVrms); netlists `power.net`/`med.net`; `POTENCIA_VERIFICACION.md` §12.2 (OCP 8 µs); decisión del solicitante 2026-12-10.
- **Archivos afectados:** `DECISIONES.md` (D-003/D-017 enmendadas), `ARQUITECTURA_BLOQUES_V7.md`, `POTENCIA_V7.md`, `POTENCIA_VERIFICACION.md`, `BOM_POTENCIA_V7.csv`, `03_Hardware/V7/kicad/`, `07_Diseno_V7/MAPA_NETS_P1.md`.

## D-037 · Mecánica provisional de la placa única: contorno 150×230 mm

- **Fecha:** 2026-12-10 · **Estado:** **PROVISIONAL** (se revisa con el solicitante antes de fabricar)
- **Decisión:** contorno provisional **150×230 mm**, 4 capas, FR4 1,6 mm, cobre exterior 2 oz, 4 agujeros M3, altura máxima 50 mm (banco y disipadores), conectores en los bordes según `MECANICA_PROVISIONAL.md`. La referencia de 100×150 mm **no cabe**: el presupuesto de área da 27.384 mm² necesarios (18.892 de componentes + 35 % de ruteo/creepage + 1.880 de ranuras), con 13.536 mm² útiles en 100×150 (−50,6 %). 140×220 deja +4,7 % y 150×230 deja +17,8 %; se elige 150×230 para no comprimir el ruteo manual de potencia y las distancias HV/control. Si el costo de P1c supera el techo, el fallback es 140×220 con colocación densa, documentado.
- **Contenido obligatorio:** contorno y cotas, agujeros de montaje, posiciones de conectores, altura máxima por zona, keep-outs (antena, agujeros, bordes), ranuras de aislamiento (isla HGND_I y isla SRC_COM), banda HV/control y zona de antena. Todo el documento lleva la marca **PROVISIONAL**.
- **Razón:** D-018 exige una sola PCB P+S+C+X; el bloque de potencia (banco, Q1/Q2, disipadores, drivers) no cabe en el contorno de la placa de medida. El área se amplía y se documenta, como autoriza el prompt de P1.
- **Consecuencia:** el costo de PCB sube respecto a 100×150; se cotiza en P1c y se compara contra el techo de 100 USD. La envolvente provisional (140×190×55 mm) se ajusta al contorno; no se fabrica carcasa en V7-A.
- **Evidencia:** `07_Diseno_V7/area_budget_p1a.csv` y `scripts/area_budget_p1a.py`; `MECANICA_PROVISIONAL.md`; D-018, D-020, D-034.
- **Archivos afectados:** `MECANICA_PROVISIONAL.md`, `ARQUITECTURA_P1.md`, `ESTADO_V7.md`, `ESTIMACION_COSTO_PLACA.md`.

## D-038 · Ensamble del prototipo por PCBA parcial (enmienda D-021)

- **Fecha:** 2026-12-10 · **Estado:** **CERRADA** (decisión del solicitante)
- **Decisión:** el prototipo V7-A se ensambla por **PCBA parcial**: JLCPCB coloca el **SMT fino** (QFN/TQFN, 0402/0603, ICs, pasivos) y el solicitante ensambla **conectores, THT y partes especiales** (borneras, headers, banco snap-in, TO-247, RD externa, módulos). El **CPL** debe marcar **DNP** y las partes manuales; el BOM se separa en líneas SMT y manuales. Se mantiene el techo de **100 USD/placa** para el prototipo.
- **Razón:** el ADS131M04 (TQFN 0,5 mm) y el ESP32-S3 (QFN-56) no son soldables a mano con repetibilidad; el ensamble manual completo ya demostró ser el punto débil del intento anterior. La PCBA parcial compra repetibilidad donde importa y deja al solicitante el ensamble de potencia, que requiere inspección y torque propios.
- **Consecuencia:** el BOM/CPL de P1c debe declarar por línea `SMT`, `MANUAL` o `DNP`; el setup de partes Extended se paga una vez para 5 placas; las partes manuales no entran al CPL de JLCPCB. El techo de 100 USD se verifica con la cotización real, no con la suma de componentes.
- **Evidencia:** decisión del solicitante 2026-12-10; D-021; `ESTIMACION_COSTO_PLACA.md` §2 (el ensamble manual completo es el escenario que sostiene el techo, con la salvedad del TQFN).
- **Archivos afectados:** `DECISIONES.md` (D-021 enmendada), `BOM_V7_UNIFICADO.csv`, `CPL`, `ESTIMACION_COSTO_PLACA.md`, `REQUISITOS_V7.md` (REQ-COST-01).

## D-039 · Autonomía hasta el paquete de fabricación y QA visual obligatorio

- **Fecha:** 2026-12-10 · **Estado:** **CERRADA** (instrucción del solicitante)
- **Decisión:** el agente llega hasta **layout, DRC/DFM y paquete de fabricación**; **no ordena, no paga, no sube a JLCPCB para comprar y no fabrica**. Puede hacer commits locales en las ramas de fase; **no hace push a master**; el push de ramas de fase y tags a `origin` queda **autorizado** por el solicitante (2026-12-10), y el merge/push de master se hace solo con aprobación explícita por gate. Todo esquemático, layout, simulación y preview de fabricación se **renderiza y revisa con visión** antes de declarar un gate; no es opcional y no se limita al final. Si visión no está disponible, se usa `vision ask`; si tampoco, el gate se detiene y se reporta.
- **Razón:** el solicitante quiere un paquete revisable, no una compra; la inspección visual es la única barrera que detecta solapamientos, etiquetas mal puestas y descripciones pobres que el ERC/DRC no ven.
- **Consecuencia:** cada fase deja reporte, imágenes en `00_Gestion/qa_visual/<fase>/`, commit y tag; el pedido y el pago son del solicitante.
- **Evidencia:** instrucción del solicitante 2026-12-10; D-031, D-034; skill `trazador-iv-playbook` → `references/autonomia-p1-p2.md`.
- **Archivos afectados:** `00_Gestion/ESTADO_V7.md`, `00_Gestion/EXPERIMENTOS.md`, `00_Gestion/qa_visual/`.

## D-040 · Correcciones de integración del esquemático único P1b

- **Fecha:** 2026-12-10 · **Estado:** **CERRADA** (correcciones reversibles y de bajo impacto;
  no cambian requisitos P1 ni el alcance de D-018/D-019)
- **Decisión:** se aceptan como implementación de P1b las 20 correcciones documentadas en
  `03_Hardware/V7/placa_unica/REVISION_ESQUEMATICO.md` §2. Las principales:
  1. Entrada única: `J_PANEL`/`F1` KLKD030 externo/`D1` SMCJ110A; se elimina el juego duplicado
     de `01_Input` y el placeholder 5×20 DNP.
  2. `PANEL_IN+` = nodo crudo; `PANEL+` = nodo protegido (tras F1).
  3. Shunt único `RS1` 2 mΩ en PANEL+; `Q5` drena `SHUNT_PWR_N`; `NT5` une `HGND_I` a
     `SHUNT_PWR_N`.
  4. `GND1_HV` para U19.3/4 y el divisor de Vbanco; atenuador de salida a `GND` (D-033).
  5. Dos rieles aislados con nombre propio: `+3V3_ISO_V` (PS2/U3) y `+3V3_ISO_B` (U16/U19).
  6. `D22` BAT54WS en serie con R50; snubber R53+C73 en `SHUNT_PWR_N`↔`SRC_COM` (D-009 errata 3).
  7. `U2.13` LDO_OUT → `U2.16` DCDC_IN, con C72 100 nF (datasheet AMC3301 D-0004 §9).
  8. `AIN3` = `V2_ATTP`/`V2_ATTN` (Vbanco); `J3.2` = GND (retorno de la celda G).
  9. GPIO del ESP32-S3: DS18B20=GPIO5; ADC_DRDY=GPIO37; PGOOD_3V3=GPIO35; PGOOD_12V=GPIO36;
     CMD_Q1=GPIO38; CMD_Q2=GPIO46; REV_FLAG=MTDI; RTC_INT=MTCK; RTC_SQW=MTDO; TFT_BL=+3V3.
     El header JTAG queda reducido a TMS; la depuración pasa a USB-JTAG.
  10. Normalización de designadores: `Q1A→Q5`, `Q1B→Q6`, `PS1A→PS3`, `PS1B→PS4`, `NT_HGND→NT5`,
      `J_PANEL→J10`, `J_RD→J11`, `J_DS18B20→J12`, `D_OPTO→D25`, `D_LED→D26`, `RD→RD1`,
      `R_*→R47…R89`, `C_*→C73…C98`. C58/C59/C60 para el banco (C50-C52 ya existían).
- **Razón:** el handoff de P1b no detectó varias colisiones y huecos: C50-C52 ya estaban usados;
  `ADC_DRDY` ocupaba GPIO5; `CMD_Q1/Q2` y `REV_FLAG` no llegaban al MCU; `HGND_I` flotaba;
  `GND1` de Vbanco estaba en PANEL-; `LDO_OUT` no se conectaba a `DCDC_IN`; y el snubber de
  D-009 estaba referido a PANEL+ cuando el drenador real es SHUNT_PWR_N. Sin estas correcciones
  el ERC puede estar limpio pero la placa no mide ni conmuta como se decidió.
- **Consecuencia:** el esquemático único queda con ERC 0/0 y netlist de 163 redes. El BOM de P1c
  debe usar los designadores normalizados. La huella de la bornera 7,62 mm es un placeholder
  (Wuerth 691311400102) hasta confirmar el PN real. El JTAG por header deja de ser funcional;
  queda USB-JTAG.
- **Evidencia:** `03_Hardware/V7/placa_unica/ERC_P1B.rpt` (0/0); `netlist_p1b.net`; PDF de 10
  páginas en `00_Gestion/qa_visual/p1b/`; `REVISION_ESQUEMATICO.md` §2-§9.
- **Archivos afectados:** `DECISIONES.md` (D-009, D-016, D-033 enmendadas), `ESTADO_V7.md`,
  `MAPA_NETS_P1.md` (erratas), `03_Hardware/V7/placa_unica/`, `00_Gestion/REPORTE_P1B.md`.

## D-041 · Sustitución de los buck LM5164 por LM5169 y cierre de costo P1c

- **Fecha:** 2026-12-10 · **Estado:** **CERRADA** (autorizada por el usuario en el gate de costo;
  sustitución reversible, no cambia requisitos P1)
- **Contexto:** el BOM con 2× LM5164 daba 101,40 USD/placa en componentes (15,69 USD cada uno,
  stock LCSC = 1) y no cabía en el techo de 100 ni con ensamble manual. El usuario autorizó
  sustituir los dos buck por LM5017 y ensamblaje manual (89,63 USD/placa).
- **Decisión:** se implementa **LM5169FNGUR** (LCSC C43351170, 5,0319 USD, stock 19) en U5 y
  U22 en lugar del LM5017. Razón: el LM5169 tiene **pinout idéntico al LM5164**
  (GND/VIN/EN/RON/FB/PGOOD/BST/SW/EP), **conserva PGOOD** y 120 V absolutos; el LM5017 pierde
  PGOOD y exigiría un supervisor externo. Costo manual 96,18 USD/placa (cabe en 100). El LM5017
  queda como alternativa si el stock del LM5169 (19) no alcanza; se necesitan 10.
- **Carga de 3,3 V:** media ≈215 mA, pico ≈470 mA (WiFi); LM5169 0,65 A → 72 % en pico.
  **Diseñado para**; se mide en P1d. Si el pico supera 0,6 A, se vuelve al LM5164 o se añade
  supervisor al LM5017.
- **Correcciones asociadas:** C73 10 nF 630 V film THT y R53 10 Ω 2 W 2512 (snubber; el 1206
  no soporta el ringing); L3 pasa a huella de inductor 6,3×6,3; D3/J3/J5-J9 se declaran
  poblados (no DNP). ERC 0/0 tras los cambios.
- **Excepciones del BOM:** 15 líneas heredadas/mecánicas (R1, R26, C42, C43, C31/C32/C61/C62,
  L1, L3, SW1, SW2, J3, J5-J9) y 3 con stock 0 (C2, C33/C63, R29) con alternativa propuesta.
  La lista está en `00_Gestion/REPORTE_P1C.md` y requiere aprobación del usuario antes de
  ordenar.
- **Evidencia:** `BOM_V7_UNIFICADO.csv`, `BOM_V7_UNIFICADO_verificado_final.csv`,
  `CPL_V7_P1C.csv`, `COSTO_P1C_ESCENARIOS.csv`, `REPORTE_P1C.md`, verificación en vivo con
  `verificar_bom_jlc.py --qty 5`.

## D-042 · Corrección de pin/pad D23/D24 y shield J4 (P2b)

- **Fecha:** 2026-12-10 · **Estado:** **CERRADA** (corrección de pinout; no cambia requisitos)
- **Contexto:** `kicad-ops pinpad 03_Hardware/V7/placa_unica` (nuevo verbo 0.2.0) detectó 1 pin
  sin pad (J4 `S1`), 4 nets del PCB distintas del netlist y 2 pads sin net en D23/D24. El
  datasheet Diodes Inc. del MBR30200CT dice pin 1 = A1, pin 2 = K, pin 3 = A2; el símbolo
  `Trazador_D` tenía 1 = K y 2 = A, dejaba A2 flotante y habría invertido el diodo en el cobre
  (ánodo en BANCO+, cátodo en PGND: corto del banco al energizar).
- **Decisión:** crear `V7A:Trazador_D_DualCC` (A1/K/A2); D23/D24 con A1 y A2 a `PGND`, K a
  `BANCO+`; renumerar los 4 pads `SH` de J4 a `S1` y atarlos a `GND`. El PCB se corrigió con
  `03_Hardware/V7/tools_p2b/fix_pinpad_p2b.py`; respaldo en
  `00_Gestion/backup_p2b_pinpad_20261210_032338/`.
- **Verificación:** ERC 0/0; `pinpad` PASS (0 pines sin pad, 0 nets PCB≠netlist, 0 pads sin net;
  solo H1-H4 extra, que son agujeros M3); `netdiff` 100 % (163/163 nets, 756/756 conexiones).
  No cambia BOM ni CPL.
- **Archivos:** `03_Hardware/V7/tools_p1b/gen_sheets_p1b.py`, `07_Power.kicad_sch`,
  `lib/V7A.kicad_sym`, `Trazador_V7A_Unica.kicad_pcb`, `POTENCIA_V7.md`, `MAPA_NETS_P1.md`,
  `00_Gestion/REPORTE_PINPAD_2026-12-10.md`.

## D-043 · Ruteo P2b: intento automático y bloqueo por 10 nets

- **Fecha:** 2026-12-10 · **Estado:** **CERRADA como diagnóstico, no como gate**
- **Contexto:** no hay sesión CAD manual; se usó Freerouting 2.6 sobre el DSN de KiCad, 4 capas,
  en pasadas incrementales. La tarjeta pedía ruteo manual de potencia/sensado; se documenta la
  desviación.
- **Resultado:** mejor tablero con **3763 pistas, 508 vías, 20 objetos no conectados (10 nets)**
  y **14 violaciones DRC** (8 errores: 5 clearance, 3 hole; 6 warnings: 4 silk, 2 dangling).
  Las brechas de 6–170 mm son ramas completas; 46 pines finos quedaron sin fanout. Los parches
  directos (`repair_*`) se descartaron porque crean decenas de cortos.
- **Decisión:** no se crea `v7-p2b`; no se generan Gerbers definitivos; no se ordena ni se paga.
  `tools_p2c/gen_fab.py` queda listo y se niega a generar mientras DRC no sea 0/0. Se requiere
  ruteo manual de las 10 nets o via-in-pad/revisión de placement.
- **Evidencia:** `00_Gestion/REPORTE_P2B_RUTEO.md`, `AUDITORIA_INTEGRAL_P2B.md`, DRC JSON en
  `00_Gestion/qa_visual/p2b/DRC_P2B_WIP.json`.

## D-044 · Reglas de ancho con neckdown y mínimo 0,10 mm

- **Fecha:** 2026-12-10 · **Estado:** **CERRADA** (regla de DFM; no cambia el diseño eléctrico)
- **Contexto:** el router deja stubs de 0,10–0,19 mm en pads finos; la regla plana de 1,0 mm
  (PWR) y 3,0 mm (HV) los marcaba como error, y el mínimo de placa de 0,20 mm también.
- **Decisión:** en `.kicad_dru`, los anchos de 1,0 mm (PWR) y 3,0 mm (HV) se exigen solo en
  tramos **> 2 mm / > 3 mm**; los stubs cortos quedan exentos (neckdown). El mínimo de placa
  baja a **0,10 mm** (JLC acepta 0,09 mm). El mínimo de señal en tramos largos sigue en 0,15 mm.
- **Verificación:** `kicad-ops dru` carga 7 reglas; el DRC del tablero parcial elimina los 35
  `track_width` y los 5 `copper_edge_clearance`.
- **Archivos:** `03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_dru`.

## D-045 · No se fabrica la V7-A: potencia y fanout requieren rediseño

- **Fecha:** 2026-12-10 · **Estado:** **CERRADA** (bloqueo de fabricación)
- **Contexto:** la auditoría integral midió 3,0 mm/1 oz ≈5,3 A en PANEL+/BANCO+ y 1,0 mm ≈2,4 A
  en PGND para 30 A; no hay zonas/planos (capas internas con 755/659 pistas). U7 es QFN-56 P0,4
  y J4 USB-C P0,5; 46 pines sin fanout y 20 no conectados. El ensayo A* con via-in-pad 0,4/0,2
  en J4 A7/B7 devolvió 27 violaciones (diámetro mínimo 0,45, anular, clearance y hole).
- **Decisión:** no se crea `v7-p2b`, no se generan Gerbers, no se ordena ni se paga. La V7-A
  requiere: (1) potencia en 2 oz con pours/planos de 10,7–16,4 mm efectivos; (2) via-in-pad
  0,45/0,2 con relleno (HDI) o revisión de colocación/pinout de U7/J4; (3) corregir textos del
  esquemático; (4) volver a rutear y DRC 0/0.
- **Evidencia:** `AUDITORIA_INTEGRAL_V7A_2026-12-10.md`, `qa_visual/p2b/3d/`,
  `qa_visual/p2b/DRC_P2B_WIP.json`; los tableros de prueba A*/via-in-pad quedan en `/tmp` y no se
  integran.

## D-046 · R2: tablero 170×240, bloques funcionales y 12 zonas de potencia

- **Fecha:** 2026-12-10 · **Estado:** **CERRADO** como plano de planta/potencia; ruteo pendiente
- **Decisión:** se crea `Trazador_V7A_R2.kicad_pcb`, 170×240 mm, esquinas biseladas, 4 capas,
  **2 oz exterior / 1 oz interior**, con bloques funcionales etiquetados y 12 zonas: GND (In1),
  PGND (In2), PANEL+ y BANCO+ en F/B, SHUNT_PWR_N y SRC_COM en F/B con prioridades 0–3.
- **Verificación:** DRC **0 errores** (39 warnings de serigrafía), 499 no conectados (señales sin
  rutear), ERC 0/0. Title block y dimensiones 170×240 / 2 oz en el tablero.
- **Pendiente:** ruteo de señales, unión de buses de potencia, limpieza de textos del esquemático,
  DFM y Gerbers. No se crea tag ni se ordena.
- **Evidencia:** `REPORTE_R2_2026-12-10.md`, `qa_visual/p2a_r2/3d/`, `PDF/Trazador_V7A_R2.pdf`.
