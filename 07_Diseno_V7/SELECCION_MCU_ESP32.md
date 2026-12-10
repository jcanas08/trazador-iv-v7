# MCU del V7: el mejor chip ESP32 (no el board)

**Fecha:** 2026-11-09 · **Decisión del solicitante:** quedarse con ESP32. **Alcance:** solo el
chip, no módulos ni placas de desarrollo. Precios qty1 LCSC verificados el 2026-11-09.

## 1. Lo que el chip debe cumplir

| Necesidad | Detalle | ¿Crítico? |
|---|---|---|
| SPI maestro | ADS131M04 a 4 canales × 24 bits × 32 kSPS ≈ 3,1 Mbit/s, con DMA | Sí |
| GPIO | TFT (5) + SD (4) + ADC (5) + RTC (2) + botones (3) + buzzer/LED (2) + USB (2) + UART (2) ≈ **25** | Sí |
| USB | CDC/MSC para volcado de CSV | Sí |
| Memoria | 4 MB flash para firmware + 2 MB PSRAM para buffers de TFT/SD | Deseable |
| WiFi/BLE | Telemetría P3 y BLE para campo | Deseable |
| Temperatura | −40…+85 °C en el chip; el R8 solo llega a +65 °C | Sí en campo |
| ADC interno | No se usa: el ADS131M04 hace la conversión | Irrelevante |

## 2. Candidatos (solo chips)

| Chip | LCSC | Precio q1 | Stock | Flash / PSRAM | GPIO | Temp. | Comentario |
|---|---|---:|---:|---|---:|---|---|
| **ESP32-S3FH4R2** | **C3013940** | **3,4519** | **5.042** | **4 MB + 2 MB** | **36** | **−40…+85 °C** | **Elegido** |
| ESP32-S3FN8 | C2913196 | 3,3789 | 4.905 | 8 MB, sin PSRAM | 36 | −40…+85 °C | Alternativa si no se quiere PSRAM |
| ESP32-S3R8 | C2913194 | 3,1780 | 11.172 | 8 MB PSRAM, sin flash | 36 | **−40…+65 °C** | Descartado por temperatura |
| ESP32-S3 (pelado) | C2913192 | 2,8353 | 744 | Sin flash/PSRAM | 36 | **−40…+105 °C** | Requiere flash externa; opción si el gabinete es caliente |
| ESP32-C6 | C5364646 | 2,5152 | 972 | Sin PSRAM | **23** | −40…+85 °C | Single-core 160 MHz; 23 GPIO es justo |
| ESP32-C3 | — | — | — | Sin PSRAM | **22** | −40…+85 °C | Insuficiente para TFT + SD + ADC |
| ESP32-S2 | — | — | — | Sin PSRAM | 43 | −40…+85 °C | Single-core, sin BLE, más viejo |

## 3. Por qué el ESP32-S3FH4R2

1. **Memoria en el mismo chip:** 4 MB de flash + 2 MB de PSRAM. No hay que añadir flash externa ni
   PSRAM; el BOM y el routing quedan más simples.
2. **36 GPIO:** alcanzan para los ~25 señales del trazador con margen para expansión.
3. **Doble núcleo a 240 MHz:** un núcleo atiende el SPI del ADC y el otro el TFT/SD; el ADS131M04
   no pierde muestras.
4. **USB-OTG y USB Serial/JTAG:** volcado de CSV y depuración sin adaptador.
5. **−40…+85 °C:** el R8 solo llega a +65 °C, y en un gabinete IP65 al sol la temperatura interna
   puede superar eso. El FH4R2 tiene margen.
6. **Precio:** 3,45 USD, más barato que el XIAO (10 USD) y que un módulo ESP32-S3 (≈5,24 USD).

**Cuándo cambiar:**

- Si no se quiere PSRAM y se prefieren 8 MB de flash: **ESP32-S3FN8** (3,38 USD), 0,07 USD menos.
- Si el gabinete va a superar 85 °C: **ESP32-S3 pelado** (2,84 USD) + flash SPI externa de 8 MB
  (≈0,8 USD); llega a 105 °C, pero añade partes y routing.
- Si se acepta un solo núcleo y menos pines: **ESP32-C6** (2,52 USD); no lo recomiendo porque 23
  GPIO quedan justos y el TFT + SD + ADC + RTC + botones ya suman ~25.

## 4. Lo que el chip pelado necesita alrededor

El FH4R2 es un QFN-56 de 7×7 mm; no es un módulo. Para que funcione hay que poner:

| Bloque | Componentes | Nota |
|---|---|---|
| Reloj | Cristal de 40 MHz ±10 ppm + 2 cargas | El PLL y el RF lo exigen |
| RF | Red π de 3 componentes + antena | Antena PCB o IPEX; traza de 50 Ω y keep-out |
| Alimentación | 3,3 V a ≥500 mA (buck o LDO) | Picos de TX WiFi |
| Desacople | 0,1 µF + 10 µF por pin de poder | Seguir el hardware design guideline de Espressif |
| Reset/strapping | 10 kΩ en EN, RC de reset, resistencias de GPIO0/3/45/46 | evita arranques en modo flash |
| USB | 2× 22 Ω en serie + ESD | USB-C o micro-USB |
| Flash/PSRAM | **ninguno** | Ya vienen en el chip (FH4R2) |

**Costo real del chip pelado:** 3,45 USD (chip) + ≈0,20 (cristal 40 MHz) + ≈0,10 (red π) +
≈0,50–1,00 (antena IPEX; la PCB es gratis pero ocupa área) + pasivos ≈0,50 = **≈4,3–4,8 USD**.
Sigue siendo más barato que el módulo (5,24) y mucho más que el XIAO (10).

**Trabajo de RF:** el chip pelado exige diseñar la traza de 50 Ω, la red de adaptación y la antena,
y validar el RF. Si no se quiere asumir eso, el módulo ESP32-S3-WROOM es la alternativa; pero el
solicitante pidió chip, así que el diseño debe incluir el frente de RF.

## 5. Presupuesto de pines (con el FH4R2)

| Función | Pines | Total |
|---|---|---:|
| TFT SPI (SCLK, MOSI, CS, DC, RST) | 5 | 5 |
| microSD SPI (SCLK, MOSI, MISO, CS) | 4 (comparte bus) | +1 CS |
| ADS131M04 SPI (SCLK, MOSI, MISO, CS, DRDY) | 5 | 5 |
| Reloj del ADC (MCLK) | 1 | 1 |
| RTC I²C (SDA, SCL) | 2 | 2 |
| Botones (3) + buzzer (1) + LED RGB (1) | 5 | 5 |
| USB (D+, D−) | 2 | 2 |
| UART de depuración | 2 | 2 |
| **Total** | | **≈23–25** |

Con 36 GPIO hay margen para un segundo UART, un sensor extra o un header de expansión.

## 6. Veredicto

**ESP32-S3FH4R2 (C3013940), 3,45 USD, stock 5.042.** Es el mejor chip ESP32 para este trazador:
memoria integrada, 36 GPIO, doble núcleo, USB y −40…+85 °C. El R8 se descarta por los 65 °C; el
FN8 es la alternativa sin PSRAM; el C6 y el C3 se quedan cortos de pines; el S2 no tiene BLE.

La decisión **D-004 queda cerrada con ESP32-S3FH4R2**, salvo que el gabinete exija 105 °C, en cuyo
caso se cambia al ESP32-S3 pelado + flash externa.
