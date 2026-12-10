# Cadena de medida V7: AMC3301 (corriente) + AMC1311B (tensión) + ADS131M04

> **Nota 2026-12-10:** D-036 mueve el shunt de corriente a **PANEL+ (lado alto)**; las referencias
> al shunt en el retorno de este documento son históricas. La topología vigente está en
> `ARQUITECTURA_P1.md` §4.3 y `POTENCIA_V7.md` §3.

**Fecha:** 2026-11-09 · **Base:** D-003, datasheets D-0004 (AMC3301), AMC1311, AMC3330 y
D-0005 (ADS131M04). **Corrección:** el AMC3301 **no** sirve para el canal de tensión; se cambia
por el AMC1311. El ISO7741 sigue fuera.

## 1. Por qué el AMC3301 no sirve para tensión

El AMC3301 **sí es DC**: es un amplificador aislado acoplado en continua, con offset, ganancia y
ancho de banda especificados desde DC (290 kHz). Se usa en motores e inversores porque allí hay AC,
pero mide DC sin problema. El problema es otro: está optimizado para **shunts de baja impedancia**.

| Parámetro | AMC3301 | Consecuencia |
|---|---:|---|
| Corriente de polarización de entrada (`IIB`) | **−41…−24 µA** (típ. −30 µA) | Con un divisor de 10 kΩ de Thévenin, 30 µA × 10 kΩ = **300 mV** de error |
| Resistencia de entrada diferencial | **22 kΩ** | Carga el divisor; no es alta impedancia |
| Rango de entrada | ±250 mV | Para 100 V haría falta un divisor 400:1 |

Con un divisor 400:1 de 1 MΩ + 2,5 kΩ (Thévenin ≈ 2,5 kΩ), los 30 µA introducen **75 mV** de
error sobre 250 mV: **30 %**. Con 3 MΩ + 7,5 kΩ, el error sería aún mayor. Por eso el AMC3301
**no se puede usar con un divisor de alta impedancia**: está pensado para los 2 mΩ del shunt, donde
30 µA × 2 mΩ = 60 nV (irrelevante).

## 2. El chip correcto para tensión: AMC1311

| Parámetro | AMC1311BDWVR | Comentario |
|---|---:|---|
| Entrada | 0–2 V, **single-ended** | Diseñado para divisores resistivos de alta impedancia |
| Resistencia de entrada | **1 GΩ** | El divisor no se carga |
| Corriente de polarización | ±15 nA (típ. 3,5 nA) | 15 nA × 20 kΩ = 0,3 µV: despreciable |
| Ganancia | 1 | Salida diferencial ±1 V para entrada 0–2 V |
| Error de ganancia | ±1 % (AMC1311) · ±0,2 % (AMC1311B) | El no-B se calibra; el B es mejor sin calibrar |
| Offset | ±9,9 mV (no-B) · ±1,5 mV (B) | Calibrable a 0 V |
| No linealidad | 0,04 % | |
| Aislamiento | 5 kVrms reforzado, 1500 Vrms de trabajo | |
| Alimentación lado alto | **3,0–5,5 V (B)** | 3,3 V del B0303S |
| Precio / stock | **2,5983 USD / 1.540** (C783598) | Grado B, SOIC-8; más barato que el AMC3301 (3,21) |

**El AMC1311B no lleva DC/DC integrado**: hay que darle 3,3 V en el lado alto con un módulo
aislado. Se usa el **B0303S-1WR3** (C7465185, 3,3 V, 1 W, 1,5 kV, **1,0826 USD**, stock 10.993).
El consumo del lado alto es 6–8,4 mA, muy por debajo de los 303 mA del módulo.

> El B0303S es **no regulado**, pero su salida de 3,3 V ±10 % (3,0–3,6 V) queda dentro del rango
> 3,0–5,5 V del AMC1311B; no necesita LDO. La única precaución es que la carga del lado alto no
> baje de ~1 mA, y aquí es 6–8,4 mA.

**Alternativa integrada:** el **AMC3330** (C2999368, 5,0317 USD, stock 2.052) lleva DC/DC
integrado y ±0,2 % de ganancia, pero su resistencia de entrada es **0,1–1,2 MΩ**, no 1 GΩ. Con un
divisor de 10 kΩ de Thévenin, el error de carga es ~0,8–10 %: peor que el AMC1311. Se descarta
para esta aplicación; es útil cuando no se quiere una fuente aislada extra y la exactitud no es
crítica.

## 3. El divisor correcto (el del BOM estaba mal)

El BOM decía “divisor 1 MΩ / 39 kΩ”. Eso es **26,6:1**, no 400:1: a 100 V daría 3,76 V en la
entrada del AMC3301, muy por encima de ±250 mV. Con el AMC1311 el divisor correcto es:

| Parámetro | Valor |
|---|---|
| Relación | **55:1** (margen para 110 V) |
| R superior | 1 MΩ (0,1 %, 25 ppm) |
| R inferior | 18,2 kΩ (0,1 %, 25 ppm) |
| Tensión en la entrada a 100 V | 1,79 V |
| Tensión en la entrada a 110 V | 1,97 V (dentro del rango 0–2 V) |
| Corriente del divisor | ≈100 µA |
| Potencia del divisor a 100 V | ≈10 mW |
| Error de relación con 0,1 % | ≈0,1 % |
| Error de carga (1 GΩ) | ≈0,002 % |

La salida diferencial del AMC1311 a 100 V es **+0,79 V**, dentro del fondo de escala de ±1,2 V del
ADS131M04 a ganancia 1. No hace falta atenuador 2:1.

## 4. La cadena completa

```
Panel+ ──F1──┬── divisor 55:1 ──► AMC1311(V) ──┐
             │                                 │
             └── banco 3×2200 µF ──► shunt 2 mΩ ─┴─► AMC3301(I) ──┐
                        │                                          │
                        └── Q1a/Q1b ──► PGND                        │
                                                                   ▼
                                            ADS131M04 ──SPI──► ESP32-S3FH4R2
                                              ▲   ▲
                                           G (AIN2) T (AIN3)
```

| Señal | Origen | Destino | Detalle |
|---|---|---|---|
| Tensión | divisor 55:1 en los bornes | `VIN` del AMC1311 | `GND1` = panel−; 1,79 V a 100 V |
| Corriente | shunt 2 mΩ en el retorno | `INP/INN` del AMC3301 | `HGND` = lado banco del shunt; ±250 mV |
| Salida V | `VOUTP/VOUTN` del AMC1311 | `AIN0P/AIN0N` | ±1 V; sin atenuador |
| Salida I | `OUTP/OUTN` del AMC3301 | `AIN1P/AIN1N` | 0,492 V a 30 A; PGA 1 (FSR ±1,2 V) |
| Irradiancia | celda de referencia | `AIN2P/AIN2N` | 0–1,2 V |
| Temperatura | NTC/PT1000 | `AIN3P/AIN3N` | 0–1,2 V |
| Reloj | oscilador 8,192 MHz | `CLKIN` | Sin reloj el ADC no arranca |
| SPI | `SCLK/DIN/DOUT/CS/DRDY` | GPIO del ESP32-S3 | Directo, sin aislador |

**Alimentación:**

| Chip | Alimentación | Nota |
|---|---|---|
| AMC3301 (I) | `VDD` 3,3 V lado control; lado alto por DC/DC interno | `HLDO_OUT` solo 1 mA externo |
| AMC1311B (V) | `VDD2` 3,3 V lado control; `VDD1` **3,3 V aislados** del B0303S | 6–8,4 mA en el lado alto |
| ADS131M04 | `AVDD` y `DVDD` 3,3 V; `CLKIN` 8,192 MHz | Sin fuente aislada: está en el lado control |
| ISO7741 | — | **No se usa** |

### 4.1 ¿El ADC se adecua a los dos sensores?

Sí, con **ganancia 1** en ambos canales. El ADS131M04 tiene FSR diferencial ±VREF/ganancia =
±1,2 V a ganancia 1; su entrada absoluta admite AGND −1,3 V a AVDD (3,3 V), y el común de los AMC
es 1,44 V.

| Canal | Salida del sensor | FSR del ADC | Uso | Margen |
|---|---:|---:|---:|---|
| Corriente (30 A) | 0,492 V | ±1,2 V | 41 % | 2,4× hasta el clip (~73 A) |
| Tensión (100 V) | 0,79 V | ±1,2 V | 66 % | 1,5× hasta el clip (~136 V) |
| Tensión (110 V) | 0,97 V | ±1,2 V | 81 % | TVS a 110 V |

Con ganancia 2 el FSR baja a ±0,6 V: el canal de corriente se saturaría a ~36 A y el de tensión a
~85 V. Por eso **ganancia 1**, no 2. La resolución del ADC (143 nV/LSB) equivale a 8,7 µA/LSB en
corriente y 7,9 µV/LSB en tensión; el ruido dominante es el del AMC3301 (300 µVRMS de salida), no
el del ADC. El filtro recomendado por TI (1 kΩ + 10 nF por canal) y la impedancia de entrada de
300 kΩ a ganancia 1 introducen una atenuación de ~0,3–0,7 % que se elimina en la calibración.

## 5. Presupuesto de error del canal de tensión

| Fuente | Error | Comentario |
|---|---:|---|
| Resistores del divisor 0,1 % | 0,10 % | Relación; se calibra si se mide el divisor real |
| Ganancia AMC1311B | 0,20 % | Se elimina con calibración de 1 punto |
| Offset AMC1311B | 0,125 % de 2 V (2,5 mV a 3,3 V) | Se elimina con calibración a 0 V |
| No linealidad | 0,04 % | Residual |
| Ganancia ADS131M04 | 0,10 % | Incluye referencia |
| **RSS sin calibrar** | **≈0,28 %** | Dominado por la ganancia del AMC1311B |
| **RSS tras calibración de 2 puntos** | **≈0,12–0,15 %** | Si el patrón es ≤0,1 % |

El **AMC1311B** es el elegido: ±0,2 % de ganancia y ±2,5 mV de offset a 3,3 V. El RSS sin calibrar
es ≈0,28 % y baja a ≈0,12–0,15 % con calibración de dos puntos.

## 6. Por qué no otras alternativas

| Alternativa | Por qué se descarta |
|---|---|
| **AMC3301 para tensión** | 30 µA de `IIB` y 22 kΩ de entrada: error de decenas de mV con un divisor de alta impedancia |
| **AMC3330** | Integra DC/DC y tiene ±0,2 % de ganancia, pero su entrada es 0,1–1,2 MΩ: error de carga de ~1 % con 10 kΩ; además cuesta 5,03 USD |
| **AMC1311 sin fuente aislada** | No funciona: el lado alto necesita 3,3 V; el B0303S los da por 1,08 USD |
| **Divisor + ADC no aislado** | La tierra del panel y la del MCU se unen; el USB queda al potencial del panel |
| **INA228 / INA239** | 85 V de bus, sin aislamiento y conversión secuencial: 2,3 % de error en P a 30 V |

## 7. Impacto en el BOM

| Antes | Ahora | Diferencia |
|---|---|---|
| 2× AMC3301 (6,39 USD) | AMC3301 (I) 3,20 + AMC1311B (V) 2,60 + B0303S 1,08 = **6,88 USD** | **+0,49 USD** |
| Shunt 2 mΩ 5 W Bourns (1,48 USD) | Shunt 2 mΩ 5 W HoSRX, LCSC (0,66 USD) | **−0,82 USD** |
| Divisor 400:1 (1 MΩ/39 kΩ, mal) | Divisor 55:1 (1 MΩ/18,2 kΩ) | Mismo costo, valores correctos |
| Atenuador 2:1 | **No hace falta** | −0,10 USD |

El bloque de medida queda en **≈13,7 USD** y el total del BOM baja a **≈63,3 USD**. La exactitud
del canal de tensión mejora de “imposible con el AMC3301” a **≈0,15 % tras calibración**.
