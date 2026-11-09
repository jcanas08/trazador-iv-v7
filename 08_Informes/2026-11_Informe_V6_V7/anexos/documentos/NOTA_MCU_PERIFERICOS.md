# NOTA — MCU y periféricos · Trazador I-V V7-A

Fecha: 2026-09-12 · Instrumento portátil de campo, máx 100 V / 30 A, barridos 6–28 ms · MCU actual: XIAO ESP32-C3 · Periféricos actuales: OLED + SD
Moneda: USD qty1. Precios de referencia (tienda oficial / distribuidor, 2026); verificar antes de comprar.

---

## PARTE 1 — ¿Sigue siendo el XIAO ESP32-C3 la mejor opción?

### 1.1 Tabla comparativa

| Criterio | ESP32-C3 (XIAO) — actual | ESP32-S3 (XIAO) — recomendado | STM32G431 (chip / Nucleo-32) | RP2040 (Zero / Pico) | nRF52840 (XIAO) |
|---|---|---|---|---|---|
| Núcleo / reloj | RISC-V 32 bit @ 160 MHz, 1 núcleo | Xtensa LX7 dual-core @ 240 MHz | Cortex-M4F @ 170 MHz + FPU | Cortex-M0+ dual @ 133 MHz, sin FPU | Cortex-M4F @ 64 MHz + FPU |
| ADC interno | SAR 12 bit, 6 ch, ~100 ksps práctico, DNL ±7 / INL ±12, sin DMA-ADC usable con WiFi | SAR 12 bit, 20 ch (10+10), ~100 ksps/ch práctico, hasta ~2 Msps teóricos con DMA y WiFi off; DNL ±4 / INL ±8 | 2× SAR 12 bit **4 Msps** c/u, oversampling HW a 16 bit, scan + DMA + trigger por timer | SAR 12 bit, 4 ch, 500 ksps agregados, ENOB real ~8–9 bit | SAADC 12 bit (14 bit oversampling), 8 ch, ~200 ksps |
| Velocidad útil para barrido 6–28 ms | Justo: ~100 ksps → 600–2800 pts/barrido en 1 canal; con 2 canales (V+I) baja a la mitad. Suficiente para 100–200 pts, pero sin margen ni sobremuestreo | Cómodo: GDMA + 512 KB SRAM permiten doble buffer de miles de muestras; un núcleo muestrea, el otro calcula/grafica | Sobrado: 4 Msps → decenas de miles de pts por barrido; disparo HW sincronizado con la rampa de carga. El favorito industrial por algo | Aceptable para 100 pts lentos, pero resolución efectiva pobre (~8 bit) y sin radio: exige módulo externo para BLE/WiFi | Bueno para BLE, flojo para cómputo: 64 MHz se queda corto para ajuste de curva + TFT a 240 MHz-equivalente |
| WiFi / BLE | WiFi4 + BLE5 | WiFi4 + BLE5 (mejor RF, más throughput) | Ninguno (hay que añadir ESP o módulo) | Ninguno (versión W añade WiFi, ADC igual de flojo) | BLE5.3 excelente, sin WiFi |
| RAM / flash | 400 KB SRAM / 4 MB flash | **512 KB SRAM + 8 MB PSRAM + 8 MB flash** (variante XIAO S3 Sense) | 32 KB SRAM / 128 KB flash (G431KB); sobra para FW bare-metal, falta para framebuffer + logs | 264 KB SRAM / 2 MB flash | 256 KB RAM / 1 MB flash |
| USB | USB-serial (CDC), sin OTG | **USB OTG FS + USB-Serial/JTAG nativo** (MSC/CDC para volcado a PC sin SD) | USB-FS device (según encapsulado) | USB device (MSC/CDC) | USB device |
| Precio módulo qty1 | ~5 USD (XIAO C3, Seeed ~4.99) | ~8–10 USD (XIAO S3 ~7.5–10) | Chip ~3–5 USD + Nucleo-G431KB ~15 USD (prototipo) | ~4–6 USD (Pico / Zero) | ~10 USD (XIAO nRF52840 ~9.90) |
| Ecosistema | Arduino + ESP-IDF + MicroPython, bueno | El mejor de la tabla: Arduino/ESP-IDF, LVGL, TFT_eSPI, BLE+WiFi, ejemplos abundantes | STM32Cube + HAL/LL, excelente analógico, curva de aprendizaje mayor, radio por separado | Muy bueno en educación, flojo en radio y analógico | Bueno en BLE (Zephyr/Arduino), peor en displays y WiFi |

Fuentes: Espressif ADC performance (tabla SAR C3/S3, 100 ksps, DNL/INL); datasheet ESP32-S3 (dual LX7 240 MHz, 512 KB SRAM, USB OTG); ST (G4: 5× ADC 12 bit 4 Msps, oversampling 16 bit); foros RP2040 (500 ksps agregados, ENOB ~8); Nordic (SAADC nRF52840); precios Seeed/Amazon/Botland 2024–2026.

### 1.2 Análisis para barridos de 6–28 ms

- Requisito real: un barrido I-V típico necesita 100–200 puntos (V, I) + margen para promediado. A 28 ms y 200 pts → 1 punto cada 140 µs (~7 ksps/canal). A 6 ms y 200 pts → 1 punto cada 30 µs (~33 ksps/canal). Cualquier MCU de la tabla llega en velocidad bruta.
- El problema no es la velocidad, es la **calidad analógica + determinismo**: el ADC del C3/S3 tiene DNL ±7/±4 e INL ±12/±8 LSB y deriva con temperatura y WiFi activo; el RP2040 anda en ENOB ~8. Para un instrumento de campo que declara Isc/Voc/Pmax con 1–2 % de error, el ADC interno de cualquier ESP/RP2040 **no debe ser el camino de medida**: el V7 ya prevé ADC externo (o amplificadores + ADC dedicado), y el MCU solo orquesta, muestrea por SPI/DMA y calcula.
- Con ADC externo, el criterio pasa a ser: RAM para buffers, DMA/SPI rápido, USB para volcado, radio para app, y ecosistema para ir rápido. Ahí el C3 se queda corto (400 KB sin PSRAM, 1 núcleo, pocos GPIO: SPI pantalla + SPI ADC + SD + I²C pelean pines), mientras el S3 da 512 KB + 8 MB PSRAM, GDMA, USB-OTG y ~2× cómputo.

### 1.3 Recomendación

**Migrar V7 a XIAO ESP32-S3 (no-Sense, o Sense si se quiere BLE-antena u.FL). Mantener el C3 solo como plan B / prototipo.**

Justificación en 5 puntos:

1. **Barridos con margen**: GDMA + doble núcleo permiten muestrear el ADC externo por SPI a cientos de ksps en un core mientras el otro filtra, detecta Voc/Isc y refresca la TFT. En el C3 todo compite en un solo RISC-V a 160 MHz.
2. **USB nativo útil**: el OTG FS del S3 permite volcado MSC/CDC al PC sin depender de la microSD (que falla en campo). El C3 solo tiene CDC-serial.
3. **Pantalla sin pelear pines**: el S3 tiene más GPIO y periférico LCD/CAM; maneja TFT SPI 320×240 + táctil + SD sin multiplexar todo como en el C3.
4. **Mismo ecosistema, coste +3 USD**: se conserva Arduino/ESP-IDF, LVGL y las librerías actuales; el sobrecoste (~5 → ~8 USD) es despreciable frente al shunt, relés y caja.
5. **STM32G431 descartado como MCU principal** (aunque sea el mejor ADC): obligaría a añadir radio + USB + stack BLE/WiFi por separado y a reescribir todo en Cube; tiene sentido solo como **front-end analógico esclavo** (opcional V7-B) si algún día se quiere trigger HW a 4 Msps. RP2040 y nRF52840 pierden: el primero por ADC pobre y sin radio, el segundo por CPU corta y sin WiFi.

Plan concreto: V7-A = XIAO S3 + ADC externo (el de la NOTA de cadena analógica) por SPI + TFT SPI + SD + BLE. Reservar footprint compatible XIAO (mismo pinout 21×17.5 mm) para poder pinchar C3 o S3 indistintamente en el PCB.

---

## PARTE 2 — Pantallas e interfaces en trazadores comerciales

### 2.1 Qué hacen los comerciales

| Equipo | Interfaz principal | Pantalla embarcada | Radio / volcado |
|---|---|---|---|
| **Fluke PVA-1500 (Solmetric)** | **App en tablet/laptop** (PVA Application + Data Analysis Tool): controla el trazador, muestra la curva en grande, gestiona base de datos de módulos | No: el cabezal PVA es ciego; toda la UI vive en el PC/tablet | WiFi propio del PVA hacia la tablet; CSV + base de datos en PC |
| **Seaward PV200/PV210** | **Pantalla embarcada + botones**: muestra Voc, Isc y la curva I-V en el propio LCD tras cada barrido; recall de memorias con tecla display-toggle | LCD gráfico monocromo/segmentos (curva + valores), legible al sol, sin táctil | USB al PC + software SolarCert; sin app móvil en esta gama |
| **HT I-V500w / I-V400w** | **Híbrida**: LCD retroiluminado embarcado (Voc, Isc, Vmpp, Impp, Pmax, FF) + app HTANALYSIS por WiFi + software Windows por USB | LCD backlit embarcado + WiFi a móvil | WiFi integrado + USB; auto-off para batería |

Patrón del mercado: gama alta (Fluke) externaliza todo a la app; gama media-baja (Seaward, HT) da **pantalla embarcada legible al sol + volcado a PC/móvil**. Ningún comercial serio usa OLED pequeña como única UI (se quema al sol y no cabe la curva), ni e-paper (refresco lento, mala para curva en vivo).

### 2.2 Recomendación pantalla V7

**TFT IPS 2.4" 320×240 SPI (ILI9341 o ST7789) sin táctil en V7-A; dejar footprint para versión táctil (XPT2046) en V7-B. Mantener el OLED 0.96" solo como display de estado secundario o eliminarlo.**

- **Por qué TFT y no OLED**: la curva I-V necesita 320×240 a color para ver el codo, el punto Pmax y flags de error de un vistazo con sol. El OLED de 128×64 no cabe y se degrada con UV/calor de tejado.
- **Por qué 2.4" SPI y no paralelo ni e-paper**: cabe en caja de mano (~42×60 mm de ventana), se alimenta a 3.3 V, 4 hilos SPI + DC/CS/RST la maneja cualquier ESP con TFT_eSPI/LVGL, y cuesta ~5 USD. El paralelo de 3.5" pide 16 GPIO que el XIAO no tiene; el e-paper tarda ~1 s en refrescar y no sirve para barrido en vivo.
- **Tamaño/interfaz**: 2.4", 320×240 (QVGA), IPS, SPI 40–80 MHz, backlight regulable por PWM (clave al sol), lector microSD opcional en el propio módulo (ahorra conector).
- **Precio/stock LCSC (referencia qty1, verificar)**: módulo TFT 2.4" SPI ILI9341 ~4.5–6 USD; TFT 2.0" ST7789 240×320 ~3.5–5 USD; OLED 0.96" SSD1306 ~2.5–3 USD. En LCSC los paneles genéricos SPI (ILI9341/ST7789) suelen tener stock de miles; alternativa inmediata en AliExpress/Amazon si LCSC falla. Si el presupuesto aprieta, el ST7789 de 2.0" es válido (misma resolución, menor área).

Mapeo UI mínimo V7 (embarcada): curva I-V + Voc/Isc/Pmax/FF + icono batería/BLE/SD + código de error; el análisis fino (comparación con STC, series de medidas) va a la app/PC, como Fluke.

---

## PARTE 3 — Periféricos de campo

### 3.1 Decisiones (una por una)

- **Botones/encoder**: 3 botones táctiles sellados (▲ ▼ OK) + 1 botón dedicado START rojo. Suficiente con una mano y guantes; el encoder rotativo es cómodo pero entra polvo/agua y falla en tejados. Táctil capacitivo, no: con lluvia se dispara solo.
- **Buzzer**: piezo activo 3.3 V (p. ej. serie MLT o genérico 12×9.5 mm) con patrones: 1 bip = barrido OK, 2 bips = error, largo = sobretensión. Imprescindible porque con sol fuerte no se mira la pantalla.
- **LED estado**: 1 RGB (o 2 LED: verde/rojo) + backlight de la TFT como indicador grueso. Verde parpadeo = midiendo; fijo = listo; rojo = fallo/protección. No más: cada LED es un agujero en la caja.
- **USB-C vs microSD**: **ambos, con roles distintos**. USB-C = carga + consola/CDC + volcado MSC al PC (conector sellado con tapón). microSD = registro autónomo de campañas (CSV por barrido, sin depender del móvil). La SD va en zócalo con push-push y detección de inserción; el FW escribe siempre a SD si hay tarjeta y replica por BLE si hay enlace.
- **BLE vs WiFi para volcado al PC**: **BLE para campo (comando + curva en vivo a la app), WiFi solo a demanda para descarga masiva**. El WiFi del ESP traga ~100–200 mA y calienta la caja al sol; el BLE transfiere una curva de 200 pts en <1 s y mantiene la batería. Volcado masivo (cientos de CSV) por WiFi-AP o por USB-MSC, a elegir en menú.

### 3.2 Lista de compra MCU + periféricos (mínimo 6 filas)

| # | Ítem | Modelo / ref. | Precio ref. USD qty1 | Fuente | Stock (a fecha de nota) |
|---|---|---|---|---|---|
| 1 | MCU principal | Seeed XIAO ESP32-S3 (8 MB flash, sin Sense) | ~8 | Seeed Studio / Mouser / Amazon | Alto (producto activo; Amazon/Botland con stock) |
| 2 | Pantalla principal | Módulo TFT IPS 2.4" 320×240 SPI ILI9341 (con SD on-board) | ~5 | LCSC / AliExpress / Elecrow | Alto (miles en LCSC/AliExpress) |
| 3 | Pantalla alternativa compacta | Módulo TFT 2.0" 240×320 SPI ST7789 | ~4 | LCSC / AliExpress | Alto |
| 4 | microSD + zócalo | Tarjeta microSD 16 GB clase 10 + zócalo push-push SMD (el del módulo TFT vale para prototipo) | ~6 (tarjeta) + ~1 (zócalo) | Cualquier retail / LCSC (zócalo tipo C172318 y similares) | Alto |
| 5 | Botones + buzzer + LED | 4× pulsador táctil sellado 6×6 IP67 + piezo activo 3.3 V + LED RGB cátodo común | ~2 (kit) | LCSC / AliExpress | Alto |
| 6 | USB-C + protección | Conector USB-C 16 p mid-mount + TVS (ESD0524 o similar) + tapón antipolvo | ~2 | LCSC | Alto |
| 7 | (Repuesto / plan B) MCU | Seeed XIAO ESP32-C3 | ~5 | Seeed / Amazon | Alto |
| 8 | Cable / depuración | Cable USB-C–C corto 0.5 m + adaptador UART-USB (si se usa Nucleo/G431 en banco) | ~5 | Retail | Alto |

Total orientativo MCU+periféricos V7-A (filas 1–6): **~25–30 USD**.

### 3.3 Riesgos y notas de diseño

- El ADC interno del S3 **no** se usa para V/I de potencia (solo batería/temperatura); la medida va por ADC externo según NOTA de cadena analógica.
- Apagar WiFi durante el barrido (solo BLE-advertising o nada) para evitar ruido en el ADC y picos de consumo; reencender tras guardar.
- Backlight de la TFT por PWM con sensor de luz opcional (fotodiodo) para legibilidad solar sin fundir la batería.
- Caja: ventana de policarbonato sobre la TFT, botones con membrana, USB-C con tapón IP54 mínimo.

---

*Ver también: NOTA de cadena analógica/ADC externo y NOTA de potencia (shunt, relés, protecciones) en este mismo directorio.*
