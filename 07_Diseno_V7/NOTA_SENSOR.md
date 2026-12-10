# NOTA SENSOR — Corriente/tensión 100 V / 30 A, exactitud <0.5 %

> **Nota 2026-12-10:** D-036 mueve el shunt de 2 mΩ a **PANEL+ (lado alto)** con `HGND_I` en el
> terminal del lado Q1A; la ubicación en el retorno que describe esta nota es histórica y quedó
> corregida en `DECISIONES.md` (D-003/D-036) y `POTENCIA_V7.md` §3.

Fecha: 2026-09-12. Trazador I-V V7-A (panel individual, máx 100 V / 30 A).
Objetivo: elegir el canal de medida I+V con exactitud de laboratorio (<0.5 % por canal
después de calibración de 1 punto) capaz de resolver un barrido de **≥200 puntos en 6–28 ms**
(es decir, **7.1 kSPS mín – 33.3 kSPS ideal** para I+V por punto). Precios USD qty1, stock al día de la nota.

## 1. Límite físico común a toda la familia INA22x/23x

Ningún INA228/229/237/238/239 mide 100 V directo: **bus VBUS 0–85 V y modo común
−0.3…+85 V** (verificado en fichas LCSC C2846803/C2876522/C2864837/C4370984 y DS TI).
Consecuencias:

- **Corriente en low-side: SÍ sirve.** Con el shunt en el retorno a tierra, el modo común
  visto por IN+/IN− es I×Rshunt (≈ mV), muy dentro de rango. Lo que NO puede medirse
  directo es la tensión de bus de 100 V (pin VBUS).
- **Tensión de 100 V: exige divisor externo** (p. ej. 100 V→75 V para VBUS, o 100 V→±250 mV
  para un AMC) o un segundo canal aislado. El divisor añade ~0.1–0.2 % (resistencias 0.1 %
  + calibración) al error del canal V.
- **Low-side NO es aislado**: el shunt en el retorno eleva la tierra del panel en I×R
  (30 A × 2 mΩ = 60 mV) y comparte tierra con la electrónica. Vale solo con tierra común;
  si el V7-A necesita flotar el panel o hay Puentes/SCR conmutando, hace falta aislamiento
  (opciones d–f o AMC).

## 2. Candidatos

### (a) INA229 (20-bit SPI) / INA239 (16-bit SPI)
- INA229: ganancia ±0.05 % máx, offset ±1 µV, deriva ±0.01 µV/°C, CMRR 154 dB mín,
  conv. 50 µs–4.12 ms, SPI 10 MHz. El mejor ADC de la familia.
- INA239: ganancia ±0.1 % máx, offset ±5 µV, resto igual (conv. 50 µs, SPI 10 MHz).
- Velocidad realista: I+V secuencial ≈ 2×50 µs + overhead ≈ 100–150 µs → **~7–10 kSPS**,
  200 pts en ~20–28 ms. Cumple el barrido lento, **no el de 6 ms**.
- Disponibilidad: INA229 **sin stock en LCSC** (C2846803 y variante auto C2870151, stock 0).
  INA239 con stock 97. Por disponibilidad, el 239 le gana al 229 hoy.

### (b) INA238 / INA237 (16-bit I2C)
- INA238: ganancia ±0.1 %, I2C hasta 2.94 MHz, misma conversión 50 µs mín → misma
  velocidad que (a), bus SPI→I2C más lento en lectura pero suficiente a 10 kSPS.
- INA237: equivalente sin sensor de temperatura, Vos 15 µV s/LCSC; el más barato ($1.99).
- INA238 **sin stock directo en LCSC** (solo marketplace con lead time); INA237 con
  stock 4831. Opción económica si I2C basta y el barrido es ≥20 ms.

### (c) Shunt low-side + INA228 reutilizado
- INA228: 20-bit I2C, bus 85 V, Vos 1 µV. Para corriente en low-side funciona igual que (a).
- Tensión: divisor 100 V→<85 V hacia VBUS (ratio ~1.33:1, resistencias 0.1 %).
- **Pierde aislamiento**: no hay barrera; exige tierra común y tolerar 60 mV de rebote de
  tierra a 30 A. En banco de laboratorio con fuente y PC compartiendo tierra es aceptable;
  con conmutación de potencia, ruidoso.
- Stock LCSC 0 (C2887910, $8.44) y variante C2862904 no disponible → reutilizar solo si ya
  está en mano; no comprar.

### (d) Hall lazo abierto LEM HO / Tamura (aislado, salida analógica → ADC externo)
- LEM HO 25-NP-0000: nominal 25 A (rango medida ±62.5 A con primario multiturno),
  **exactitud 1 %**, respuesta 3.5 µs, salida 2.5±0.8 V, 5 V. DigiKey $11.18, stock 477.
- Tamura L01Z050S05: 50 A lazo abierto. DigiKey $16.08, stock 145.
- Velocidad sobrada (límite = ADC del MCU), aislamiento nativo, **pero 1 % no cumple
  <0.5 %** sin calibración multipunto por pieza (deriva térmica del Hall). Lazo cerrado
  (LAH/HAIS) mejora a ~0.2–0.5 % pero precio ×3–5 y sin stock LCSC. Descartados como canal
  de laboratorio; válidos como protección/sobrecorriente.

### (e) AMC3301 + ADS131 (cadena aislada con shunt, ya cotizada en 21 USD)
- AMC3301DWER: ganancia fija 8.2, entrada ±250 mV, error ganancia **±0.2 % máx**
  (±40 ppm/°C), BW −3 dB **334 kHz** (specs Mouser), aislamiento capacitivo reforzado,
  **DC/DC integrado** (no necesita fuente aislada externa). LCSC $4.12 stock 2189;
  Mouser $3.90 stock 372; TI $3.33.
- ADS131M04IPWR: 24-bit ΔΣ, 4 ch, **32 kSPS máx** → 200 pts en 6.25 ms. DigiKey $7.14,
  stock 1172. Sus 4 ch single-ended admiten 2 vías pseudo-diferenciales (I y V) por soft.
- Cadena: shunt 2 mΩ 0.1 % (60 mV a 30 A) + AMC3301 (I) y divisor 100 V→250 mV + AMC3301
  (V), ambos al ADS131. Error típico: I = 0.2 %+0.1 % shunt; V = 0.2 %+0.2 % divisor →
  **<0.5 % con calibración de 1 punto** ✓. Velocidad ✓ (hasta el barrido de 6 ms).
  Coste silicio (2×AMC+ADS131+shunt) ≈ $16–18; los 21 USD cotizados incluían
  acondicionamiento/fuente. **Sigue siendo opción válida a 100 V**: el aislamiento del
  AMC desacopla el modo común y el divisor de V trabaja contra tierra local del panel.
- Variante barata: AMC1301DWVR ($1.70, stock 4721) + fuente aislada externa; solo si se
  quiere ahorrar ~$2.4 a costa de una push-pull discreta.

### (f) Allegro aislado integrado ACS37800 / ACS37220
- ACS37800KMACTR-030B3-SPI (±30 A, SPI, SOICW-16): **BW de medida 1 kHz** (DS, p.1) →
  ~28 muestras útiles en 28 ms: **NO alcanza el barrido**. Además ESENS(I) ±1.5 % /
  ±1 % y ESENS(V) ±1.8 %/±1.5 % → **no cumple <0.5 %** sin calibración. DigiKey $6.72
  stock 1960; LCSC solo variante ±15 A (C3685912, $8.30, stock 1, rango insuficiente
  para 30 A). Descartado como canal de precisión; útil como monitor RMS/protección.
- ACS37220LMZTR-060B3 (±60 A, 22 mV/A, salida analógica **BW 150 kHz**): velocidad ✓
  con ADC externo, pero ESENS **±1.5 %** máx (−40…150 °C), offset ±10 mV (≈0.45 A) y
  deriva lifetime ±2.9 % → **no cumple <0.5 %** sin calibración individual. Arrow $2.04
  stock 176. Descartado como canal lab; candidato a sensor de protección barato.

## 3. Tabla comparativa (100 V / 30 A, ≥200 pts, <0.5 %/canal)

| Opción | Rango V | Exactitud canal (típ, cal 1 pt) | Velocidad (200 pts) | ADC externo | Precio qty1 USD | Stock LCSC | Veredicto |
|---|---|---|---|---|---|---|---|
| INA229AIDGSR, SPI 20-bit | 0–85 V (VBUS; 100 V solo con divisor) | I ~0.15 % | ~20–28 ms ✓ lento / ✗ 6 ms | No | 5.89 | 0 | Muy bueno pero sin stock |
| INA239AIDGSR, SPI 16-bit | id. | I ~0.2 %, V ~0.3 % | ~20–28 ms ✓ lento / ✗ 6 ms | No | 4.87 | 97 | Alternativa válida, no aislada |
| INA237AIDGSR, I2C 16-bit | id. | I ~0.25 %, V ~0.35 % | ~20–28 ms, I2C limita | No | 1.99 | 4831 | La más barata, no aislada |
| INA238AIDGST, I2C 16-bit | id. | ≈ INA237 | ≈ INA237 | No | 5.36 (marketplace) | 0 directo | Solo si vuelve stock |
| INA228 low-side reutilizado | id. + divisor | I ~0.15 %, V ~0.35 % | ~20–28 ms | No | 8.44 | 0 | Solo si ya está en mano; sin aislamiento |
| 2× AMC3301DWER + ADS131M04 | 100 V (divisor→±250 mV) / 30 A (shunt) | I ~0.3 %, V ~0.4 % | **~6.3 ms @32 kSPS** ✓✓ | Sí (incluido) | 4.12 + 7.14 | 2189 / 1172* | **Principal: aislada, rápida, <0.5 %** |
| ACS37800-030B3-SPI | ±30 A / V con divisor ext. | ~1–1.5 % ✗ | BW 1 kHz ✗ | No | 6.72 | 1960* | Descartado (lento + impreciso) |
| ACS37220-060B3 + ADC | ±60 A | ±1.5 %+offset ✗ | 150 kHz ✓ (con ADC) | Sí | 2.04 | 176* | Solo protección, no lab |
| LEM HO 25-NP-0000 + ADC | 25 A nom / 62.5 A pk | 1 % ✗ | 3.5 µs ✓ (con ADC) | Sí | 11.18 | 477* | Solo protección/monitoreo |
| Tamura L01Z050S05 + ADC | 50 A | ~0.5–1 % ✗ | µs ✓ (con ADC) | Sí | 16.08 | 145* | Caro e impreciso para lab |

\* Stock fuera de LCSC (DigiKey/Arrow vía Octopart al 2026-09-12).

## 4. Cotizaciones verificadas (qty1, USD)

| # | PN | Fuente | Precio | Stock |
|---|---|---|---|---|
| 1 | INA229AIDGSR (C2846803) | https://www.lcsc.com/product-detail/current-sense-amplifiers_texas-instruments-ina229aidgsr_C2846803.html | 5.89 | 0 |
| 2 | INA239AIDGSR (C2876522) | https://www.lcsc.com/product-detail/C2876522.html | 4.87 | 97 |
| 3 | INA237AIDGSR (C2864837) | https://www.lcsc.com/product-detail/C2864837.html | 1.99 | 4831 |
| 4 | INA238AIDGST (C4370984) | https://www.lcsc.com/product-detail/C4370984.html | 5.36 (marketplace, 12–16 d) | 0 directo |
| 5 | INA228AIDGSR (C2887910) | https://www.lcsc.com/product-detail/C2887910.html | 8.44 | 0 |
| 6 | AMC3301DWER (C2869778) | https://www.mouser.com/ProductDetail/Texas-Instruments/AMC3301DWER?qs=B6kkDfuK7%2FBE8XAstzkvNA%3D%3D (LCSC $4.12 / 2189: https://www.lcsc.com/product-image/C2869778.html) | 3.90 | 372 (Mouser) / 2189 (LCSC) |
| 7 | ADS131M04IPWR | https://octopart.com/search?q=ADS131M04 (DigiKey) | 7.14 | 1172 |
| 8 | ACS37800KMACTR-015B5-SPI (C3685912, ±15 A: insuficiente) | https://www.lcsc.com/product-image/C3685912.html | 8.30 | 1 |
| 9 | ACS37800KMACTR-030B3-SPI (±30 A) | https://octopart.com/search?q=ACS37800KMACTR-030B3-SPI (DigiKey) | 6.72 | 1960 |
| 10 | ACS37220LEZATR-100B3 | https://octopart.com/search?q=ACS37220LEZATR-100B3 (Arrow) | 2.04 | 176 |
| 11 | LEM HO 25-NP-0000 (DigiKey 398-1143-ND) | https://www.lem.com/en/product-list/ho-25np0000 — https://octopart.com/search?q=HO+25-NP-0000+LEM | 11.18 | 477 |
| 12 | Tamura L01Z050S05 | https://www.digikey.com/en/products/detail/tamura/L01Z050S05/529405 | 16.08 | 145 |
| 13 | AMC1301DWVR (C190273, reserva barata) | https://www.lcsc.com/product-detail/C190273.html | 1.70 | 4721 |

Fuentes de exactitud/BW: DS INA229/239/238 (vía fichas LCSC), DS ACS37800 Allegro
(BW 1 kHz; ESENS(I) ±1.5 %/±1 %), DS ACS37220MZ Allegro (ESENS ±1.5 %, BW 150 kHz),
página LEM HO 25-NP-0000 (1 %, 62.5 A pk), specs Mouser AMC3301DWER (BW 334 kHz),
Octopart (precios/stock d–f).

## 5. Recomendación

**Principal — cadena aislada 2× AMC3301DWER + ADS131M04IPWR.**
Silicio ≈ $15.4 (2×4.12 + 7.14) + shunt 2 mΩ 0.1 %/3 W + pasivos ≈ **$17–18/canal I+V**.
Cumple 100 V (divisor 400:1 al segundo AMC), 30 A, <0.5 % con cal 1 punto, barrido hasta
6 ms, aislamiento reforzado y stock inmediato (LCSC + DigiKey). Coherente con los 21 USD
ya cotizados para la cadena completa.

**Alternativa — INA239AIDGSR (C2876522, $4.87, stock 97) en low-side + divisor VBUS.**
Silicio ≈ $6. Rápida de implementar, <0.5 % en I, V con ~0.3 % tras divisor+cal,
barrido ≥20 ms, **sin aislamiento** (solo tierra común). Si el firmware exige 6 ms o el
panel debe flotar, no sirve: volver a la principal.

Descartar para precisión: ACS37800 (lento+1 %), ACS37220 (1.5 %), LEM HO / Tamura (1 %,
caros). INA229 solo si reaparece stock. Shunt sugerido: 2 mΩ, 0.1 %, 3–5 W, 4 hilos
(60 mV a 30 A; disipación 1.8 W).
