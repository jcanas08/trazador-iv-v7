# Parámetros y curvas P-V / P-T en fotovoltaica — Base teórica para el Trazador I-V V7

**Proyecto:** Trazador I-V capacitivo (6800 µF, XIAO ESP32-C3 + INA228, hasta 800 W, error < 3 %) — UAM Manizales.
**Fecha:** 2026-09-12. **Idioma:** español. **Alcance:** qué mide el barrido, cómo se extrae cada parámetro,
cómo dependen de T y G, qué firmas de falla deforma la curva, y qué debe calcular el firmware a bordo vs. el PC.

---

## 1. Curvas I-V, P-V y P-T: definiciones

### 1.1 Curva I-V
Barrido completo de puntos de operación $(V_k, I_k)$ desde cortocircuito $(0, I_{sc})$ hasta
circuito abierto $(V_{oc}, 0)$. En oscuridad sigue la ecuación del diodo; iluminada se desplaza al
4.º cuadrante por la fotocorriente $I_L$ (principio de superposición) [1]:

$$I = I_0\left[\exp\left(\frac{qV}{nkT}\right)-1\right] - I_L \quad \text{(ideal, 1.er cuadrante: } I = I_L - I_0[\exp(qV/nkT)-1]\text{)}$$

### 1.2 Curva P-V
Potencia punto a punto: $P_k = V_k \cdot I_k$. Parte de 0 en $I_{sc}$, sube a un máximo
$P_{max}$ en $(V_{mpp}, I_{mpp})$ y vuelve a 0 en $V_{oc}$. Es la curva que usan los MPPT y el
criterio de aceptación de campo (comparar $P_{max}$ corregida a STC contra placa).

### 1.3 Curvas P-T / dependencia térmica
$P_{max}(T)$ cae casi linealmente con la temperatura de celda (el silicio cristalino pierde
≈ −0.35 a −0.45 %/°C en potencia). La "curva P-T" en la práctica del trazador son dos cosas:

1. **Familia de curvas P-V parametrizadas por T** (a G constante): al subir T, $V_{oc}$ cae
   fuerte (~−2.2 mV/celda/°C), $I_{sc}$ sube levemente (+0.05 %/°C), $P_{max}$ cae.
2. **Corrección térmica del barrido a STC** (IEC 60891): trasladar la curva medida
   $(G, T_c)$ a $(1000\,\mathrm{W/m^2}, 25\,°\mathrm{C})$ para comparar contra datasheet [2].

---

## 2. Modelo de un diodo (5 parámetros)

$$I = I_{ph} - I_0\left[\exp\left(\frac{V + I R_s}{n V_t}\right)-1\right] - \frac{V + I R_s}{R_{sh}}, \qquad V_t = \frac{kT}{q}$$

| Parámetro | Significado físico | Efecto en la curva |
|---|---|---|
| $I_{ph}$ | Fotocorriente (≈ $I_{sc}$) | Escala vertical con $G$ |
| $I_0$ | Corriente de saturación del diodo | Fija $V_{oc}$; crece con T |
| $n$ | Factor de idealidad (1–2) | "Redondez" del codo |
| $R_s$ | Resistencia serie (contactos, metalización) | Aplana la zona de $V_{oc}$ (pendiente en $V_{oc}$ ≈ $-1/R_s$) |
| $R_{sh}$ | Resistencia paralelo (fugas, PID, shunts) | Inclina la zona de $I_{sc}$ (pendiente en $I_{sc}$ ≈ $-1/R_{sh}$) |

Ecuación explícita con función W de Lambert (útil en PC, no en el C3) [3]:

$$I = \frac{R_{sh}(I_{ph}+I_0)-V}{R_s+R_{sh}} - \frac{nV_t}{R_s}\,W\!\left(\frac{R_s R_{sh} I_0}{nV_t(R_s+R_{sh})}\exp\frac{R_{sh}(R_s I_{ph}+R_s I_0+V)}{nV_t(R_s+R_{sh})}\right)$$

**Extracción de parámetros:** el artículo de referencia [3] combina optimización inteligente con
la forma explícita de Lambert-W; alternativas clásicas: ajuste por mínimos cuadrados no lineal
(Levenberg-Marquardt) sobre el barrido completo, o método de 5 puntos (pendientes en $I_{sc}$ y
$V_{oc}$ + MPP). Para el Trazador: **extraer $R_s, R_{sh}$ por pendientes en el PC** (ver §4);
no ajustar el modelo completo en el ESP32-C3.

---

## 3. Parámetros estándar y fórmulas

### 3.1 Definiciones (STC: $G=1000\,\mathrm{W/m^2}$, $T_c=25\,°\mathrm{C}$, AM1.5G)

| Símbolo | Nombre | Definición / fórmula |
|---|---|---|
| $I_{sc}$ | Corriente de cortocircuito | $I(V=0)$. Proporcional a $G$ |
| $V_{oc}$ | Tensión de circuito abierto | $V(I=0)$. $\propto \ln(G)$, cae con T |
| $V_{mpp}, I_{mpp}$ | Punto de máxima potencia | $\arg\max(V\cdot I)$ |
| $P_{max}$ | Potencia pico | $P_{max} = V_{mpp}\,I_{mpp}$ |
| $FF$ | Fill factor | $FF = \dfrac{V_{mpp} I_{mpp}}{V_{oc} I_{sc}} = \dfrac{P_{max}}{V_{oc} I_{sc}}$ (0–1; c-Si típico 0.75–0.83) [1] |
| $\eta$ | Eficiencia | $\eta = \dfrac{P_{max}}{G \cdot A} = \dfrac{FF\,V_{oc}\,I_{sc}}{G\,A}$ |
| $\beta, \alpha, \gamma$ | Coef. térmicos | $\beta=\frac{1}{V_{oc}}\frac{dV_{oc}}{dT}$, $\alpha=\frac{1}{I_{sc}}\frac{dI_{sc}}{dT}$, $\gamma=\frac{1}{P_{max}}\frac{dP_{max}}{dT}$ (datasheet: %/°C) |
| $R_s, R_{sh}$ | Resistencias serie/paralelo | De pendientes: $R_{sh}\approx -\left.\frac{dV}{dI}\right\|_{I_{sc}}$, $R_s\approx -\left.\frac{dV}{dI}\right\|_{V_{oc}}$ |

### 3.2 $FF$ y eficiencia (PVEducation [1])
El $FF$ mide la "cuadratura" de la curva: área del rectángulo máximo $(V_{mpp},I_{mpp})$ sobre el
rectángulo $V_{oc}\times I_{sc}$. Células de mayor $V_{oc}$ admiten $FF$ teórico mayor porque la
zona redondeada pesa menos. $FF$ bajo con $V_{oc}, I_{sc}$ normales ⇒ sospecha de $R_s$ alta o
$R_{sh}$ baja, no de baja irradiancia.

### 3.3 Dependencia con irradiancia $G$ (a T constante)

$$I_{sc}(G) \approx I_{sc,STC}\cdot\frac{G}{1000}, \qquad
V_{oc}(G) \approx V_{oc,STC} + nN_sV_t\ln\!\left(\frac{G}{1000}\right), \qquad
P_{max} \propto G\ (\text{aprox. lineal})$$

### 3.4 Dependencia con temperatura (coeficientes del datasheet)

$$X(T_c) = X_{STC}\,[1 + c_X\,(T_c - 25)], \quad X \in \{V_{oc}, I_{sc}, P_{max}\}$$

Valores típicos c-Si: $\gamma \approx -0.35$ a $-0.45\,\%/\mathrm{°C}$,
$\beta \approx -0.27$ a $-0.35\,\%/\mathrm{°C}$, $\alpha \approx +0.04$ a $+0.06\,\%/\mathrm{°C}$.

### 3.5 Corrección a STC (IEC 60891, rev. 2021) [2]
La comparativa de Piliougine, Sánchez-Friera y Spagnuolo [2] evalúa los procedimientos de la norma
frente a alternativas bilineales. La edición 2021 define **cuatro**:

- **Proc. 1:** corrección algebraica con $R_s$, $\kappa$, $\alpha$ y $\beta$; válida dentro de
  **±40 %** de irradiancia.
- **Proc. 2:** corrección algebraica con los coeficientes $B_1/B_2$ para desviaciones >±40 %.
- **Proc. 3:** interpolación entre 2–4 curvas medidas a distintas $G$ y $T$.
- **Proc. 4:** traslado mediante el modelo de un diodo.
- **Recomendación para el Trazador:** implementar en PC el Proc. 1 (solo necesita el barrido +
  $T_c$ + $G$ + $\alpha,\beta$ de placa) y documentar incertidumbre; los Proc. 2–4 solo si hay
  curvas de referencia o se necesita corregir fuera de la ventana de ±40 %.

---

## 4. Extracción de cada parámetro desde el barrido capacitivo

El trazador capacitivo carga un banco (6800 µF) desde $V\approx 0$ hasta $V_{oc}$; cada muestra
$(V_k,I_k)$ es un punto de la curva. Procedimiento recomendado:

| # | Parámetro | Cómo se extrae | Notas de implementación |
|---|---|---|---|
| 1 | $I_{sc}$ | Extrapolar a $V=0$ (regresión lineal de los primeros N puntos, no un solo punto) | El primer punto real nunca es $V=0$ exacto; interpolar evita sesgo del MOSFET/ESR |
| 2 | $V_{oc}$ | Extrapolar a $I=0$ (regresión lineal de los últimos N puntos) | El condensador termina de cargar asintóticamente; interpolar evita subestimar |
| 3 | $P_{max}, V_{mpp}, I_{mpp}$ | $\max_k(V_k I_k)$ + **interpolación parabólica** con vecinos $(k-1,k,k+1)$ | El MPP real cae entre muestras; la parábola reduce el error de cuantización < 0.5 % |
| 4 | $FF$ | $P_{max}/(V_{oc}I_{sc})$ | Calcular después de 1–3 |
| 5 | $\eta$ | $P_{max}/(G\cdot A)$ | Requiere $G$ (piranómetro/referencia) y área $A$ del módulo |
| 6 | $R_{sh}$ | Pendiente $-dV/dI$ en torno a $I_{sc}$ (ajuste lineal ±10 % de $I_{sc}$) | Sensible al ruido: promediar + regresión, no derivada punto a punto |
| 7 | $R_s$ | Pendiente $-dV/dI$ en torno a $V_{oc}$ (ajuste lineal últimos puntos) | Igual que arriba; indicador de degradación de contactos |
| 8 | $T_c, G$ | Sensores externos sincronizados al barrido | $T_c$: PT100/termopar en backsheet; $G$: celda de referencia o piranómetro (Kipp & Zonen) |
| 9 | Curva STC | IEC 60891 Proc. 1 en PC | Ver §3.5 |

**Muestreo:** barrido de ~50–200 ms con INA228 a alta tasa; remuestrear a paso de V uniforme
(interpolar) antes de derivar $R_s/R_{sh}$ y antes de graficar.

---

## 5. Sombreado parcial y degradación: firmas en la curva

### 5.1 Sombreado parcial
Crea **escalones en I-V y múltiples picos en P-V** (los diodos de bypass activan secciones).
Fadhel et al. [4] muestran que el análisis de componentes principales (PCA) sobre la curva I-V
detecta y clasifica sombreado en sistemas aislados; firmas clave: escalones, $I_{sc}$ reducido
proporcional a la sección sombreada, $FF$ aparente bajo con $V_{oc}$ casi intacto.

### 5.2 Tabla falla → firma en curva

| Falla / condición | Firma en I-V | Firma en P-V / parámetros |
|---|---|---|
| Sombreado parcial / suciedad local | Escalones ("staircase"), codo(s) extra | Múltiples picos; $P_{max}$ cae, $V_{oc}$ casi igual |
| Diodo de bypass en corto | Escalón fijo + tramo plano; $V_{oc}$ cae ≈ $1/3$ (módulo 60 celdas, 3 diodos) | $P_{max}$ cae ~1/3 |
| Diodo de bypass abierto (+ sombreado) | Hot-spot; curva colapsa a baja $I$ | Un solo pico muy bajo |
| $R_s$ alta (corrosión, PID inicial, conexiones) | Pendiente suave cerca de $V_{oc}$ | $FF$ cae, $V_{oc}$ casi igual, codo redondeado |
| $R_{sh}$ baja (PID, shunts, microfisuras) [5] | Pendiente marcada cerca de $I_{sc}$ | $FF$ cae −13.7 % típico en PID avanzado [5]; $V_{oc}$ cae leve |
| PID (degradación inducida por potencial) [5] | Inclinación en $I_{sc}$ + leve caída $V_{oc}$ | $FF$ y $\eta$ caen; $R_{sh}$ colapsa (correlación práctica–simulación MATLAB en [5]) |
| LID/LeTID, envejecimiento uniforme | Curva "encogida" proporcional, sin escalones | $P_{max}, I_{sc}$ caen; $FF$ estable |
| Baja irradiancia (no es falla) | Curva proporcionalmente más baja, $V_{oc}$ algo menor | $P_{max}\propto G$; **corregir a STC antes de diagnosticar** |
| Celda caliente / mismatch térmico | $V_{oc}$ bajo para la $G$ dada | $\gamma$-corrección lo revela: si tras corregir sigue bajo ⇒ falla real |

**Regla de oro del diagnóstico:** nunca diagnosticar sobre la curva cruda; primero corregir a
STC (o comparar contra curva gemela sana a igual $G,T$), luego leer la firma.

---

## 6. MPPT (P&O) vs. barrido completo

| Aspecto | P&O (Perturb & Observe) | Barrido completo (trazador) |
|---|---|---|
| Objetivo | Operar en el MPP, no medirlo | Medir toda la curva y $P_{max}$ real |
| Principio | Perturba $V$, observa $\Delta P$; sube la colina | Carga capacitiva $0\to V_{oc}$ registrando $(V,I)$ |
| Costo/velocidad | Barato, continuo, siempre en línea | Requiere desconexión momentánea del inversor/carga |
| Sombreado parcial | **Se atasca en máximos locales** (un solo pico supuesto) | **Ve todos los picos**; MPP global verdadero |
| Oscilación | Oscila alrededor del MPP (pérdida 1–3 %); compromiso paso/velocidad | Sin oscilación; resolución limitada por n.º de muestras |
| Mejoras P&O | Paso adaptativo, P&O mejorado con control de deriva (Anya et al. [6] reducen oscilaciones y falsas direcciones ante rampas de $G$) | Remuestreo + interpolación parabólica del MPP |
| Rol en el Trazador | Referencia de comparación (qué vería un inversor con P&O bajo sombreado) | **Método primario**: el barrido periódico recalibra/desenmascara al P&O |

Análisis de Anya et al. [6]: el P&O clásico falla ante cambios rápidos de irradiancia
(dirección falsa) y desperdicia energía oscilando; su P&O mejorado adapta el paso y bloquea la
deriva. Para el Trazador V7 la implicación es metrológica: el barrido completo es el
"ground truth" intermitente contra el que se valida cualquier MPPT.

---

## 7. Guías de análisis (cómo usarlas en el proyecto)

| Guía | Qué aporta | Uso en Trazador |
|---|---|---|
| **PVEducation (PVCDROM)** [1] | Definiciones canónicas: $FF$, $\eta$, ecuación del diodo, superposición; applets I-V | Base teórica del firmware y del informe; fórmulas de §3 |
| **Fluke SMFT-1000** (tester PV multifunción + I-V, hasta 1000 V) | Flujo de campo: secuencia de prueba, criterios pasa/falla, reporte | Modelo de UX de campo: 1 barrido → veredicto + guardado; imitar su pantalla de resultados |
| **Kipp & Zonen** (piranómetros, IEC 61724) | Medida de $G$ de referencia, clasificación de piranómetros | Especificar el sensor de $G$ del Trazador y su incertidumbre (domina el error de $\eta$) |
| **NIST** (celda de referencia SRI 6014; programa de performance eléctrica PV) | Trazabilidad de calibración, espectro de referencia | Cadena de calibración: celda de referencia calibrada → corrección $G$ → error < 3 % |
| **IEC 60891:2021** (vía [2]) | Procedimientos de corrección T/G | Algoritmo de corrección en PC (§3.5) |
| **De Riso et al. (trazador portátil de bajo costo)** [7] | Diseño de referencia: inspección in-situ/on-line de módulos | Benchmark de arquitectura y validación experimental |

---

## 8. Implicaciones para el firmware V7 (XIAO ESP32-C3 + INA228)

### 8.1 A bordo (tiempo real, RAM mínima)
- [x] Control de carga del banco 6800 µF + disparo sincronizado INA228 (V, I, T).
- [x] Detección de fin de barrido ($I \approx 0$ / timeout) y captura de $T_c, G$.
- [x] Cálculo entero/punto-flotante ligero por barrido: $I_{sc}$ (interp. lineal),
      $V_{oc}$ (interp. lineal), $P_{max}/V_{mpp}/I_{mpp}$ (máx + parábola), $FF$.
- [x] Chequeos de calidad del barrido: n.º de muestras, monotonicidad de $V$,
      saturación ADC, ripple; flag de "barrido válido/inválido".
- [x] Transmisión del vector $(V_k,I_k)$ crudo + metadatos ($T_c, G$, timestamp) al PC.
- [ ] **NO a bordo:** ajuste del modelo de un diodo, Lambert-W, PCA, IEC 60891 completa.

### 8.2 En PC (post-proceso, Python)
- [ ] Remuestreo a V uniforme, filtrado Savitzky-Golay, derivadas para $R_s/R_{sh}$.
- [ ] Corrección IEC 60891 Proc. 1 a STC + presupuesto de incertidumbre (meta error < 3 %).
- [ ] Ajuste del modelo de un diodo (5 parámetros) y extracción de $n, I_0$ [3].
- [ ] Detección de escalones / conteo de picos P-V (sombreado) y clasificador PCA [4].
- [ ] Comparación contra datasheet y contra histórico del mismo módulo (deriva de $FF$, $P_{max}$).
- [ ] Exportación CSV + informe con veredicto (sano / sombreado / $R_s$ alta / $R_{sh}$ baja / PID sospechoso).

### 8.3 Presupuesto de error (diseño para < 3 % en $P_{max}$)
Dominan: sensor de $G$ (±2 % típico sin calibración → calibrar), $T_c$ (±1 °C ≈ ±0.4 % en $P$),
INA228 (ganancia/offset; calibrar a 2 puntos), interpolación del MPP (< 0.5 % con parábola),
resolución del barrido (≥ 100 puntos útiles). Documentar cada término en el informe de validación.

---

## 9. Referencias (estilo IEEE)

[1] C. B. Honsberg y S. G. Bowden, "Fill factor," *PV Education (PVCDROM)*.
En línea: https://www.pveducation.org/pvcdrom/solar-cell-operation/fill-factor

[2] M. Piliougine y P. Sánchez-Friera, "Comparative of IEC 60891 and other procedures for
temperature and irradiance corrections to measured I–V characteristics of photovoltaic
devices," *Energies*, vol. 17, n.º 3, art. 566, 2024.

[3] J. Li, C. Qin, C. Yang y B. Ai, "Extraction of single diode model parameters of solar
cells and PV modules by combining an intelligent optimization algorithm with simplified
explicit equation based on Lambert W function," *Energies*, vol. 16, n.º 14, art. 5425, 2023.

[4] S. Fadhel *et al.*, "PV shading fault detection and classification based on I-V curve
using principal component analysis: Application to isolated PV system," *Solar Energy*,
(preprint abierto HAL-01970593), 2019.

[5] A. A. Q. Hasan *et al.*, "Impact analysis of potential induced degradation on crystalline
silicon solar cell performance by correlating practical diagnosis with MATLAB simulation,"
*Materials*, vol. 15, n.º 22, art. 8056, 2022.

[6] I. F. Anya *et al.*, "Performance improvement of perturb and observe maximum power point
tracking technique for solar PV applications," Brunel Univ. (FullText, repositorio BURA), 2021.

[7] M. De Riso, M. Dhimish, P. Guerriero *et al.*, "Design of a portable low-cost I-V curve
tracer for on-line and in situ inspection of PV modules," *Micromachines*, vol. 15, n.º 7,
art. 896, 2024.

[8] Fluke Corp., "SMFT-1000 multifunction PV tester and performance analyzer."
En línea: https://www.fluke.com/en-us/product/electrical-testing/best-solar-energy-industry-tools/smft-1000-pv-tester

[9] Kipp & Zonen, "Utility-scale solar & PV performance; pyranometers."
En línea: https://www.kippzonen.com/applications/utility-scale-solar-performance

[10] NIST, "SRI 6014 calibrated reference photovoltaic cell."
En línea: https://www.nist.gov/sri/standard-reference-instruments/sri-6014-calibrated-reference-photovoltaic-cell

[11] C. B. Honsberg y S. G. Bowden, "IV curve," *PV Education (PVCDROM)*.
En línea: https://www.pveducation.org/pvcdrom/solar-cell-operation/iv-curve

---

## 10. BibTeX

```bibtex
@misc{pveducation_ff,
  author = {Honsberg, C. B. and Bowden, S. G.},
  title = {Fill Factor},
  howpublished = {\url{https://www.pveducation.org/pvcdrom/solar-cell-operation/fill-factor}},
  note = {PV Education (PVCDROM), consultado 2026-09-12}
}
@article{piliougine2024iec60891,
  author = {Piliougine, Michel and S{\'a}nchez-Friera, Paula},
  title = {Comparative of {IEC} 60891 and Other Procedures for Temperature and Irradiance Corrections to Measured {I--V} Characteristics of Photovoltaic Devices},
  journal = {Energies},
  volume = {17},
  number = {3},
  pages = {566},
  year = {2024},
  doi = {10.3390/en17030566}
}
@article{li2023singlediode,
  author = {Li, Jianing and Qin, Cheng and Yang, Chen and Ai, Bin},
  title = {Extraction of Single Diode Model Parameters of Solar Cells and {PV} Modules by Combining an Intelligent Optimization Algorithm with Simplified Explicit Equation Based on {L}ambert {W} Function},
  journal = {Energies},
  volume = {16},
  number = {14},
  pages = {5425},
  year = {2023},
  doi = {10.3390/en16145425}
}
@article{fadhel2019shading,
  author = {Fadhel, Siwar and Delpha, Claude and Diallo, Demba and Bahri, I. and Migan-Dubois, Anne and Trabelsi, Mohamed and Mimouni, Mohamed Faouzi},
  title = {{PV} Shading Fault Detection and Classification Based on {I-V} Curve Using Principal Component Analysis: Application to Isolated {PV} System},
  journal = {Solar Energy},
  year = {2019},
  note = {Preprint abierto: HAL-01970593}
}
@article{hasan2022pid,
  author = {Hasan, Abdulwahab A. Q. and Alkahtani, Ammar Ahmed and Islam, Mohammad Aminul and Alsariera, Yazan A. and Sathiswary, Santhiran and Kassim, Nabilah M. and Hossain, Mohammad Ismail and Ishikawa, Yasuaki},
  title = {Impact Analysis of Potential Induced Degradation on Crystalline Silicon Solar Cell Performance by Correlating Practical Diagnosis with {MATLAB} Simulation},
  journal = {Materials},
  volume = {15},
  number = {22},
  pages = {8056},
  year = {2022},
  doi = {10.3390/ma15228056}
}
@techreport{anya2021po,
  author = {Anya, Ihechiluru Fortune and Saha, Chitta and Ahmed, Hafiz and Huda, M. N. and Rajbhandari, Sujan},
  title = {Performance Improvement of Perturb and Observe Maximum Power Point Tracking Technique for Solar {PV} Applications},
  institution = {Brunel University (repositorio BURA)},
  year = {2021}
}
@article{deriso2024tracer,
  author = {De Riso, Monica and Dhimish, Mahmoud and Guerriero, Pierluigi},
  title = {Design of a Portable Low-Cost {I-V} Curve Tracer for On-Line and In Situ Inspection of {PV} Modules},
  journal = {Micromachines},
  volume = {15},
  number = {7},
  pages = {896},
  year = {2024},
  doi = {10.3390/mi15070896}
}
@misc{fluke_smft1000,
  author = {{Fluke Corporation}},
  title = {{SMFT}-1000 Multifunction {PV} Tester and Performance Analyzer},
  howpublished = {\url{https://www.fluke.com/en-us/product/electrical-testing/best-solar-energy-industry-tools/smft-1000-pv-tester}},
  note = {Consultado 2026-09-12}
}
@misc{kippzonen_pv,
  author = {{Kipp \& Zonen}},
  title = {Utility-Scale Solar \& {PV} Performance; Pyranometers},
  howpublished = {\url{https://www.kippzonen.com/applications/utility-scale-solar-performance}},
  note = {Consultado 2026-09-12}
}
@misc{nist_sri6014,
  author = {{NIST}},
  title = {{SRI} 6014 Calibrated Reference Photovoltaic Cell},
  howpublished = {\url{https://www.nist.gov/sri/standard-reference-instruments/sri-6014-calibrated-reference-photovoltaic-cell}},
  note = {Consultado 2026-09-12}
}
@misc{pveducation_iv,
  author = {Honsberg, C. B. and Bowden, S. G.},
  title = {{IV} Curve},
  howpublished = {\url{https://www.pveducation.org/pvcdrom/solar-cell-operation/iv-curve}},
  note = {PV Education (PVCDROM), consultado 2026-09-12}
}
```

---

## 11. PDFs descargados (papers/ con prefijo P_)

| Archivo | Contenido | Págs. / validez |
|---|---|---|
| `P_single-diode-extraction_Energies2023.pdf` | Li et al., extracción de parámetros del modelo de un diodo (Lambert-W + optimización) | 10 págs., PDF válido |
| `P_shading-fault-IV_Fadhel2019_HAL.pdf` | Fadhel et al., detección/clasificación de sombreado por curva I-V con PCA | 32 págs., PDF válido |
| `P_lowcost-IV-tracer_Micromachines2024.pdf` | De Riso et al., trazador I-V portátil de bajo costo (benchmark de arquitectura) | 10 págs., PDF válido |
| `P_MPPT-PO-improvement_Brunel.pdf` | Anya et al., mejora de P&O (deriva, oscilaciones) | 21 págs., PDF válido |
| `P_IEC60891-comparison_Energies2024.pdf` | Piliougine et al., comparativa IEC 60891 y correcciones T/G | 10 págs., PDF válido |
| `P_PID-degradation_Materials2022.pdf` | Hasan et al., impacto de PID en FF/Rsh con validación MATLAB | 10 págs., PDF válido |

*Nota de carpeta:* existe además `M_01_osti_nrel_iv_measurement_techniques.pdf` (de otra línea de
investigación paralela); no se tocó.
