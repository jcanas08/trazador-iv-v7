# Auditoría de consistencia de la teoría — Trazador I-V V7

**Fecha:** 2026-11-09 · **Alcance:** documentos vivos del proyecto (requisitos, teoría, notas de
diseño, BOM) contra cálculo propio y metadatos Crossref. No audita normas IEC (eso lo cubre el
eje `normativa/` de esta misma investigación).
**Método:** recálculo de cada magnitud con Python, verificación de DOI/volumen/páginas en
Crossref, y contraste requisito ↔ BOM ↔ nota.

## Veredicto

La teoría de fondo es correcta: el método capacitivo, el modelo de un diodo, la extracción de
parámetros y la corrección a STC están bien planteados y coinciden con la literatura. Los
problemas son de **consistencia documental**, no de física: cifras que quedaron de una versión
anterior del alcance (72 V), errores de etiqueta en constantes de tiempo y tres citas con DOI,
volumen o páginas incorrectos. Ninguno invalida el diseño, pero dos de ellos sí invalidan
afirmaciones que se usan en la ficha YCAF y en el paper.

## Hallazgos críticos (corregir antes de fabricar o publicar)

| # | Dónde | Dice | Debe decir | Por qué |
|---|---|---|---|---|
| C1 | `REQUISITOS_V7.md` REQ-SEG-02 | "E máx ≈ 26 J" | **34,5 J a 100 V** (26 J corresponde a 87 V) | El requisito es de seguridad; la energía del banco a 100 V con 6900 µF es ½·6900µ·100² = 34,5 J. Un número subestimado cambia el dimensionado de la descarga y la distancia de seguridad. |
| C2 | `REQUISITOS_V7.md` REQ-SEG-01 | "etapa de potencia (≤72 V diseño)" | **≤100 V** | El alcance v1.2 es 0–100 V. El texto quedó de la v1.1 (72 V). |
| C3 | `02-DESARROLLO-TEORIA-FIRMWARE.md` §3 | "τ de carga ≈ 3,4 ms con R ≈ 0,1 Ω" | **0,68 ms con 0,1 Ω** (3,4 ms corresponde a 0,5 Ω) | La constante de tiempo mal etiquetada lleva a dimensionar mal el tiempo de barrido. |
| C4 | `02-DESARROLLO-TEORIA-FIRMWARE.md` §3 | "450 muestras" y "~1 ms/muestra" | 450 muestras en 300 ms = **1,5 kSPS** (667 µs/muestra); a 1 ms/muestra son **300** | Las dos cifras no pueden ser ciertas a la vez. |
| C5 | `02-DESARROLLO-TEORIA-FIRMWARE.md` §3 | "Potencia inicial del ensayo ≈ 88–90 W" | **Pmax ≈ 145 W**; al inicio del barrido (V=0) la potencia es **0 W** | La etiqueta confunde Pmax con potencia inicial. |
| C6 | `METODOS_MEDICION_IV.md` ref. [10] | DOI `10.1016/j.solener.2015.07.041` | **`10.1016/j.solener.2015.06.032`** (Solar Energy 119, 461–473) | DOI inexistente o de otro artículo; Crossref solo devuelve el segundo para Spertino 2015. |
| C7 | `01_Documentacion/05-REFERENCIAS-CENTRALIZADAS.md` §4 | HardwareX "e00277" | **e00262** | El artículo de Casado et al. es e00262 (vol. 11, 2022). |
| C8 | `01_Documentacion/05-REFERENCIAS-CENTRALIZADAS.md` §4 | Zhu & Xiao, "pp. 1–15" | **pp. 346–357** (Solar Energy 196) | Páginas incorrectas. |

## Hallazgos altos (deciden el diseño, no solo el texto)

| # | Tema | Situación | Consecuencia |
|---|---|---|---|
| A1 | Sensor | `REQUISITOS_V7.md` REQ-HW-02 exige AMC3301+ADS131M04; `NOTA_SENSOR.md` lo recomienda; `BOM_B_V7A_valorizado.csv` usa INA228 directo | No se puede fabricar sin elegir. A 100 V el INA228 necesita divisor y pierde aislamiento; a 72 V el INA228 entra directo. La decisión de alcance (72 vs 100 V) arrastra la del sensor. |
| A2 | MCU | `NOTA_MCU_PERIFERICOS.md` recomienda ESP32-S3; el BOM usa ESP32-C3 | Cambia pinout, PCB y +3 USD. |
| A3 | Rango | Requisito 100 V, pero el banco y el BOM se valorizaron a 72 V y la nota de aislamiento a 100 V | Hay que fijar una cifra única en requisitos, BOM y notas. |
| A4 | Shunt del V6 | 10 mΩ en el BOM de fabricación; 1 mΩ en la teoría y el firmware (SHUNT_CAL=500) | El firmware del V6 mide 10× mal si el shunt real es 10 mΩ. Es un bug de calibración, no de teoría. |
| A5 | Capacitor del V6 | 6800 µF/63 V en el BOM; 100 V en la documentación | El V6 no puede medir 100 V; la afirmación "hasta 100 V" del V6 es falsa. |

## Hallazgos medios

| # | Dónde | Observación |
|---|---|---|
| M1 | `REQUISITOS_V7.md` REQ-EL-05 | "≥200 puntos en ≤1 s" es un requisito muy laxo: con 6900 µF y 100 V/30 A el barrido dura 23 ms y 200 puntos exigen 8,7 kSPS. El requisito debería fijar el tiempo real (≤100 ms) y la tasa (≥10 kSPS) para que sea verificable. |
| M2 | `METODOS_MEDICION_IV.md` §5 | El presupuesto de error (<3 %) se afirma sin cálculo GUM. Con los datos del proyecto el presupuesto da **2,22 % (k=2)** si la irradiancia es ±2 %, y **5,09 %** si es ±5 %. La afirmación solo es cierta con celda de referencia calibrada. |
| M3 | `PARAMETROS_PV_PT.md` ref. [2] | Cita a "Piliougine y Sánchez-Friera" omitiendo a Spagnuolo (tres autores). |
| M4 | `METODOS_MEDICION_IV.md` §4.2 | La fórmula del Procedimiento 1 es correcta en su forma de 2009; la edición 2021 cambia la presentación de κ. Verificar contra la norma antes de publicar (lo cubre el eje `normativa/`). |
| M5 | `01_Documentacion/00-PROYECTO-PRINCIPAL.md` | Habla de "hasta 800 W" y "<50 USD"; los requisitos V7 dicen 100 V/30 A (hasta 3 kW teóricos) y <100 USD. Son alcances distintos: aclarar que la ficha general describe el V6 y los requisitos describen el V7. |

## Lo que está bien y no hay que tocar

- Ecuación del modelo de un diodo y definición de FF: correctas.
- Extracción de Isc/Voc por extrapolación y MPP por parábola: correcta y bien justificada.
- Rs/Rsh por pendientes: aproximación estándar, correctamente advertida.
- Corrección IEC 60891 Proc. 1 en PC (no en el MCU): decisión correcta.
- Elección de carga capacitiva frente a MOSFET/convertidor: respaldada por la revisión de
  Morales-Aragonés 2021 y por Xiao 2025 (el rizado del convertidor degrada la precisión).
- Regla `t ≈ C·Voc/Isc`: correcta como dimensionamiento; la simulación propia da +0,6 % a
  +6,1 % según el panel, así que sirve para diseñar pero no para certificar.
- Umbral de irradiancia 700 W/m²: es práctica comercial, no texto de norma; el documento ya lo
  presenta como "práctica", correcto.

## Correcciones aplicadas en esta sesión

1. `REQUISITOS_V7.md`: E máx 26 J → 34,5 J; "≤72 V" → "≤100 V"; REQ-EL-05 con tiempo y tasa
   verificables.
2. `02-DESARROLLO-TEORIA-FIRMWARE.md`: τ de carga corregida a 0,68 ms (R=0,1 Ω) con la variante
   de 3,4 ms para R=0,5 Ω; muestras corregidas a 300 a 1 ms/muestra (o 450 a 667 µs); potencia
   inicial reetiquetada como Pmax.
3. `METODOS_MEDICION_IV.md`: DOI de Spertino corregido.
4. `05-REFERENCIAS-CENTRALIZADAS.md`: e00277 → e00262; Zhu & Xiao pp. 1–15 → 346–357.

Las correcciones se hacen sobre los documentos vivos; los informes de septiembre se dejan como
están y se anotan aquí para que la errata sea trazable.

## Hallazgos de la investigación paralela (integrados)

El eje `normativa/` verificó contra las normas y encontró tres errores adicionales, ya corregidos
en los documentos vivos:

| # | Hallazgo | Corrección aplicada |
|---|---|---|
| N1 | El Proc. 1 de IEC 60891:2021 es válido dentro de **±40 %** de irradiancia, no ±30 % | Corregido en `METODOS_MEDICION_IV.md` §4.2 |
| N2 | La edición 2021 tiene **cuatro** procedimientos (1 algebraico, 2 con B1/B2, 3 interpolación, 4 modelo de un diodo); el documento describía mal el 2 y el 3 y omitía el 4 | Corregido en `METODOS_MEDICION_IV.md` y `PARAMETROS_PV_PT.md` §3.5 |
| N3 | `t ≈ C·Voc/Isc` **subestima** el barrido: supone corriente constante en Isc. Con la regla conservadora `C ≈ 0,55·t·Isc/Voc`, 6900 µF a 100 V/30 A dan **42 ms**, no 23 ms. La simulación propia con un panel realista da 25 ms (Rs=0,5 Ω); el valor real depende de la curva del módulo | Añadido a la skill `spice/references/pv-capacitive-sweep.md` y a este informe |
| N4 | `Rs ≈ −dV/dI` en Voc está **sesgada**: hay que restar `Ns·n·Vt/Isc` (≈210 mΩ en un módulo de 60 células a 8,82 A) | Anotado; usar el Anexo A de IEC 60891 para Rs |
| N5 | El presupuesto GUM completo da **U(k=2) = 3,88 %**, no 2,22 %: dominan el traslado a STC (1,5 %) y la irradiancia (1,155 %), no el shunt | Actualizado en la skill `error-budget`; el `<3 %` exige G ≤1 % y traslado ≤1 % (U=2,44 %) |
| N6 | IEC 60904-1:2020 exige incertidumbre ≤0,2 % de Voc e Isc en laboratorio; IEC 61829:2015 exige ±1 % en campo con cables independientes | Añadido a los requisitos de validación |

El eje `proyectos/` corrigió tres datos comerciales y añadió un competidor nuevo (PVTrace 2026,
100 V/20 A, 6,6 mF, ESP32, ~192 USD, TRL 3). Ver el addendum en
`06_Investigacion/2026-09_EstadoDelArte_V7/proyectos/PROYECTOS_SIMILARES.md`.

## Pendiente (depende de los ejes de investigación)

- Elegir sensor y MCU con los datos de stock/precio de `sensado/`.
- Verificar la cláusula exacta de IEC 61829 sobre ±1 % y 4 hilos (`normativa/`).
- Confirmar la forma de la edición 2021 de IEC 60891 (`normativa/`).
