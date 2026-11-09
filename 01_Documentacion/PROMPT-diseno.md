<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# You are an expert embedded systems and power electronics engineer with deep experience

in isolated measurement circuits and IV curve tracers for photovoltaic systems.

## Context

I am building an IV Curve Tracer for solar panels. I selected the INA228 (85V max bus
voltage, I2C interface) to measure voltage and current simultaneously. The power domain
specs are:

- Bus voltage: up to 85 V (INA228 maximum)
- Current: up to 10 A (via shunt resistor)
- Interface to MCU: I2C


## Problem

The INA228 requires its GND pin to share reference with the measured circuit (power
domain). This causes the power ground and the control/MCU ground to merge, creating
a ground loop risk, noise coupling, and potential safety issues between the power
and control domains.

## Task

Propose and compare at least 3 technically viable solutions to achieve galvanic
isolation between the power domain (INA228 + solar panel) and the control domain
(MCU), considering:

1. I2C signal isolation (SDA/SCL lines)
2. Power supply isolation for the INA228 VCC
3. Compatibility with 85V bus voltage and 10A current measurement
4. Practical implementation complexity and cost

## Format

For each solution provide:

- Solution name and core component(s)
- How it solves the isolation problem
- Pros and cons specific to this IV tracer application
- Recommended component example (part number if possible)

End with a ranked recommendation explaining which solution is best for this use case
and why.

## Constraints

- The INA228 must remain in the design (already selected)
- Solutions must support I2C isolation (not replace INA228 with SPI/UART alternatives)
- Prefer solutions available in DIP or SMD packages common in prototyping

Respond in Spanish.

Aquí tienes el análisis completo de las tres soluciones técnicas más viables para aislar galvánicamente el dominio de potencia (INA228) del dominio de control (MCU):

***

## Problema de referencia común

El INA228 conecta su pin GND al nodo negativo del bus medido. En un trazador IV con hasta 85 V de bus, esto une la referencia del panel solar con la del MCU, creando ruido, bucles de tierra y riesgo de daño al ESP32-C3 en condiciones de falla. La solución exige aislar **tanto las señales I2C como la alimentación VCC** del INA228.[^1_1]

***

## Solución 1 — Aislador I2C dedicado + DC-DC aislado discreto

**Componentes clave:** `TI ISO1540` (aislador I2C) + módulo DC-DC aislado (ej. `B0505S` o `MGJ2D051W5`)

El ISO1540 es un aislador I2C bidireccional basado en tecnología capacitiva SiO₂ de TI, que soporta hasta 1 MHz (Fast-mode Plus) y aislamiento de 2500 Vrms. Se conecta entre el I2C del MCU (lado de control) y el I2C del INA228 (lado de potencia). El módulo DC-DC aislado provee VCC limpio e independiente al INA228 desde el rail del MCU.[^1_2][^1_3]


| Criterio | Detalle |
| :-- | :-- |
| Aislamiento señal | ISO1540: 2500 Vrms, bidireccional, soporta clock-stretching [^1_2] |
| Aislamiento potencia | B0505S: 5V→5V aislado, 1W; MGJ2D051W5: 5V→5V, 2W |
| Tensión de bus | Compatible (INA228 soporta 85V, aislador no toca el bus de potencia) [^1_1] |
| Paquete | ISO1540: SOIC-8 / SO-8; B0505S: SIP-7 (prototipado fácil) |

**Pros:**

- ISO1540 es de TI, bien documentado, fácil de conseguir (~\$1.5–\$2 USD)
- Aislamiento de señal y potencia completamente separados, óptimo para debug
- Clock-stretching soportado, compatible con el comportamiento del INA228[^1_3]
- Módulo B0505S muy común en prototipado, DIP-compatible[^1_2]

**Contras:**

- Requiere dos componentes distintos (aislador + DC-DC), mayor área de PCB
- El B0505S tiene ~78% eficiencia y puede tener algo de ripple; requiere filtrado adicional en VCC del INA228
- Dos referencias de tierra secundarias deben mantenerse estrictamente separadas

***

## Solución 2 — Aislador I2C magnético ADuM1250 + DC-DC aislado

**Componentes clave:** `ADuM1250` (Analog Devices, iCoupler®) + DC-DC aislado

El ADuM1250 usa tecnología de transformadores de chip a escala (iCoupler® magnético) para aislar ambos canales SDA y SCL bidireccionales en un solo SOIC-8. Soporta hasta 1 MHz y 3.0–5.5 V, con aislamiento de hasta 2500 Vrms y inmunidad a transitorios de modo común (CMTI) superior a la tecnología óptica.[^1_4][^1_5][^1_6]


| Criterio | Detalle |
| :-- | :-- |
| Aislamiento señal | ADuM1250: 2500 Vrms, magnético, CMTI ~25 kV/µs [^1_7] |
| Aislamiento potencia | DC-DC externo (igual que Solución 1) |
| Hot-swap | Sí, circuito anti-glitch integrado [^1_5] |
| Paquete | SOIC-8, disponible en DigiKey/Mouser |

**Pros:**

- Tecnología magnética: mayor inmunidad EMI que capacitiva, ideal con cables de panel solar[^1_6]
- CMTI muy alto (~25 kV/µs), robusto ante transitorios del circuito de carga capacitivo del trazador IV
- Muy documentado, ampliamente usado en entornos industriales[^1_4]
- Hot-swap integrado sin glitches en bus I2C

**Contras:**

- Precio ligeramente superior al ISO1540 (~\$3–\$5 USD)
- Igual requiere DC-DC aislado externo para VCC del INA228
- Tecnología propietaria; menos flexible si se cambia de fabricante

***

## Solución 3 — Aislador digital integrado con potencia ISOW7741 (TI)

**Componente clave:** `TI ISOW7741` (aislador quad-channel con DC-DC integrado)

El ISOW7741 integra en un solo IC un aislador de 4 canales digitales **más** un convertidor DC-DC de alta eficiencia que entrega hasta 550 mW de potencia aislada en el lado secundario. Para I2C, los canales se configuran como 2 unidireccionales que replican SDA y SCL con lógica bidireccional externa (o se combina con un buffer I2C). Elimina completamente el DC-DC externo.[^1_8][^1_9]


| Criterio | Detalle |
| :-- | :-- |
| Aislamiento señal | 5000 Vrms reforzado, CMTI >100 kV/µs [^1_9] |
| Aislamiento potencia | Integrado hasta 550 mW — suficiente para INA228 (~3.3V @ 10 mA) [^1_8] |
| Data rate | Hasta 100 Mbps [^1_10] |
| Paquete | SSOP-20 / DFM-20 SMD |

**Pros:**

- **Una sola solución** para señal y potencia: mínimo conteo de componentes
- 5000 Vrms de aislamiento reforzado — mayor nivel de seguridad disponible[^1_9]
- CMTI >100 kV/µs, excelente para entornos ruidosos con paneles y MOSFETs[^1_8]
- No necesita DC-DC externo, simplifica layout de PCB considerablemente

**Contras:**

- No es un aislador I2C nativo: los canales son unidireccionales genéricos; la bidireccionalidad de SDA exige lógica adicional (ej. buffer open-drain externo o usar con ISO1540 en cascada)
- Paquete SSOP-20, más difícil para prototipado a mano vs SOIC-8
- Precio más alto (~\$5–\$8 USD)
- Requiere configuración cuidadosa para respetar protocolo I2C (clock-stretching, ACK)

***

## Tabla comparativa

| Criterio | ISO1540 + B0505S | ADuM1250 + DC-DC | ISOW7741 |
| :-- | :-- | :-- | :-- |
| Aislamiento señal | 2500 Vrms [^1_2] | 2500 Vrms [^1_7] | 5000 Vrms [^1_9] |
| Potencia aislada | Externo (B0505S) | Externo | **Integrada 550 mW** [^1_8] |
| Compatibilidad I2C nativa | ✅ Sí | ✅ Sí | ⚠️ Parcial (canal unidireccional) |
| Clock-stretching | ✅ Sí [^1_3] | ✅ Sí | ⚠️ Requiere diseño adicional |
| CMTI | ~25 kV/µs | ~25 kV/µs | >100 kV/µs [^1_9] |
| Facilidad de prototipado | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| Costo estimado | ~\$3–\$5 total | ~\$5–\$7 total | ~\$5–\$8 |
| N° de componentes | 2 | 2 | 1 |


***

## Recomendación Rankeada

**🥇 1.ª opción — ISO1540 + módulo B0505S (o MGJ2D051W5)**

Para este trazador IV en fase de prototipado, esta combinación es la más **práctica y directa**: el ISO1540 fue diseñado explícitamente para I2C con soporte nativo de bidireccionalidad y clock-stretching, que el INA228 puede necesitar en conversiones largas. El B0505S es encontrable fácilmente en distribuidores locales o AliExpress. La arquitectura discreta facilita el debug de cada dominio por separado.[^1_3][^1_2]

**🥈 2.ª opción — ADuM1250 + DC-DC aislado**

Recomendado si el circuito opera en un entorno con fuertes transitorios EMI (cables largos hacia el panel, MOSFETs de carga) gracias a su tecnología magnética y mayor CMTI. Ligera ventaja en robustez sobre el ISO1540 en entornos industriales hostiles.[^1_6]

**🥉 3.ª opción — ISOW7741**

Reservar para una versión final del PCB donde el conteo de componentes sea crítico y se disponga de experiencia para manejar la bidireccionalidad I2C manualmente. No recomendado para la primera iteración de prototipado por su complejidad de configuración.[^1_8]
<span style="display:none">[^1_11][^1_12][^1_13][^1_14][^1_15][^1_16][^1_17][^1_18][^1_19][^1_20][^1_21][^1_22][^1_23][^1_24][^1_25][^1_26][^1_27][^1_28][^1_29][^1_30][^1_31][^1_32][^1_33][^1_34][^1_35][^1_36][^1_37][^1_38][^1_39][^1_40][^1_41][^1_42]</span>

<div align="center">⁂</div>

[^1_1]: ina228.pdf

[^1_2]: https://cdn-reichelt.de/documents/datenblatt/A200/ISO1541-TI.pdf

[^1_3]: https://cdn-learn.adafruit.com/downloads/pdf/adafruit-iso1540-bidirectional-i2c-isolator.pdf

[^1_4]: https://www.analog.com/en/products/adum1250.html

[^1_5]: https://www.bdtic.com/en/adi/adum1250

[^1_6]: https://www.youtube.com/watch?v=MKTil85o9ts

[^1_7]: https://ruelectronics.com/files/Data_ADuM1250_1251-d4ab54063edda8eb93fe34564d6532a4.pdf

[^1_8]: https://www.ti.com/lit/pdf/slau845

[^1_9]: https://www.ti.com/product/ISOW7741

[^1_10]: https://www.ti.com/product/es-mx/ISOW7741/part-details/ISOW7741FBDFMR

[^1_11]: Diagnostico_Integral_OLED_INA228_SD_PWM.txt

[^1_12]: Trazador de curvas I‑V capacitivo con XIAO ESP32‑C3 e INA228 – Documento técnico integral.md

[^1_13]: C80628.pdf

[^1_14]: C729751.pdf

[^1_15]: RX24-RXG24-Series_.pdf

[^1_16]: ENG_DS_1773035_E.pdf

[^1_17]: C66405.pdf

[^1_18]: lmr16006.pdf

[^1_19]: C520651.pdf

[^1_20]: C5248080.pdf

[^1_21]: C771743.pdf

[^1_22]: C3975295.pdf

[^1_23]: bq27421-g1.pdf

[^1_24]: Seeeduino-XIAO-ESP32C3-SCH.pdf

[^1_25]: https://www.ti.com/lit/ds/symlink/ina228.pdf

[^1_26]: https://www.adafruit.com/product/5832

[^1_27]: https://www.ti.com/lit/slla417

[^1_28]: https://www.mikroe.com/i2c-isolator-7-click

[^1_29]: https://www.analog.com/media/en/technical-documentation/data-sheets/adum1250_1251.pdf

[^1_30]: https://hoperf.com/news/Product_Launch/1324.html

[^1_31]: https://www.mouser.ec/new/analog-devices/adi-adum1254-adum1255-isolators/

[^1_32]: https://www.novosns.com/en/isolated-i2c-isolator

[^1_33]: https://www.reichelt.com/de/en/shop/product/digital_i2c_isolator_2-channel_3_0_5_5_v_150_ns_so-8-185562

[^1_34]: https://www.analog.com/en/product-category/isolated-i2c.html

[^1_35]: https://www.mouser.es/c/semiconductors/interface-ics/digital-isolators/?type=I2C+Isolator

[^1_36]: https://www.ti.com/product/ISO1540-Q1

[^1_37]: https://www.ti.com/product-category/isolation/isolated-interface-ics/i2c-isolators/products.html

[^1_38]: https://www.ti.com/lit/ds/symlink/isow7741-q1.pdf

[^1_39]: https://img.electronicdesign.com/files/base/ebm/electronicdesign/document/2021/12/TI_indd.61b9095163b05.pdf?dl=TI_indd.61b9095163b05.pdf

[^1_40]: https://www.mouser.ec/c/n/semiconductors/integrated-circuits-ics/interface-ics/digital-isolators/?m=Texas+Instruments\&series=ISO7741

[^1_41]: https://www.ti.com/video/6143476283001

[^1_42]: https://www.ti.com/tool/es-mx/ISOW7741DFMEVM


---

# You are an expert embedded systems and power electronics engineer specializing in

isolated measurement circuits for photovoltaic systems.

## System Context

I am building an IV Curve Tracer for solar panels with the following architecture:

- Power domain: Solar panel up to 85V bus voltage, up to 10A current
- Measurement IC: INA228 (I2C, powered in the power domain side)
- Control domain: MCU (3.3V logic), must remain galvanically isolated from power domain
- I2C isolation: To be implemented (SDA/SCL lines must cross the isolation barrier)
- Isolation goal: Power GND and Control GND must never merge


## Problem

During an IV sweep, the panel voltage drops significantly (can reach near 0V at
short-circuit point). This causes the INA228 supply voltage to collapse if powered
from the panel side, potentially shutting it down mid-sweep and corrupting measurements.

The naive fix — feeding 3.3V directly from the MCU to the INA228 — would merge
both grounds and break the galvanic isolation.

## Task

Propose a complete isolated power + I2C isolation architecture that:

1. Keeps power GND and control GND fully galvanically isolated
2. Provides stable 3.3V supply to the INA228 regardless of panel voltage (including
during full IV sweep from Voc down to Isc)
3. Isolates the I2C bus (SDA/SCL) across the isolation barrier
4. Remains functional when panel voltage is near 0V (short-circuit condition)

## Format

- Describe the recommended architecture as a block diagram in text form
- For each isolation/power block, specify: function, recommended component or topology,
and why it fits this application
- List critical design considerations (startup sequence, UVLO, decoupling, I2C
pull-up placement relative to isolation barrier)
- Provide a concrete BOM-ready component recommendation (part numbers) for:
a) I2C isolator IC
b) Isolated DC-DC converter (3.3V out, powered from control side 3.3V or 5V)


## Constraints

- INA228 must remain in the design
- Isolated DC-DC must be powered from the CONTROL side (not the panel), so it works
even at Voc=0V
- Prefer components available in prototyping-friendly packages (SOIC, DIP, module)
- No optocoupler-based I2C solutions that require manual current limiting per line

Respond in Spanish.

Con la información del datasheet del INA228 confirmada (VS = 2.7–5.5 V, consumo ~640 µA activo, I2C hasta 400 kHz / 2.94 MHz en Fast-mode Plus), aquí está la arquitectura completa recomendada:[^2_1]

***

## Arquitectura de Aislamiento Completa

El núcleo del problema es que el INA228 necesita una referencia GND flotante anclada al negativo del panel, pero su alimentación VS (2.7–5.5 V) y su bus I2C deben cruzar la barrera de aislamiento sin nunca unir ambas tierras. La solución se estructura en **tres bloques independientes**:[^2_1]

***

## Diagrama de Bloques (Descripción Textual)

```
DOMINIO DE CONTROL (MCU)          │ BARRERA DE AISLAMIENTO │  DOMINIO DE POTENCIA (Panel Solar)
─────────────────────────────────────────────────────────────────────────────────────────────
                                  │                        │
 [MCU ESP32-C3]                   │                        │  [INA228]
  3.3V_CTRL ──►[DC-DC Aislado]───►│──── 3.3V_ISO ─────────►│── VS (2.7–5.5V)
              (MGJ2D051W3)        │                        │   GND_ISO ─── GND_PWR (Panel -)
  GND_CTRL ──►[GND ref entrada]   │                        │
                                  │                        │
  SCL_MCU ───►[ISO1540 Lado A]───►│──── SCL_ISO ──────────►│── SCL (INA228)
  SDA_MCU ◄──►[ISO1540 Lado A]◄──►│──── SDA_ISO ◄─────────►│── SDA (INA228)
              VCC_A = 3.3V_CTRL   │    VCC_B = 3.3V_ISO    │
  GND_CTRL ──┘                    │    GND_B = GND_ISO ────►│── GND (INA228)
                                  │                        │
─────────────────────────────────────────────────────────────────────────────────────────────
Pull-ups en Lado A: 4.7kΩ a 3.3V_CTRL   Pull-ups en Lado B: 4.7kΩ a 3.3V_ISO
```


***

## Bloque 1 — DC-DC Aislado (Alimentación del INA228)

**Función:** Proveer 3.3 V estable al INA228 desde el lado del MCU, completamente independiente del voltaje del panel.

**Por qué es crítico:** Durante el barrido IV, el panel puede llegar a 0 V en el punto de cortocircuito. Si el INA228 se alimentara del panel, su VS colapsaría y se reiniciaría, perdiendo la medición en el punto más importante de la curva. Al alimentarlo desde el lado de control, opera sin interrupciones durante todo el barrido.[^2_1]

**Topología:** Convertidor DC-DC aislado de pequeña potencia (flyback o push-pull integrado), entrada 3.3 V o 5 V desde el MCU, salida 3.3 V aislada. Potencia requerida muy baja: INA228 consume máx ~1.1 mA en operación continua, por lo que 100–250 mW son más que suficientes.[^2_1]


| Parámetro | Valor requerido | Componente recomendado |
| :-- | :-- | :-- |
| Potencia de salida | ≥ 50 mW (INA228 solo) | MGJ2D051W3 (2W, 5V→3.3V) |
| Entrada | 5V (desde MCU) | — |
| Salida aislada | 3.3 V | — |
| Paquete | SIP-7 / módulo SMD | Murata MGJ2D051W3R7 |
| Aislamiento | 1000 Vrms | Suficiente para 85V bus |
| Alternativa | Recom RPM-5.0S o B0503S (5V→3.3V) | DIP-compatible |

> **Componente BOM:** `Murata MGJ2D051W3R7` — módulo DC-DC 2W, 5 V entrada, 3.3 V salida aislada, paquete SIP-7 soldable directamente en protoboard. Alternativa económica: `Recom RPM-5.0S` o `MORNSUN B0503S-1WR2`.

***

## Bloque 2 — Aislador I2C (Cruce de Señales SDA/SCL)

**Función:** Transmitir bidireccionalmente las líneas SDA y SCL entre el dominio del MCU y el dominio del INA228 sin conducción galvánica.

**Por qué ISO1540:** El INA228 usa clock-stretching (retiene SCL en bajo durante conversiones). El ISO1540 de TI soporta este comportamiento porque maneja bidireccionalidad verdadera en ambas líneas con detección de estado open-drain, a diferencia de los aisladores genéricos unidireccionales. Soporta hasta 1 MHz (compatible con el Fast-mode Plus del INA228 a 400 kHz estándar).[^2_2][^2_3][^2_1]


| Parámetro | ISO1540 |
| :-- | :-- |
| Tipo de aislamiento | Capacitivo (SiO₂) TI |
| Aislamiento | 2500 Vrms |
| Velocidad máxima | 1 MHz |
| VCC_A | 2.7–5.5 V (lado MCU, 3.3 V) |
| VCC_B | 2.7–5.5 V (lado INA228, 3.3V_ISO) |
| Clock-stretching | ✅ Soportado |
| Paquete | SOIC-8 |

> **Componente BOM:** `TI ISO1540DR` — SOIC-8, disponible en Mouser/DigiKey (~\$1.80 USD). El lado A se alimenta de 3.3V_CTRL y el lado B de 3.3V_ISO (salida del DC-DC aislado).

***

## Bloque 3 — INA228 + Resistencia Shunt

El INA228 opera flotante: su GND está conectado al negativo del panel (GND_PWR), su VS a 3.3V_ISO, y sus pines IN+/IN− a los extremos del shunt. El pin VBUS se conecta al positivo del panel para medición de tensión de bus (hasta 85 V referenciado a GND_PWR, dentro del rango del IC).[^2_1]

***

## Consideraciones Críticas de Diseño

**1. Ubicación de pull-ups I2C:**

- Pull-ups en lado A (MCU): 4.7 kΩ a `3.3V_CTRL`
- Pull-ups en lado B (INA228): 4.7 kΩ a `3.3V_ISO`
- Nunca conectar pull-ups de ambos lados al mismo riel — rompe el aislamiento[^2_2]

**2. Secuencia de arranque:**

- El DC-DC aislado debe encender **antes** de que el MCU intente inicializar el INA228 vía I2C
- El INA228 tiene tiempo de POR (Power-On Reset) de 300 µs máx después de que VS supere 1.26 V; agregar 5 ms de delay en el firmware tras encendido[^2_1]

**3. Desacoplamiento del INA228:**

- 100 nF cerámico directamente en VS–GND del INA228 (mínimo), más 1 µF en paralelo[^2_1]
- El DC-DC aislado puede generar ripple de conmutación; filtrar con ferrita + 100 nF adicional si se usa en medición de alta resolución (20-bit ADC sensible a ruido en VS)

**4. UVLO (Under-Voltage Lock-Out):**

- El MGJ2D051W3 tiene habilitación desde ~4.5 V en la entrada; si el MCU opera a 3.3 V, usar la versión de entrada 3.3 V (`MGJ2D031W3`) o alimentar el DC-DC desde el rail de 5 V del USB/regulador
- Sin UVLO externo propio, el INA228 simplemente entrará en POR si VS cae bajo 2.7 V  — esto no ocurrirá si el DC-DC se alimenta del lado de control[^2_1]

**5. Separación física de GND en PCB:**

- `GND_CTRL` y `GND_ISO` deben ser planos completamente separados sin ningún via compartido
- La distancia de separación en PCB bajo la barrera del ISO1540 debe ser ≥ 0.4 mm (según especificación de aislamiento del componente)

**6. Línea ALERT del INA228:**

- Si se usa la salida ALERT, debe cruzar también por un canal aislado (tercer canal del ISO1540 no existe en la versión básica — usar pin digital adicional con optoacoplador PC817 o un segundo aislador de canal único como `ISO7221`)

***

## BOM Consolidada

| Referencia | Componente | Part Number | Función |
| :-- | :-- | :-- | :-- |
| U_ISO | Aislador I2C bidireccional | `TI ISO1540DR` (SOIC-8) | Aislamiento SDA/SCL |
| U_DCDC | DC-DC aislado 3.3V/2W | `Murata MGJ2D051W3R7` (SIP-7) | Alimentación aislada INA228 |
| C1, C2 | 100 nF + 1 µF cerámico (X7R) | Genérico 0402/0603 | Desacoplamiento VS del INA228 |
| C3 | 10 µF electrolítico salida DC-DC | Genérico | Filtro salida 3.3V_ISO |
| L1 | Ferrita 600Ω@100MHz | BLM18AG601SN1D | Filtro ripple DC-DC → INA228 |
| R1, R2 | 4.7 kΩ (×2 lado A + ×2 lado B) | Genérico | Pull-ups I2C en ambos dominios |

<div align="center">⁂</div>

[^2_1]: ina228.pdf

[^2_2]: https://cdn-reichelt.de/documents/datenblatt/A200/ISO1541-TI.pdf

[^2_3]: https://cdn-learn.adafruit.com/downloads/pdf/adafruit-iso1540-bidirectional-i2c-isolator.pdf


---

# bien hazme una lista de fuentes dc-dc aisladas las cuales sean 3.3v entrada -> 3.3v salida

Aquí está la lista consolidada de fuentes DC-DC aisladas con **entrada 3.3 V → salida 3.3 V**, ordenadas por fabricante y potencia:

***

## Fuentes DC-DC Aisladas 3.3V → 3.3V

### MORNSUN

| Part Number | Potencia | Corriente salida | Aislamiento | Paquete | Regulada |
| :-- | :-- | :-- | :-- | :-- | :-- |
| `B0303S-1WR2` | 1 W | 303 mA | 1500 Vdc [^3_1][^3_2] | SIP-4 | No |
| `B0303S-1WR3` | 1 W | 303 mA | 1500 Vdc [^3_3] | SIP-4 | No |

**Nota:** La serie B0303S requiere desconectar la fuente de entrada si ocurre cortocircuito prolongado — considerar protección externa.[^3_4]

***

### RECOM

| Part Number | Potencia | Corriente salida | Aislamiento | Paquete | Regulada |
| :-- | :-- | :-- | :-- | :-- | :-- |
| `RO-3.33.3S` | 1 W | 303 mA | 1000 Vdc [^3_5][^3_6] | SIP-4 | No |

Protección de cortocircuito incluida, eficiencia ~75%, certificación médica.[^3_6]

***

### Murata Power Solutions

| Part Number | Potencia | Corriente salida | Aislamiento | Paquete | Regulada |
| :-- | :-- | :-- | :-- | :-- | :-- |
| `MEE1S0303SC` | 1 W | 303 mA | 1000 Vdc [^3_7][^3_8] | SIP-4 | No |
| `MEF1S0303SC` | 1 W | 303 mA | 1000 Vdc (opt. 3kV) [^3_9] | SIP-4 | **Sí** |

La serie MEF1 agrega regulación de salida y opción de aislamiento a 3000 Vdc, útil si el ripple en VS del INA228 es crítico.[^3_9]

***

### Mean Well

| Part Number | Potencia | Corriente salida | Aislamiento | Paquete | Regulada |
| :-- | :-- | :-- | :-- | :-- | :-- |
| `MDS01M-03N` | 1 W | 303 mA | 1000 Vdc (grado médico) [^3_10] | SIP-7 | No |

Grado médico (2xMOPP), opción de mayor aislamiento, más caro pero certificado.[^3_10]

***

### Flex Power Modules / Traco

| Part Number | Potencia | Corriente salida | Aislamiento | Paquete | Regulada |
| :-- | :-- | :-- | :-- | :-- | :-- |
| `PUC0303S1B` (Flex) | 1 W | 303 mA | **6000 Vdc** [^3_11] | SIP-7 | No |

Destaca por su aislamiento extremadamente alto (6000 Vdc), recomendado si el sistema escala a paneles de mayor voltaje.

***

## Comparativa Rápida para el Trazador IV

| Criterio | B0303S-1WR2 | RO-3.33.3S | MEE1S0303SC | MEF1S0303SC | MDS01M-03N |
| :-- | :-- | :-- | :-- | :-- | :-- |
| Precio estimado | ~\$1–2 USD | ~\$3–5 USD | ~\$3–4 USD | ~\$4–6 USD | ~\$5–8 USD |
| Aislamiento | 1500 Vdc | 1000 Vdc | 1000 Vdc | 1000–3000 Vdc | 1000 Vdc |
| Regulada | No | No | No | **Sí** | No |
| Facilidad de prototipado | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| Disponibilidad local/AliExpress | Alta | Media | Media | Baja | Baja |


***

## Recomendación para este Proyecto

Para el trazador IV con INA228, la mejor opción práctica es el **`MORNSUN B0303S-1WR2`**: mayor aislamiento (1500 Vdc > 85 V de bus con margen amplio), precio más bajo, SIP-4 compatible con protoboard, y amplia disponibilidad en AliExpress/LCSC. Solo añade un capacitor de 10 µF + 100 nF en la salida para filtrar el ripple antes del pin VS del INA228.[^3_1][^3_12]

Si necesitas salida **regulada** (más estable para el ADC de 20-bit del INA228), escala al **`MEF1S0303SC` de Murata**.[^3_9]
<span style="display:none">[^3_13][^3_14][^3_15][^3_16][^3_17][^3_18][^3_19][^3_20][^3_21][^3_22][^3_23][^3_24][^3_25][^3_26][^3_27][^3_28][^3_29][^3_30][^3_31]</span>

<div align="center">⁂</div>

[^3_1]: https://www.electronicscomp.com/b0303s-1wr2-mornsun-3.3v-to-3.3v-dc-dc-converter-1w-power-supply-module

[^3_2]: https://www.micros.com.pl/en/product/dc-b0303s-1wr2,77004.html

[^3_3]: https://www.eevblog.com/forum/manufacture/mornsun-on-the-naughty-step/

[^3_4]: https://www.mornsun-power.com/public/uploads/pdf/B_D-1WR2.pdf

[^3_5]: https://www.tme.com/us/en-us/details/ro-3.33.3s/dc-dc-converters/recom/

[^3_6]: https://au.element14.com/recom-power/ro-3-33-3s/dc-dc-conv-1w-3-3v-0-303a-sip/dp/2440427

[^3_7]: https://uk.farnell.com/murata-power-solutions/mee1s0303sc/converter-dc-dc-3-3v-1w/dp/2147662

[^3_8]: https://www.mouser.mx/new/murata/Murata-Power-MEE1/

[^3_9]: https://www.murata.com/products/productdata/8807029735454/kdc-mef1.pdf

[^3_10]: https://il.farnell.com/mean-well/mds01m-03n/dc-dc-converter-3-3v-0-303a/dp/4673344

[^3_11]: https://www.traceparts.com/en/product/flex-power-modules-pucb-series?CatalogPath=FLEX_1066218929%3AFLEX.010\&Product=90-25062024-031624

[^3_12]: ina228.pdf

[^3_13]: https://www.mouser.com/c/power/dc-dc-converters/?input+voltage%2C+nominal=3.3+V

[^3_14]: https://www.ti.com/lit/gpn/ptv03020w

[^3_15]: https://www.yuandean.com/en/product/Economical-DC-DC-Converters_13DSC-2W-Series.html

[^3_16]: https://makerselectronics.com/product/b0303s-1w-isolated-dc-dc-converter/

[^3_17]: https://evelta.com/ls03-13b03r3-3-3v-ac-dc-converter-module-sip/

[^3_18]: https://conexatech.com/product/mek1s-0303-3-3vdc-1w-unregulated-sip7-3kv-isolated-dc-dc-converter/

[^3_19]: https://www.electronicscomp.com/k78l03-1000r3-mornsun-3.3v-output-dc-dc-converter-1w-high-efficiency-switching-regulator-module-sip-package

[^3_20]: https://www.scribd.com/document/979973079/B-LS-1WR3-12-5-dc-converter

[^3_21]: https://www.mornsun-power.com/html/products/37/smd-regulated-output--0.75-1w.html

[^3_22]: https://assets.wolfspeed.com/uploads/2024/01/Wolfspeed_PRD-06981_CRD-06600DD065N_6.6kW_High_Frequency_LLC_DC-DC_Converter_User_Guide.pdf

[^3_23]: https://www.jameco.com/z/MDS01L-03N-MEAN-WELL-DC-DC-Medical-Grade-Unregulated-Converter-1W-3-3V-31-303mA-5Vin-SIP-7_2686039.html

[^3_24]: https://www.directindustry.com/industrial-manufacturer/regulated-dc-dc-converter-205408.html

[^3_25]: https://imrad.com.ua/userdata/modules/productFiles/file_apbrBuB.PDF

[^3_26]: https://www.mantech.co.za/datasheets/products/B_S-1WR2.pdf

[^3_27]: https://ormix.lv/en/catalog/showpdf/name/aebe3b3af1582f02dc109847243cd7f6.pdf/

[^3_28]: https://il.rsdelivers.com/product/recom/ro-0533s/recom-ro-dc-dc-converter-33v-dc/300ma-output-45-55-v-dc-input-1w-through-hole-85c/1669016

[^3_29]: http://193.36.146.242/mornsun.pdf

[^3_30]: https://za.rs-online.com/web/b/recom/?pn=41

[^3_31]: https://www.veswin.com/product-B0303S-1WR2.html


---

# Ahora recomiendame un buen regulador lineal de 12v para alimentar los dos reles de 360mW y los mosfet tipo N que estoy usando

Con el contexto del proyecto claro, aquí hay un dato crítico antes de recomendar: **la fuente del 12 V importa tanto como el regulador mismo**.

***

## ⚠️ Problema Previo: ¿De dónde viene el 12 V?

El diseño actual deriva los 12 V del panel mediante un divisor resistivo + Zener. Esto tiene dos problemas graves:[^4_1]

1. **Durante el barrido IV**, el voltaje del panel cae de Voc (~36 V) hasta ~0 V en el punto de cortocircuito — el rail de 12 V colapsará con él, desenergizando los relés en medio de la medición
2. Si se usa con paneles de mayor Voc (hasta 85 V), los LM7812 y similares **se destruyen** (Vin máx = 35 V)[^4_2]

La solución correcta es alimentar el rail de 12 V desde el **lado de control (batería/LiPo)**, no desde el panel — exactamente igual al criterio de la fuente aislada del INA228.

***

## Arquitectura Recomendada: Cascada Buck + Linear

```
LiPo (3.7–4.2V) → Boost 5V (XIAO interno) → LMR16006 buck 15V → LM7812 → 12V
                                               (ya está en el proyecto)
```

O si hay una entrada de 12–24 V externa disponible (adaptador de banco):

```
15–24V entrada → LM7812 → 12V limpio para relés y gate drive
```


***

## Reguladores Lineales de 12V Recomendados

| Part Number | Vin máx | Iout máx | Dropout | Paquete | Protecciones | Disponibilidad |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| **L7812CV** (ST) | 35 V | 1.5 A | ~2 V | TO-220 | Térmica, CC, SOA [^4_3] | ⭐⭐⭐⭐ Alta / Cali |
| **LM7812CT** (TI/Fairchild) | 35 V | 1.5 A | ~2 V | TO-220 | Térmica, CC [^4_2] | ⭐⭐⭐⭐ Alta |
| **LM317T** (ajustable → 12V) | 40 V | 1.5 A | ~2.5 V | TO-220 | Térmica, CC | ⭐⭐⭐⭐ Alta |
| **78M12** | 35 V | 0.5 A | ~2 V | TO-220 / SOT-89 | Térmica | ⭐⭐⭐ Media |
| **LM2596-12** (buck, no lineal) | 40 V | 3 A | — | TO-263 | Mejor eficiencia | ⭐⭐⭐ Media |


***

## Cálculo de Disipación Térmica

Carga total real del rail de 12 V:

- 2 relés GEO 3F-12: 2 × 30 mA = **60 mA**[^4_4]
- Gate drive IRF630N + margen: ~15 mA[^4_5]
- **Total: ~75 mA**

Con el esquema **LMR16006 → 15 V → LM7812 → 12 V**:

$$
P_{disipada} = (15\,V - 12\,V) \times 0.075\,A = \mathbf{225\,mW}
$$

Sin heatsink en TO-220, a temperatura ambiente. Perfecto.

Con entrada directa desde panel a 36 V (**no recomendado**):

$$
P_{disipada} = (36\,V - 12\,V) \times 0.075\,A = \mathbf{1.8\,W}
$$

Requiere heatsink pequeño, y el LM7812 está al límite de su Vin máx (35 V vs. 36 V Voc).[^4_2]

***

## Recomendación Final

**Usa el `L7812CV` o `LM7812CT` en TO-220**, alimentado desde una salida de 15 V generada por el **LMR16006** (que ya está en tu proyecto). Esta cascada:[^4_6][^4_1]

- Mantiene el 12 V estable durante **todo el barrido IV**, incluso a Isc=0 V de panel
- Disipa solo ~225 mW en el lineal — sin heatsink necesario
- Aprovecha el LMR16006 que ya tienes documentado (4–60 V entrada, hasta 600 mA)
- Cuesta menos de \$0.50 USD por unidad en cualquier distribuidor local

Si quieres mayor ajustabilidad para pruebas, usa un **LM317T** con dos resistencias para fijar exactamente 12.0 V, con la misma topología de entrada.
<span style="display:none">[^4_10][^4_11][^4_12][^4_13][^4_14][^4_15][^4_16][^4_17][^4_18][^4_19][^4_20][^4_21][^4_22][^4_23][^4_24][^4_7][^4_8][^4_9]</span>

<div align="center">⁂</div>

[^4_1]: Trazador-de-curvas-I-V-capacitivo-con-XIAO-ESP32-C3-e-INA228-Documento-tecnico-integral.md

[^4_2]: https://www.tme.com/Document/e486619d03b7be8a0c6fb433341b0420/lm7812.pdf

[^4_3]: https://yorobotics.co/producto/regulador-voltaje-tension-lineal-l7812cv-to-220-l7812-lm7812/

[^4_4]: C771743.pdf

[^4_5]: C520651.pdf

[^4_6]: lmr16006.pdf

[^4_7]: https://www.youtube.com/watch?v=DuRBhVAZhbs

[^4_8]: https://www.youtube.com/watch?v=7O3Ntsondss

[^4_9]: https://www.youtube.com/watch?v=ZnkZ6mQ4XLk

[^4_10]: https://www.youtube.com/watch?v=bXZWeubICvA

[^4_11]: https://www.youtube.com/watch?v=D-ScEn57eHc

[^4_12]: https://tiendaqbit.com/products/copia-de-regulador-lineal-de-voltaje-lm7812-to-220-9v-dc

[^4_13]: https://es.aliexpress.com/item/32841894331.html

[^4_14]: https://www.retroamplis.com/LM7812

[^4_15]: https://www.microchip.com/en-us/products/power-management/voltage-current-power-conversion/dc-dc-linear-regulator-ldos/hv-linear-regulators

[^4_16]: https://leantec.es/tienda/regulador-tension-l7812cv-lm7812-7812-12v-15a-voltage-regulator-to-220/

[^4_17]: https://www.richtek.com/m/Products/Linear Regulator/Single Output Linear Regulator/RT9074?sc_lang=en

[^4_18]: https://www.newark.com/c/semiconductors-ics/power-management-ics-pmic/voltage-regulators/ldo-voltage-regulators?input-voltage-max=30v

[^4_19]: https://www.mouser.com/c/semiconductors/integrated-circuits-ics/power-management-ics/voltage-regulators-voltage-controllers/linear-voltage-regulators/?output+voltage=12+V

[^4_20]: https://www.infineon.com/products/power/power-supply-ics/linear-voltage-regulators/high-performance-voltage-regulators

[^4_21]: https://uk.rs-online.com/web/c/semiconductors/power-management-ics/voltage-regulators/?if=linear-voltage-regulators

[^4_22]: https://www.mouser.ec/c/n/semiconductors/power-management-ics/voltage-regulators-voltage-controllers/linear-voltage-regulators/?output+voltage=-+12+V\&package+%2F+case=TO-220-3\&polarity=Negative

[^4_23]: https://www.alibaba.com/showroom/voltage-regulator-smd.html

[^4_24]: https://www.sunrom.com/c/power-regulator


---

# Necesito cambiar mi regulador buck lmr16006 por uno que me aguante hasta al menos 100v y que me saque ya sea 12v o superior

Con los datos de los tres candidatos más relevantes confirmados, aquí está el análisis completo:

***

## Reemplazos del LMR16006 para ≥100 V de entrada

El LMR16006 tiene un límite absoluto de 60 V, insuficiente para un sistema con paneles de hasta 85 V (más transitorios). Los tres candidatos reales para ≥100 V son:[^5_1]

***

## Comparativa de Candidatos

| Parámetro | **LM5164** (TI) | **MP9486** (MPS) | **LTC3895** (ADI) |
| :-- | :-- | :-- | :-- |
| Vin máximo | **100 V** [^5_2] | **95 V** (100 V pico) [^5_3] | **140 V** (150 V abs) [^5_4] |
| Iout máximo | 1 A [^5_5] | 1 A [^5_6] | Depende del MOSFET externo [^5_4] |
| Vout ajustable | Sí (con resistores) | Sí | Sí (0.8–60 V) [^5_4] |
| MOSFETs integrados | ✅ Sí (síncrónico) | ✅ Sí | ❌ No — controlador externo |
| Paquete | **SOIC-8** (1.27 mm pitch) [^5_7] | SOT23-8 / SOIC-8 [^5_8] | TSSOP-38 [^5_4] |
| Complejidad de diseño | Baja | Baja | **Alta** (requiere MOSFETs N-ch externos, bootstrap, etc.) |
| Disponibilidad / costo | Media (~\$3–5 USD) | Media (~\$3–4 USD) | Alta pero cara (~\$8–15 USD) |
| Frecuencia switching | 200 kHz – 2.2 MHz [^5_2] | 100–400 kHz [^5_6] | Hasta 850 kHz [^5_4] |
| Quiescent current | Ultra-bajo (Iq ~6 µA) [^5_5] | Bajo | 40 µA [^5_4] |


***

## Análisis por Opción

### 🥇 LM5164 — Recomendado principal

Es el sucesor espiritual del LMR16006 para alta tensión: misma filosofía de diseño sencillo de TI (SIMPLE SWITCHER), COT sin compensación externa, soft-start integrado de 3 ms, UVLO, protección térmica y de cortocircuito. La salida de 12 V se fija con dos resistores (divisor en el pin FB). Paquete SOIC-8 soldable a mano.[^5_2][^5_5]

**Limitación real:** Su Vin máximo operativo es 100 V — para tu bus de 85 V tienes **15 V de margen**, pero debes usar capacitor de entrada rated a ≥100 V (125 V recomendado) para sobrevivir transitorios.[^5_9]

### 🥈 MP9486 — Alternativa viable

Muy similar al LM5164 pero de Monolithic Power Systems. Soporta 4.5–95 V continuo con picos de hasta 100 V. SOIC-8 o SOT23-8, también con MOSFETs integrados y diseño minimalista. Buen candidato si el LM5164 no está disponible localmente.[^5_3][^5_8]

### 🥉 LTC3895 — Solo para versión final de PCB

Es un controlador (sin MOSFETs), requiere dos MOSFETs N-ch externos de alta tensión, gate driver bootstrap, y más componentes pasivos. Soporta hasta 140 V, útil si en el futuro escala a paneles de 120 V, pero **demasiado complejo para prototipado**. No recomendado para tu etapa actual.[^5_4]

***

## Diseño Concreto con LM5164 → 12 V

Los resistores de feedback para Vout = 12 V se calculan con la tensión de referencia interna del LM5164 (Vref = 1 V típico):

$$
R_{TOP} = R_{BOT} \times \left(\frac{V_{OUT}}{V_{REF}} - 1\right) = R_{BOT} \times 11
$$

Usando R_BOT = 100 kΩ → **R_TOP = 1.1 MΩ** (o 1 MΩ + 100 kΩ en serie).

**BOM mínima para LM5164 a 12 V / 1 A:**


| Componente | Valor / Part | Función |
| :-- | :-- | :-- |
| U1 | `LM5164DSGR` (SOIC-8) | Buck 100V/1A |
| L1 | 68 µH, ≥1.5 A, rated >100V | Inductor de potencia |
| Cin | 10 µF / **125 V** cerámico X7R | Filtro entrada — ⚠️ voltaje crítico |
| Cout | 22–47 µF / 25 V cerámico X7R | Filtro salida 12 V |
| R_TOP | 1.1 MΩ | Divisor FB |
| R_BOT | 100 kΩ | Divisor FB |
| C_boot | 100 nF / 10 V | Bootstrap (si requerido) |

> **Nota de seguridad:** El capacitor de entrada **debe ser rated a ≥125 V** — no 100 V — para sobrevivir transitorios del panel solar. En cerámico esta tensión es costosa/difícil; considera usar un electrolítico de 100–105 µF / 160 V en paralelo con 100 nF cerámico.[^5_9]
<span style="display:none">[^5_10][^5_11][^5_12][^5_13][^5_14][^5_15][^5_16][^5_17][^5_18][^5_19][^5_20][^5_21][^5_22][^5_23][^5_24][^5_25][^5_26][^5_27][^5_28][^5_29][^5_30][^5_31][^5_32][^5_33][^5_34][^5_35][^5_36][^5_37][^5_38]</span>

<div align="center">⁂</div>

[^5_1]: lmr16006.pdf

[^5_2]: https://www.ti.com/lit/ds/symlink/lm5164.pdf

[^5_3]: https://www.scribd.com/document/730057963/EV9486-N-00A

[^5_4]: https://www.analog.com/en/products/ltc3895.html

[^5_5]: https://components101.com/news/lm5164-100v-1a-dc-dc-buck-converter

[^5_6]: https://www.monolithicpower.com/en/documentview/productdocument/index/version/2/document_type/Datasheet/lang/en/sku/MP9486/

[^5_7]: https://www.mouser.com/new/texas-instruments/ti-lm5164-q1-converters/

[^5_8]: https://components101.com/ics/mp9486-step-down-converter-basics-working-pinout-circuit-datasheet

[^5_9]: https://www.youtube.com/watch?v=4VtLREd1TWo

[^5_10]: https://www.youtube.com/watch?v=-2_IRf6oDgw

[^5_11]: https://www.youtube.com/watch?v=IfPAvD2_Fds

[^5_12]: https://www.youtube.com/watch?v=IpoI6ERn5zM

[^5_13]: https://www.youtube.com/watch?v=Hewly1foD64

[^5_14]: https://www.youtube.com/watch?v=D-ScEn57eHc

[^5_15]: https://www.youtube.com/watch?v=UyuorNB8xBg

[^5_16]: https://www.youtube.com/watch?v=JXokGwGViLI

[^5_17]: https://www.youtube.com/watch?v=m8rK9gU30v4

[^5_18]: https://www.youtube.com/watch?v=izUDxwgpzt8

[^5_19]: https://www.youtube.com/watch?v=V03WGVNPThQ

[^5_20]: https://www.st.com/en/power-management/buck-regulators.html

[^5_21]: https://www.mouser.com/c/semiconductors/power-management-ics/voltage-regulators-voltage-controllers/switching-voltage-regulators/?output+voltage=12+V

[^5_22]: https://www.monolithicpower.com/en/mp9486.html

[^5_23]: https://www.radiolocman.com/datasheet/data.html?di=508229\&%2FLMR33630

[^5_24]: https://www.diodes.com/assets/product-showcases/High-Voltage-Buck-Converter-Diodes-AL17050-NPA-072018.pdf

[^5_25]: https://www.reddit.com/r/ECE/comments/1k9zw8v/100v_to_12v1a_dc_to_dc_buck_converter_circuit/

[^5_26]: https://www.ti.com/product/LMR36015

[^5_27]: https://www.analog.com/media/en/technical-documentation/data-sheets/3895fa.pdf

[^5_28]: https://www.aliexpress.com/item/1005003682304107.html

[^5_29]: https://www.ti.com/product/LMR33630

[^5_30]: https://www.alibaba.com/showroom/dc-dc-converter-price.html

[^5_31]: https://www.micros.com.pl/en/integrated-circuits/voltage-regulators/switching-regulators/

[^5_32]: https://www.ti.com/lit/ds/symlink/lmr36015.pdf

[^5_33]: https://datasheet4u.com/datasheets/etcTI/LM5164-Q1/1406409

[^5_34]: https://www.electronics-lab.com/lm5164-6v-100v-input-1-synchronous-buck-dc-dc-converter-ultra-low/

[^5_35]: https://www.radiolocman.com/datasheet/data.html?di=378913\&%2FLTC3895

[^5_36]: https://datasheet4u.com/datasheets/MPS/MP9486/1524075

[^5_37]: https://www.rlocman.es/datasheet/pdf.html?di=150551

[^5_38]: https://www.analog.com/media/en/technical-documentation/user-guides/dc2117afa.pdf

