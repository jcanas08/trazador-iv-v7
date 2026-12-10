# Piezas confirmadas V7 — v6

**Actualizado:** 2026-11-18 · **Cambio v8 JPCC:** se confirma 2× B1212S-1WR3 DEXU C2938778 (1,10 USD, stock 1004) en vez de C55111136 (1,50 USD, stock 112). **Cambio v7 JPCC:** se confirman Q2 IRF540NPBF C2566 y 2× driver CA-IS3211VBJ C7422552 pieza por pieza (stock driver 985 API / 7503 reporte usuario, ambos >10 para 5 placas; paquete real SOIC-6-300mil). **Cambio v6 JPCC:** se confirma Q1a/Q1b IRFP4568PBF C2920 pieza por pieza; se descarta C54839525 Minos (RthJC 0,60 vs 0,29 °C/W, Pd 208 vs 517 W, Tj 150 vs 175 °C). **Regla:** la sección A es lo que el solicitante confirmó pieza por
pieza; la B, lo cerrado por decisión con PN concreto; la C, lo que falta. Precios qty1 en USD, sin
impuestos ni envío. `JLC` = precio de ensamble JLCPCB; `LCSC` = precio de compra suelta.

## A. Confirmadas

| # | Designador | MPN | LCSC | Sistema | Precio JLC | Precio LCSC | Stock | Estado |
|---|---|---|---|---|---:|---:|---|---|
| 1 | DISP1 | HS24S010B — TFT 2,4" 320×240 SPI ST7789, 3,3 V, −20…+70 °C | C5329587 | Control / HMI | **5,9802** | 6,0334 | JLC 12 · LCSC 0 | confirmado |
| 2 | U-RTC | FRTC1337S — RTC I²C SOP-8, 2 alarmas + SQW, 1,8–5,5 V | C42413383 | Control / HMI | **0,3311** | 0,4621 | LCSC 8.759 | confirmado |
| 3 | C1, C2, C3 | RGA222M2ABK-2245 — 2200 µF/100 V 105 °C snap-in | C134576 | Banco capacitivo | **2,3129 c/u** | 2,3391 c/u | JLC 370 · LCSC 336 | confirmado (D-010) |
| 4 | U2 | AMC3301DWER — amplificador aislado de corriente, ±250 mV, SOIC-16 | C2869778 | Medida / corriente | 3,1955¹ | 3,1955 | LCSC 2.208 | confirmado |
| 5 | U3 | AMC1311BDWVR — amplificador aislado de tensión, 1 GΩ, grado B, SOIC-8 | C783598 | Medida / tensión | 2,5983¹ | 2,5983 | LCSC 1.540 | confirmado |
| 6 | PS2 | B0303S-1WR3 — DC-DC aislado 3,3 V/3,3 V 1 W, 1,5 kV | C7465185 | Alimentación aislada | 1,0826¹ | 1,0826 | LCSC 10.993 | confirmado |
| 7 | CLK | 3N08192G33YC — oscilador CMOS 8,192 MHz, SMD3225-4P | C252332 | Medida / reloj | 0,5584¹ | 0,5584 | LCSC 2.144 | confirmado |
| 8 | U7 | ESP32-S3FH4R2 — MCU, 4 MB flash + 2 MB PSRAM, QFN-56 | C3013940 | Control | 3,4519¹ | 3,4519 | LCSC 5.042 | confirmado |
| 9 | U4 | ADS131M04IPWR — ADC 24 bits, 4 canales simultáneos | C2862562 | Medida / ADC | 4,6888¹ | 4,6888 | LCSC 738 | confirmado |
| 10 | RS | HoSRX3920-5W-2mR-0.5% — shunt 2 mΩ, 5 W, ±0,5 %, 25 ppm, 3920 | C18724174 | Medida / corriente | 0,6572¹ | 0,6572 | LCSC 11.766 | confirmado |
| 11 | Q1a, Q1b | IRFP4568PBF — MOSFET N 150 V/171 A/5,9 mΩ TO-247 | C2920 | Conmutación / corte | 2,3026 c/u | 2,3223 c/u | JLC 6406 | confirmado 2026-11-18 |
| 12 | Q2 | IRF540NPBF — MOSFET N 100 V/33 A/44 mΩ TO-220 | C2566 | Conmutación / descarga | 0,3625 | 0,3524 | JLC 89620 | confirmado 2026-11-18 |
| 13 | U-DRV1, U-DRV2 | CA-IS3211VBJ — driver aislado 5/6 A 5,7 kVrms SOIC-6 | C7422552 | Conmutación / gate | 0,4646 c/u | 0,4632 c/u | JLC 985 / reporte 7503 | confirmado 2026-11-18 |
| 14 | PS-HV1, PS-HV2 | B1212S-1WR3 DEXU — DC-DC aislado 12 V/12 V 1 W 1,5 kV SIP | C2938778 | Conmutación / gate | 1,1023 c/u | 1,0925 c/u | LCSC 1004 | confirmado 2026-11-18 |

**Subtotal confirmado:** 35,39 + 2×1,1023 = **37,60 USD** (precios JLC q1).

¹ Precio LCSC q1; JLCPCB lo cotiza al ensamblar. No es precio de ensamble confirmado.

### Notas de las confirmadas

- **TFT:** el precio anterior (5,63) quedó viejo; el correcto de JLCPCB es **5,98**. LCSC retail
  está en **0**: solo se consigue por la línea de ensamble de JLCPCB (12 uds) o esperando reposición.
- **RTC:** se mantiene el FRTC1337S. El DS3231SN es objetivamente más exacto (±2 ppm con TCXO
  integrado, C722469; ±3,5 ppm en −40…+85 °C) frente a un RTC sin TCXO que depende del cristal
  externo (típ. ±20 ppm ⇒ ±1,7 s/día), pero cuesta **8,94–11,12 USD** contra **0,46 USD**: 20×
  por un dato que es metadato, no una magnitud de medida. El punto medio es el DS3231MZ
  (±5 ppm, MEMS, SOIC-8, **3,205 USD**, stock 19.147). **Falta añadir al BOM el cristal de
  32,768 kHz** (±20 ppm, 12,5 pF) y los dos condensadores de carga.
- **Condensadores:** 3 en paralelo = 6,6 mF a 100 V. La decisión D-010 fija 100 V con TVS a 110 V
  porque **no existe 2200 µF/160 V en LCSC**. La energía a 100 V es **½CV² = 33 J**, no 26 J.
- **AMC3301 (corriente):** va con el shunt de 2 mΩ en **PANEL+ (lado alto, D-036)**; su entrada es
  ±250 mV y su salida diferencial llega a 0,492 V a 30 A. Alimentación 3,3 V en el lado de control;
  el lado alto lo genera su DC/DC interno. **No sirve para el divisor de tensión** (30 µA de `IIB`, 22 kΩ).
- **AMC1311B (tensión):** entrada de 1 GΩ, 0–2 V, ganancia 1; grado B (±0,2 % de ganancia,
  ±2,5 mV de offset a 3,3 V). Va con el divisor **55:1** (1 MΩ/18,2 kΩ, 0,1 %) y el **B0303S** de
  3,3 V aislados. Su salida a 100 V es +0,79 V, dentro de ±1,2 V del ADC.
- **B0303S:** 3,3 V/3,3 V, 1 W, 1,5 kV. Alimenta solo el lado alto del AMC1311B (6–8,4 mA). Su
  salida no regulada de 3,3 V ±10 % queda dentro del rango 3,0–5,5 V del grado B; no necesita LDO.
- **Reloj 8,192 MHz:** el ADS131M04 **no arranca sin `CLKIN`**; el oscilador es la fuente. Va con
  100 nF + 1 µF de desacople y 33 Ω en serie hacia el ADC.
- **ESP32-S3FH4R2:** es el **chip desnudo**, no el módulo. Exige cristal de 40 MHz, red π de
  adaptación, antena, desacople y una fuente de 3,3 V a ≥500 mA; el módulo WROOM sería la
  alternativa si no se quiere diseñar el RF. Los pasivos de RF se ajustan con VNA.
- **ADS131M04:** 4 canales simultáneos, 24 bits, **ganancia 1** en todos. FSR ±1,2 V; el canal de
  corriente usa 0,492 V a 30 A y el de tensión 0,79 V a 100 V. Filtro **1 kΩ + 10 nF** por canal,
  220 nF en `CAP`, 8,192 MHz en `CLKIN`. Con ganancia 2 el canal de corriente se satura a ~36 A.
- **Shunt:** HoSRX3920-5W-2mR-0.5 %, 2 mΩ, **5 W**, **±0,5 %**, **25 ppm/°C**, encapsulado **3920**.
  A 30 A disipa 1,8 W (36 % de 5 W); stock 11.766; 0,6572 USD. Es mejor que el HoLLR de 3 W/±1 %/
  50 ppm, pero el 3920 es más grande que un 2512: el layout debe reservar ese footprint.
- **Q1a/Q1b C2920 JPCC 2026-11-18:** IRFP4568PBF Infineon, TO-247, 150 V/171 A/5,9 mΩ máx, RthJC 0,29 °C/W, Pd 517 W, Tj 175 °C, Vgs ±30 V, EAS 763 mJ, IDM 684 A. Back-to-back con surtidores comunes. Se descarta Minos C54839525 (140 A Si, RthJC 0,60, Pd 208 W, Tj 150 °C, Vgs ±20 V).
- **Q2 C2566 JPCC 2026-11-18:** IRF540NPBF Infineon TO-220, 100 V/33 A/44 mΩ, stock 89620. Rama de descarga banco+ → RD → Q2 → PGND.
- **Drivers C7422552 JPCC 2026-11-18:** CA-IS3211VBJ Chipanalog, 5/6 A, 5,7 kVrms, UVLO 8 V, VCC 10-30 V. Paquete real SOIC-6-300mil, corregir footprint SOIC-8 marcador en Mod_P.
- **B1212S C2938778 JPCC 2026-11-18:** DEXU B1212S-1WR3, 12Vin/12Vout 83mA 1W 1,5kV SIP, 1,1023 USD, stock 1004. Reemplaza a C55111136 (1,50 USD, stock 112) y a C3031174 YLPTEC (1,25 USD).

## B. Conmutación cerrada por decisión, no pieza a pieza

Q1a/Q1b, Q2, drivers y B1212S ya pasaron a A (v6-v8). B queda vacío salvo descartado. C55111136 queda como alterno caro/bajo stock de C2938778.

| Bloque | Pieza | MPN | LCSC | Precio | Stock | Decisión |
|---|---|---|---:|---:|---:|---|
| — | Aislador SPI ISO7741 | — | — | — | — | **Descartado:** el ADC va en el lado de control |

## C. Pendiente

| Bloque | Pieza | Estado | Documento |
|---|---|---|---|
| Protección / alimentación | Fusible, TVS, RD, Q2, batería, buck de 3,3 V, fuel gauge | **PENDIENTE** (D-013) | `DECISIONES.md` |
| Mecánica | Gabinete IP65, MC4, prensaestopas | por cotizar, fuera del techo | D-012 |

## D. Reglas de esta lista

1. Sin `Cxxxxx` o MPN exacto no hay pieza: una descripción no es comprable.
2. El MPN manda sobre la familia (variante de tensión, bobina o corriente).
3. El stock se compara con la cantidad real (cantidad × qty de placas), no con 1.
4. El rating DC no es el rating AC: un relé de 30 A/240 VAC puede declarar 0,3 A a 100 VDC.
5. Un precio no entra aquí sin consulta en vivo el mismo día y sin stock > 0.
6. `JLC` y `LCSC` son precios distintos; no se mezclan en una misma suma.
