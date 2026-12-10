# Conmutación del banco V7: MOSFET, configuración y driver

> **Errata 2026-11-09 (simulación LTspice/ngspice):** la topología original (Q1 en el retorno +
> Q2/RD de banco+ a PGND) **no descarga el banco**: al abrir Q1, el banco− queda flotante y Q2/RD
> descarga el panel, no el banco. En la simulación, el banco se queda en **64 V** a 500 ms y el
> chequeo `Vbanco < 5 V` nunca pasa. La corrección (variante B) es **Q1 en el panel+** y **Q2/RD
> en el banco**; el banco baja a **0,21 V**. Ver `04_Simulacion/ltspice/V7_conmutacion/` y la
> sección 8.

**Fecha:** 2026-11-09 · **Base:** D-002 (método capacitivo), D-009 (MOSFET en vez de relé),
D-010 (banco fijo de 6,6 mF), simulación `04_Simulacion/ngspice/v7_banco_capacitivo/`,
datasheets D-0008 (TLP5702) y D-0009 (HF105F).

## 1. ¿Cuántos MOSFET y de qué tipo?

**Tres MOSFET en total:**

| Designador | Tipo | MPN | LCSC | Vds / Id / Rds_on | Precio | Stock | Función |
|---|---|---|---:|---|---:|---:|---|
| Q1a, Q1b | N-channel, 150 V, TO-247 | IRFP4568PBF | C2920 | 150 V / 171 A / 5,9 mΩ | 2,3026 | 6.966 | Corte bidireccional del banco (2 en back-to-back) |
| Q2 | N-channel, 100 V, TO-220 | IRF540NPBF | C2566 | 100 V / 33 A / 44 mΩ | 0,3657 | 97.340 | Interruptor de la rama de descarga |

- **Q1a/Q1b en back-to-back con surtidores comunes**, en el retorno de baja: el drenador de Q1a
  va al shunt (lado banco−), el drenador de Q1b va a PGND, y los surtidores se unen. Los diodos de
  cuerpo quedan enfrentados: con los dos apagados no conduce ninguno, en ningún sentido.
- **Q2 en el lado bajo de la rama de descarga:** drenador a RD (que va a banco+), surtidor a PGND.
  Cuando Q2 conduce, RD queda en paralelo con el banco y lo descarga.
- **No se usa un solo MOSFET para Q1** porque su diodo de cuerpo conduce en un sentido: o no corta
  la carga, o no protege contra polaridad inversa. El back-to-back cuesta 5,9 mΩ extra
  (0,18 V a 30 A), aceptable.

## 2. ¿El panel llega a 0 V?

**Sí, durante el barrido.** El que fija la tensión es el banco, no el interruptor: al cerrar Q1,
el condensador descargado es un cortocircuito y el panel opera en Isc. La serie solo añade:

| Elemento | R | Caída a 30 A |
|---|---:|---:|
| 2× IRFP4568 back-to-back | 11,8 mΩ | 0,35 V |
| Shunt 2 mΩ | 2,0 mΩ | 0,06 V |
| Cable/bornes | ~5 mΩ | 0,15 V |
| **Total** | **18,8 mΩ** | **0,56 V** |

Ese medio voltio es el primer punto de la curva, no un fallo: la curva es plana cerca de 0 V y
Isc se lee igual. Lo que importa es que **el banco esté descargado antes de cerrar** (REQ-MET-03).
Un relé tendría 10–30 mΩ de contacto, del mismo orden o peor.

## 3. El driver: 2× CA-IS3211VBJ, no el TLP5702

El TLP5702H exige **VCC de 15 a 30 V**; el BOM proponía 12 V. En vez de añadir un módulo de 15 V
(3,23 USD), se cambia el driver por uno que trabaja a 12 V y es mejor:

| Driver | VCC salida | Aislamiento | Iout | Entrada | Precio | Stock | Veredicto |
|---|---|---|---:|---|---:|---:|---|
| TLP5702H | 15–30 V | 5 kVrms | ±2,5 A | LED | 0,4809 | 2.888 | Necesita 15 V; fuera de spec a 12 V |
| **CA-IS3211VBJ** | **10–30 V (UVLO 8 V)** | **5,7 kVrms** | **5 A source / 6 A sink** | LED | **0,4632** | **7.858** | **Elegido** |
| CA-IS3211VCJ | 14–30 V (UVLO 12 V) | 5,7 kVrms | 5/6 A | LED | 0,4632 | 689 | UVLO 12 V: no sirve a 12 V |
| SiLM5350MBDCM | 4–30 V (UVLO 8,5 V) | 5 kVrms | 10 A | CMOS | ≈1,2 | verificar | Alternativa, entrada CMOS |
| Si8273BBD | 4,2–30 V | 2,5 kVrms | 4 A | CMOS | 4,3003 | **0** | Sin stock |
| 1ED3140MU12F | 9,6–32 V | 3 kVrms | 6,5 A | CMOS | 2,1551 | 128 | Marca, pero 3 kV y 4,6× |

**El CA-IS3211VBJ es el mejor equilibrio:** 0,46 USD, 7.858 en stock, 5,7 kVrms, 5/6 A, 70 ns de
propagación, UVLO de 8 V y VCC de 10–30 V. A 12 V queda cómodo. El **VCJ no sirve**: su UVLO es
de 12 V y a 12 V no arranca con margen.

### 3.1 Por qué dos drivers y dos fuentes de 12 V

Los dos interruptores tienen referencias distintas:

- **Q1 (back-to-back):** el surtidor común **flota** entre el shunt y PGND. El driver debe estar
  referenciado a ese surtidor común; su alimentación de 12 V también.
- **Q2 (descarga):** el surtidor está en **PGND**. Su driver y su 12 V se referencian a PGND.

Por eso van **dos CA-IS3211VBJ** y **dos módulos B1212S-1WR3** (12 V, 1 W, 1,5 kV, C55111136,
1,5012 USD, stock 115), uno por cada referencia. Compartir un solo módulo obligaría a un bootstrap
o a un driver de alta tensión, más complejo y menos robusto.

### 3.2 Conexión del driver

```
MCU GPIO ──220 Ω──► ANODE (pin 1)        VCC (pin 6) ── 12 V aislado
                    CATHODE (pin 3) ── GND   VEE (pin 4) ── surtidor de Q1 (o PGND en Q2)
                                             VOUT (pin 5) ── 10 Ω ── gate
                                                              │
                                                            10 kΩ a surtidor
```

- Entrada activa en alto: 3,3 V → 220 Ω → ánodo; cátodo a GND. Corriente ≈8 mA, dentro del GPIO
  del ESP32-S3.
- Salida: 10 Ω en serie con la compuerta y un diodo Schottky en paralelo para el apagado rápido.
  10 kΩ de compuerta a surtidor para garantizar el apagado si el driver no está alimentado.
- El CA-IS3211 tiene UVLO y mantiene la salida baja si VCC falta. Aun así, el pull-down es
  obligatorio.
- **Barrera:** el CA-IS3211 aporta 5,7 kVrms; el B1212S aporta 1,5 kV funcionales. La barrera
  efectiva es la menor (1,5 kV), suficiente para 100 V funcionales. Si se declara reforzada, hay
  que cambiar el B1212S por un módulo de 3 kV.

## 4. Secuencia de operación

1. Verificar `Vbanco < 5 V`, Q2 abierto.
2. Cerrar Q1 y adquirir los 200 puntos.
3. Abrir Q1 cuando `I ≈ 0` (Voc).
4. Cerrar Q2 y descargar por RD, vigilando `Vbanco`.
5. Abrir Q2 cuando `Vbanco < 5 V`; el bleed de 2×47 kΩ termina la descarga lenta.
6. En fallo: abrir Q1, cerrar Q2, marcar error y bloquear otro barrido hasta `Vbanco < 5 V`.

RD: 10 Ω/150 W o 2×100 W. La energía a 100 V es `½CV² = 33 J` (no 26 J); 100 W durante 5τ
(τ = 66 ms) es marginal.

## 5. Por qué no los relés del BOM viejo

| Relé | Rating real | Veredicto |
|---|---|---|
| HF105F (C2976768) | 28 VDC / 20 A; la variante LCSC es de bobina 5 V | **No conmuta 100 VDC** |
| HF49FD (C28975) | A 100 VDC solo 0,3 A | Solo señal |
| HFD4/5-S1R (C124871) | Sin stock | Descartado |
| VS-25TTS16 | Sin stock en las 6 variantes | Descartado |

El MOSFET no tiene arco DC, conmuta en cientos de nanosegundos, tiene `Rds_on` bajo y repetible y
puede interrumpir una corriente de fallo antes de que actúe el fusible. La contrapartida es el
back-to-back y el driver flotante, que ya están resueltos.

## 6. Cambios en el BOM y costo

| Cambio | Antes | Ahora | Diferencia |
|---|---|---:|---:|
| Q1 | 1× IRFP4568 (2,30) | 2× IRFP4568 (4,61) | +2,30 |
| Q2 | MOSFET genérico 1,00 | IRF540NPBF (0,37) | −0,63 |
| Driver | TLP5702H (0,48) | 2× CA-IS3211VBJ (0,93) | +0,45 |
| Alimentación del driver | AM1SS-1215S (3,23) | 2× B1212S-1WR3 (3,00) | −0,23 |
| **Neto** | | | **+1,89 USD** |

El conjunto queda en **3 MOSFET + 2 drivers + 2 módulos de 12 V** por 8,88 USD, dentro del techo.

## 7. Pasivos de la conmutación

| Elemento | Valor | Qty | Función |
|---|---|---:|---|
| R_LED1, R_LED2 | 220 Ω, 1 %, 0402 | 2 | Corriente del LED de entrada del CA-IS3211 (≈8 mA) |
| R_GS1, R_GS2 | 10 kΩ, 1 %, 0402 | 2 | Pull-down de compuerta a surtidor |
| R_G1, R_G2 | 10 Ω, 1 %, 0603 | 2 | Serie de compuerta (encendido) |
| D_G1, D_G2 | BAT54, SOD-323 | 2 | Apagado rápido, en paralelo con R_G |
| C_VCC1, C_VCC2 | 100 nF, 50 V, X7R, 0402 | 2 | Desacople cercano del driver |
| C_VCC3, C_VCC4 | 10 µF, 25 V, X5R, 0805 | 2 | Bulk del driver |
| C_B12IN1…4 | 10 µF/25 V + 100 nF, 0805/0402 | 4 | Entrada de cada B1212S |
| C_B12OUT1…4 | 10 µF/25 V + 100 nF, 0805/0402 | 4 | Salida de cada B1212S |

El detalle completo, incluidos los pasivos de los sensores, el ADC y el MCU, está en
`PASIVOS_V7.md`.

## 8. Errata de topología (simulación 2026-11-09)

La simulación de carga/descarga en `04_Simulacion/ltspice/V7_conmutacion/` encontró un fallo de
topología en la versión original:

- **Q1 en el retorno** (entre banco− y PGND) + **Q2/RD de banco+ a PGND**. Al abrir Q1, el banco−
  queda flotante; Q2/RD queda en paralelo con el **panel**, no con el banco. El panel alimenta RD
  y el banco no se descarga: **Vbanco = 64 V a 500 ms** (sigue por encima del umbral de 5 V).
- **Corrección (variante B):** **Q1a/Q1b en el panel+** (entre panel+ y banco+) y **Q2/RD en el
  banco** (banco+ → RD → Q2 → PGND). El banco baja a **0,21 V** en 690 ms y el panel queda a su
  Voc, aislado.
- Los **3 MOSFET, 2 drivers y 2 B1212S no cambian**; cambia el layout y la referencia del driver
  de Q1, que ahora flota en el surtidor común del lado alto (panel+/banco+). El CA-IS3211 (5,7
  kVrms) y el B1212S (1,5 kV) soportan ese common-mode.
- **Pendiente:** el divisor de tensión actual mide el panel, no el banco. El chequeo
  `Vbanco < 5 V` necesita un canal o divisor propio (D-013), y el fin de carga debe detectarse por
  `I≈0`, no con un tiempo fijo.

Todo esto sigue bajo **D-013 (protección y alimentación), pendiente**: no se congela el BOM ni se
fabrica hasta cerrarla.
