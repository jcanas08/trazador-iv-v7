# JLCPCB para el Trazador I-V V7 — informe de verificación (2026-11-09)

## Veredicto

**JLCPCB sirve para el V7 tal como está especificado (4 capas, 100 × 150 mm, 1.6 mm), pero la skill `jlcpcb` del perfil está desactualizada en diez puntos y tres son peligrosos para este diseño.** El proceso de 4 capas admite hasta 663 × 593 mm, trace/space de 0.09 mm con 1 oz y anillo PTH de 0.15 mm absoluto — más holgado en tamaño y más estrecho en anillo de lo que decía la skill. El ensamble Economic cubre la combinación del V7 (4 capas, 1.6 mm, verde, HASL o ENIG, una cara, SMT + THT, hasta 50 unidades); Standard sólo hace falta para doble cara. La decisión económica real no es el ensamble sino el cobre: **2 oz lleva la placa de USD 34.30 a 72.40 con 5 unidades (+111 %)**.

## Lo que cambió respecto de la skill

| Dato | Skill dice | Vigente 2026 | Impacto |
|---|---|---|---|
| Placa máx. 2 capas | 500 × 400 mm | 670 × 600 mm (1020 × 600 ampliado) | Era falso |
| Placa máx. 4 capas | no lo dice | 663 × 593 mm | 100 × 150 sobra |
| Trace/space 2 capas | 0.127 mm | **0.10 mm** (1 oz) | Holgura extra |
| Trace/space multicapa | 0.09 mm | 0.09 mm (1 oz) / **0.15 mm con 2 oz** | **Crítico con 2 oz** |
| Anillo PTH | 0.125 mm | **0.20 rec. / 0.18 abs. (2 capas) / 0.15 abs. (multicapa)** | **La skill permitía un anillo no garantizado** |
| Economic PCBA | 1 cara, sólo SMD, 0201, 0.5 mm, 3–5 d | **1 cara, SMT + THT, 0402, IC 0.4 mm, BGA 0.5 mm, 1–3 d** | Habilita THT en Economic |
| Standard PCBA | SMD + THT, 01005, 0.4 mm | doble cara, 01005, **0.35 mm**, BGA 0.3 mm, ≥ 4 d | — |
| Fee extended | USD 3 por parte única | **3.07 Economic / 1.53 Standard (toda parte única)** | En Standard pagan también las basic |
| Mínimo de ensamble | 5 placas | **2 placas** (Economic 2–50; Standard 2–80 000) | Prototipo de 2 |
| Serigrafía | alto 0.8 mm | **alto ≥ 1.0 mm**, línea ≥ 0.15 mm | Textos de 0.8 mm ilegibles |

Tampoco menciona las **Preferred Extended Parts** (exentas del feeder fee en Economic), el tope de **50 unidades**, ni que Economic **no admite** castellated, gold fingers ni edge plating.

## Precios (cotizaciones reales, no estimaciones)

FR-4, 4 capas, 100 × 150 mm, 1.6 mm, verde, HASL con plomo, 1 oz.

| Variante | Web | Desktop |
|---|---|---|
| Qty 5, 1 oz, HASL | **USD 34.30** | 32.30 |
| Qty 10, 1 oz, HASL | **USD 43.50** | 41.50 |
| Qty 5, ENIG | **USD 52.60** | 50.60 |
| Qty 5, 2 oz | **USD 72.40** | 70.40 |
| Qty 10, 2 oz | **USD 86.60** | 84.60 |
| Stencil sin marco 380 × 280 | **USD 7.22** | 5.22 |

Envío real a Colombia: 0.38 kg → Global Standard Direct Line **USD 16.74** (14–18 días), FedEx 37.16, UPS 38.68, DHL 42.79. 0.64 kg → 23.17 / 52.79 / 50.60 / 52.80. **Total qty 5 por la vía económica ≈ USD 51** (placa + envío, sin aranceles).

El ensamble **no tiene cotización real** porque no hay Gerbers ni BOM cerrados. Con las tarifas publicadas, un ejemplo con 120 uniones SMT, 6 THT y 30 partes únicas (10 extended) da ≈ USD 46.7 en Economic y ≈ USD 98.7 en Standard, más componentes: son supuestos míos, no del proyecto.

## Evidencia

| # | Afirmación | Fuente | Fecha |
|---|---|---|---|
| E1 | 4 capas: máx. 663 × 593 mm; mín. 3 × 3 mm | jlcpcb.com/capabilities/pcb-capabilities | 2026-11-09 |
| E2 | Multicapa 1 oz: 0.09/0.09 mm; 2 oz: 0.15/0.15 mm | ídem | 2026-11-09 |
| E3 | Anillo PTH multicapa: 0.20 rec. / 0.15 abs. | ídem | 2026-11-09 |
| E4 | Economic: 1 cara, 2/4/6 capas, 0402, 0.4 mm, 2–50 pcs | jlcpcb.com/capabilities/pcb-assembly-capabilities | 2026-11-09 |
| E5 | Feeder: USD 3.07 extended (Economic) / 1.53 toda parte (Standard) | help/article/40-pcb-assembly-price | act. 2026-10-22 |
| E6 | Precios 34.30 / 43.50 / 52.60 / 72.40 / 86.60 | cart.jlcpcb.com/quote | 2026-11-09 |
| E7 | Envío Colombia 0.38 kg: 16.74 a 42.79 USD | jlcpcb.com/shipping | 2026-11-09 |
| E8 | BOM: Comment, Designator, Footprint, JLCPCB Part # · CPL: Designator, Mid X, Mid Y, Rotation, Layer (mm) | help/article/how-to-generate-the-bom-and-centroid-file-from-kicad | act. 2026-09-08 |

## No verificado

- **"Paper between layers"** y **acabado de plata**: no aparecen en el cotizador ni en las tablas; sólo OSP, HASL y ENIG. `[NO PUBLICADO]`.
- **Ampacidad**: JLCPCB no publica curva de corriente; calcular con IPC-2152.
- **Precio PCBA del V7**: requiere Gerbers y BOM/CPL. `[NO VERIFICADO]`.

## Recomendación operativa

1. Diseñar con **1 oz** y polígonos anchos; 2 oz sólo si la caída a 30 A no cierra (+USD 38 por 5 placas).
2. Fijar el anillo PTH en **0.25 mm** en todo el diseño.
3. **Economic PCBA** para el prototipo (2–50 pcs, una cara); **Standard** sólo para doble cara o > 50 unidades.
4. Correr **JLCDFM** y aplicar `CHECKLIST_DFM_TRAZADOR.md`, en especial barrera galvánica y vías de potencia.
5. Actualizar la skill `jlcpcb`: hoy induce a diseñar con un anillo que el fabricante no garantiza.

---

*Capacidades completas: `CAPACIDADES_JLCPCB_2026.md`. Checklist: `CHECKLIST_DFM_TRAZADOR.md`. Fuentes: `fuentes.csv`, `refs.bib`, `evidencia.json`.*
