# Checklist DFM — Trazador I-V V7 (JLCPCB, 4 capas, 100 × 150 mm)

**Versión:** 2026-11-09 · **Base:** capacidades verificadas en `CAPACIDADES_JLCPCB_2026.md`.
**Regla de oro:** toda cifra marcada **JLC** es una capacidad publicada por JLCPCB (con URL en el documento de capacidades). Las cifras marcadas **PROY** son criterios de diseño del Trazador V7 derivados de la función eléctrica — **no** son reglas de JLCPCB y deben validarse contra IEC 62109-1 / IEC 60664-1 y el ensayo real.

---

## A. Pre-vuelo del paquete de fabricación

- [ ] Un solo archivo `.zip` con Gerbers + Excellon. **Sin** PDF, DXF ni notas dentro del zip: JLCPCB las ignora (sólo lee Gerber) — *Instructions for Ordering §2*.
- [ ] **Una sola** capa de contorno. Si hay GM1, GM2, GKO y Profile, JLCPCB toma la GM de menor número e ignora el resto.
- [ ] Slots, cutouts y V-cuts **en la misma capa que el contorno**; si no, se pierden y JLCPCB no se responsabiliza.
- [ ] Capa de máscara presente y no vacía. Si falta, la placa sale **toda cubierta** de máscara.
- [ ] Ancho de línea del contorno ≈ 0.15 mm (si es mayor, se toma el centro de la línea).
- [ ] Sin vías ciegas ni enterradas (no se fabrican en el proceso estándar; el V7 es 4 capas through-hole).
- [ ] Sin ranuras rectangulares de esquinas vivas: **no soportadas**.
- [ ] Correr **JLCDFM** (<https://jlcdfm.com/>) antes de subir; es gratis e ilimitado.

## B. Reglas geométricas que el V7 toca (JLC)

| # | Ítem | Límite JLC | Objetivo V7 | Cómo se verifica |
|---|---|---|---|---|
| B1 | Trace/space, 1 oz, multicapa | 0.09 / 0.09 mm (3.5/3.5 mil) | ≥ 0.15 mm en señal; ≥ 0.20 mm en zona de potencia | DRC de KiCad con `.kicad_dru` de JLCPCB |
| B2 | Trace/space, 2 oz, multicapa | 0.15 / 0.15 mm | ≥ 0.25 mm | DRC + revisión visual |
| B3 | Anillo PTH, multicapa 1 oz | 0.20 mm rec. / **0.15 mm absoluto** | ≥ 0.25 mm en todos los PTH | Inspección de pads |
| B4 | Anillo NPTH | ≥ 0.45 mm | ≥ 0.50 mm | — |
| B5 | Taladro–taladro | 0.2 mm (vía-vía) / 0.45 mm (pad-pad) | ≥ 0.30 mm | DRC |
| B6 | Cobre a borde ruteado | ≥ 0.2 mm | **≥ 0.50 mm** (por el banco de 100 V y la humedad IP65) | DRC + capa de contorno |
| B7 | Cobre a V-cut | ≥ 0.4 mm | ≥ 0.60 mm | Si se paneliza con V-cut |
| B8 | Puente de máscara 1 oz | 0.10 mm (verde) / 0.13 mm (negro, blanco) | ≥ 0.15 mm | Revisión de máscara |
| B9 | Serigrafía a pad | ≥ 0.15 mm | ≥ 0.20 mm | DRC de serigrafía |
| B10 | Texto de serigrafía | ≥ 1.0 mm de alto, ≥ 0.15 mm de línea | 1.2 mm / 0.18 mm | Ajuste de fuentes |
| B11 | Expansión de máscara | 1:1 (LDI desde jun-2025) | 1:1, sin valores negativos | Board Setup |
| B12 | Vía tapada con máscara | ≤ 0.5 mm Ø y ≥ 0.35 mm a aperturas | Usar 0.3/0.6 mm tapada | Regla de vías |
| B13 | Ranura metalizada | ≥ 0.35 mm (multicapa), largo ≥ 2 × ancho | Usar 1.0 mm si es de aislamiento | Capa de taladros |
| B14 | Ranura no metalizada | ≥ 1.0 mm | 1.2 mm para ranuras de aislamiento | Capa mecánica |
| B15 | Espesor | 0.4–4.5 mm (≥ 2.5 mm sólo 12+ capas) | **1.6 mm** | Opción de pedido |
| B16 | Tamaño de placa | 3 × 3 mm mín.; 663 × 593 mm máx. (4 capas) | 100 × 150 mm ✔ | — |

## C. Potencia: MOSFET de 30 A, fusible, TVS y banco de 6,6 mF / 100 V

- [ ] **Cobre de potencia.** 30 A continuos no se sostienen con 1 oz y 0.5 mm de pista. Decisión de diseño: **2 oz exterior** o varios polos en paralelo entre capas. Costo medido: 2 oz lleva la placa de USD 34.30 → **72.40** a qty 5 (ver §4 de capacidades). Si el presupuesto manda, usar 1 oz con polígonos anchos y vías múltiples, y declarar la caída de tensión esperada.
- [ ] **Vías de potencia.** Mínimo JLC 0.15/0.25 mm; para corriente usar **0.3 mm de taladro / 0.6 mm de diámetro** y poner 6–10 en paralelo por cruce. Anillo resultante = 0.15 mm, el mínimo absoluto: **subir a 0.7 mm de diámetro** para quedar en 0.20 mm.
- [ ] **Ampacidad.** JLCPCB **no publica** curva de corriente. Calcular con IPC-2152 y dejar margen; el ΔT admisible del proyecto (< 20 °C) es una decisión PROY, no un dato del fabricante.
- [ ] **MOSFET de seguridad (D-009, IRFP4568PBF TO-247).** El encapsulado TO-247 tiene el drenaje en la pestaña metálica: si se atornilla a un disipador conectado a GND, el drenaje queda a GND. Aislar con mica/sil-pad y separar los pads de gate (0.6 mm de pista, sin cruzar la zona de potencia). El gate driver TLP5702 va **al otro lado de la barrera**.
- [ ] **Fusible.** Pads con anillo ≥ 0.25 mm, sin máscara encima del elemento. Si el fusible es de cartucho con clips THT, taladro ≥ 0.5 mm (recomendación JLC para que no entre estaño/máscara) y anillo ≥ 0.20 mm.
- [ ] **TVS.** Paquete SMD grande (SMC/SMB): verificar que la separación pad-pad ≥ 0.15 mm (JLC) y que el puente de máscara ≥ 0.10 mm. No violar el `pad-to-track ≥ 0.1 mm`.
- [ ] **Banco 3 × 2200 µF / 100 V (C134576, D-010, 6,6 mF).** TVS a 110 V obligatoria: el banco no tiene margen de sobretensión. Electrolíticos THT: taladros ≥ 1.0 mm, anillo ≥ 0.25 mm, paso según el componente (típ. 10 mm para snap-in). **Punto crítico 1:** la serigrafía de polaridad debe quedar a ≥ 0.15 mm del pad y no sobre la apertura, o JLCPCB la recorta y se pierde la marca. **Punto crítico 2:** separar los 3 capacitores ≥ 3 mm entre cuerpos para que el calor de soldadura no los estratifique y para que la selección de los 3 mejores del lote sea posible.
- [ ] **Descarga automática.** La resistencia de sangrado disipa; si es SMD de 2512, dejar cobre de disipación en ambas caras y **no** tapar con máscara las áreas térmicas sin necesidad.
- [ ] **Pistas sin máscara.** Si se deja cobre descubierto para disipación o para un shunt, la regla cambia: sin máscara el mínimo es **0.25/0.25 mm y sólo ENIG** (con HASL hay riesgo de corto). Aplicar ENIG si se usa esta técnica.
- [ ] **Shunt 2 mΩ + AMC3301 (D-003).** Pistas kelvin: 2 pistas separadas hasta el pad del shunt, sin cruzar la zona de corriente. Ancho mínimo 0.3 mm; no comparten cobre con la pista de 30 A. Los dos AMC3301 van uno por extremo del shunt y su lado de salida cruza la barrera por el ISO7741/ADS131M04.
- [ ] **Fusible + TVS + relé en la misma zona:** verificar que ningún taladro de montaje quede a < 0.5 mm del cobre (criterio PROY) y que las ranuras de aislamiento no corten el plano de masa de forma que quede una lengua de cobre suelta (JLC advierte de "dangling ends" que cortocircuitan por dry film).

## D. Aislamiento (AMC3301, ISO7741, DC-DC aislado)

- [ ] **Barrera galvánica continua.** Una sola línea imaginaria que separe lado primario (0–100 V, 0–30 A) de lado secundario (ESP32-S3, USB). Ninguna pista, pad, vía ni plano puede cruzarla.
- [ ] **Distancia de fuga.** Objetivo PROY: **≥ 8 mm** en superficie y **≥ 0.4 mm** de distancia de aislación en el stackup, con ranura de 1.2 mm NPTH bajo los optoacopladores y el DC-DC. Verificar contra la tabla de IEC 62109-1 para 100 V DC, grado de contaminación 2 — el valor final lo fija el estándar, no este checklist.
- [ ] **Ranura bajo el aislador.** Si se usa ranura, que sea **NPTH ≥ 1.0 mm** (JLC) y que cruce toda la barrera; si queda un puente de FR-4, la distancia se mide por el camino más corto.
- [ ] **DC-DC aislado.** Los pads de primario y secundario suelen estar a 2–4 mm: **no** agregar cobre ni vías entre ellos. Revisar que el keepout del footprint no esté siendo violado por un plano de masa.
- [ ] **Slots de aislamiento y plano de masa.** Si el plano de GND se parte en dos, definir explícitamente el puente (o la ausencia de puente). Un plano partido por una ranura sin intención deja dos masas flotantes.
- [ ] **Conectores MC4 / borneras.** THT con paso grande: taladros ≥ 1.0 mm, anillo ≥ 0.25 mm, y **sin** cobre a < 0.5 mm del borde (los MC4 se manipulan y el cobre expuesto en el borde es un punto de falla por humedad).
- [ ] **Recubrimiento / IP65.** JLCPCB no ofrece conformal coating en el flujo estándar **[NO PUBLICADO]**; el IP65/67 se resuelve con gabinete y sellado, no con la placa.

## E. Ensamble (si se pide PCBA)

- [ ] **Economic PCBA alcanza** para: 4 capas, 1.6 mm, verde, HASL o ENIG, una cara, SMT + THT, 2–50 pcs, 0402 mínimo, IC 0.4 mm, BGA 0.5 mm. **No** admite doble cara, castellated, gold fingers ni edge plating.
- [ ] Si el V7 necesita **componentes en ambas caras** → Standard PCBA (setup 25.56 una cara / 51.12 doble; feeders 1.53 por parte única; fixtures 16.42).
- [ ] **BOM:** CSV/XLS/XLSX con `Comment`, `Designator`, `Footprint`, `JLCPCB Part #`. Verificar que el header sea exacto.
- [ ] **CPL:** `Designator`, `Mid X`, `Mid Y`, `Rotation`, `Layer`; **milímetros**; una cara por fila.
- [ ] **Designators huérfanos:** el CPL no debe contener taladros de montaje, fiduciales ni test points que no estén en el BOM (JLCPCB rechaza el upload). Filtrar el CPL contra el BOM antes de subir.
- [ ] **Rotación:** revisar SOT-23/SOT-223/SOIC/QFN con el preview de JLCPCB; las partes simétricas (R, C) no delatan un error de 180°.
- [ ] **Partes extended:** cada una cuesta **USD 3.07** en Economic (USD 1.53 por parte única en Standard, sean basic o extended). Consolidar valores para reducir el número de partes únicas.
- [ ] **Preferred Extended:** si una parte está en esa categoría, no paga feeder fee en Economic — vale la pena buscar el equivalente "Preferred".
- [ ] **Fiduciales:** Economic no los exige (JLCPCB los agrega); Standard los exige.
- [ ] **Panel:** si se paneliza, ≤ 250 × 250 mm y con mouse bites (Economic no admite V-cut).

## F. Errores que JLCPCB rechaza o corrige sin avisar

| Error | Por qué falla | Prevención |
|---|---|---|
| Serigrafía sobre pads / aperturas | JLCPCB prioriza la apertura y **borra** la serigrafía; se pierden polaridades y referencias | Regla serigrafía-pad ≥ 0.15 mm; DRC de serigrafía |
| Texto < 1.0 mm de alto o línea < 0.15 mm | Ilegible; pueden ensancharlo a 0.15 mm sin consultar | Subir tamaño antes de exportar |
| Cobre a < 0.2 mm del borde ruteado | Riesgo de corto al despanelar | ≥ 0.5 mm (objetivo V7) |
| Taladro demasiado cerca del borde | Sin regla publicada para no-castellated; el borde puede despostillarse | ≥ 0.5 mm; ≥ 1 mm si es castellated |
| Capa de máscara ausente o vacía | La placa sale totalmente cubierta | Verificar el Gerber |
| Expansión de máscara negativa | Pads cubiertos, no soldables | Usar 1:1 o positivo |
| Pads THT diseñados como vías + "tented vias" | Pads tapados por máscara, imposible soldar | Marcar los pads como pads, no como vías |
| Vías ciegas/enterradas en proceso estándar | No se fabrican; desaparecen | Sólo through-hole |
| Ranuras rectangulares sin radio | No soportadas | Usar óvalo o esquinas redondeadas |
| Ranura fuera de la capa de contorno | Se pierde, y JLCPCB no se responsabiliza | Misma capa que el contorno |
| Taladro < 0.15 mm | Fuera de capacidad (0.1 mm sólo ≤ 1 mm y ENIG/OSP) | ≥ 0.2 mm |
| Anillo PTH < 0.15 mm | Vía desconectada | ≥ 0.25 mm |
| BGA con pad 0.2–0.25 mm sin ENIG | No se puede fabricar el pad | ENIG obligatorio |
| Pad SMD < 0.25 × 0.25 mm | Fuera de capacidad | Rediseñar |
| Dos taladros solapados | El taladro se desvía o se rompe la broca | Separación ≥ 0.2 mm (vía-vía) |
| Texto espejado en cara superior | Sale espejado en el producto | Texto superior derecho, inferior espejado |
| Falta capa de contorno o de taladros | Pedido **cancelado** automáticamente | Checklist de exportación |
| > 5 diseños en "Single PCB" / > 10 en "Panel by Customer" | Pedido cancelado | Un diseño por archivo |

---

## G. Checklist de una página (imprimible)

```
[ ] Gerbers + Excellon en un solo .zip, sin PDF/DXF
[ ] Una sola capa de contorno; slots y V-cut en ella
[ ] Capa de máscara presente, expansión 1:1
[ ] Sin vías ciegas/enterradas ni ranuras rectangulares
[ ] Trace/space ≥ 0.15 mm (1 oz) — ≥ 0.25 mm si 2 oz
[ ] Anillo PTH ≥ 0.25 mm en todos los pads
[ ] Cobre a borde ≥ 0.5 mm (ruteo)
[ ] Serigrafía a pad ≥ 0.20 mm; texto ≥ 1.2 mm
[ ] Polaridad de electrolíticos marcada y fuera de la apertura
[ ] Barrera galvánica: ninguna pista/vía/plano la cruza
[ ] Ranura de aislamiento ≥ 1.2 mm NPTH bajo aisladores
[ ] Vías de potencia 0.3/0.7 mm, ≥ 6 en paralelo
[ ] Shunt kelvin sin cruzar la zona de corriente
[ ] JLCDFM ejecutado, 0 errores rojos
[ ] BOM con header Comment/Designator/Footprint/JLCPCB Part #
[ ] CPL en mm, sin designators huérfanos
[ ] Economic vs Standard decidido (doble cara ⇒ Standard)
[ ] Partes extended contadas × USD 3.07 (Economic)
```

---

### Referencias de este checklist

- JLCPCB, *Rigid PCB Capabilities* — <https://jlcpcb.com/capabilities/pcb-capabilities> (consultado 2026-11-09).
- JLCPCB, *PCB Assembly Capabilities* — <https://jlcpcb.com/capabilities/pcb-assembly-capabilities> (consultado 2026-11-09).
- JLCPCB, *Instructions for Ordering* — <https://jlcpcb.com/help/article/instructions-for-ordering> (act. 2026-09-08).
- JLCPCB, *PCB Design Minesweeping – Common Mistakes* — <https://jlcpcb.com/help/article/common-mistakes-when-using-altium-designer> (act. 2026-09-09).
- JLCPCB, *PCB Assembly Cost* — <https://jlcpcb.com/help/article/40-pcb-assembly-price> (act. 2026-10-22).
- JLCPCB, *What is Castellated holes / half-holes?* — <https://jlcpcb.com/help/article/what-is-castellated-holes> (act. 2026-09-08).
