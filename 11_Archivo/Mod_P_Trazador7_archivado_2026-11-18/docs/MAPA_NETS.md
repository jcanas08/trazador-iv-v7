# Mapa de nets — Mod_P_Trazador7

**Fuente de verdad:** este documento y `kicad/Mod_P_Trazador7.kicad_sch`. Cada fila se contrastó
contra el datasheet correspondiente (pinout verificado, no supuesto).

## 1. AMC3301DWER — sensor de corriente (SOIC-16W, C2869778)

| Pin | Nombre | Net en la placa | Nota |
|---:|---|---|---|
| 1 | DCDC_OUT | `DCDC_OUT` | Unir con pin 3 (HLDO_IN) en la placa |
| 2 | DCDC_HGND | `HGND_I` | Referencia del DC/DC interno |
| 3 | HLDO_IN | `DCDC_OUT` | Alimentación del LDO alto |
| 4 | NC | — | Sin conectar |
| 5 | HLDO_OUT | `HLDO_OUT` | Solo 1 mA de carga externa |
| 6 | INP | `AMC_INP` | Tras 10 Ω desde `SHUNT_HI` |
| 7 | INN | `AMC_INN` | Tras 10 Ω desde `SHUNT_LO` |
| 8 | HGND | `HGND_I` | Unir a `DCDC_HGND` solo en este pin |
| 9 | GND | `GND` | Lado de control |
| 10 | OUTN | `I_OUTN` | Diferencial a `AIN1N` |
| 11 | OUTP | `I_OUTP` | Diferencial a `AIN1P` |
| 12 | VDD | `+3V3` | Lado de control |
| 13 | LDO_OUT | `LDO_OUT` | Test point; no cargar |
| 14 | DIAG | `DIAG_I` | Open-drain, pull-up 47 kΩ |
| 15 | DCDC_GND | `GND` | |
| 16 | DCDC_IN | `+3V3` | Alimentación del DC/DC |

**Conexión crítica:** el shunt se conecta en **Kelvin**. `HGND_I` se toma del terminal del shunt
del lado `INN` con traza propia; `DCDC_HGND` se une a `HGND_I` **solo** en los pines del chip.

## 2. AMC1311BDWVR — sensor de tensión (SOIC-8, C783598)

| Pin | Nombre | Net | Nota |
|---:|---|---|---|
| 1 | VDD1 | `+3V3_ISO` | 3,3 V aislados del B0303S |
| 2 | VIN | `VDIV_MID` | Punto medio del divisor 55:1 |
| 3 | SHTDN | `GND1_HV` | Activo alto; a GND1 = habilitado |
| 4 | GND1 | `GND1_HV` | Panel− / lado alto |
| 5 | GND2 | `GND` | Lado de control |
| 6 | VOUTN | `V_OUTN` | Diferencial a `AIN0N` |
| 7 | VOUTP | `V_OUTP` | Diferencial a `AIN0P` |
| 8 | VDD2 | `+3V3` | Lado de control |

**Divisor:** R1 = 1 MΩ 0,1 % 25 ppm (2512), R2 = 18,2 kΩ 0,1 % 25 ppm (0603).
Relación 55,95:1 → 1,79 V a 100 V, 1,97 V a 110 V (techo de la TVS).

## 3. ADS131M04IPWR — ADC 24 bits, 4 canales (TSSOP-20 PW, C2862562)

| Pin | Nombre | Net | Pin | Nombre | Net |
|---:|---|---|---:|---|---|
| 1 | AVDD | `+3V3` | 11 | SYNC/RESET | `ADC_SYNC` |
| 2 | AGND | `GND` | 12 | CS | `ADC_CS` |
| 3 | AIN0P | `AIN0P_F` | 13 | DRDY | `ADC_DRDY` |
| 4 | AIN0N | `AIN0N_F` | 14 | SCLK | `ADC_SCLK_F` |
| 5 | AIN1N | `AIN1N_F` | 15 | DOUT | `ADC_DOUT_F` |
| 6 | AIN1P | `AIN1P_F` | 16 | DIN | `ADC_DIN_F` |
| 7 | AIN2P | `G_G` | 17 | CLKIN | `CLK_8192` |
| 8 | AIN2N | `G_G` | 18 | CAP | `CAP_ADC` |
| 9 | AIN3N | `T_G` | 19 | DGND | `GND` |
| 10 | AIN3P | `T_G` | 20 | DVDD | `+3V3` |

**Filtro por canal (TI, Figura 9-1):** 1 kΩ en serie en cada entrada + 10 nF diferencial.
**Ganancia 1** en los cuatro canales (FSR ±1,2 V). El `CAP` lleva **220 nF** a DGND.
**CLKIN exige 8,192 MHz externo**: sin ese reloj el ADC no arranca.

Asignación de canales:

| Canal | Señal | Rango |
|---|---|---|
| AIN0 | Tensión del panel (AMC1311B) | ±1,0 V |
| AIN1 | Corriente del shunt (AMC3301) | 0,492 V a 30 A |
| AIN2 | Irradiancia (celda de referencia) | 0–1,2 V |
| AIN3 | Temperatura (NTC/PT1000) | 0–1,2 V |

## 4. ESP32-S3FH4R2 — MCU (QFN-56, C3013940)

| Pin | Señal | Net | Pin | Señal | Net |
|---:|---|---|---:|---|---|
| 1 | GPIO0 | `GPIO0` | 16 | EN | `EN_3V3` |
| 2 | GPIO1 | `MCU_GQ1` | 17 | GPIO45 | — |
| 3 | GPIO2 | `MCU_GQ2` | 18 | GPIO46 | — |
| 4 | GPIO3 | `ADC_SYNC` | 19 | TXD0 | `DBG_TX` |
| 5 | GPIO4 (ADC) | `G_G` | 20 | RXD0 | `DBG_RX` |
| 6 | GPIO5 (ADC) | `T_G` | 21 | VDD3V3 | `+3V3` |
| 7 | GPIO6 | `ADC_SCLK_F` | 22 | VSS | `GND` |
| 8 | GPIO7 | `ADC_DIN_F` | 23 | XTAL_P | `XTAL_P` |
| 9 | GPIO8 | `ADC_DOUT_F` | 24 | XTAL_N | `XTAL_N` |
| 10 | GPIO9 | `ADC_CS` | 25 | RF_IO | `RF_IO` |
| 11 | GPIO10 | `ADC_DRDY` | 26 | VDD_SPI | `+3V3` |
| 12 | GPIO11 | `TFT_SCK` | 27 | GND_RF | `GND` |
| 13 | GPIO12 | `TFT_MOSI` | 28 | GPIO21 | `I2C_SDA` |
| 14 | GPIO13 | `TFT_CS` | 29 | GPIO22 | `I2C_SCL` |
| 15 | GPIO14 | `TFT_DC` | | | |

> **Aviso:** la asignación GPIO es de arranque, no definitiva. GPIO45/46 y GPIO0 son pines de
> strapping: si se usan, revisar el nivel en el arranque. `RF_IO` necesita red π y antena;
> los valores de arranque (2,4 nH, 1,2 pF, 1,8 pF) se ajustan con VNA sobre la placa real.

## 5. Conmutación (D-009, con la errata de topología aplicada)

| Q | MPN | D | S | G | Función |
|---|---|---|---|---|---|
| Q1A | IRFP4568PBF | `BANCO-` | `SRC_COM` | `GATE_Q1` | corte bidireccional |
| Q1B | IRFP4568PBF | `SRC_COM` | `PGND` | `GATE_Q1` | back-to-back, surtidores comunes |
| Q2 | IRF540NPBF | `BANCO+` | `PGND` | `GATE_Q2` | rama de descarga (RD externa) |

**Errata D-009 aplicada:** Q1a/Q1b en el **panel+ / banco+** y Q2/RD en el **banco**, para que
al abrir Q1 el banco no quede flotante y la descarga llegue a 0,21 V (la topología original lo
dejaba en 64 V a 500 ms).

| Driver | VCC | VEE | Entrada | Salida |
|---|---|---|---|---|
| U6A (CA-IS3211VBJ) | `+12V_Q1` | `SRC_COM` | `MCU_GQ1` | `GATE_Q1` |
| U6B (CA-IS3211VBJ) | `+12V_Q2` | `PGND` | `MCU_GQ2` | `GATE_Q2` |

Cada driver lleva su propio **B1212S-1WR3** porque las referencias son distintas (Q1 flota en
el surtidor común; Q2 está en PGND). 10 Ω en serie con la compuerta + 10 kΩ a surtidor.

## 6. Alimentación

| Net | Origen | Consumo | Nota |
|---|---|---|---|
| `PANEL+` / `PANEL-` | Conector J_PANEL | hasta 30 A | Entrada del panel |
| `BANCO+` / `BANCO-` | 3× 2200 µF | 33 J a 100 V | TVS SMCJ110A fija el techo |
| `+12V_SYS` | Fuente externa (J_PWR) | — | Alimenta los dos B1212S |
| `+12V_Q1`, `+12V_Q2` | B1212S-1WR3 | 1 W | Aislados 1,5 kV |
| `+3V3` | Fuente externa (J_PWR) | ≥ 500 mA | ESP32-S3 + ADC + TFT |
| `+3V3_ISO` | B0303S-1WR3 | 6–8,4 mA | Solo lado alto del AMC1311B |
| `GND` | — | — | Plano en In1.Cu y B.Cu |
| `PGND` | — | — | Retorno de potencia; unir a GND en un punto |
| `HGND_I` | — | — | Referencia del shunt; **no** unir a GND |
| `GND1_HV` | — | — | Panel−; **no** unir a GND |

**Regla de planos:** `GND` continuo en `In1.Cu` y `B.Cu`. `PGND` y `GND1_HV` se rutean como
islas locales y se unen a `GND` en **un solo punto** cada uno (star ground), definido al rutear.

## 7. Nets de test (22 test points)

| TP | Net | TP | Net |
|---|---|---|---|
| TP01 | `DIAG_I` | TP12 | `SD_CMD` |
| TP02 | `EN_3V3` | TP13 | `SD_DAT0` |
| TP03 | `GPIO0` | TP14 | `SD_DAT1` |
| TP04 | `HLDO_OUT` | TP15 | `SD_DAT2` |
| TP05 | `LDO_OUT` | TP16 | `SD_DAT3` |
| TP06 | `PANEL-` | TP17 | `TFT_RST` |
| TP07 | `Q2D` | TP18 | `ADC_DIN_F` |
| TP08 | `RF_IO` | TP19 | `ADC_DOUT_F` |
| TP09 | `RTC_SQW` | TP20 | `ADC_SCLK_F` |
| TP10 | `SD_CD` | TP21 | `XTAL_N` |
| TP11 | `SD_CLK` | TP22 | `XTAL_P` |
