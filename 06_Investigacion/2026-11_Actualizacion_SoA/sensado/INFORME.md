# Sensado V/I 100 V / 30 A — veredicto V7-A

Stock/precio: **2026-11-09**, API JLCPCB/LCSC + DigiKey. USD qty1.

## Veredicto

**Cadena (c): 2× AMC3301DWER + ADS131M04IPWR + shunt 2 mΩ en lado HV.** Bloque de medida **13,2 USD q1 / 10,2 USD q100**; error **≤0,32 % por canal (RSS)** y **≤0,2 % tras calibración de 1 punto** en 20 °C; **200 puntos en 6,25 ms** (32 kSPS) o 3,1 ms (64 kSPS); aislamiento **reforzado 4,25 kVrms UL1577 / 6 kVpk** con DC/DC aislado integrado. Única que cumple 100 V, <0,5 % y ≥7 kSPS con muestreo **simultáneo**.

## Tabla (200 puntos)

| Cadena | Ganancia / offset | Deriva | BW / CMRR | Velocidad real | Aislam. | USD q1 (IC) | Extras | Riesgo |
|---|---|---|---|---|---|---|---|---|
| (a) INA228 + divisor, shunt low-side | ±0,05 % / ±1 µV | 20 ppm/°C | 154 dB; conv. 50 µs–4,12 ms | **~6,7 kSPS → 30 ms** | **0** | 6,78 | 1 IC+shunt+3R | VBUS 85 V máx.; ISO1540 (1 MHz) lo baja a 5,8 kSPS; sin aislar |
| (b) INA229/239/238/237 | 229: ±0,05 %/1 µV; 239: ±0,1 %/5 µV; 237: **±0,3 %/50 µV** | 20–50 ppm/°C | 120–154 dB | 239 SPI: ~9 kSPS → **22 ms** | **0** | 1,83–5,80 | 1 IC+shunt+3R | INA229 stock 0; INA239 10 uds; INA238 0; sin aislar |
| (c) 2× AMC3301 + ADS131M04 | ±0,2 % / ±150 µV (AMC); ADC ±0,1 % | 40 + 50 ppm/°C | 334 kHz; CMTI 85 kV/µs | **32–64 kSPS → 6,25–3,1 ms**, 4 ch simultáneos | **4,25 reforzado** | 11,05 | 3 IC+shunt+5R+4C | Stock ADC 743 |
| (d) ACS37800-030B3-SPI | ESENS(I) **±1,9 %** (25–125 °C), ±2,4 % (−40–25 °C) | — | **1 kHz** | **~1 kSPS → 200 ms** | 5,0 / 565 V trabajo | 8,85 | 1 IC+divisor | Lento e impreciso; stock 20 |
| (e) LEM HO 25-NP + ADC | ±1 % (lin. ±0,5 %) | n.d. | DC–250 kHz, 3,5 µs | ADC | inherente [NO VERIF.] | 15,86 | sensor+ADC | 1 % no cumple; caro |

## Por qué (c): la simultaneidad decide

En la carga del banco `dV/dt = I/C`: con 2200 µF y 30 A son **13,6 mV/µs**. Si I y V se convierten en secuencia (INA228/239: 50 µs entre ambas), el par (V,I) queda desfasado y **P se sobreestima 2,3 % con 50 µs y 4,5 % con 100 µs a 30 V** — comparable al presupuesto de 3 % en Pmax. Corregirlo en firmware con `V(t+Δt)=V(t)+I·Δt/C` deja ~0,5 % residual, porque el electrolítico es ±20 %. El ADS131M04 muestrea **4 canales a la vez** y elimina el problema. Además (a)/(b) no aíslan: a 100 V se supera SELV (60 V DC) y el operador toca USB; solo (c) y (d) dan barrera ≥2,5 kVrms.

## Conmutación y protecciones

1. **HF105F no corta 100 VDC**: ficha *"Max. switching voltage 277VAC / 28VDC"*, *"30A 240VAC / 20A 28VDC"*. Los 40 A son a 277 VAC; en DC el techo es 28 V. Y **C2976768 es la bobina de 5 V** (`005D`), no la de 12 V que declara el BOM; la de 12 V es C5312066 (332 uds, 2,85 USD).
2. **HF49FD** = *"5A 250VAC/30VDC"*, *"125VDC (at 0.3A)"*: a 100 VDC corta 0,3 A. Solo señal.
3. **VS-25TTS16: stock 0 en las 6 variantes.** Sustituto: TYN1225RG-JSM (C7498983, 7875, 0,38 USD, 25 A/1200 V).
4. **HFD4/5-S1R C124871 y HFD4/12 C139498: stock 0.**
5. **B0505S-1WR3 aísla 1500 VDC**, no 3 kVDC (*"1500VDC/min, 3000VDC/1s"*).
6. **RD 10 Ω/100 W se dimensionó para 26 J**, pero 6900 µF a 100 V son **34,5 J** (a 72 V, 17,9 J).

**Sustituto del banco:** IRFP4568PBF (150 V, 171 A; C2920, 6988, 2,30 USD) + TLP5702 (C163201, 40 000 uds, 0,62 USD, 5 kVrms) + B1212S-1WR3 (C3031174, 12 598, 1,25 USD) = **4,47 USD**. Relés DC reales no caben: HFE82V-60/12 37,45 USD y stock 0; LEV100A5ANG 32,11 USD.

## Costo y dependencia del alcance

(a) 8,71 · (b) 3,76 · (c) **13,22** · (d) 9,70 · (e) 16,46 USD. Con conmutación MOSFET el bloque queda en **17,7 USD**.

**El veredicto depende del alcance:** a **72 V** el INA228 mide VBUS directo (72 < 85 V), sin divisor y con ~0,1 % en V; el banco guarda 17,9 J y la RD de 26 J alcanza. Ahí (a) es un *cost-down* legítimo si se acepta tierra común y envolvente cerrada. A **100 V** el divisor es obligatorio en toda la familia INA2xx, la energía sube a 34,5 J y la barrera deja de ser opcional: (c) es la respuesta.

## Riesgos

- **ADS131M04IPWR: 743 uds en LCSC y 0 en DigiKey** (+1840 el 10-11). Segunda fuente: ADS131M08IPBSR (C2862610, 9283, 4,37 USD, 32 kSPS). AMC3301DWER: 2303 LCSC / 951 DigiKey.
- IC **Extended** en JLCPCB: ~3 USD por referencia (≈9 USD por corrida de 5).
- Atenuador 2:1 tras el AMC (±2,05 V vs fondo ±1,2 V del ADC), 0,1 %/25 ppm, y divisor 400:1 con 3× 1 MΩ 1206 en serie: +0,05–0,1 %.
- **Mouser no verificable** (HTTP 403): [NO VERIFICADO]. DigiKey sí: AMC3301 951/4,50; INA228 0/5,31; ADS131M04 0/7,64; ACS37800 1693/7,35; LEM 220/11,18.
- Voc de 100 V a 25 °C sube ~10 % a −10 °C: declarar 110 V; el MOSFET de 150 V y el AMC (1,2 kVrms) dan margen.
