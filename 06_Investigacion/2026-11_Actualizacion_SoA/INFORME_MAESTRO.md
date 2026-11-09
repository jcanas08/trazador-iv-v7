# Informe maestro — Actualización técnica del Trazador I-V (noviembre 2026)

**Fecha:** 2026-11-09 · **Alcance:** literatura 2023–2026, proyectos y comerciales, cadena de
sensado 100 V/30 A, normativa y metrología, capacidades de JLCPCB y auditoría interna del proyecto.
**Método:** 5 ejes de investigación en paralelo con verificación de fuentes + auditoría propia con
recálculo numérico y Crossref. Cada eje tiene su informe en la subcarpeta correspondiente; este
documento es la síntesis y las consecuencias para el V7.

---

## Resumen ejecutivo

1. **La arquitectura del V7 es la correcta.** La carga capacitiva sigue siendo la opción de menor
   costo y mayor velocidad en 2023–2026, y es la que usan todos los trazadores de campo comerciales
   (Fluke, Seaward, Metrel, HT, EKO). El convertidor y la carga lineal se justifican solo para
   medición en línea, que es el siguiente producto (V8), no el V7.
2. **El objetivo 100 V/30 A a <100 USD no está respaldado por la literatura.** El único trazador
   <100 USD verificado es de 35 V/5 A (Machado 2025) y el de 100 V llega a 12 A por 163 €
   (Cáceres 2020). El V7 sería el primero en esa combinación, lo cual es una contribución real
   pero también un riesgo de coste que hay que declarar, no esconder.
3. **La cadena de medida recomendada es 2× AMC3301 + ADS131M04** (13,22 USD), no el INA228, si el
   alcance se mantiene en 100 V. La razón no es la exactitud sino la **simultaneidad de muestreo**:
   el INA228 convierte V e I en secuencia y eso sobreestima P un 2,3 % a 30 V, del orden del
   presupuesto de 3 %. A 72 V el INA228 directo vuelve a ser válido y cuesta 8,71 USD.
4. **El presupuesto de incertidumbre no cumple el <3 % tal como está especificado.** Da
   U(k=2) = 3,88 %, dominado por el traslado a STC (1,5 %) y la irradiancia (1,155 %), no por el
   shunt. Con G calibrada a ±1 % y traslado acotado a 1,0 % baja a 2,44 %. La conclusión práctica:
   **invertir en la celda de referencia, no en un ADC mejor.**
5. **JLCPCB sirve para el V7, pero la skill estaba desactualizada en 10 puntos y 3 eran
   peligrosos.** Anillo PTH real 0,20 mm recomendado / 0,15 absoluto (la skill decía 0,125 y no se
   garantiza); 2 oz obliga a 0,15 mm de trace/space; y Economic PCBA sí admite THT y hasta 50
   unidades. Placa 4L 100×150 qty5 = **34,30 USD**; con envío a Colombia ≈ 51 USD.
6. **La teoría tiene erratas, no errores de física.** Se corrigieron 8 inconsistencias internas
   (energía del banco, τ de carga, muestras, potencia inicial, citas) y 6 hallazgos normativos
   (Proc. 1 ±40 %, cuatro procedimientos, subestimación del barrido, Rs sesgada, presupuesto GUM).

---

## 1. Estado del arte 2023–2026

**Fuente:** `papers/INFORME.md` (36 fuentes, 20 PDFs descargados, 8 referencias base verificadas).

### Qué se publica y con qué arquitectura

| Arquitectura | Trabajos representativos | Rango típico | Exactitud declarada | Costo |
|---|---|---|---|---|
| **Capacitiva** | Cáceres 2020, Rivai 2025, Ki 2024, JINST 2023 | 100–450 V, 1,8–12 A | Incertidumbre certificada (Cáceres) | 163 € (100 V/12 A) |
| **Lineal (Darlington/MOSFET)** | De Riso 2024 y 2024b, Madsen 2025 | 36–40 V, 10–15 A | <1 % a 3 % (RSD) | 355–700 € |
| **IGBT dual (string)** | Appana 2026 | 1500 V, 20 A | <2 % vs modelo | <35 000 INR |
| **Banco resistivo conmutado** | Machado 2025 | 35 V, 5 A | MAPE 4,40 % | <100 USD |
| **Convertidor DC-DC** | Muñoz 2024, Rhiat 2026, Labiod 2025 | 22–300 W | −1,3 % vs SMU (Muñoz) | <15 € (buck) |
| **Cuatro cuadrantes** | Solo SMU de laboratorio | ≤14 V/250 mA en analizadores | Referencia | Prohibitivo |

### Veredicto

- La **carga capacitiva** es la mejor relación costo/exactitud/velocidad para un instrumento
  portátil; su límite es el tiempo de barrido y la incapacidad de medir en línea.
- La **medición en línea** es el frente activo: De Riso con desconexión momentánea (MOSFET +
  bypass) y Appana con IGBT dual no intrusivo a 1500 V/20 A. Ambos renuncian al capacitor y son
  el patrón para el V8.
- **Ningún trabajo 2023–2026 cumple 30 A en módulo individual con <100 USD y menos aún con
  incertidumbre calibrada a 100 V/30 A.** La combinación del V7 es un hueco real de la literatura.
- A 30 A un shunt de 5 mΩ disipa 4,5 W; el banco de 6900 µF/100 V y la cadena de 30 A son los
  candidatos a dominar el BOM, no el ADC.

### Verificación de la línea base

Siete de las ocho referencias base coinciden en DOI, volumen y páginas. **Spertino et al. 2015
estaba mal citado**: el DOI `10.1016/j.solener.2015.07.041` pertenece a Ajanovic y Haas; el correcto
es `10.1016/j.solener.2015.06.032`, *Solar Energy* 119:461–473, con Murtaza y Chiaberge como
coautores. Ya corregido en `METODOS_MEDICION_IV.md` y en la biblioteca (P-0018).

---

## 2. Proyectos abiertos y equipos comerciales

**Fuente:** `proyectos/INFORME.md` (8 proyectos abiertos, 7 comerciales, 36 fuentes).

### Proyectos abiertos

| Proyecto | Arquitectura | Rango | Costo | Estado |
|---|---|---|---|---|
| IV Swinger 2 (Satterlee) | Capacitiva, UNO + MCP3202 12 bit | **80 V/10 A/450 W** | ~50 USD | v2.8.2 (2023), commit 2025, 2 issues |
| Casado 2022 (HardwareX) | Capacitiva 2200 µF, RPi4 + AD2 | 200 V/20 A | 1 152 € | Publicado, OSHWA |
| De Riso 2024 | Lineal Darlington, dsPIC33EP | 40 V/10 A | 355 € | Medición en línea |
| Machado 2025 | Banco R por relés, Arduino Mega | 35 V/5 A | <100 USD | 45 s, MAPE 4,4 % |
| Cáceres 2020 | Capacitiva, Tiva C + LabVIEW | 100 V/12 A | <200 € | Incertidumbre certificada |
| **PVTrace 2026** | Capacitiva 6,6 mF, ESP32, 2 ADC 12 bit | **100 V/20 A** | **~192 USD** | **TRL 3, sin prototipo** |

**No existe IV Swinger 3.** El repositorio no tiene tag, carpeta ni hardware v3; la única mención
es una errata en el README. Última release v2.8.2 (jun-2023), último commit mar-2025.

### Equipos comerciales (precios verificados 2026-11-09)

| Equipo | Arquitectura | Rango | Exactitud | Precio |
|---|---|---|---|---|
| Fluke PVA-1500T2 | Capacitiva | 1500 V; 30 A (<19 % ef.) / 10 A (≥19 %) | ±(0,5 %+0,25 V); ±(0,5 %+0,04 A) | 15 051 USD (13 250 TestEquity) |
| Fluke PVA-1500HE2 | Capacitiva reforzada | 1500 V/30 A | ídem | 18 961 USD |
| Seaward PV:1525-IV | Capacitiva | 1500 V/25 A | no publicada | 3 305 GBP |
| HT I-V500w | Capacitiva | 1500 V/10 A o 1000 V/15 A | ±(0,5 %+2) V; ±(1,0 %+2) I | 4 500–6 325 USD |
| HT I-V600 | Capacitiva | 1500 V/40 A | no publicada | 12 000 USD |
| **Metrel MI3109** | Capacitiva | n.d. | n.d. | **1 326 GBP** |
| EKO MP-160 | Carga electrónica | 300 V/10 A | ±0,5 % FS | cotización |
| Uni-T UT673PV+ | **MPPT, sin curva** | 150 V/20 A | ±(1,0 %+10) Pmax | ~47 € |

**El trazador comercial completo más barato verificado es el Metrel MI3109 (1 326 GBP)**, no los
~2 400 USD que asumía la línea base de septiembre. El PVA-1500T2 se limita a 10 A con módulos de
alta eficiencia porque su capacitancia dificulta el barrido: es el argumento técnico que respalda
el banco conmutado del V7 y fija el requisito de tiempo.

### Brechas y ventajas del V7

**Nos superan en:** medición en línea (De Riso, Appana), número de puntos y throughput (Fluke),
certificación IEC y exactitud publicada (comerciales), madurez de software (Sensors 2021).

**Ventajamos en:** costo (1 326 GBP vs <100 USD), rango 30 A en un instrumento de bajo costo
(ningún abierto lo tiene), cadena de medida moderna con aislamiento y muestreo simultáneo, y
trazabilidad (CSV + STC + presupuesto de error) que ningún instrumento <1 000 USD publica.

**El competidor real es PVTrace 2026** (100 V/20 A, 6,6 mF, ESP32, ~192 USD, CERN-OHL-S). Está en
TRL 3 y su README admite aislamiento sin verificar; hay que seguirlo y diferenciarse por los 30 A,
el aislamiento y la validación publicada.

---

## 3. Cadena de sensado 100 V / 30 A

**Fuente:** `sensado/INFORME.md` (stock y precio consultados 2026-11-09).

### Comparativa

| Cadena | Exactitud | Velocidad (200 pts) | Aislamiento | Silicio q1 | Veredicto |
|---|---|---|---|---|---|
| INA228 + divisor + shunt low-side | ±0,05 % / ±1 µV | ~30 ms (6,7 kSPS) | **0** | 6,78 USD | No cumple a 100 V |
| INA229/239/238/237 | 0,05–0,3 % | ~22 ms (9 kSPS) | **0** | 1,83–5,80 USD | Solo INA237 por stock; no aísla |
| **2× AMC3301 + ADS131M04** | **±0,2 % / ±150 µV** | **6,25 ms (32 kSPS)** | **4,25 kVrms** | **13,22 USD** | **Recomendada** |
| ACS37800 | ±1,9 % | 200 ms (1 kHz) | 5 kV | 8,85 USD | Descartada |
| LEM HO 25-NP + ADC | ±1 % | limitada por ADC | inherente | 11,18 USD | Solo protección |

### Por qué la simultaneidad decide

Con 2200 µF y 30 A, `dV/dt = 13,6 mV/µs`. Un desfase I–V de 50 µs sobreestima P un **2,3 %**; de
100 µs, un **4,5 %**. Corregirlo en firmware con `V(t+Δt) = V(t) + I·Δt/C` deja ~0,5 % residual
porque C es un electrolítico ±20 %. El ADS131M04 muestrea 4 canales a la vez y elimina el problema;
el INA228/239 convierten en secuencia.

### Fallos de BOM detectados

| Parte | Problema | Sustituto |
|---|---|---|
| HF105F (C2976768) | Máx. 28 VDC / 20 A; **no conmuta 100 VDC**. Es la variante de bobina **5 V**, no 12 V | IRFP4568PBF (150 V, 171 A, 5,9 mΩ) + TLP5702 + B1212S-1WR3 = 4,47 USD |
| HF49FD (C28975) | A 100 VDC solo corta 0,3 A | Solo relé de señal |
| VS-25TTS16 | **Stock 0** en las 6 variantes | TYN1225RG-JSM (25 A/1200 V, 0,38 USD) para pulso |
| HFD4/5-S1R y HFD4/12 | **Stock 0** | Buscar alternativa o eliminar |
| B0505S-1WR3 | Aísla **1500 VDC**, no 3 kVDC | AMC3301 con DC/DC integrado lo elimina |
| RD 10 Ω/100 W | Dimensionada para 26 J; a 100 V son **34,5 J** | Verificar o subir a 150 W |

### Decisión

- **100 V:** 2× AMC3301DWER (C2869778, 3,19 USD) + ADS131M04IPWR (C2862562, 4,68 USD) + shunt
  2 mΩ 5 W (C154709, 0,88 USD). Bloque 13,22 USD q1 / 10,19 USD q100.
- **72 V:** INA228 + shunt 1 mΩ, 8,71 USD, con tierra común y envolvente cerrada.
- **Riesgo de stock:** ADS131M04 743 uds en LCSC y 0 en DigiKey (1 840 en tránsito al 10-11).
  Alternativa: ADS131M08IPBSR (9 283 uds, 4,37 USD).

---

## 4. Normativa y metrología

**Fuente:** `normativa/INFORME.md` (19 fuentes, 9 fórmulas auditadas, script de presupuesto).

### Requisitos que aplican

| Norma | Exigencia | Cláusula |
|---|---|---|
| IEC 60904-1:2020 | V/I con incertidumbre ≤0,2 % de Voc e Isc; 4 hilos; G 800–1 200 W/m²; G estable ±1 %; T ≤1 °C | 4.2, 4.4, 5 |
| IEC 61829:2015 | ±1 % de Voc e Isc con cables independientes; barrido rápido frente a G y lento frente al establecimiento; **G ≥700 W/m²** para STC; T backsheet ±1 °C; análisis de incertidumbre | 4.3, 5.3 |
| IEC 60891:2021 | **Cuatro procedimientos**; el Proc. 1 es válido dentro de **±40 %** de G2 | 4.1–4.5 |
| IEC 62446-1 | Curva I-V = ensayo Categoría 2; Anexo D interpreta curvas | 7.2, Anexo D |
| IEC 61724-1 | No es norma de trazadores; por analogía, Clase A: G ≤2 %, T ±1 °C | 4, 8 |
| IEC 61010-1 | No hay CAT específica FV; a 100 V/PD2, 0,13–0,61 mm según red. Equipos PV: CAT III 1000 V DC | 6.7, Tabla 6 |

**Ninguna norma fija mínimo de puntos ni tiempo máximo.** Los 200 puntos y 100 ms del V7 son
requisito de diseño propio; la práctica publicada pide ≥50 puntos en 20–100 ms (Cáceres 2020).

### Errores de la teoría corregidos

| # | Error | Corrección |
|---|---|---|
| 1 | Proc. 1 válido a ±30 % | **±40 %** |
| 2 | Dos procedimientos descritos mal, uno omitido | **Cuatro**: algebraico, B1/B2, interpolación, modelo de un diodo |
| 3 | `t ≈ C·Voc/Isc` = 23 ms a 100 V/30 A | La regla supone I constante; con `C ≈ 0,55·t·Isc/Voc` son **42 ms**. La simulación propia da 25 ms con Rs=0,5 Ω |
| 4 | `Rs ≈ −dV/dI` en Voc | Falta restar `Ns·n·Vt/Isc` (≈210 mΩ en módulo de 60 células) |
| 5 | Presupuesto GUM = 2,22 % | Con traslado a STC y G ±2 %: **3,88 %**. No cumple <3 % |
| 6 | Energía del banco 26 J | **34,5 J** a 100 V (26 J corresponde a 87 V) |

### Presupuesto de incertidumbre (caso completo)

| Fuente | u estándar | Contribución |
|---|---|---|
| Traslado a STC (IEC 60891) | 1,500 % | 1,500 % |
| Irradiancia ±2 % | 1,155 % | 1,155 % |
| Shunt 1 mΩ 0,5 % | 0,289 % | 0,289 % |
| NTC ±1 °C (γ=0,35 %/°C) | 0,202 % | 0,202 % |
| Interpolación MPP | 0,173 % | 0,173 % |
| Repetibilidad (tipo A) | 0,150 % | 0,150 % |
| Divisor 2×0,1 % | 0,058 % | 0,058 % |
| Ganancia INA228 | 0,029 % | 0,029 % |
| Offset + cuantización | 0,002 % | 0,002 % |
| **u combinada** | | **1,94 %** |
| **U (k=2)** | | **3,88 %** |

**Para cumplir <3 %:** G ≤1 % y traslado ≤1,0 % → **U = 2,44 %**. No se arregla con un ADC mejor.

---

## 5. JLCPCB: capacidades y costos reales

**Fuente:** `jlcpcb/INFORME.md`, `CAPACIDADES_JLCPCB_2026.md`, `CHECKLIST_DFM_TRAZADOR.md`.

### Capacidades que afectan al V7

| Parámetro | Vigente 2026 | Lo que decía la skill |
|---|---|---|
| Placa 4 capas máx. | **663 × 593 mm** | no lo decía (decía 500×400 para 2 capas) |
| Trace/space 1 oz multicapa | **0,09 mm** | 0,09 mm (correcto) |
| Trace/space **2 oz** | **0,15 mm** | no lo decía |
| Anillo PTH multicapa 1 oz | **0,20 rec. / 0,15 abs.** | **0,125 mm** (no garantizado) |
| Economic PCBA | **una cara, SMT + THT, 0402, IC 0,4 mm, 2–50 pcs** | solo SMD, 0201, mínimo 5 |
| Standard PCBA | doble cara, 01005, 0,35 mm, BGA 0,3 mm, 2–80 000 pcs | ídem aproximado |
| Fee extended | **3,07 USD Economic / 1,53 USD toda parte en Standard** | 3 USD por extended |
| Serigrafía | **alto ≥1,0 mm**, línea ≥0,15 mm | alto 0,8 mm |

**Tres puntos peligrosos:** el anillo de 0,125 mm que la skill permitía no está garantizado; 2 oz
obliga a 0,15 mm de trace/space (no 0,09); y Economic no admite castellated, gold fingers ni edge
plating. Los tres afectan directamente a un PCB de potencia con barrera galvánica.

### Costos reales (cotizador oficial, 2026-11-09)

| Variante | Qty 5 | Qty 10 |
|---|---|---|
| 4L 100×150, 1,6 mm, verde, HASL, 1 oz | **34,30 USD** | 43,50 USD |
| ídem + ENIG | 52,60 USD | — |
| ídem + 2 oz exterior | **72,40 USD (+111 %)** | 86,60 USD |
| Stencil sin marco 380×280 | 7,22 USD | — |
| Envío Colombia 0,38 kg (Global Standard, 14–18 d) | 16,74 USD | 23,17 USD |
| **Total qty 5 por vía económica** | **≈51 USD** | ≈67 USD |

El ensamble no tiene cotización real sin Gerbers/BOM. La fórmula tarifaria y un ejemplo con
supuestos (120 uniones SMT, 6 THT, 30 partes, 10 extended) dan ≈46,7 USD Economic / ≈98,7 USD
Standard **más componentes**; es una estimación, no una cotización.

**Decisión de diseño:** 1 oz y polígonos anchos; 2 oz solo si la caída a 30 A no cierra (cuesta
+38 USD por 5 placas). Anillo PTH a 0,25 mm en todo el diseño.

---

## 6. Qué cambia en el V7

### Decisiones cerradas o recomendadas

| ID | Decisión | Estado |
|---|---|---|
| D-003 | Sensor: AMC3301+ADS131M04 a 100 V (13,22 USD) / INA228 a 72 V (8,71 USD) | Recomendada, pendiente de alcance |
| D-009 | Conmutación: MOSFET IRFP4568PBF + TLP5702 + B1212S (4,47 USD), no HF105F | Recomendada |
| D-005 | JLCPCB/LCSC como proveedor; verificación de BOM obligatoria | Cerrada |
| — | Anillo PTH 0,25 mm; 1 oz; Economic PCBA una cara | Cerrada por capacidad del fabricante |
| — | Presupuesto de error: G ≤1 % y traslado ≤1 % para cumplir <3 % | Cerrada |

### Acciones inmediatas

1. **Fijar el alcance 72 V vs 100 V** (decisión del usuario). Arrastra sensor, banco, aislamiento y
   costo: 8,71 vs 13,22 USD en el bloque de medida, más envolvente y barrera.
2. **Reescribir el BOM** con las partes verificadas y los sustitutos; eliminar los 6 `EST` y las
   partes sin stock (HFD4, VS-25TTS16).
3. **Actualizar REQUISITOS_V7.md** con el tiempo de barrido real (42 ms conservador, no 23), la
   energía de 34,5 J y el presupuesto de 3,88 %.
4. **Añadir al plan de validación** la incertidumbre del traslado y la calibración de G; sin eso el
   <3 % es una afirmación no defendible.
5. **Seguir PVTrace 2026** y diferenciar el V7 por 30 A, aislamiento y validación publicada.

### Lo que no cambia

- La topología capacitiva conmutada.
- La corrección a STC en PC (no en el MCU).
- El rango de 200 puntos por barrido.
- La decisión de V8 (string 1500 V) como producto separado.

---

## 7. Riesgos vivos

| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| El alcance 100 V encarece el instrumento por encima de 100 USD | Media | Alto | Aceptar 72 V o vender el V7 como instrumento de 2 placas |
| Stock único del ADS131M04 | Media | Alto | Segunda fuente ADS131M08; comprar 10 uds antes de congelar |
| La irradiancia domina el error y no hay celda calibrada | Alta | Alto | Comprar celda de referencia o piranómetro con certificado |
| El banco de 6900 µF no cabe o cuesta | Media | Medio | 2200 µF cubre 22 ms a 100 V/10 A; el barrido sigue siendo válido |
| JLCPCB cambia capacidades o precios | Baja | Medio | Referencia `capacidades-2026.md` con fecha; re-verificar antes de pedir |
| El firmware V6 no sirve de base | Alta | Medio | Reescribir FSM con `micros()` y tests en host |

---

## 8. Índice de entregables

| Documento | Ruta |
|---|---|
| Literatura 2023–2026 | `papers/INFORME.md` + 20 PDFs + `fuentes.csv` + `refs.bib` |
| Proyectos y comerciales | `proyectos/INFORME.md` + `fuentes.csv` + `evidencia.json` |
| Cadena de sensado | `sensado/INFORME.md` + `fuentes.csv` + `refs.bib` |
| Normativa y metrología | `normativa/INFORME.md` + `presupuesto_incertidumbre.py` + `incertidumbre.txt` |
| JLCPCB | `jlcpcb/INFORME.md` + `CAPACIDADES_JLCPCB_2026.md` + `CHECKLIST_DFM_TRAZADOR.md` |
| Auditoría interna | `auditoria_interna/AUDITORIA_CONSISTENCIA.md` |
| Biblioteca única | `05_Biblioteca/INDICE.md` (57 documentos) |
| Decisión de sensor | `07_Diseno_V7/DECISION_SENSOR_2026-11-09.md` |
| Registro de decisiones | `00_Gestion/DECISIONES.md` |
| Roadmap | `00_Gestion/ROADMAP.md` |
