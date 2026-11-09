# Sensado de tensión y corriente 100 V / 30 A — veredicto V7-A

**Consulta de stock/precio: 2026-11-09** (API JLCPCB/LCSC `selectSmtComponentList` + detalle `wmsc`; DigiKey como 2.ª fuente). Precios USD qty1.

## Veredicto

**Cadena (c): 2× AMC3301DWER + ADS131M04IPWR, shunt 2 mΩ en el lado HV.**
Costo del bloque de medida **13,2 USD qty1 / 10,2 USD qty100**; error **≤0,32 % por canal** (RSS sin calibrar) y **≤0,2 % tras calibración de 1 punto** en 20 °C de excursión; **200 puntos en 6,25 ms** a 32 kSPS (3,1 ms a 64 kSPS); aislamiento **reforzado 4,25 kVrms (UL1577) / 6 kVpk**, con DC/DC aislado integrado. Es la única cadena que cumple las tres restricciones duras a la vez: 100 V, <0,5 % y ≥7 kSPS con muestreo **simultáneo**.

## Tabla comparativa (100 V / 30 A, 200 puntos)

| Cadena | Exactitud (ganancia / offset) | Deriva | BW / CMRR | Velocidad real (200 pts) | Aislam. kVrms | Silicio q1 | Componentes extra | Riesgo | Veredicto |
|---|---|---|---|---|---|---|---|---|---|
| (a) INA228 + divisor + shunt low-side | ±0,05 % / ±1 µV | 20 ppm/°C | 154 dB CMRR; conv. 50 µs–4,12 ms | **~6,7 kSPS → ~30 ms** (I²C 2,94 MHz) | **0** | 6,78 | 1 IC + shunt + 3 R | Sin aislamiento; VBUS 85 V máx.; I²C→ISO1540 (1 MHz) baja a ~5,8 kSPS | No cumple velocidad ni seguridad |
| (b) INA229 / INA239 / INA238 / INA237 | 229: ±0,05 %/±1 µV · 239: ±0,1 %/±5 µV · 237: **±0,3 %/±50 µV** | 20–50 ppm/°C | 120–154 dB; 50 µs | 239 SPI: ~9 kSPS → **~22 ms** | **0** | 1,83–5,80 | 1 IC + shunt + 3 R | **INA229 stock 0**; INA239 solo 10 uds; INA238 0; no aislado | Solo INA237 por stock; no aislado |
| (c) 2× AMC3301 + ADS131M04 | ±0,2 % / ±150 µV (AMC) + ADC ±0,1 % | 40 ppm/°C (AMC), 50 ppm/°C shunt | 334 kHz; CMTI 85 kV/µs | **32–64 kSPS → 6,25–3,1 ms**, 4 canales simultáneos** | **4,25 (reforzado)** | 8,18 + 4,68 | 3 IC + shunt + 5 R + 4 C | Único punto débil: stock del ADC (743) | **Recomendada** |
| (d) ACS37800-030B3-SPI | ESENS(I) **±1,9 %** (25–125 °C), ±2,4 % (−40–25 °C) | — | **BW 1 kHz** | **~1 kSPS → 200 ms** | 5,0 / 565 V trabajo | 8,85 | 1 IC + divisor | Lento e impreciso; stock 20 | Descartada |
| (e) LEM HO 25-NP + ADC | ±1 % (linealidad ±0,5 %) | no declarada | DC–250 kHz, 3,5 µs | limitada por ADC | inherente [NO VERIFICADO] | 11,18 + 4,68 | sensor + ADC + acond. | 1 % no cumple; caro | Solo protección |

## Por qué (c) y no (a)/(b): la simultaneidad decide

Durante la carga del banco, `dV/dt = I/C`. Con 2200 µF y 30 A son **13,6 mV/µs**. Si I y V se muestrean en secuencia (INA228/239: una conversión de 50 µs entre ambas), el par (V,I) queda desfasado y **P se sobreestima 2,3 % con 50 µs y 4,5 % con 100 µs a 30 V** — solo, sin contar el resto del error. Es el mismo orden que el presupuesto de 3 % en Pmax. Se puede corregir en firmware con `V(t+Δt)=V(t)+I·Δt/C`, pero C es un electrolítico ±20 %, así que la corrección deja ~0,5 % residual. El ADS131M04 muestrea **4 canales a la vez**: el desfase desaparece y el barrido de 6 ms entra con margen.

Además, (a)/(b) no aíslan: el pin VBUS admite 85 V y el shunt low-side eleva la tierra del panel en I·R. A 100 V se supera el límite SELV (60 V DC) y el operador toca USB/debug. La nota de aislamiento exige barreras ≥2,5 kVrms; solo (c) y (d) las dan.

## Conmutación y protecciones: dos fallos de BOM

1. **HF105F no puede conmutar 100 VDC.** Su ficha dice *"Max. switching voltage 277VAC / 28VDC"* y *"30A 240VAC / 20A 28VDC"*. Los 40 A son de transporte, no de corte. Sirve a 28 V, no a 100 V. Además **C2976768 es la variante de bobina 5 V** (`HF105F-1/005D-1HST`), no la de 12 V que dice el BOM; la de 12 V es C5312066 (332 uds, 2,85 USD).
2. **HF49FD** declara *"5A 250VAC/30VDC"* y *"Max. switching voltage 250VAC/125VDC (at 0.3A)"*: a 100 VDC solo corta 0,3 A. Vale como relé de señal, no para el banco.
3. **VS-25TTS16: stock 0 en las 6 variantes LCSC.** Sustituto disponible: TYN1225RG-JSM (C7498983, 7875 uds, 0,38 USD, 25 A/1200 V), suficiente para pulso de 28 ms pero no para corte bidireccional.
4. **HFD4/5-S1R (C124871) stock 0**; HFD4/12 (C139498) también 0.
5. **B0505S-1WR3 aísla 1500 VDC**, no 3 kVDC como afirma la nota de aislamiento (ficha: *"1500VDC/min, 3000VDC/1s"*).
6. **RD 10 Ω/100 W está dimensionada para "Emax 26 J"**, pero 6900 µF a 100 V son **34,5 J** (a 72 V, 17,9 J).

**Sustituto recomendado del banco:** MOSFET **IRFP4568PBF** (150 V, 171 A, 5,9 mΩ; C2920, 6988 uds, 2,30 USD) + **TLP5702** (C163201, 40 000 uds, 0,62 USD, 5000 Vrms) + **B1212S-1WR3** (C3031174, 12 598 uds, 1,25 USD) = **4,47 USD**. Los relés DC reales (HFE82V-60/12: 37,45 USD y stock 0) o el contactor LEV100A5ANG (32,11 USD) no caben en el presupuesto.

## Costo y dependencia del alcance

| Bloque | q1 USD |
|---|---|
| (c) 2×AMC3301 + ADS131M04 + shunt 2 mΩ + divisor + atenuadores + pasivos | **13,22** |
| (a) INA228 + shunt + divisor | 8,71 |
| (b) INA237 + shunt + divisor | 3,76 |
| (d) ACS37800 + divisor | 9,70 |
| (e) LEM HO 25-NP + ADS131M04 | 16,46 |
| Conmutación MOSFET+TLP5702+B1212S | 4,47 |
| Conmutación HF105F (no apta a 100 VDC) | 2,85 |

**El veredicto depende del alcance, y hay que decirlo:** a **72 V** el INA228 mide VBUS directo (72 < 85 V), sin divisor, con ~0,1 % en V; el banco almacena 17,9 J y la RD de 26 J alcanza. Ahí (a) es un *cost-down* legítimo **si** se acepta tierra común y envolvente cerrada. A **100 V** el divisor es obligatorio en toda la familia INA2xx, la energía sube a 34,5 J y la barrera deja de ser opcional: (a) y (b) quedan fuera y (c) es la respuesta.

## Riesgos y límites

- **Stock del ADC:** ADS131M04IPWR 743 uds (LCSC) y **0 en DigiKey** (1 840 en tránsito al 10-11-2026). Segunda fuente: **ADS131M08IPBSR** (C2862610, 9283 uds, 4,37 USD, 32 kSPS → 6,25 ms). AMC3301DWER: 2303 LCSC / 951 DigiKey.
- **Todos los IC son *Extended*** en JLCPCB: ~3 USD por referencia y lote (≈9 USD por corrida de 5 placas).
- El atenuador 2:1 tras el AMC (salida ±2,05 V vs fondo de escala ±1,2 V del ADS131M04) debe ser 0,1 %/25 ppm; aporta 0,05–0,1 %.
- Divisor 400:1 a 100 V: usar 3× 1 MΩ 1206 en serie, 0,1 %, con ranura y guard-ring.
- **Mouser no verificable** (HTTP 403 a la consulta automatizada): sus precios quedan [NO VERIFICADO]; DigiKey sí se verificó para AMC3301, INA228, ADS131M04, ACS37800 y LEM.
- Un panel de 100 V Voc a 25 °C sube ~10 % a −10 °C: el rango real de entrada debería declararse 110 V, lo que obliga a revisar el divisor y el MOSFET (150 V da margen; el AMC3301 admite 1,2 kVrms de trabajo).

**Descartar para precisión:** ACS37800 (1 kHz + ±1,9 %), ACS37220 (±1,5 %), LEM HO/Tamura (±1 %). INA229 solo si vuelve el stock.
