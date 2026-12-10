# Precios revalidados — Trazador I-V V7-A

**Fecha de consulta:** 2026-11-09 · **Cantidad:** qty1 · **Moneda:** USD, sin impuestos ni envío.
**Método:** `jlcsearch.tscircuit.com` (precio y stock de ensamble JLCPCB) + `wmsc.lcsc.com/ftps/wm/product/detail`
(precio de venta LCSC y stock propio), consultados por `Cxxxxx` directo. No se usó búsqueda por texto:
el índice de LCSC devuelve 0 para consultas que sí tienen pieza.

> Regla: **precio JLCPCB ≠ precio LCSC**. El primero es el que cobra JLCPCB al ensamblar; el segundo
> es el de comprar la pieza suelta. Un BOM de compra manual se cotiza con LCSC; un PCBA con JLCPCB.
> El stock también es distinto: `jlcsearch.stock` es el de la línea de ensamble; `stockNumber` es el
> inventario propio de LCSC.

## 1. Piezas confirmadas y candidatas

| Pieza | MPN | LCSC | Precio JLCPCB q1 | Stock JLCPCB | Precio LCSC q1 | Stock LCSC | Estado |
|---|---|---|---:|---:|---:|---:|---|
| TFT 2,4" 320×240 SPI | HS24S010B | C5329587 | **5,9802** | 12 | **6,0334** | **0** | JLCPCB OK / LCSC sin stock |
| RTC I²C SOP-8 | FRTC1337S | C42413383 | **0,3311** | n/r | **0,4621** | 8.759 | OK |
| Electrolítico 2200 µF/100 V | RGA222M2ABK-2245 | C134576 | **2,3129** | 370 | **2,3391** | 336 | OK |
| Amplificador aislado ±250 mV (corriente) | AMC3301DWER | C2869778 | **3,1955** | n/r | **3,2099** | 2.208 | OK |
| Amplificador aislado de tensión, 1 GΩ, grado B | AMC1311BDWVR | C783598 | **2,5983** | 1.540 | **2,5983** | 1.540 | OK |
| DC-DC aislado 3,3→3,3 V 1 W | B0303S-1WR3 | C7465185 | **1,0826** | 10.993 | **1,0826** | 10.993 | OK |
| Amplificador aislado ±1 V con DC/DC (alternativa) | AMC3330DWER | C2999368 | 5,0317 | 2.052 | **5,0317** | 2.052 | Alternativa integrada, entrada 0,1–1,2 MΩ |
| ADC 24 bits 4 canales | ADS131M04IPWR | C2862562 | **4,6888** | n/r | **4,6854** | 738 | OK |
| Oscilador 8,192 MHz | 3N08192G33YC | C252332 | 0,5584 | 2.144 | **0,5584** | 2.144 | OK |
| Aislador digital 4 canales | ISO7741FDWR | C485810 | **1,7670** | n/r | **1,7650** | 711 | OK, **descartado** (el ADC va en el lado de control) |
| MOSFET N 150 V 171 A | IRFP4568PBF | C2920 | **2,3026** | n/r | **2,3168** | 6.966 | OK |
| MOSFET N 100 V 33 A | IRF540NPBF | C2566 | 0,3657 | 97.340 | **0,3657** | 97.340 | OK |
| Driver de compuerta (descartado) | TLP5702H | C6553544 | **0,4809** | 2.888 | **0,4845** | 2.888 | 15–30 V: no sirve a 12 V |
| Driver de compuerta elegido | CA-IS3211VBJ | C7422552 | 0,4632 | 7.858 | **0,4632** | 7.858 | OK |
| Shunt 2 mΩ 3 W 2512 (alternativa económica) | HoLLR2512-3W-2mR-1% | C2994640 | 0,0699 | 116.410 | **0,0699** | 116.410 | Alternativa: 1,8 W a 30 A (60 % de 3 W) |
| Shunt 2 mΩ 5 W 3920 (elegido) | HoSRX3920-5W-2mR-0.5% | C18724174 | **0,6572** | 11.766 | **0,6572** | 11.766 | **Elegido:** ±0,5 %, 25 ppm; 1,8 W a 30 A (36 %) |
| Shunt 2 mΩ 5 W 2512 (alternativa) | CSS2H-2512K-2L00FE | C1729157 | 0,8340 | 3 | **0,8340** | **3** | **Stock insuficiente**; DigiKey 21.565 a 1,48 |
| Shunt 1 mΩ 5 W 2512 (alternativa) | CSS2H-2512R-1L00F | C4175647 | 0,5593 | n/r | **0,5636** | 2.569 | OK |
| DC-DC aislado 12→12 V 1 W | B1212S-1WR3 (HI-LINK) | C474031 | 1,1066 | **0** | 1,1066 | **0** | Sin stock |
| DC-DC aislado 12→12 V 1 W | B1212S-1WR3 (ReSine) | C55111136 | 1,5012 | 115 | **1,5012** | 115 | OK |
| DC-DC aislado 12→15 V 1 W | AM1SS-1215S-NZ | C22372199 | 3,2301 | 43 | **3,2301** | 43 | No usado (era para el TLP5702) |
| RTC TCXO ±2 ppm (comparación) | DS3231SN# | C722469 | 11,1151 | 498 | **11,1151** | 498 | OK |
| RTC TCXO ±2 ppm reel (comparación) | DS3231SN#T&R | C9866 | 8,9361 | 5.030 | **8,9361** | 5.030 | OK |
| RTC MEMS ±5 ppm (comparación) | DS3231MZ+TRL | C107410 | 3,2050 | 19.147 | **3,2050** | 19.147 | OK |
| MCU ESP32-S3 (chip) | ESP32-S3R8 | C2913194 | 3,1780 | 11.172 | **3,1780** | 11.172 | OK, pero −40…+65 °C |
| MCU elegido | ESP32-S3FH4R2 | C3013940 | 3,4519 | 5.042 | **3,4519** | 5.042 | OK |
| MCU STM32G431CBT6 | STM32G431CBT6 | C529355 | 4,8149 | 8.065 | **4,8149** | 8.065 | OK |
| MCU STM32G474CBT6 | STM32G474CBT6 | C730123 | 4,5790 | 464 | **4,5790** | 464 | OK |
| MCU STM32G431CBU6 | STM32G431CBU6 | C529356 | 6,4898 | 3.250 | **6,4898** | 3.250 | OK |
| MCU STM32G474RET6 | STM32G474RET6 | C521608 | 13,1525 | 151 | **13,1525** | 151 | OK, caro |
| MCU STM32H563VIT6 | STM32H563VIT6 | C6937834 | 16,9900 | **0** | **16,9900** | **0** | Sin stock |
| MCU STM32U575CIU6Q | STM32U575CIU6Q | C5271013 | 14,5069 | n/r | **14,5069** | n/r | Caro |

`n/r` = el campo no viene en la respuesta; no significa 0.

## 2. Líneas sin PN (siguen como estimación)

Estas no se pueden revalidar todavía porque no tienen `Cxxxxx` ni MPN exacto:

| Línea | Estimación | Qué falta |
|---|---:|---|
| Divisor 1 MΩ / 39 kΩ 0,1 % 25 ppm | 0,30 | Elegir PN y tolerancia final (400:1 o 685:1) |
| Cerámicos de desacople 100 nF / 1 µF 50 V | 0,05 | Elegir dieléctrico y tensión |
| TVS 110 V SMCJ110A | 0,80 | **No hay Cxxxxx localizado**; el SMCJ110A existe en DigiKey (Taiwan Semiconductor, Littelfuse, MCC) pero LCSC no lo indexa por texto |
| Rgate 10 Ω + diodo de apagado | 0,10 | Elegir PN |
| Bleed 2×47 kΩ 1206 100 V | 0,10 | Elegir PN |
| RD 10 Ω/100 W chasis | 5,50 | Elegir PN; revisar energía a 100 V (34,5 J) |
| Fusible 30 A 32 VDC + portafusible | 1,50 | Elegir PN; verificar rating DC |
| XIAO ESP32-S3 | — | **Descartado:** reemplazado por el chip ESP32-S3FH4R2 (3,45 USD) |
| Zócalo microSD + pasivos de control | 4,80 | Elegir PN |

## 3. Hallazgos que cambian decisiones

1. **El TFT está sin stock en LCSC (0) y solo quedan 12 en JLCPCB.** Si la placa se ensambla en
   JLCPCB, alcanza para una corrida de 5; si se compra suelto, hoy no se puede. El precio correcto
   de ensamble es **5,98 USD**, no 5,63.
2. **El shunt de 2 mΩ no es viable por LCSC:** stock 3. La alternativa LCSC es el de **1 mΩ**
   (C4175647, 2.569 uds, 0,56 USD), que baja la señal de 60 a 30 mV a 30 A y empeora el offset
   relativo del AMC3301 (0,5 % vs 0,25 %). La opción correcta es comprarlo en **DigiKey**
   (21.565 uds, 1,48 USD), lo que **rompe la decisión D-005 de proveedor único LCSC**.
3. **El TLP5702H exige VCC de 15 a 30 V** (datasheet Toshiba, D-0008). El BOM propone
   B1212S-1WR3 de **12 V**: está fuera de especificación. Hay que usar un módulo 12→15 V
   (AM1SS-1215S-NZ, 3,23 USD, stock 43) o cambiar de driver.
4. **El B1212S-1WR3 de HI-LINK está en 0**; la variante ReSine (C55111136) tiene 115 y cuesta
   1,50 USD. El precio estimado de 1,07 ya no es válido.
5. **El banco de 3×2200 µF sube de 6,12 a 6,94 USD** (2,31 c/u en JLCPCB, 2,34 en LCSC). Sigue
   dentro del techo.
6. **La lista confirmada vieja (5,95 USD) estaba por debajo del precio real** porque usaba 5,63
   para el TFT y 0,32 para el RTC. Con los 3 condensadores, el total confirmado es **13,25 USD**
   (JLCPCB) o **13,51 USD** (LCSC).

## 4. Impacto en el total

Con el BOM `BOM_B_V7A_D010.csv` en su versión 2026-11-09 (ISO7741 fuera, ESP32-S3FH4R2 en vez de
XIAO, 2× CA-IS3211 + 2× B1212S, 2× Q1, Q2 IRF540N, oscilador de 8,192 MHz):

| Concepto | Antes (2026-09-12) | Ahora (2026-11-09) |
|---|---:|---:|
| BOM de placa, sin mecánica ni conectores | 64,34 | **63,33** |
| Piezas confirmadas | 5,95 | **29,49** |
| Margen sobre el techo de 100 USD | 35,66 | **36,67** |

El total baja a **63,33 USD** (−1,01 USD) pese a añadir el segundo MOSFET, el driver doble y los dos
módulos de 12 V, porque se eliminan el ISO7741 (−1,77), el XIAO (−6,55) y el AMC3301 de tensión
(−3,20), se sustituyen por el ESP32-S3FH4R2 (3,45), el AMC1311B (2,60) y el B0303S (1,08), y el
shunt pasa del Bourns de 5 W (1,48 en DigiKey) al HoSRX de 5 W (0,66 en LCSC). Los cambios
principales: +2,30 del segundo IRFP4568, +0,93 de los dos CA-IS3211, +3,00 de los dos B1212S,
+0,56 del oscilador de 8,192 MHz, +0,80 de cristal/RF, −0,63 de Q2, −1,77 del ISO7741, −6,55 del
XIAO, −3,20 del AMC3301 de tensión, +2,60 del AMC1311B, +1,08 del B0303S, −0,82 del shunt, +0,98
del TFT y +0,82 del banco. El techo de 100 USD sigue holgado **solo con ensamble manual**.

## 5. Cómo reproducir

```bash
python3 ~/.hermes/skills/lcsc/scripts/search_lcsc.py C5329587 --details --json
# o el detalle directo:
curl -s "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=C5329587"
curl -s "https://jlcsearch.tscircuit.com/api/search?q=C5329587&limit=5&full=true"
```

Los datos crudos de esta corrida quedaron en `~/.hermes/cache/scratch/v7_precios/precios_v7.json`
(máquina local, no en el repositorio).
