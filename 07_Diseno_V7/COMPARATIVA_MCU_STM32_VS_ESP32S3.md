# MCU del V7: STM32 vs ESP32-S3

> **Nota (2026-11-09):** el solicitante decidió seguir con **ESP32**, y dentro de la familia se
> eligió el chip **ESP32-S3FH4R2**. Este documento queda como histórico de la comparación
> STM32 vs ESP32; la selección vigente está en `SELECCION_MCU_ESP32.md`.

**Fecha:** 2026-11-09 · **Estado:** D-004 reabierta · **Precios:** verificados en LCSC el
2026-11-09 (`PRECIOS_VERIFICADOS_2026-11-09.md`).

## 1. Lo que el MCU tiene que hacer (y lo que no)

| Necesidad | Detalle | ¿Crítico? |
|---|---|---|
| SPI maestro | ADS131M04 a 4 canales × 24 bits × 32 kSPS ≈ 3,1 Mbit/s; DMA obligatorio | Sí |
| GPIO | TFT (5) + SD (4) + ADC (5) + RTC (2) + botones (3) + buzzer/LED (2) + USB (2) ≈ **21–23** | Sí |
| USB | CDC/MSC para volcado de CSV | Sí |
| RTC | I²C al FRTC1337S + VBAT | Sí |
| Batería | ≥ 50 barridos; el barrido de 30 A domina el consumo | No crítico |
| WiFi/BLE | MQTT es P3; BLE para campo es deseable, no obligatorio | **No** |
| ADC interno | No se usa: el ADS131M04 hace la conversión | Irrelevante |
| Precisión analógica del MCU | Irrelevante para la medida; solo para auxiliares | Irrelevante |

**Conclusión previa:** como el ADC es externo y de 24 bits, la discusión no es “qué ADC tiene el
MCU” sino **determinismo del SPI, GPIO, consumo, RF y costo**.

## 2. Candidatos con precio y stock reales

| MCU | Precio q1 | Stock | Núcleo | Flash / RAM | GPIO | DMA | USB | RF | Comentario |
|---|---:|---:|---|---|---|---|---|---|---|
| **STM32G474CBT6** (C730123) | **4,579** | 464 | M4F 170 MHz | 512 KB / 96 KB + 32 KB CCM | ≈38 (LQFP-48) | 16 canales | FS | No | Mejor relación precio/prestación |
| STM32G431CBT6 (C529355) | 4,815 | 8.065 | M4F 170 MHz | 128 KB / 32 KB | ≈38 (LQFP-48) | 12 canales | FS | No | Más stock, menos flash/RAM |
| STM32G431CBU6 (C529356) | 6,490 | 3.250 | M4F 170 MHz | 128 KB / 32 KB | ≈38 (UFQFPN-48) | 12 canales | FS | No | Mismo chip, otro encapsulado |
| STM32G474RET6 (C521608) | 13,153 | 151 | M4F 170 MHz | 512 KB / 128 KB | ≈52 (LQFP-64) | 16 canales | FS | No | Caro para lo que aporta |
| STM32H563VIT6 (C6937834) | 16,990 | **0** | M33 250 MHz | 2 MB / 640 KB | ≈80 (LQFP-100) | 16 canales | FS | No | Sobredimensionado y sin stock |
| STM32U575CIU6Q (C5271013) | 14,507 | n/r | M33 160 MHz | 2 MB / 786 KB | ≈50 | 16 canales | FS | No | Ultra-bajo consumo, caro |
| ESP32-S3R8 (C2913194) | 3,178 | 11.172 | 2× LX7 240 MHz | 8 MB PSRAM (flash ext.) | 36 (chip) | GDMA | OTG | WiFi/BLE | Chip; requiere diseño RF |
| Módulo ESP32-S3 con antena | ≈5,24 | n/r | 2× LX7 240 MHz | 8 MB flash + 8 MB PSRAM | ≈36 | GDMA | OTG | WiFi/BLE | Módulo listo para usar |
| XIAO ESP32-S3 | ≈10,00 | Seeed | 2× LX7 240 MHz | 8 MB + 8 MB | **11** | GDMA | OTG | WiFi/BLE | **11 GPIO: no alcanza** |

## 3. Comparación por criterio

| Criterio | STM32G474CBT6 | ESP32-S3 (módulo) | XIAO ESP32-S3 |
|---|---|---|---|
| **GPIO para 21–23 señales** | ✅ 38 | ✅ 36 | ❌ 11; exige expansores |
| **SPI determinista con DMA** | ✅ Sin caché ni RF; DMA de 16 canales | ⚠️ GDMA potente, pero caché/flash y WiFi compiten | ⚠️ Igual, con menos pines |
| **Ruido EMI en medida de 24 bits** | ✅ Sin radio; se puede apagar todo | ⚠️ WiFi/BLE se puede desactivar durante el barrido, pero el módulo sigue siendo una fuente RF | ⚠️ Igual |
| **Consumo en reposo** | ⚠️ G4: decenas de µA en stop | ⚠️ Mayor que L4/U5; el módulo suma regulador | ⚠️ Mayor |
| **Consumo en barrido** | ✅ El barrido de 30 A domina; el MCU es irrelevante | ✅ Igual | ✅ Igual |
| **WiFi/BLE** | ❌ Necesita módulo aparte | ✅ Integrado | ✅ Integrado |
| **Costo por placa** | **4,58 + ~1 de cristales/pasivos** | 5,24 | 10,00 |
| **Costo de herramienta** | ST-Link V2 ≈10 USD (una vez) | USB directo | USB directo |
| **Reutilización del firmware V6** | ❌ Portar de Arduino/ESP-IDF a HAL/LL + FreeRTOS | ✅ Alta | ✅ Alta |
| **Depuración** | ✅ SWD/JTAG con ST-Link | ⚠️ JTAG/USB; menos cómodo | ⚠️ Igual |
| **Temperatura** | −40…+85 °C (industrial) | −40…+85 °C (módulo) / −40…+65 °C (XIAO) | −40…+65 °C |
| **Ciclo de vida / stock** | 464 uds (G474CBT6), 8.065 (G431CBT6) | 11.172 (chip) | Seeed, no LCSC/JLC |

## 4. Lo que cambia de verdad al pasar a STM32

1. **GPIO:** el XIAO no puede con TFT + SD + ADC + RTC + botones; el STM32 de 48 pines sí. Esta
   es la razón más fuerte, y aplica incluso si se sigue con ESP32: **habría que usar un módulo
   ESP32-S3-WROOM, no el XIAO**.
2. **Determinismo:** el ADS131M04 entrega datos a 32 kSPS; el SPI debe servirlos sin perder
   muestras. El DMA del STM32 es directo; el ESP32-S3 también puede, pero el caché y el stack WiFi
   añaden variables. Con WiFi apagado, el ESP32-S3 es aceptable; con WiFi encendido, el riesgo de
   *buffer overrun* sube.
3. **Ruido:** un instrumento que mide 24 bits y 60 mV de fondo de escala agradece no tener una
   radio de 2,4 GHz a 2 cm del shunt. Se puede apagar, pero el módulo sigue ahí.
4. **Consumo:** el G4 no es ultra-bajo consumo; si la autonomía de 50 barridos se queda corta, el
   candidato sería un STM32L4/U5, no el G4. Pero el barrido (30 A × 67 ms) consume mucho más que
   el MCU; el consumo del MCU importa para el estante, no para la autonomía.
5. **Costo:** el G474CBT6 es **más barato** que el módulo ESP32-S3 y que el XIAO, y no necesita
   antena ni certificación RF. El ST-Link es un gasto único.
6. **Firmware:** es el costo real. El V6 está en Arduino/ESP-IDF; pasar a STM32 implica HAL/LL,
   FreeRTOS y reescribir la FSM, el driver del ADS131M04 y el volcado USB. Es un trabajo de
   **1–2 semanas** para alguien que ya conoce el proyecto, no un cambio de una tarde.

## 5. Veredicto

- **Si el WiFi/BLE no es obligatorio en la placa:** **STM32G474CBT6** (4,58 USD, LQFP-48,
  512 KB/96 KB, 5 ADC, 16 DMA, USB, CORDIC/FMAC). Es la opción con mejor costo, GPIO,
  determinismo y EMI. Dejar un header UART/SPI para un módulo ESP32-C3-MINI o similar si más
  adelante se quiere telemetría.
- **Si el WiFi/BLE sí es obligatorio:** **módulo ESP32-S3-WROOM** (≈5,24 USD), no el XIAO. Se
  conserva el ecosistema ESP-IDF y el firmware V6, con 36 GPIO y antena integrada.
- **El XIAO ESP32-S3 se descarta en cualquier caso:** 11 GPIO no alcanzan para 21–23 señales y
  cuesta el doble que un módulo completo.

## 6. Lo que hay que decidir antes de congelar

1. ¿WiFi/BLE va en la placa o es un accesorio externo? (Define ESP32 vs STM32.)
2. ¿Se acepta reescribir el firmware o se prioriza reutilizar el V6? (Costo de 1–2 semanas.)
3. ¿La autonomía de 50 barridos exige un L4/U5 en vez de un G4? (Calcular con el consumo real
   del TFT y la SD, no con el del MCU.)
4. ¿La temperatura de operación en campo exige −40…+85 °C? (Descarta el XIAO de −40…+65 °C.)

La decisión D-004 queda **ABIERTA** hasta responder 1 y 2. La recomendación técnica es
STM32G474CBT6; la recomendación de menor riesgo de cronograma es módulo ESP32-S3-WROOM.
