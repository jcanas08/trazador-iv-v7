# Mapa de nets P1 — placa única V7-A

**Versión:** 1.0 (2026-12-10) · **Fase:** P1a · **Base:** netlists `Mod_MED_V7` (109 redes) y hoja
de potencia `Trazador_V7.kicad_sch` (60 redes), fusionados y curados para la placa única.

**Regla:** este mapa es la **autoridad de nombres** para P1b. Un net que no esté aquí se agrega con
su justificación; no se crean dos nombres para el mismo cobre.

## 1. Convenciones

| Prefijo / sufijo | Significado | Ejemplo |
|---|---|---|
| `PANEL`, `BANCO`, `SRC`, `RD_` | Nodo de potencia HV | `PANEL+`, `BANCO+`, `SRC_COM` |
| `HGND_`, `GND1_` | Dominio aislado de alta | `HGND_I`, `GND1_HV` |
| `_ISO` | Rail aislado | `+3V3_ISO` |
| `I_`, `V_`, `V2_` | Canal de corriente, tensión de panel, tensión de banco | `I_OUTP`, `V2_FILT_N` |
| `_FILT_` | Lado ADC después del filtro | `I_FILT_P` |
| `ADC_`, `USB_`, `SD_`, `TFT_`, `RTC_` | Control digital | `ADC_DRDY` |
| `CMD_`, `SAFE`, `OV_`, `OCP_`, `REV_` | Lógica de seguridad | `CMD_Q1`, `SAFE5` |

**Alias prohibidos:** `PANEL−` y `BANCO−` son el mismo cobre que `PGND`; se usa `PGND` y se anota el
alias en el texto. `SHUNT_SNS_N` es `HGND_I`; se usa `HGND_I`.

## 2. Potencia HV y retorno

| Net | Origen | Destino | Conector/TP | Clase | Nota |
|---|---|---|---|---|---|
| `PANEL_IN+` | J_PANEL pin 1 | F1 pin 1 | J_PANEL, TP1 | HV_PWR | Entrada de panel |
| `PANEL+` | F1 pin 2 | D1, RS pad P1, opto, divisores, buck | TP1 | HV_PWR | Nodo protegido; 0–100 V |
| `SHUNT_PWR_N` | RS pad P2 | Q1A drenador | — | HV_PWR | 60 mV a 30 A; cobre 3 mm/pour |
| `SRC_COM` | Q1A/Q1B fuentes | R_GS1, PS1A pin 3, C_VCC1 | TP4 | HV_SW | Isla flotante; nodo conmutado |
| `BANCO+` | Q1B drenador | C1–C3+, D2, D_REV, RD, divisores | TP3 | HV_PWR | 33 J a 100 V |
| `RD_Q2` | RD pin 2 | Q2 drenador | — | HV_PWR | Descarga; fuera de placa |
| `PGND` | J_PANEL pin 2 | Q2 source, banco−, D1/D2, D_REV, bleed, buck | TP2 | PWR | Alias `PANEL−`/`BANCO−`; 30 A |
| `GND` | Buck salida | ADC, MCU, USB, oscilador, AMC salidas | TP | PWR | 0 V de control; unido a PGND en NT_PGND |
| `GND1_HV` | U16 B0303S pin 3 | AMC1311B pin 3/4, divisores | TP8 | ISO_V | 0 V aislado = PGND; no unir a GND |
| `HGND_I` | RS pad S− | AMC3301 INN, VDD1 decoupling | TP7 | ISO_HI | Flota a PANEL+; ranura 8 mm |

**D23/D24 (MBR30200CT, TO-220-3):** pin 1 = A1 y pin 3 = A2 van a `PGND`; pin 2 = K va a
`BANCO+`. El símbolo es `V7A:Trazador_D_DualCC`; no usar el `Trazador_D` de 2 pines. El datasheet
Diodes Inc. da 15 A por mitad y 30 A por empaque; con D23 y D24 (4 mitades) el clamp es de 60 A.

## 3. Sensado de corriente (B11)

| Net | Origen | Destino | Conector/TP | Clase | Nota |
|---|---|---|---|---|---|
| `SHUNT_SNS_P` | RS pad S+ | AMC3301 INP | TP9 | SENSE_HV | Kelvin; ≤15 mm; guard ring HGND_I |
| `AMC_INN` | RS pad S− | AMC3301 INN | TP7 | SENSE_HV | Unido a HGND_I en el pad |
| `VDD1_AMC` | AMC3301 VDD1 | C decoupling a HGND_I | — | ISO_HI | Salida del DC/DC integrado |
| `I_OUTP` | AMC3301 OUTP | INA132 pin 3, filtro ADC | TP9 | SENSE | 1,44 V ± 0,246 V a 30 A |
| `I_OUTN` | AMC3301 OUTN | INA132 pin 2, filtro ADC | TP10 | SENSE | Diferencial |
| `I_FILT_P` | R filtro | ADS131M04 AIN1P | TP16 | SENSE | 1 kΩ/10 nF |
| `I_FILT_N` | R filtro | ADS131M04 AIN1N | — | SENSE | Par de 0,3 mm, misma longitud |
| `VOUT_I` | INA132 salida | TLV3201 IN+, R_PD17 | — | SAFE | 0,554 V a 33,8 A |
| `THOCP` | R_THOCP/R_THB2 | TLV3201 IN− | — | SAFE | Umbral 33,8 A |
| `OCP_OK` | TLV3201 salida | AND de Q1 (U11) | — | SAFE | Alto si I < 33,8 A |

## 4. Sensado de tensión de panel

| Net | Origen | Destino | Conector/TP | Clase | Nota |
|---|---|---|---|---|---|
| `VDIV_P` | PANEL+ | R1 1 MΩ | — | SENSE_HV | 55,95:1; 0,1 %, 25 ppm |
| `VDIV_TAP` | R1/R2 | AMC1311B VIN | TP11 | SENSE_HV | 1,787 V a 100 V |
| `V_OUTP` | AMC1311B OUTP | atenuador 0,5/filtro | TP11 | SENSE | 2 V a 100 V antes del atenuador |
| `V_OUTN` | AMC1311B OUTN | atenuador 0,5/filtro | TP12 | SENSE | Diferencial |
| `V_FILT_P` | Filtro | ADS131M04 AIN0P | TP15 | SENSE | 0,894 V a 100 V |
| `V_FILT_N` | Filtro | ADS131M04 AIN0N | — | SENSE | Par de 0,3 mm |

## 5. Sensado de tensión de banco

| Net | Origen | Destino | Conector/TP | Clase | Nota |
|---|---|---|---|---|---|
| `VDIV_BCO` | BANCO+ | R_DIV3A 499k | — | SENSE_HV | Divisor de Vbanco |
| `VDIV_BCO_MID` | R_DIV3A/R_DIV3B | R_DIV3B | — | SENSE_HV | Punto medio |
| `V2_IN` | R_DIV4 18k2 | AMC1311B VIN2 | TP13 | SENSE_HV | 0–100 V → 0–2 V |
| `V2_OUTP` | AMC1311B OUTP | atenuador/filtro | TP13 | SENSE | Diferencial |
| `V2_OUTN` | AMC1311B OUTN | atenuador/filtro | TP14 | SENSE | Diferencial |
| `V2_FILT_P` | Filtro | ADS131M04 AIN3P | TP17 | SENSE | 0,894 V a 100 V |
| `V2_FILT_N` | Filtro | ADS131M04 AIN3N | — | SENSE | Par de 0,3 mm |
| `VOUT_VDIV` | INA132 salida | TLV3012B U9/U15 | — | SAFE | SAFE5 y OV_OK |
| `SAFE5` | TLV3012B U9 | AND de Q1 | — | SAFE | Vbanco <5 V |
| `OV_OK` | TLV3012B U15 | AND de Q1 | — | SAFE | Vbanco <100 V |
| `TH5` | R_TH5/R_TH1K | U9 IN− | — | SAFE | Umbral 5 V |
| `THOV` | R_THOV/R_THB1 | U15 IN− | — | SAFE | Umbral 100 V |
| `REF_1242` | U9 REF | R_TH5, R_THOCP | — | SAFE | 1,242 V |

## 6. ADC y reloj

| Net | Origen | Destino | Conector/TP | Clase | Nota |
|---|---|---|---|---|---|
| `AIN2P` | Divisor VDD/2 | ADS131M04 AIN2P | — | SENSE | Diagnóstico |
| `AIN2N` | GND | ADS131M04 AIN2N | — | SENSE | Referencia del diagnóstico |
| `CLK_RAW` | Oscilador 8,192 MHz | R 33 Ω | — | CLOCK | 3N08192G33YC |
| `CLK_8192` | R 33 Ω | ADS131M04 CLKIN | TP21 | CLOCK | ≤20 mm; lejos de conmutación |
| `CAP_ADC` | ADS131M04 CAP | C 220 nF a GND | — | SENSE | ≤3 mm del pin |
| `ADC_CS` | ESP32-S3 | ADS131M04 CS | — | CTRL | SPI |
| `ADC_SCLK` | ESP32-S3 | ADS131M04 SCLK | — | CTRL | SPI |
| `ADC_DIN` | ESP32-S3 | ADS131M04 DIN | — | CTRL | SPI |
| `ADC_DOUT` | ADS131M04 DOUT | ESP32-S3 | — | CTRL | SPI |
| `ADC_DRDY` | ADS131M04 DRDY | ESP32-S3 | — | CTRL | Interrupción |
| `ADC_SYNC` | ESP32-S3 | ADS131M04 SYNC | — | CTRL | Sincronismo |
| `ADC_RESET` | ESP32-S3 | ADS131M04 RESET | — | CTRL | Reset |

## 7. Control, USB y RF

| Net | Origen | Destino | Conector/TP | Clase | Nota |
|---|---|---|---|---|---|
| `USB_DP` / `USB_DM` | J_USB | ESP32-S3 | J_USB | USB | 90 Ω diferencial |
| `USB_CC1` / `USB_CC2` | J_USB | R 5,1 kΩ a GND | J_USB | USB | Sink |
| `VBUS` | J_USB A4/A9/B4/B9 | ESD USBLC6 | J_USB | PWR | 5 V |
| `+5V_USB` | ESD | LDO 3,3 V | — | PWR | Protegido |
| `+3V3_OR` | LDO 3,3 V | OR ideal | — | PWR | Bring-up |
| `EN` | SW1/R | ESP32-S3 EN | SW1, TP22 | CTRL | Reset |
| `GPIO0` | SW2 | ESP32-S3 GPIO0 | SW2 | CTRL | Boot |
| `XTAL_P` / `XTAL_N` | Cristal 40 MHz | ESP32-S3 | — | RF | Guard ring; ≤10 mm |
| `RF_IN` | ESP32-S3 LNA | Red π | — | RF | 2,4 nH/1,2 pF/1,8 pF |
| `ANT` | Red π | J_SMA | J_SMA | RF | 50 Ω; keep-out |
| `PGOOD_3V3` | LM5164 PGOOD | GPIO | — | CTRL | Open-drain |
| `PGOOD_12V` | LM5164 PGOOD | GPIO | — | CTRL | Open-drain |
| `EN_3V3` | Divider/UVLO | LM5164 EN | — | CTRL | UVLO ≈8 V |
| `EN_12V` | Divider/UVLO | LM5164 EN | — | CTRL | UVLO ≈15 V |
| `FB_3V3` / `FB_12V` | Divisor | LM5164 FB | — | CTRL | 3,3 V / 12 V |
| `SW_3V3` / `SW_12V` | LM5164 SW | Inductor | — | PWR | Nodo conmutado; mantener corto |
| `BST_3V3` / `BST_12V` | LM5164 BST | C bootstrap | — | PWR | |

## 8. Periféricos

| Net | Origen | Destino | Conector/TP | Clase | Nota |
|---|---|---|---|---|---|
| `SD_CS`, `SD_SCLK`, `SD_MOSI`, `SD_MISO` | ESP32-S3 | microSD | J_SD | CTRL | SPI; 0,25 mm |
| `SD_CD` | microSD | ESP32-S3 | J_SD | CTRL | Card detect |
| `TFT_CS`, `TFT_DC`, `TFT_RST`, `TFT_BL` | ESP32-S3 | J_TFT | J_TFT | CTRL | Módulo externo |
| `TFT_SCLK`, `TFT_MOSI` | ESP32-S3 | J_TFT | J_TFT | CTRL | SPI |
| `RTC_SDA`, `RTC_SCL` | ESP32-S3 | J_RTC | J_RTC | CTRL | I2C; pull-ups 4,7 kΩ |
| `RTC_INT`, `RTC_SQW` | J_RTC | ESP32-S3 | J_RTC | CTRL | Interrupción/1 Hz |
| `DS18B20` | J_DS18B20 | ESP32-S3 GPIO5 | J_DS18B20 | CTRL | 1-Wire; pull-up 4,7 kΩ |
| `BUZZER` | ESP32-S3 | Q/ buzzer | — | CTRL | Aviso local |
| `LED_STATUS` | ESP32-S3 | LED | — | CTRL | Estado |
| `UART_TX`, `UART_RX` | ESP32-S3 | J_UART | J_UART | CTRL | DNP |
| `JTAG_TMS`, `JTAG_TCK`, `JTAG_TDO`, `JTAG_TDI` | ESP32-S3 | J_UART | J_UART | CTRL | DNP |

## 9. Seguridad y secuencia

| Net | Origen | Destino | Conector/TP | Clase | Nota |
|---|---|---|---|---|---|
| `CMD_Q1` | ESP32-S3 | AND U10 | — | SAFE | Cerrar Q1 |
| `CMD_Q2` | ESP32-S3 | Driver Q2 | — | SAFE | Cerrar Q2 |
| `EN_Q1` | AND U12 | Driver Q1 | — | SAFE | Habilita LED del CA-IS3211 |
| `AND1` | U10 | U12 | — | SAFE | CMD_Q1 ∧ SAFE5 |
| `AND2` | U11 | U12 | — | SAFE | OV_OK ∧ OCP_OK |
| `REV_FLAG` | Opto U13 | ESP32-S3/AND | — | SAFE | Polaridad correcta |
| `GATE_Q1` | Driver U6A | Q1A/Q1B gate | TP5 | ISO_HI | 10 Ω ON + BAT54; 110 Ω OFF |
| `GATE_Q2` | Driver U6B | Q2 gate | TP6 | SAFE | 10 Ω |
| `Q3_B`, `Q4_B` | Lógica | Testigo | — | SAFE | Banco cargado / SAFE5 |
| `LED3_A/K` | Q4 | LED rojo | — | SAFE | Testigo de banco cargado |

## 10. Alimentación

| Net | Origen | Destino | Conector/TP | Clase | Nota |
|---|---|---|---|---|---|
| `+3V3` | Buck 3,3 V / OR USB | Todo el control | TP18 | PWR | 0,7 A |
| `+12V_SYS` | Buck 12 V | PS1A/PS1B | TP19 | PWR | 0,2 A; Vpanel ≥15 V |
| `+12V_Q1` | PS1A | U6A VCC | — | ISO_HI | Referido a SRC_COM |
| `+12V_Q2` | PS1B | U6B VCC | — | PWR | Referido a PGND |
| `+3V3_ISO` | U16 B0303S | AMC1311B VDD1 | TP20 | ISO_V | 1 W; GND1_HV |
| `VDD2_AMC` | +3V3 | AMC3301 VDD2 | — | PWR | Desacople 1 µF + 100 nF |
| `VBUS` | J_USB | ESD/LDO | — | PWR | 5 V |

## 11. Test points (22)

| TP | Net | Uso |
|---|---|---|
| TP1 | `PANEL+` | Entrada HV |
| TP2 | `PGND` | Retorno de potencia |
| TP3 | `BANCO+` | Banco |
| TP4 | `SRC_COM` | Nodo conmutado |
| TP5 | `GATE_Q1` | Compuerta Q1 |
| TP6 | `GATE_Q2` | Compuerta Q2 |
| TP7 | `HGND_I` | Referencia de la isla de corriente |
| TP8 | `GND1_HV` | 0 V aislado |
| TP9 | `I_OUTP` | Salida de corriente |
| TP10 | `I_OUTN` | Salida de corriente |
| TP11 | `V_OUTP` | Salida de tensión de panel |
| TP12 | `V_OUTN` | Salida de tensión de panel |
| TP13 | `V2_OUTP` | Salida de tensión de banco |
| TP14 | `V2_OUTN` | Salida de tensión de banco |
| TP15 | `AIN0P` | Entrada ADC Vpanel |
| TP16 | `AIN1P` | Entrada ADC corriente |
| TP17 | `AIN3P` | Entrada ADC Vbanco |
| TP18 | `+3V3` | Rail digital |
| TP19 | `+12V_SYS` | Rail de drivers |
| TP20 | `+3V3_ISO` | Rail aislado |
| TP21 | `CLK_8192` | Reloj del ADC |
| TP22 | `EN` | Reset del MCU |

## 12. Net ties y uniones permitidas

| Unión | Net A | Net B | Ubicación | Regla |
|---|---|---|---|---|
| NT_PGND | `PGND` | `GND` | Retorno del capacitor de salida del buck 3,3 V | Única unión; prohibido duplicar |
| NT_HV | `PANEL+` | `SHUNT_PWR_P` | Pad de potencia del shunt | Mismo cobre; no es un net tie lógico |
| NT_GND1 | `GND1_HV` | `PGND` | Retorno de U16 B0303S | Única unión del 0 V aislado |

## 13. Nets que se eliminan respecto a los insumos

| Net del insumo | Motivo |
|---|---|
| `SHUNT_HI` / `SHUNT_LO` de la hoja de potencia | El shunt se mueve a PANEL+ y su sensado se llama `SHUNT_SNS_P` / `HGND_I` |
| `J_S` y `J_C` (conectores entre placas) | Placa única; las señales pasan a nets internos |
| `J_PWR` (+3V3/GND/+12V) | Los rails se generan en la placa; no hay conector de alimentación |
| `V2_ATTP/N` duplicados | Se conserva una sola red de atenuador por canal |
| `SHUNT_LO` como retorno de potencia | El retorno es `PGND`; el shunt ya no está en el retorno |

## 14. Verificación del mapa

- [ ] Todo net tiene al menos dos nodos (salvo nets de test point y no-connect declarados).
- [ ] Ningún net de potencia comparte nombre con un net de control.
- [ ] `HGND_I`, `SRC_COM` y `GND1_HV` tienen su isla/unión definida y su regla de creepage.
- [ ] `PGND` y `GND` se unen solo en `NT_PGND`.
- [ ] Los 22 test points existen y son accesibles en el layout.
- [ ] El netlist de P1b se compara contra este mapa: toda diferencia se justifica y se registra.

## 15. Erratas P1b (2026-12-10)

La captura del esquemático único ajustó estos puntos; el mapa sigue siendo la autoridad de
nombres salvo donde se indica.

| Tema | Mapa P1a | Implementado P1b | Motivo |
|---|---|---|---|
| Nodo del shunt | `PANEL+` → RS P1; `SHUNT_PWR_N` → Q1A | Igual, pero el shunt es `RS1` en `02_Sense_I` y `Q5` drena `SHUNT_PWR_N` | D-036 |
| Común del AMC3301 | `HGND_I` flota | `NT5` une `HGND_I` a `SHUNT_PWR_N` | El AMC3301 necesita común en el terminal del shunt |
| Riel aislado | `+3V3_ISO` único | `+3V3_ISO_V` (PS2/U3) y `+3V3_ISO_B` (U16/U19) | Hay dos B0303S, uno por AMC1311B; no se paralelan |
| AIN2 | Diagnóstico VDD/2 | G (celda de referencia) | D-016 manda; no hay canal libre para el diagnóstico |
| AIN3 | Vbanco | Vbanco (`V2_ATTP`/`V2_ATTN`) | D-016; se rewireó el filtro de 04_ADC |
| Test points | TP1-TP22 con numeración fija | TP1-TP3 y TP7-TP11 existentes; TP4-TP6 y TP12-TP25 nuevos | Los números de TP1/2/3/7-11 ya estaban en 05/06; se documenta la tabla real en `REVISION_ESQUEMATICO.md` §8 |
| CMD/REV/RTC | Desde el MCU sin pin asignado | CMD_Q1=GPIO38, CMD_Q2=GPIO46, REV_FLAG=MTDI, RTC_INT=MTCK, RTC_SQW=MTDO | Pines libres reales; el header JTAG queda en TMS y se usa USB-JTAG |
| TFT_BL | GPIO | +3V3 (header J7.7) | Módulo TFT externo/DNP; sin GPIO dedicado |
| Designadores | `Q1A/Q1B`, `R_*`, `C_*` | `Q5/Q6`, `R47-R89`, `C73-C98`, `PS3/PS4`, `J10-J12`, `NT5` | KiCad exige prefijo+numero para anotar y rutear |
