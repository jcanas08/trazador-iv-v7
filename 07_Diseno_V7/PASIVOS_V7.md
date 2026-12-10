# Pasivos de la V7 — lista para que lo confirmado funcione

**Fecha:** 2026-11-09 · **Base:** datasheets AMC3301, AMC1311B, ADS131M04, ESP32-S3, FRTC1337S,
CA-IS3211, B0303S y B1212S. **Alcance:** pasivos de los bloques ya confirmados (sensores, reloj,
MCU) más los del ADC, shunt y conmutación, que son parte de la misma cadena.

**Regla:** los valores son los que exige el datasheet o el cálculo; los genéricos (100 nF, 1 µF,
10 kΩ) se compran como *Basic* de JLCPCB al congelar el BOM. Los críticos son los de **0,1 % /
25 ppm**, los **C0G** de los filtros y los de **tensión** del divisor y del banco.

## 1. Resumen por bloque

| Bloque | R | C | Otros | Total |
|---|---:|---:|---:|---:|
| AMC3301 (corriente) | 3 | 10 | — | 13 |
| AMC1311B (tensión) + B0303S | 3 | 13 | — | 16 |
| Oscilador 8,192 MHz | 2 | 2 | — | 4 |
| ADS131M04 (ADC) | 14 | 9 | — | 23 |
| ESP32-S3FH4R2 | 10 | 15 | 1 cristal 40 MHz + RF | 26 |
| RTC FRTC1337S | 2 | 4 | 1 cristal 32,768 kHz | 7 |
| TFT HS24S010B | 2 | 2 | 1 MOSFET de backlight | 5 |
| Drivers CA-IS3211 + B1212S | 6 | 8 | 2 Schottky | 16 |
| **Total** | **42** | **63** | **~6** | **~111** |

## 2. AMC3301 — sensor de corriente

| Designador | Valor | Encapsulado | Qty | Para qué |
|---|---|---|---:|---|
| R_FI1, R_FI2 | 10 Ω, 1 % | 0603 | 2 | Filtro de entrada diferencial (datasheet) |
| C_FI | 10 nF, 50 V, C0G | 0603 | 1 | Filtro diferencial INP/INN |
| C_VDD1 | 1 nF, 50 V, C0G | 0402 | 1 | Desacople cercano de VDD |
| C_VDD2 | 1 µF, 10 V, X7R | 0603 | 1 | Desacople de VDD |
| C_DCI | 100 nF, 50 V, X7R | 0402 | 1 | DCDC_IN a DCDC_GND |
| C_DCO1 | 1 µF, 10 V, X7R | 0603 | 1 | DCDC_OUT a DCDC_HGND |
| C_DCO2 | 1 nF, 50 V, C0G | 0402 | 1 | DCDC_OUT cercano |
| C_HLI | 100 nF, 50 V, X7R | 0402 | 1 | HLDO_IN |
| C_HLO1 | 1 nF, 50 V, C0G | 0402 | 1 | HLDO_OUT cercano |
| C_HLO2 | 100 nF, 50 V, X7R | 0402 | 1 | HLDO_OUT |
| R_DIAG | 47 kΩ, 1 % | 0402 | 1 | Pull-up del DIAG (open-drain) |

**Conexión crítica:** `HGND` se toma del terminal del shunt del lado `INN`, con traza separada;
`DCDC_HGND` se une a `HGND` solo en los pines del AMC3301. Los 10 Ω van en serie con cada entrada,
fuera del shunt; el shunt se conecta en Kelvin.

## 3. AMC1311B — sensor de tensión

| Designador | Valor | Encapsulado | Qty | Para qué |
|---|---|---|---:|---|
| R_DIV1 | **1 MΩ, 0,1 %, 25 ppm** | 2512 | 1 | Divisor 55:1, rama superior |
| R_DIV2 | **18,2 kΩ, 0,1 %, 25 ppm** | 0603 | 1 | Divisor 55:1, rama inferior |
| C_DIV | 1 nF, 200 V, C0G | 0603 | 1 | Filtro del divisor; 1,79 V a 100 V |
| R_VI | 100 Ω, 1 % | 0402 | 1 | Serie a `VIN` (protección/ruido) |
| C_VI | 100 pF, 50 V, C0G | 0402 | 1 | Filtro a `GND1` |
| C_V1A | 100 nF, 50 V, X7R | 0402 | 1 | Desacople VDD1 |
| C_V1B | 1 µF, 10 V, X7R | 0603 | 1 | Desacople VDD1 |
| C_V2A | 100 nF, 50 V, X7R | 0402 | 1 | Desacople VDD2 |
| C_V2B | 1 µF, 10 V, X7R | 0603 | 1 | Desacople VDD2 |
| R_SHTDN | 0 Ω (puente a GND1) | 0402 | 1 | `SHTDN` a GND1: el equipo queda habilitado |

**B0303S (PS2):**

| Designador | Valor | Encapsulado | Qty | Para qué |
|---|---|---|---:|---|
| C_B3IN1 | 10 µF, 16 V, X5R | 0805 | 1 | Entrada del módulo |
| C_B3IN2 | 100 nF, 50 V, X7R | 0402 | 1 | Entrada del módulo |
| C_B3OUT1 | 10 µF, 16 V, X5R | 0805 | 1 | Salida del módulo |
| C_B3OUT2 | 100 nF, 50 V, X7R | 0402 | 1 | Salida del módulo |

**Conexión crítica:** el divisor va entre panel+ y `GND1` (panel−); el punto medio a `VIN`. El
divisor consume ≈100 µA y disipa ≈10 mW a 100 V. El B0303S alimenta solo `VDD1`; `VDD2` va a 3,3 V
del lado de control. La barrera del B0303S es 1,5 kV; la del AMC1311B es 5 kVrms.

## 4. Oscilador 8,192 MHz (CLK)

| Designador | Valor | Encapsulado | Qty | Para qué |
|---|---|---|---:|---|
| C_OSC1 | 100 nF, 50 V, X7R | 0402 | 1 | Desacople del oscilador |
| C_OSC2 | 1 µF, 10 V, X7R | 0603 | 1 | Desacople del oscilador |
| R_OE | 10 kΩ, 1 % | 0402 | 1 | OE a VDD (habilita la salida) |
| R_CLK | 33 Ω, 1 % | 0402 | 1 | Serie hacia `CLKIN` del ADC |

**Conexión:** salida del oscilador → 33 Ω → `CLKIN`; el ADC no arranca sin este reloj. El
oscilador es de 3,3 V y su salida es CMOS de 3,3 V, compatible con `CLKIN`.

## 5. ADS131M04 — ADC

| Designador | Valor | Encapsulado | Qty | Para qué |
|---|---|---|---:|---|
| C_AVDD1 | 1 µF, 10 V, X7R | 0603 | 1 | AVDD a AGND |
| C_AVDD2 | 100 nF, 50 V, X7R | 0402 | 1 | AVDD cercano |
| C_DVDD1 | 1 µF, 10 V, X7R | 0603 | 1 | DVDD a DGND |
| C_DVDD2 | 100 nF, 50 V, X7R | 0402 | 1 | DVDD cercano |
| C_CAP | 220 nF, 16 V, X7R | 0402 | 1 | `CAP` a DGND (LDO interno) |
| R_AIN0P/N, R_AIN1P/N, R_AIN2P/N, R_AIN3P/N | 1 kΩ, 1 % | 0402 | 8 | Filtro antialias por canal |
| C_AIN0…C_AIN3 | 10 nF, 50 V, C0G | 0402 | 4 | Filtro diferencial por canal |
| R_SYNC | 10 kΩ, 1 % | 0402 | 1 | Pull-up de `SYNC/RESET` |
| R_SPI1…R_SPI5 | 22 Ω, 1 % | 0402 | 5 | Serie en SCLK/DIN/DOUT/CS/DRDY |

**Conexión crítica:** los cuatro canales usan el filtro **1 kΩ + 10 nF** que recomienda TI
(Figura 9-1); la entrada es diferencial y el `CAP` necesita 220 nF. La ganancia es **1** en todos
los canales: con ganancia 2 el fondo de escala baja a ±0,6 V y el canal de corriente se saturaría
a ~36 A. El reloj de 8,192 MHz va por `CLKIN`; el SPI va directo al ESP32-S3, sin aislador.

## 6. ESP32-S3FH4R2 — MCU

| Designador | Valor | Encapsulado | Qty | Para qué |
|---|---|---|---:|---|
| C_VDD3V3_1…8 | 100 nF, 50 V, X7R | 0402 | 8 | Desacople por pin de alimentación |
| C_VDD3V3_9…11 | 1 µF, 10 V, X7R | 0603 | 3 | Desacople por rail |
| C_VDD3V3_12 | 10 µF, 10 V, X5R | 0805 | 1 | Bulk de 3,3 V |
| C_VDD_SPI | 1 µF, 10 V, X7R | 0603 | 1 | VDD_SPI |
| Y1 | 40 MHz, ±10 ppm, 10 pF | 3225 | 1 | Cristal del MCU |
| C_Y1, C_Y2 | 18 pF, 50 V, C0G | 0402 | 2 | Carga del cristal (ajustar al cristal) |
| R_EN | 10 kΩ, 1 % | 0402 | 1 | Pull-up de EN |
| C_EN | 1 µF, 10 V, X7R | 0603 | 1 | Retardo de EN |
| R_IO0 | 10 kΩ, 1 % | 0402 | 1 | Pull-up de GPIO0 (boot) |
| R_IO45, R_IO46 | 10 kΩ, 1 % | 0402 | 2 | Strapping de GPIO45/46 (revisar boot) |
| L_RF | 2,4 nH (valor de arranque) | 0402 | 1 | Red π de adaptación 2,4 GHz |
| C_RF1, C_RF2 | 1,2 pF / 1,8 pF (arranque) | 0402 | 2 | Red π de adaptación |

**Conexión crítica:** el ESP32-S3FH4R2 es el **chip desnudo**. La red π y la antena se ajustan con
VNA sobre la PCB real; los valores de la tabla son de arranque, no definitivos. Sin el cristal de
40 MHz y su red de carga, el chip no arranca. La fuente de 3,3 V debe dar ≥500 mA (D-013).

## 7. RTC FRTC1337S

| Designador | Valor | Encapsulado | Qty | Para qué |
|---|---|---|---:|---|
| Y_RTC | 32,768 kHz, 12,5 pF, ±20 ppm | 3215 | 1 | Cristal del RTC |
| C_RTC1, C_RTC2 | 18 pF, 50 V, C0G | 0402 | 2 | Carga del cristal (ajustar) |
| R_SDA, R_SCL | 4,7 kΩ, 1 % | 0402 | 2 | Pull-ups I²C a 3,3 V |
| C_RTC_VDD1 | 100 nF, 50 V, X7R | 0402 | 1 | Desacople del RTC |
| C_RTC_VDD2 | 1 µF, 10 V, X7R | 0603 | 1 | Desacople del RTC |

**Pendiente:** la batería/supercondensador de respaldo del RTC entra en D-013 (alimentación). Sin
respaldo, el RTC pierde la hora al apagar; se sincroniza al inicio de cada sesión.

## 8. TFT HS24S010B

| Designador | Valor | Encapsulado | Qty | Para qué |
|---|---|---|---:|---|
| C_TFT1 | 100 nF, 50 V, X7R | 0402 | 1 | Desacople del TFT |
| C_TFT2 | 1 µF, 10 V, X7R | 0603 | 1 | Desacople del TFT |
| R_BL | 10 Ω, 1 % (verificar con el módulo) | 0603 | 1 | Serie del backlight |
| Q_BL | 2N7002 (SOT-23) | SOT-23 | 1 | PWM del backlight (opcional) |
| R_BL_G | 10 kΩ, 1 % | 0402 | 1 | Pull-down de la compuerta de Q_BL |

**Nota:** el valor de `R_BL` depende de la corriente del backlight del módulo; se calcula con
`R = (3,3 − Vf) / If`. Si el módulo ya trae la resistencia, se omite. El TFT tiene stock 12 en JLC
y 0 en LCSC: es el componente más crítico del lote.

## 9. Drivers CA-IS3211 y B1212S

| Designador | Valor | Encapsulado | Qty | Para qué |
|---|---|---|---:|---|
| R_LED1, R_LED2 | 220 Ω, 1 % | 0402 | 2 | Serie del LED de entrada |
| R_GS1, R_GS2 | 10 kΩ, 1 % | 0402 | 2 | Pull-down de compuerta a surtidor |
| R_G1, R_G2 | 10 Ω, 1 % | 0603 | 2 | Serie de compuerta (encendido) |
| D_G1, D_G2 | BAT54 (Schottky) | SOD-323 | 2 | Apagado rápido en paralelo con R_G |
| C_VCC1, C_VCC2 | 100 nF, 50 V, X7R | 0402 | 2 | Desacople del driver |
| C_VCC3, C_VCC4 | 10 µF, 25 V, X5R | 0805 | 2 | Bulk del driver |
| C_B12IN1, C_B12IN2 | 10 µF, 25 V, X5R | 0805 | 2 | Entrada del B1212S |
| C_B12IN3, C_B12IN4 | 100 nF, 50 V, X7R | 0402 | 2 | Entrada del B1212S |
| C_B12OUT1, C_B12OUT2 | 10 µF, 25 V, X5R | 0805 | 2 | Salida del B1212S |
| C_B12OUT3, C_B12OUT4 | 100 nF, 50 V, X7R | 0402 | 2 | Salida del B1212S |

**Conexión crítica:** el driver de Q1 se referencia al **surtidor común flotante** de Q1a/Q1b; el
de Q2, a **PGND**. Por eso son dos CA-IS3211 y dos B1212S, no uno compartido. El diodo Schottky va
en paralelo con R_G, con el ánodo en la compuerta y el cátodo en el surtidor, para apagar rápido.

## 10. Lo que falta para cerrar el BOM

- **D-013:** fusible, TVS, RD, bleed, batería del RTC, buck de 3,3 V, fuel gauge y barrera de 1,5
  vs 3 kV. Los pasivos de esa parte no están en esta lista.
- **Red π del ESP32-S3:** los valores definitivos dependen de la PCB y la antena; se ajustan con VNA.
- **Divisor y shunt:** los resistores de 0,1 % / 25 ppm y el shunt **HoSRX3920-5W-2mR-0.5 %**
  (2 mΩ, 5 W, ±0,5 %) son los dos puntos de exactitud; se calibran con patrón.
- **TFT:** el stock de JLC (12) limita el lote a ~5 placas; el backlight se verifica con el módulo.
