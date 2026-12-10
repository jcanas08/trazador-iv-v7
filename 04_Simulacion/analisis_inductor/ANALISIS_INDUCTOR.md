# ¿Es viable un inductor en la etapa de potencia del trazador I-V?

**Proyecto Trazador I-V — UAM Manizales** · Análisis del 2026-11-09
**Alcance:** V6 (banco 6,8 mF/63 V, panel de referencia 150 W) y envolvente V7 (100 V/30 A; caso de diseño 72 V/26 A).
**Scripts:** `inductor_vs_capacitor.py`, `fig_decision.py` · **Figuras:** `comparacion_L.png`, `fig_decision_inductor.png`

## Veredicto

En el V6/V7 **no**: el inductor del MPPT no es un elemento de medición, es el elemento de transferencia de energía de un convertidor conmutado. En el trazador el elemento que recorre la curva es el banco de condensadores; añadir un inductor de potencia en esa ruta no mejora la exactitud y complica el diseño.

El inductor **sí** es el componente correcto en dos casos distintos:
1. como carga del método inductivo (barrido en µs, requiere ADC rápido u osciloscopio), y
2. como núcleo de una etapa DC-DC para medición en línea (V8), que es otro instrumento.

## 1. Por qué el MPPT lleva inductor y condensadores

En un boost/buck el inductor almacena energía en cada ciclo y el panel se mantiene **en un punto fijo** con un rizado de corriente

$$\Delta I = \frac{V_{in}\,D}{L\,f_{sw}}.$$

Ejemplo: 72 V, D = 0,5, L = 100 µH, f = 100 kHz → ΔI = 3,6 A (14 % de 26 A). Los condensadores de entrada (10–100 µF) filtran ese rizado; **no barren la curva**. El trazador hace lo contrario: mueve el punto de operación una vez por medida y el condensador es el que almacena la energía del barrido, con $I = C\,dV/dt$. Son dos funciones eléctricas distintas.

## 2. Si el inductor es la carga (método inductivo)

Está publicado y funciona: Borekci y Acar [1] usan un panel de 175 W (43,3 V / 5,43 A) con L = 0,98 mH y un MOSFET, y registran la curva con un osciloscopio en cientos de µs. Pero el dimensionamiento no escala a nuestro caso:

$$t \approx \frac{L\,I_{sc}}{V_{oc}} \quad\Longleftrightarrow\quad L \approx \frac{t\,V_{oc}}{I_{sc}}.$$

Con la integral exacta del modelo de un diodo (no la regla aproximada):

| Barrido | V6 (22,7 V / 8,8 A) | V7 (72 V / 26 A) |
|---|---|---|
| 20 ms | 47,2 mH | 51,1 mH |
| 30 ms | **70,8 mH** | **76,6 mH** |
| 45 ms | 106 mH | 115 mH |

Energía almacenada a 30 ms: 2,7 J (V6) y 25,6 J (V7), comparable a la del banco (17–25 J), pero en un inductor de 77 mH/30 A: núcleo con entrehierro, DCR de decenas a cientos de mΩ, masa del orden de kg y costo de decenas a cientos de USD. El banco de 6,9 mF/100 V del BOM cuesta ≈ 10 USD y pesa decenas de gramos. Además, el inductor hay que **desenergizarlo en cada barrido** (25 J a 26 A) con rueda libre y resistencia de descarga; el banco ya se descarga con la R de 10 Ω/100 W.

**Muestreo.** Con 10 kSPS y el barrido completo (31,2 ms), el 93 % de las muestras del método inductivo cae en V > 0,8 Voc (204 de 313 en el decil 90–100 %) y la rodilla 50–80 % recibe 10 muestras (3 %). El banco reparte ≈ 30 muestras por decil. Para extraer Rs y Pmax, el inductivo es pobre.

**Seguridad.** El barrido inductivo arranca en (Voc, 0) y termina cerca de Isc; abrir el relé con 26 A en el inductor genera un pico que el IRF630N (200 V) y el TVS de 110 V no están dimensionados para absorber sin rueda libre.

## 3. Si el inductor va en serie con el banco (filtro)

Simulación V7 con C = 6,6 mF, ESR 50 mΩ y R de lazo 50 mΩ:

| L serie | t(0,95 Voc) | V_C,max | Muestras no monotónicas |
|---|---|---|---|
| 0 (base) | 18,55 ms | 72,0 V | 0 |
| 10 µH | 19,24 ms | 72,0 V | 0 |
| 100 µH | 19,09 ms | 72,0 V | 0 |
| 1 mH | 18,37 ms | 73,5 V (+2,1 %) | 1 329 de 20 000 |

Un inductor pequeño (≤ 100 µH) es invisible para la medición; uno grande (1 mH) añade sobreoscilación y rizado de baja frecuencia. Como el panel es un elemento sin memoria y el V6 sensa VBUS en `VCD_Panels` (lado panel), el lugar geométrico V–I no se corrompe, pero el inductor no aporta nada y añade energía que hay que manejar. Regla para que sea invisible: $L \ll 10^{-3}V_{oc}t/I_{sc}$ ≈ 80 µH para 30 ms.

Si el objetivo es limitar la irrupción al cerrar el relé sobre el banco descargado, un inductor de mH tampoco es la solución: para 72 V y 6,9 mF su Z0 sería sub-ohm y la corriente pico seguiría siendo alta; una resistencia de precarga de 10 Ω es más simple y barata.

## 4. Si es para V8 en línea (DC-DC)

Ahí el inductor es el elemento correcto: un buck síncrono puede llegar a D = 0 (Voc) y D = 1 (Isc); con 72 V → 48 V, 26 A, 100 kHz y 20 % de rizado, L ≈ 31 µH/30 A (3,4 W en 5 mΩ de DCR). Pero es una etapa que procesa 1,5–2 kW continuos, con filtro de entrada, control de corriente, muestreo promediado y pérdidas: otro instrumento, no el V7 portátil.

## 5. Recomendación

- **V7:** mantener el banco de 6,6–6,9 mF; no introducir un inductor en la ruta de potencia.
- **Si se quiere explorar el método inductivo:** banco de pruebas aparte, L ≈ 5–10 mH/30 A para barridos de 2–4 ms con ADC rápido, o el montaje del artículo con osciloscopio. No en la placa V7.
- **Para EMI:** choque de modo común o ferrita, no un inductor de potencia en serie con el panel.

## Nota sobre la fuente

El preprint [1] tiene una inconsistencia: su ecuación (18) da 36 µH con sus propios números, pero usan 0,98 mH; con los parámetros del propio panel, 0,98 mH da ≈ 138 µs (coherente con el trazo), así que el error está en la ecuación, no en el montaje. Para citar, usar el dato medido del osciloscopio y no la ecuación.

## Referencias

[1] S. Borekci y N. C. Acar, «Inductor based I-V curve measurement method for photovoltaic panels,» *Engineering Research Express*, vol. 6, no. 1, art. 015066, 2024, doi: 10.1088/2631-8695/ad21c4. Preprint: doi 10.21203/rs.3.rs-2791207/v1.
[2] Proyecto Trazador I-V, «Métodos de medición de curva I-V fotovoltaica,» `06_Investigacion/2026-09_EstadoDelArte_V7/metodos/METODOS_MEDICION_IV.md`, 2026.
[3] E. Durán, M. Piliougine, M. Sidrach-de-Cardona, J. Galán y J. M. Andújar, «Different methods to obtain the I–V curve of PV modules: A review,» en *33rd IEEE PVSC*, 2008, doi: 10.1109/PVSC.2008.4922578.
[4] Y. Zhu y W. Xiao, «A comprehensive review of topologies for photovoltaic I–V curve tracer,» *Solar Energy*, vol. 196, pp. 346–357, 2020, doi: 10.1016/j.solener.2019.12.020.
[5] IEC 60904-1:2020, *Photovoltaic devices – Part 1: Measurement of photovoltaic current-voltage characteristics*.
[6] IEC 61829:2015, *Photovoltaic (PV) array – On-site measurement of current-voltage characteristics*.
