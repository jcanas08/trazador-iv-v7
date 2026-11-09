# Capacidades de fabricación y PCBA de JLCPCB — referencia 2026

**Consultado:** 2026-11-09 (UTC−05:00), sesión de navegador con verificación en vivo sobre `jlcpcb.com`.
**Convenciones:** `[NO PUBLICADO]` = el dato no aparece en la página oficial consultada; `[NO VERIFICADO]` = no se pudo comprobar en esta sesión y requiere confirmación con soporte. Los precios son **cotizaciones reales** del cotizador oficial salvo donde se indique "estimación".

---

## 0. Lectura rápida para el Trazador V7 (4 capas, 100 × 150 mm)

| Pregunta | Respuesta verificada | Fuente |
|---|---|---|
| ¿Cabe en JLCPCB? | Sí: máximo 4 capas = 663 × 593 mm (ampliado 1016 × 596 mm) | [C1] |
| Trace/space con 1 oz | 0.09 / 0.09 mm (3.5 / 3.5 mil) en multicapa | [C1] |
| Trace/space con 2 oz | 0.15 / 0.15 mm (6 / 6 mil) en multicapa | [C1] |
| Anillo PTH mín. (multicapa, 1 oz) | 0.20 mm recomendado; 0.15 mm absoluto | [C1] |
| ¿Ensambla? | Sí, Economic PCBA admite 4 capas 1.6 mm verde con HASL o ENIG, 2–50 pcs | [C2] |
| ¿Doble cara? | Sólo Standard PCBA | [C2] |
| Costo placa 4L 100×150, qty 5, 1 oz, HASL | **USD 34.30** (web) / 32.30 (desktop) | [Q1] |
| Costo placa 4L 100×150, qty 10, 1 oz, HASL | **USD 43.50** (web) / 41.50 (desktop) | [Q1] |
| Costo placa 4L 100×150, qty 5, 2 oz | **USD 72.40** (web) / 70.40 (desktop) | [Q1] |

---

## 1. Fabricación rígida FR-4

**Fuente:** <https://jlcpcb.com/capabilities/pcb-capabilities> — consultado 2026-11-09. Tablas "PCB Specifications / Drilling / Traces / Soldermask / Legend / Outline".

### 1.1 Geometría, material y acabados

| Parámetro | Capacidad vigente |
|---|---|
| Número de capas | 1–32 (1–6 = mejor relación costo/plazo) |
| Dimensiones máximas | FR4 1 capa: 606 × 510 mm · 2 capas: 670 × 600 mm (ampliado 1020 × 600) · **4 capas: 663 × 593 mm** (ampliado 1016 × 596) · 6+ capas: 656 × 586 mm. Aplica a espesor ≥ 0.8 mm; FR4 delgado ≤ 599 × 497 mm |
| Dimensiones mínimas | FR4/Rogers/PTFE: **3 × 3 mm** · Castellated/plated edges: 10 × 10 mm · Aluminio/cobre: 5 × 5 mm (válido para ≥ 0.6 mm; menos requiere revisión manual) |
| Tolerancia dimensional | ±0.2 mm (ruteo regular), ±0.1 mm (precisión), ±0.4 mm (V-score) |
| Espesor | 0.4 – 4.5 mm. Opciones FR4: 0.4 / 0.6 / 0.8 / 1.0 / 1.2 / 1.6 / 2.0 mm. **≥ 2.5 mm sólo para 12+ capas** |
| Tolerancia de espesor | ±10 % si ≥ 1.0 mm (ej. 1.6 mm → 1.44–1.76 mm); ±0.1 mm si < 1.0 mm |
| Cobre exterior (acabado) | 2 capas: 1 / 2 / 2.5 / 3.5 / 4.5 oz · **Multicapa: 1 / 2 oz** |
| Cobre interior (acabado) | 0.5 / 1 / 2 oz (0.5 oz por defecto) |
| Material | FR-4 grado A (Nan Ya, KB, Shengyi); εr 4.5 en 2 capas (7628 = 4.4; 3313 = 4.1; 2116 = 4.16) |
| Máscara de soldadura | Verde, púrpura, rojo, amarillo, azul, blanco, negro — LPI |
| Acabados superficiales | **HASL con plomo, HASL sin plomo, ENIG, OSP**. OSP no disponible en FR-4 de una cara, FPC ni aluminio. HASL no disponible en ≥ 6 capas, ≤ 0.4 mm, alta frecuencia, cobre ni FPC |
| Plata (immersion silver) | **[NO PUBLICADO]** — el cotizador sólo ofrece OSP / HASL(lead) / LeadFree HASL / ENIG |
| Impedancia controlada | 4/6/8/…/32 capas; **tolerancia ±10 %**; stackups JLC04161H-7628/3313/1080/2116… seleccionables sin recargo en el cotizador (probado: el precio no cambió al activar "Specify Stackup") |
| Prueba de impedancia | Estándar **gratuita, ±20 %**; prueba de precisión con cargo (artículo de estructuras laminadas) |
| HDI | 1/2/3-step; vía ciega láser 0.075–0.15 mm; vía enterrada 0.15–0.55 mm (ext. 0.10 mm si el dieléctrico ≤ 1.0 mm); 3/3 mil (ext. 2.7/2.7) |

### 1.2 Taladrado, vías y ranuras

| Parámetro | Capacidad |
|---|---|
| Diámetro de taladro | 1 capa: 0.3–6.3 mm · 2 capas: **0.15–6.3 mm** · Multicapa: **0.15–6.3 mm**. Microvía 0.1 mm sólo si espesor ≤ 1 mm y acabado ENIG/OSP. Ø ≥ 6.3 mm se rutea |
| Tolerancia de taladro | PTH: **+0.13 / −0.08 mm** · Press-fit: ±0.05 mm (0.55–2.0 mm, ENIG multicapa, sólo circular) · Ranura metalizada: +0.13/−0.08 · Ranura no metalizada: ±0.2 mm |
| Tolerancia de posición | **±0.075 mm** |
| Recubrimiento promedio del barril | 18 µm |
| Vía mínima (taladro/diámetro) | **0.15 / 0.25 mm** estándar; 0.1 / 0.2 mm sólo ≤ 1 mm + ENIG/OSP. El diámetro debe superar al taladro en 0.1 mm (0.15 preferido) |
| Taladro no metalizado mín. | 0.50 mm (dibujar en mechanical/keepout) |
| Ranura metalizada | 2 capas: ≥ 0.5 mm · Multicapa: ≥ 0.35 mm; largo ≥ 2 × ancho |
| Ranura no metalizada | ≥ 1.0 mm (en GM1/GKO) |
| Separación taladro-taladro | Vía-vía ≥ 0.2 mm; pad-pad ≥ 0.45 mm |
| PTH recomendado | ≥ 0.5 mm para evitar máscara/estaño dentro del hueco |
| Castellated (medio taladro) | Ø ≥ 0.5 mm · taladro a borde ≥ 1 mm · taladro-taladro ≥ 0.5 mm · placa ≥ 10 × 10 mm · espesor ≥ 0.6 mm · **costo extra**; sin marcar "Yes" se fabrica con proceso ordinario sin garantía de calidad |
| Plated edges | ≥ 10 × 10 mm, ≥ 0.6 mm, sólo ENIG (no HASL), ≥ 3 interrupciones |
| Blind slot | Ancho ≥ 1.0 mm, profundidad ≥ 0.2 mm, anillo ≥ 0.3 mm, seguridad ≥ 0.2 mm, resto ≥ 0.2 mm; FR4 2–32 capas ≥ 0.8 mm |
| Backdrill | FR4 4–32 capas ≥ 0.8 mm; taladro 0.2–0.5 mm; backdrill típ. +0.2 mm; dieléctrico restante ≥ 0.15 mm |
| Ranuras rectangulares sin esquinas redondeadas | **No soportadas** |

### 1.3 Trazas, máscara y serigrafía

| Parámetro | Capacidad |
|---|---|
| Trace/space 1 oz | 1–2 capas: **0.10/0.10 mm** (4/4 mil) · Multicapa: **0.09/0.09 mm** (3.5/3.5 mil); 3 mil aceptable en fan-out de BGA |
| Trace/space 2 oz | 2 capas: 0.16/0.16 mm · Multicapa: **0.15/0.15 mm** |
| Trace/space 2.5 / 3.5 / 4.5 oz | 2 capas: 0.20 / 0.25 / 0.30 mm |
| Tolerancia de ancho de pista | ±20 % (0.10 mm → 0.08–0.12 mm) |
| Anillo PTH | **≥ 0.20 mm recomendado**. 2 capas 1 oz: 0.25 rec. / **0.18 absoluto**; 2 oz: 0.254. Multicapa 1 oz: **0.20 rec. / 0.15 absoluto**; 2 oz: 0.254 |
| Anillo NPTH | ≥ 0.45 mm recomendado (permite retirar 0.2 mm de cobre alrededor) |
| BGA | Pad 0.2–0.25 mm exige ENIG; pad-traza ≥ 0.1 mm (0.09 en multicapa) |
| Pad SMD mínimo | 0.25 × 0.25 mm; separación pad-pad (redes distintas) ≥ 0.15 mm |
| Pista cubierta por máscara ("trace coils") | 0.15/0.15 mm (1 oz); sin máscara: 0.25/0.25 y **sólo ENIG** |
| Vía a traza / PTH a traza / NPTH a traza | 0.2 / 0.28 (0.35 rec.) / 0.2 mm |
| Expansión de máscara | **1:1** (equipo LDI renovado en junio 2025); separar ≥ 0.09 mm de pistas vecinas |
| Puente de máscara | 1 oz: 0.10 mm (verde, rojo, amarillo, azul, púrpura) / 0.13 mm (negro, blanco) · 2 oz: 0.20 mm |
| Vía tapada con máscara | ≤ 0.5 mm de diámetro, sin aperturas, ≥ 0.35 mm a otras aperturas |
| Via-in-pad | Epoxi o pasta de cobre, 0.15–0.55 mm; por defecto en ≥ 6 capas |
| Serigrafía — línea | ≥ 0.15 mm |
| Serigrafía — altura de texto | **≥ 1.0 mm (40 mil)**; ratio ancho:alto 1:6 |
| Serigrafía a pad | ≥ 0.15 mm. Si la serigrafía cae sobre una apertura, **se prioriza la apertura** y se recorta la serigrafía (salvo nota en Remark) |

### 1.4 Contorno, slots y panelización

| Parámetro | Capacidad |
|---|---|
| Ruteo — cobre a borde | **≥ 0.2 mm**; tolerancia ±0.2 mm (regular) / ±0.1 mm (precisión) |
| Ruteo — cobre a ranura | ≥ 0.2 mm |
| Precisión alta | Requiere ≥ 50 × 50 mm y 3 taladros de herramienta ≥ 1.5 mm en esquinas distintas |
| V-cut — cobre a borde | **≥ 0.4 mm**; tolerancia ±0.4 mm; espesor ≥ 0.6 mm; ángulo 25° |
| V-cut — panel | 70 × 70 a 475 × 475 mm; separación entre V-cuts ≥ 2 mm (3 recomendado) |
| Mouse bites | Cobre a borde ≥ 0.2 mm; separación entre placas 1.6 o 2 mm; borde de herramienta ≥ 3 mm (**5 mm para SMT en JLCPCB**, taladros de 2 mm y fiduciales de 1 mm centrados a 3.85 mm del borde); Ø mouse bite 0.5–0.8 mm; separación 0.2–0.3 mm; pestaña ≥ 4 mm (5 mm con mouse bites) |
| Panel con espacio | Separación entre placas ≥ 2 mm |
| Panelizado por JLCPCB | Se paneliza con **V-cut** y sólo formas rectangulares/circulares. "Single PCB" admite ≤ 5 diseños; "Panel by Customer" ≤ 10 diseños |
| Placa > 200 × 250 mm | Se produce, pero si no se alcanza la cantidad se envían las buenas y se reembolsa la diferencia |

---

## 2. PCBA: Economic vs Standard

**Fuente:** <https://jlcpcb.com/capabilities/pcb-assembly-capabilities> — consultado 2026-11-09. Tabla "PCB Assembly Technical Capabilities".

| Característica | Economic PCBA | Standard PCBA |
|---|---|---|
| Tipo de ensamble | **Una cara** (SMT y THT) | Una y **doble cara** (SMT y THT) |
| Capas de PCB | **2, 4, 6** | 1–32 |
| Espesor | **0.8 – 1.6 mm** | Sin límite |
| Tamaño placa individual | **10 × 10 a 470 × 500 mm** | **70 × 70 a 460 × 500 mm** |
| Tamaño de panel | 10 × 10 a **250 × 250 mm** | 70 × 70 a 250 × 250 mm |
| Cantidad por pedido | **2 – 50 pcs** | **2 – 80 000 pcs** |
| Acabado / color | Limitado a las combinaciones de la tabla §2.1 | Sin límite |
| Formato de entrega | Placa individual, panel con mouse bites | Individual, panel con mouse bites o **V-cut** |
| Stackup | Sólo estándar; stackup especial no soportado | Todos |
| Gold fingers / castellated / edge plating | **No soportado** | Soportado |
| Edge rails / fiduciales | No necesarios | **Necesarios** |
| Paquete mínimo | **0402** | **01005** |
| Paso mínimo de IC | **0.4 mm** | **0.35 mm** |
| BGA mínimo (centro a centro) | **0.5 mm** | **0.3 mm** |
| Perfil de reflujo | 255 ± 5 °C (no ajustable) | 240 ± 5 °C |
| SPI | No | Sí |
| AOI / inspección visual | Sí / Sí | Sí / Sí |
| Rayos X | Sí (sólo ciertos paquetes, p. ej. BGA) | Sí (idem) |
| Tiempo de build | **1 – 3 días** | **≥ 4 días** |

### 2.1 Combinaciones admitidas en Economic PCBA (placa + acabado + cantidad)

| Capas | Espesor | Color | Acabado | Cantidad |
|---|---|---|---|---|
| 2 | 0.8 mm | Verde | HASL sin plomo / HASL con plomo | 2–30 |
| 2 | 1.0 mm | Verde, negro | HASL sin plomo / con plomo | 2–30 |
| 2 | 1.2 mm | Verde, negro | HASL sin plomo / con plomo | 2–30 |
| 2 | 1.6 mm | Verde | **HASL sin plomo / ENIG** (también con plomo) | 2–50 |
| 2 | 1.6 mm | Negro | HASL sin plomo / con plomo | 2–50 |
| 2 | 1.6 mm | Azul, púrpura | HASL sin plomo | 5–30 |
| 2 | 1.6 mm | Rojo, blanco | HASL con plomo | 5–30 |
| **4** | **1.0 mm** | **Verde** | **HASL** | **2–30** |
| **4** | **1.2 mm** | **Verde** | **HASL** | **2–50** |
| **4** | **1.6 mm** | **Verde** | **HASL sin plomo / ENIG** (también con plomo) | **2–50** |
| 6 | 1.6 mm | Verde | **ENIG** | 2–30 |

> Consecuencia para el V7: la combinación objetivo (**4 capas, 1.6 mm, verde, 1 oz, ENIG o HASL**) está dentro de Economic PCBA y admite hasta 50 unidades.
>
> **Discrepancia detectada:** el FAQ de ensamble (act. 2026-09-09) responde a "quiero pedir más de 30 piezas" recomendando panelizar o pasar a Standard, mientras la tabla de capacidades fija Economic en 2–50 pcs. Se reporta la tabla como fuente primaria; el límite exacto entre 30 y 50 requiere confirmación con soporte.

### 2.2 Partes: basic, preferred extended y extended

**Fuentes:** <https://jlcpcb.com/help/article/pcb-assembly-faqs> (act. 2026-09-09) y <https://jlcpcb.com/parts> — consultados 2026-11-09.

| Concepto | Dato vigente |
|---|---|
| Tamaño de la biblioteca | **757 538 partes en stock** ("700k+"); el FAQ de ensamble cita ~40k+ "kinds", 698 basic y 300k+ extended (cifra anterior, no actualizada) |
| Basic | Cargadas permanentemente en las máquinas; sin cargo de feeder |
| Preferred Extended | Antes Basic; ahora Extended pero **exentas del feeder loading fee en Economic** |
| Extended (normal) | Requieren montaje manual de feeder: **USD 3.07 por parte extended en Economic** |
| Standard | **USD 1.53 por parte única, sea Basic o Extended** (feeder loading) |

### 2.3 Tarifas de ensamble (USD)

**Fuente:** <https://jlcpcb.com/help/article/40-pcb-assembly-price> — última actualización 2026-10-22; consultado 2026-11-09. "Prices may vary slightly due to exchange rate fluctuations."

| Concepto | Economic PCBA | Standard PCBA |
|---|---|---|
| Setup fee | **8.18** | **25.56** una cara / **51.12** doble cara |
| Panel (por diseño adicional) | 8.18 × (n−1) | 25.56 × (n−1) / 51.12 doble cara |
| Stencil (interno, no se envía) | **1.53** | **8.21** una cara / **16.42** doble cara |
| Pre-reflow soldering | 0.016 / unión (1–1 000 000) | 0.016 / unión |
| SMT assembly | **0.0016 / unión** (1–100 000) | 0.0016 (≤50 000) / 0.0013 (50 001–100 000) / 0.0012 (>100 000) |
| Ensamble manual (THT) | 0.0164 / unión (≤10 000); 0.015 (10 001–30 000); 0.012 (30 001–100 000) | Idem |
| Mano de obra de soldadura | **3.58 por pedido** | 3.58 por pedido |
| Feeder loading | **3.07** por extended | **1.53** por parte (Basic o Extended) |
| Recargo por tamaño (> 650 cm²) | 57.46 | 57.46 |
| Empaque | Gratis | 0.50 + 0.00003 × área (cm²) |
| Inspección de rayos X | 1.64/pza (1–10); 0.82 (11–50); 0.49 (51–200); … | Idem |
| Handling fee | — | **≥ 14.93** (si la diferencia Economic/Standard es menor) |
| Recargo por placa individual | — | **0.48 / placa** (mínimo de ensamble SMT) |
| Confirmar colocación de partes | 0.45 | 0.45 |
| Almacenaje de stencil / fixture | — | 4.93 / 4.93 |
| Fixture (rígido) | — | 8.21 por fixture; 2 fixtures (1–29 pcs) = 16.42; 3 (30–99) = 24.63; 5 (100–199) = 41.04 |

### 2.4 Servicios y flujo

| Tema | Dato vigente | Fuente |
|---|---|---|
| THT / mixto | Soportado. Las partes marcadas "wave soldering" se sueldan manualmente: 3.58 + 0.0164/unión; **+1 día** de build | [A1] |
| Partes consignadas por el cliente | **Sí** se aceptan, consignándolas al stock de JLCPCB; requiere trámite aduanero y costo de servicio (~USD 45 para paquetes de bajo valor, según el aviso oficial) | [A5] |
| Ensamble de placas ajenas | **No** — sólo se ensambla lo que JLCPCB fabrica | [A1] |
| Revisión DFM | Herramienta gratuita JLCDFM (<https://jlcdfm.com/>) + revisión de ingeniería antes de producir; servicio "Review Before Payment" (revisa y ajusta el monto antes de pagar; reserva componentes hasta 7 días) | [A4], [A6] |
| Plazos | PCB 24 h estándar; ensamble típico **24 h tras la fabricación** (90 % de los pedidos; máx. 48 h). Build PCBA declarado: 1–3 días (Economic) / ≥4 días (Standard) | [A1], [C2] |
| BOM | CSV/XLS/XLSX con **Comment, Designator, Footprint, JLCPCB Part #** (también aceptado "LCSC Part #") | [A3] |
| CPL | **Designator, Mid X, Mid Y, Rotation, Layer**; coordenadas en **mm**; una sola capa por fila (Top/Bottom) | [A3] |
| Fiduciales | JLCPCB los agrega para SMT (Economic no los exige); en Standard son necesarios | [A1], [C2] |

---

## 3. Stencil

**Fuente:** <https://jlcpcb.com/capabilities/pcb-stencil-manufacturing> — consultado 2026-11-09.

| Parámetro | Capacidad |
|---|---|
| Tipos | Con marco y sin marco |
| Material | Acero inoxidable **304 HTA** |
| Apertura mínima | > 0.08 mm |
| Tolerancia de corte | ±0.003 mm (láser) |
| Formatos | Gerber con capa de pasta, DXF |
| Espesores estándar sin costo | 0.10 / 0.12 / 0.15 / 0.18 / 0.20 mm |
| Espesores especiales con costo | 0.03 / 0.04 / 0.05 / 0.06 / 0.08 / 0.25 / 0.3 / 0.4 / 0.5 mm |
| Dimensiones sin marco | Estándar 280 × 380 a 700 × 600 mm; custom ≤ 650 × 580 mm |
| Dimensiones con marco | Mín. 400 × 300 (área útil 240 × 140); máx. cuadrado 736 × 736 (útil 500 × 500); máx. rectangular 1500 × 500 (útil 1300 × 320) |
| Opciones | Nano-coating, step stencil (sólo con marco), electropolishing (ICs ≤ 0.5 mm y BGA), fiduciales grabados |
| Build time | Desde 12 h |

**Cotización real (2026-11-09, [Q2]):** stencil sin marco 380 × 280 mm (área útil 360 × 200), 1 unidad, espesor estándar → **USD 7.22 web / 5.22 desktop**, peso 0.96 kg.

---

## 4. Precios de referencia (cotizaciones reales del cotizador oficial)

**Fuente:** <https://cart.jlcpcb.com/quote> — consultado 2026-11-09. Configuración base: FR-4, **4 capas**, **100 × 150 mm**, 1.6 mm, verde, serigrafía blanca, HASL con plomo, 1 oz exterior, vías tapadas con máscara, prueba eléctrica volante, sin panelizar.

| Variante | Web Price | Desktop Price | Peso |
|---|---|---|---|
| Qty 5, 1 oz, HASL con plomo | **USD 34.30** | USD 32.30 | 0.38 kg |
| Qty 10, 1 oz, HASL con plomo | **USD 43.50** | USD 41.50 | 0.64 kg |
| Qty 5, 1 oz, **ENIG** | **USD 52.60** | USD 50.60 | 0.38 kg |
| Qty 5, **2 oz** exterior, HASL con plomo | **USD 72.40** | USD 70.40 | 0.38 kg |
| Qty 10, **2 oz** exterior, HASL con plomo | **USD 86.60** | USD 84.60 | 0.64 kg |
| Qty 5, "Panel by JLCPCB" (5 paneles) | USD 34.30 | USD 32.30 | 0.38 kg |

Observaciones verificadas en el cotizador:
- El **panelizado por JLCPCB no agregó recargo** en esta configuración (mismo precio que placa individual).
- Activar **"Specify Stackup: Yes"** (selección de stackup JLC04161H-…) **no cambió el precio**.
- **2 oz duplica aproximadamente el costo de la placa** a qty 5 (34.30 → 72.40, +111 %). Es el principal compromiso de costo del diseño de potencia.
- El cotizador **no ofrece** acabado de plata ni opción "paper between layers" para 4 capas.

### 4.1 Ensamble: estimación (NO es cotización)

No existe cotización PCBA real porque el V7 **no tiene Gerbers ni BOM cerrados**. A partir de las tarifas publicadas (§2.3) el cargo de ensamble se calcula así:

```
Economic = 8.18 + 1.53 + 0.45 + 3.58·(si hay THT)
         + 0.0176 · N_uniones_SMT      (0.0016 SMT + 0.016 pre-reflow)
         + 0.0164 · N_uniones_THT
         + 3.07 · N_partes_extended
         + precio_componentes_LCSC
Standard = 25.56 + 8.21 + 0.45 + 16.42(fixtures 1–29 pcs)
         + 0.0176 · N_uniones + 1.53 · N_partes_únicas
         + precio_componentes_LCSC
```

**Ejemplo ilustrativo con supuestos explícitos** (120 uniones SMT, 6 THT, 30 partes únicas de las cuales 10 extended, sin BGA): Economic ≈ **USD 46.7** + componentes; Standard ≈ **USD 98.7** + componentes. Los supuestos son del autor, no del proyecto: sirven sólo para mostrar el orden de magnitud y el peso dominante del feeder loading (en Standard, 30 × 1.53 = USD 45.9 sólo en feeders).

---

## 5. Envío a Colombia

**Fuente:** <https://jlcpcb.com/shipping> con destino **Colombia** — consultado 2026-11-09 (cotización real del estimador).

| Peso | DHL Express (3–6 d) | UPS Worldwide Express Saver (5–7 d) | FedEx Express (6–7 d) | Global Standard Direct Line (14–18 d) |
|---|---|---|---|---|
| 0.38 kg (qty 5) | USD 42.79 | USD 38.68 | USD 37.16 | **USD 16.74** |
| 0.64 kg (qty 10) | USD 52.80 | USD 50.60 | USD 52.79 | **USD 23.17** |

Restricciones: Global Standard Direct Line ≤ 1.5 kg, ≤ USD 150 y ≤ 55 × 40 cm. Sea shipment sólo desde 100 kg. Existe "My DHL/UPS/FedEx Account" con cargo de gestión de USD 2.00.

**Costo total de referencia (qty 5, 4 capas, 100 × 150, 1 oz, HASL):** 34.30 + 16.74 ≈ **USD 51.0** por Global Standard Direct Line, o ≈ **USD 71.5** por FedEx. *(Suma aritmética de dos cotizaciones reales; no incluye aranceles ni IVA de importación.)*

---

## 6. Datos no publicados o no verificados

| Dato | Estado | Qué haría falta |
|---|---|---|
| "Paper between layers" | **[NO PUBLICADO]** en el cotizador estándar de 4 capas y en las tablas de capacidades | Preguntar a soporte si existe como opción de empaque para multicapa y su costo |
| Acabado de plata (immersion silver) | **[NO PUBLICADO]** | Consultar a soporte; el cotizador sólo lista OSP, HASL(lead), LeadFree HASL y ENIG |
| Ampacidad de pistas | **[NO PUBLICADO]** | JLCPCB no publica curva de corriente; calcular con IPC-2152 y validar con el espesor de cobre elegido |
| Distancia mínima taladro–borde (no castellated) | **[NO PUBLICADO]** en las tablas consultadas | Usar ≥ 0.5 mm por criterio propio (castellated sí está publicado: ≥ 1 mm) |
| Espesor de ENIG (µm de Au/Ni) | **[NO PUBLICADO]** en las páginas consultadas | Solicitar ficha a soporte si el ENIG es crítico para contactos o wire bonding |
| Precio PCBA real del V7 | **[NO VERIFICADO]** | Requiere Gerbers + BOM/CPL; el cotizador calcula el precio al subirlos |
| Plazos de entrega puerta a puerta a Manizales | **[NO VERIFICADO]** | Depende de aduana; el sitio sólo publica días hábiles del transportador |

---

## Referencias

- [C1] JLCPCB, "PCB Manufacturing & Assembly Capabilities — Rigid PCB", <https://jlcpcb.com/capabilities/pcb-capabilities>, consultado 2026-11-09.
- [C2] JLCPCB, "PCB Assembly Capabilities", <https://jlcpcb.com/capabilities/pcb-assembly-capabilities>, consultado 2026-11-09.
- [C3] JLCPCB, "Controlled Impedance PCB Layer Stackup", <https://jlcpcb.com/impedance>, consultado 2026-11-09.
- [C4] JLCPCB, "Stencil Capabilities", <https://jlcpcb.com/capabilities/pcb-stencil-manufacturing>, consultado 2026-11-09.
- [A1] JLCPCB, "PCB Assembly FAQs", <https://jlcpcb.com/help/article/pcb-assembly-faqs> (act. 2026-09-09).
- [A2] JLCPCB, "PCB Assembly Cost: What Does the Price Include?", <https://jlcpcb.com/help/article/40-pcb-assembly-price> (act. 2026-10-22).
- [A3] JLCPCB, "How To Export BOM and Pick & Place Files From KiCad 10", <https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad> (act. 2026-09-08).
- [A4] JLCPCB, "Multi-Layer PCB Standard Laminated Structures", <https://jlcpcb.com/help/article/multi-layer-pcb-standard-laminated-structures> (act. 2026-09-08).
- [A5] JLCPCB, "Important note before consigning the part to JLCPCB", <https://jlcpcb.com/help/article/important-note-before-consigning-the-part-to-jlcpcb>.
- [A6] JLCPCB, "JLCPCB PCBA Review Before Payment Service", <https://jlcpcb.com/help/article/review-before-payment-service-for-pcba-orders> (act. 2026-09-22).
- [A7] JLCPCB, "Instructions for Ordering", <https://jlcpcb.com/help/article/instructions-for-ordering> (act. 2026-09-08).
- [Q1] JLCPCB, cotizador "Online PCB Quote", <https://cart.jlcpcb.com/quote>, consultado 2026-11-09.
- [Q2] JLCPCB, cotizador "Online SMT Stencil Quote", <https://cart.jlcpcb.com/quote> (producto SMT Stencil), consultado 2026-11-09.
- [S1] JLCPCB, "Shipping & Delivery", <https://jlcpcb.com/shipping>, consultado 2026-11-09.
