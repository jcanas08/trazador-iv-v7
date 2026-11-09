# Proyectos similares y estado del arte comercial — Trazadores de curva I-V fotovoltaica

**Proyecto:** Trazador I-V UAM Manizales · **Fecha:** 2026-09-12 · **Ubicación:** `10_Investigacion_Literatura/proyectos/`
**Referencia interna (Trazador UAM V6):** carga capacitiva 6800 µF · MCU XIAO ESP32-C3 + sensor INA228 · hasta 800 W · error < 3 % · costo < 50 USD/placa.

PDFs descargados (verificados con `file`/`pdfinfo`): `../papers/R_*.pdf` (5 archivos).

---

## 1. Fichas por proyecto

### (a) Trazador I-V basado en Raspberry Pi — HardwareX, 2022
- **Institución:** Industrial Electronics Group, Universidad Miguel Hernández de Elche (UMH), España.
- **Año / publicación:** 2022, *HardwareX* vol. 11, e00262 (Elsevier, acceso abierto CC BY-NC-ND). Repositorio OSF `osf.io/g8w2q`, certificación OSHWA `ES000026`, licencia LGPL 3.0.
- **MCU / sensores / DAQ:** Raspberry Pi 4B (8 GB) como controlador + **Analog Discovery 2** como adquisición; transductor de tensión LV 25-P; sensores de corriente, irradiancia y temperatura; pantalla táctil 7″; interfaz gráfica en Python (autónomo, sin PC externo).
- **Método:** carga capacitiva — electrolítico de **2200 µF** (Nichicon LNX2G222MSEG), resistencia de descarga 120 Ω, relés Omron G7L + IGBT para carga/descarga; el condensador se carga de 0 V hasta Voc barriendo la curva completa.
- **Costo:** **1151,85 €** de BOM (el Analog Discovery 2 solo ≈ 334 €).
- **Prestaciones:** entrega MPP, Voc, Isc y eficiencia en pantalla; electrónica de protecciones; pensado para verificación de instalaciones y detección de fallos.
- **Enlace:** https://doi.org/10.1016/j.ohx.2022.e00262 · texto completo también en PMC (PMCID 9058566).
- **PDF local:** no descargable por bloqueo anti-bots de ScienceDirect/PMC (verificado); se extrajeron los datos del XML de texto completo de Europe PMC. El PDF oficial está en el DOI.

### (b) Trazador portátil de bajo costo para inspección en línea — Micromachines, 2024
- **Institución:** Universidad de Nápoles Federico II (Italia) + Universidad de York (Reino Unido).
- **Año / publicación:** 2024, *Micromachines* 15(7), 896 (MDPI, acceso abierto).
- **MCU / sensores:** dsPIC33EP (70 MHz, 2× ADC de 12 bits con muestreo simultáneo + promedio digital de 16 muestras); sensor de corriente de efecto Hall; divisor resistivo hasta **40 V**; batería Li-Ion 3,7 V/2050 mAh; Bluetooth (módulo BT740-SC); GUI en MATLAB.
- **Método:** carga lineal de **doble rama con transistores Darlington + resistencias** (R2 = 10·R1) + rama MOSFET de mΩ para el punto de cortocircuito; barrido < 1 s con puntos **distribuidos uniformemente** sobre la curva. Incluye **circuito activo de desconexión** (MOSFET + diodo de bypass) que permite medir el módulo **sin apagar ni desmontar el string** (medición *on-line*).
- **Costo:** **≈ 355 €**/placa (baja en serie).
- **Prestaciones:** validado en módulos bifaciales N-type, mono-Si de 20 y 100 Wp, a-Si y poli-Si a 300/500/700 W/m²; encapsulado IP67; error típico bajo frente al modelo un diodo.
- **Enlace:** https://doi.org/10.3390/mi15070896
- **PDF local:** `../papers/R_micromachines2024_online_iv_tracer.pdf` (17 pp., válido).

### (c) Trazador I-V con Arduino y conmutación automática de carga — Applied Sciences, 2025
- **Institución:** UTFPR — Universidad Tecnológica Federal de Paraná (Curitiba / Ponta Grossa), Brasil.
- **Año / publicación:** 2025, *Applied Sciences* 15(15), 8186 (MDPI, acceso abierto).
- **MCU / sensores:** Arduino + shield LCD con teclado; sensor de corriente + divisor de tensión (calibrados por regresión contra multímetro patrón); registro de datos embarcado.
- **Método:** **banco de resistencias conmutado por relés** (vector binario de 8, combinaciones automáticas); adquisición completa en **45 s**; validación contra modelo de un diodo con optimización de parámetros.
- **Costo:** **< 100 USD**.
- **Prestaciones:** rango **0–35 V / 0–5 A**; MAPE 4,40 % contra datos del fabricante (baja de 18,23 % a 7,06 % con parámetros reoptimizados en irradiancia variable); alta repetibilidad por usar cargas fijas estables.
- **Enlace:** https://doi.org/10.3390/app15158186
- **PDF local:** `../papers/R_applsci2025_arduino_iv_tracer.pdf` (23 pp., válido).

### (d) Trazador IoT configurable open-source — Sensors (PMC), 2021
- **Institución:** Dpto. de Ingeniería Eléctrica, Electrónica y Automática, Universidad de Extremadura (Badajoz), España.
- **Año / publicación:** 2021, *Sensors* 21(22), 7650 (MDPI, acceso abierto; PMC8620002).
- **MCU / sensores / SW:** **Raspberry Pi** como nivel hardware + **MariaDB + Python + Grafana**; habla protocolos modernos y heredados (MQTT, FTP, Modbus) e interoperabilidad con **PLC y carga programable externa**; arquitectura configurable por software.
- **Método:** barrido de carga automatizado contra carga programable; adquisición, almacenamiento, comunicaciones y visualización en tiempo real, todo automático y remoto sin operador.
- **Costo:** **≈ 70 €** (solo cómputo RPi + accesorios; software 100 % libre; la carga programable es externa).
- **Prestaciones:** validado en generador monocristalino en condiciones reales; error máximo de corriente **0,21 A a 870 W/m²**; monitoreo de CPU/memoria/temperatura del propio RPi estable.
- **Enlace:** https://doi.org/10.3390/s21227650
- **PDF local:** `../papers/R_sensors2021_iot_iv_tracer.pdf` (22 pp., válido).

### (e) IV Swinger 2 (open-source comunitario)
- **Institución / autor:** Chris Satterlee (csatt, EE. UU.); proyecto comunitario, licencia abierta (CC BY-NC-SA en Instructables).
- **Año:** 2017 (v2; repositorio activo hasta 2025, 559 commits, 22 tags).
- **MCU / sensores:** **Arduino UNO R3** + shield/PCB propio (variantes perma-proto y PCB); amperímetro con **resistencia shunt** + filtros/amplificadores; voltímetro con buffer; diodos de protección 15SQ045.
- **Método:** **carga capacitiva** (banco de condensadores de carga, cap. 3.4 del documento de diseño).
- **Costo:** **≈ 50 USD** (2017).
- **Prestaciones:** hasta **Isc ≈ 10 A**, Voc ≈ 45 V (protección); documentación de 190 pp. (teoría, escalado, sensores ambientales opcionales, guía de usuario); demos en YouTube; el más replicado del mundo maker.
- **Enlaces:** https://github.com/csatt/IV_Swinger · https://www.instructables.com/IV-Swinger-2-a-50-IV-Curve-Tracer/
- **PDF local:** `../papers/R_ivswinger2_design.pdf` (documento de diseño, 190 pp., válido).

### (f) Trazador inalámbrico open-source para campo — Appropedia
- **Institución / autor:** Joshua M. Pearce (entonces Queen's/OSOTF — Ontario Solar Test Facility), 2011; licencia CC BY-SA.
- **MCU / sensores:** telemetría **XBee en modo serie transparente** hacia un PC Linux con script de registro (diseñado para evitar cableado en instalaciones grandes de monitoreo de largo plazo a la intemperie).
- **Método:** trazador para **monitoreo de largo plazo en campo** (curvas I-V periódicas de módulos en la instalación de pruebas OSOTF).
- **Costo:** **≈ 140 USD** construido.
- **Prestaciones:** operación inalámbrica de largo plazo; ahorro de cableado y de tiempo frente a trazadores comerciales de la época.
- **Enlace:** https://www.appropedia.org/Open_source_wireless_IV_curve_tracer_for_long_term_field_testing (sin paper formal; documentación wiki + ref. [1] interna).

### (g) Trazadores comerciales
| Equipo | Rango | Conectividad / SW | Precio aprox. (2025–2026) | Fuente |
|---|---|---|---|---|
| **Fluke PVA-1500T2** (kit Solmetric) | 1500 V / 30 A, modelo FV integrado, retardo entre barridos 9 s (≈ 3,5 MW/h) | Inalámbrico, app + análisis | **≈ 15 051 USD** (kit T2); kit HE2 ≈ 24 105 USD | fluke.com, myflukestore, fluke-direct |
| **Fluke PVA-1500HE2** | 1500 V / 30 A incl. módulos de alta eficiencia | Idem | **≈ 24 105 USD** | fluke-direct.com |
| **Seaward PV210** (kit completo, EE. UU.) | 1000 V / 15 A, continuidad, aislamiento 250/500/1000 V, 999 registros, IEC 62446/61829 | PVMobile/NFC/USB + SolarCert | **≈ 3 330 USD** (descontinuado → serie PV:1525) | solarcellzusa, seaward.com |
| **Seaward PV:1525** | 1500 V / **25 A**, continuidad, aislamiento, 1000 registros | Bluetooth + PV:Mobile | **≈ 2 398 GBP sin IVA** (kit) | microprecisionstore, seaward.com |
| **HT I-V500w** | 1500 V/10 A ó 1000 V/**15 A**, 128 puntos/curva, Autostart, base de módulos, app HTANALYSIS | Pantalla embarcada + app | **≈ 4 369–5 500 USD** (≈ 4 046 € en UE) | testequity, tequipment, mg-solar-shop |

Rango comercial típico: **2 400–24 000 USD**; todos cerrados, certificados y con software STC, pero de 50× a 500× el costo del Trazador UAM.

*(Contexto adicional: el comparativo de trazadores basados en convertidor, Energies 2025 — ripple de conmutación degrada la precisión frente a carga capacitiva/lineal — respalda la elección capacitiva del Trazador UAM. PDF: `../papers/R_energies2025_converter_tracers.pdf`.)*

---

## 2. Tabla comparativa frente al Trazador UAM V6

| # | Proyecto | MCU / DAQ | Método | Rango / potencia | Costo HW | Error / validación | Conectividad |
|---|---|---|---|---|---|---|---|
| UAM | **Trazador UAM V6** | XIAO ESP32-C3 + **INA228** | Capacitivo **6800 µF** | **800 W** | **< 50 USD/placa** | **< 3 %** | WiFi/BLE |
| a | HWX 2022 (UMH) | RPi 4B + Analog Discovery 2 | Capacitivo 2200 µF | Módulo FV medio | 1 152 € | s.d. (validación vs datasheet) | LCD local |
| b | Micromachines 2024 | dsPIC33EP + Hall | Darlington 2 ramas + R (estático) | 40 V / ~100 Wp | 355 € | Bajo (vs 1 diodo) | Bluetooth + MATLAB |
| c | ApplSci 2025 (UTFPR) | Arduino + LCD | Banco R por relés | 35 V / 5 A (~175 W) | < 100 USD | MAPE 4,4 % | Local + SD |
| d | Sensors 2021 (UEx) | RPi + MariaDB/Grafana | Carga programable ext. | s.d. (string) | ~70 € (+ carga ext.) | 0,21 A @870 W/m² | MQTT/Modbus/FTP |
| e | IV Swinger 2 | Arduino UNO + shunt | Capacitivo | 45 V / 10 A (~450 W) | ~50 USD | s.d. formal | Ninguna |
| f | Appropedia/Pearce | XBee + PC Linux | Campo largo plazo | s.d. | ~140 USD | s.d. | XBee |
| g | Comerciales | Propietario | Electrónico | 1000–1500 V / 15–30 A | 2 400–24 000 USD | Certificado IEC | App/nube |

### Qué nos supera (brechas reales)
1. **Medición on-line sin desconectar el string** — solo Micromachines 2024 (circuito activo MOSFET + diodo bypass). El UAM exige desconectar el módulo.
2. **Distribución uniforme de puntos y barrido < 1 s en carga estática** — Micromachines (control de 2 ramas); el capacitivo puro concentra puntos según dV/dt.
3. **Telemetría/visualización IoT madura** — Sensors 2021 (Grafana/MariaDB/MQTT/PLC); el UAM aún no tiene dashboard.
4. **Sensores ambientales + corrección STC** — HWX 2022 (irradiancia/temperatura) y software comercial (IEC 60891); el UAM no corrige a STC.
5. **Rango alta tensión/corriente y certificación** — comerciales (1500 V/30 A, IEC 62446/61829); inalcanzable y fuera del objetivo del UAM.
6. **Rigor de validación publicada** — ApplSci 2025 (MAPE, optimización JAYA, 23 pp. de método); el UAM debe publicar su protocolo de error < 3 %.

### Qué nos diferencia (ventajas del UAM)
1. **Costo/placa imbatible en capacitivos con conectividad:** < 50 USD frente a 1 152 € (HWX), 355 € (Micromachines), ~50 USD sin conectividad (IVS2).
2. **Potencia:** 800 W supera a ApplSci (~175 W), IVS2 (~450 W) y Micromachines (~100 Wp validados).
3. **Cadena de medida moderna:** INA228 (bus hasta 85 V, ADC 20 bit, ganancia programable) + ESP32-C3 (WiFi/BLE nativo) frente a UNO/dsPIC/DAQ externo.
4. **Condensador 6800 µF** (> 2200 µF del HWX): barrido más lento y denso en módulos grandes de alta corriente.
5. **Enfoque de campo de bajo costo para LatAm**, replicable por estudiantes, frente a equipos de 2 400–24 000 USD.

---

## 3. Lecciones aplicables a la V7 (priorizadas)

1. **[P1] Sensores ambientales + corrección STC (IEC 60891).** Añadir piranómetro de referencia/celda calibrada + NTC en backsheet y corrección a STC como HWX 2022 y los comerciales. Sin esto no hay comparabilidad entre días.
2. **[P1] Protocolo de validación publicable.** Replicar ApplSci 2025: calibración contra multímetro patrón, MAPE/RMSE vs modelo de un diodo y vs datasheet, N curvas ≥ 3 irradiancias. Es lo que convierte el "error < 3 %" en afirmación auditable.
3. **[P2] Uniformizar puntos del barrido.** Tomar la idea de Micromachines: muestreo con criterio (p. ej. disparo por ΔV/ΔI adaptativo o doble escala) en lugar de muestreo temporal ciego del transitorio capacitivo.
4. **[P2] Telemetría IoT ligera.** MQTT + dashboard (Grafana/ThingsBoard) sobre el WiFi del C3, siguiendo Sensors 2021 pero sin su carga externa. Primero: volcado CSV + timestamp + (G, T).
5. **[P2] Protecciones.** Polaridad inversa, TVS/sobretensión y descarga segura del banco (resistencia de bleed + relé), como HWX 2022 e IVS2 (diodos 15SQ045).
6. **[P3] Desconexión on-line (investigación).** Estudiar el circuito MOSFET + bypass de Micromachines para V8; implica seguridad en string energizado — no trivial.
7. **[P3] Empaque IP67 + conectores MC4** y guía de usuario estilo IVS2 (instructivo paso a paso + BOM + PCB abiertos) para adopción en campo.
8. **[P3] Evitar topología conmutada como carga** (buck-boost/PWM): el comparativo Energies 2025 confirma que el rizado degrada la precisión — mantener carga capacitiva/lineal.

---

## 4. Referencias (IEEE)

[1] P. Casado, J. M. Blanes, C. Torres, C. Orts, D. Marroquí y A. Garrigós, "Raspberry Pi based photovoltaic I-V curve tracer," *HardwareX*, vol. 11, e00262, abr. 2022, doi: 10.1016/j.ohx.2022.e00262.
[2] M. De Riso, M. Dhimish, P. Guerriero y S. Daliento, "Design of a portable low-cost I-V curve tracer for on-line and in situ inspection of PV modules," *Micromachines*, vol. 15, n.º 7, 896, jul. 2024, doi: 10.3390/mi15070896.
[3] P. L. O. Machado *et al.*, "A low-cost Arduino-based I–V curve tracer with automated load switching for PV panel characterization," *Appl. Sci.*, vol. 15, n.º 15, 8186, jul. 2025, doi: 10.3390/app15158186.
[4] I. González, J. M. Portalo y A. J. Calderón, "Configurable IoT open-source hardware and software I-V curve tracer for photovoltaic generators," *Sensors*, vol. 21, n.º 22, 7650, nov. 2021, doi: 10.3390/s21227650.
[5] C. Satterlee, "IV Swinger 2 – a $50 IV curve tracer," *Instructables*, 2017. [En línea]. Disponible en: https://www.instructables.com/IV-Swinger-2-a-50-IV-Curve-Tracer/ y https://github.com/csatt/IV_Swinger
[6] J. M. Pearce, "Open source wireless IV curve tracer for long term field testing," *Appropedia*, 2011. [En línea]. Disponible en: https://www.appropedia.org/Open_source_wireless_IV_curve_tracer_for_long_term_field_testing
[7] Fluke Corp., "PVA-1500 series PV analyzer, I-V curve tracer," hoja de producto, 2024. [En línea]. Disponible en: https://www.fluke.com/en-us/product/electrical-testing/best-solar-energy-industry-tools/pva-1500-iv-curve-tracer-series
[8] Seaward Ltd., "PV200 complete kit / PV:1525 series," hojas de producto. [En línea]. Disponible en: https://www.seaward.com/gb/products/solar/solar-pv-testers/
[9] HT Instruments, "I-V500w 1500 V I-V curve tracer," hoja de producto. [En línea]. Disponible en: https://www.ht-instruments.com/en/products/photovoltaic-testers/i-v-curve-tracers/i-v500w/
[10] *Comparison study of converter-based I–V tracers in photovoltaic power systems for outdoor detection*, *Energies*, vol. 18, n.º 14, 3818, 2025, doi: 10.3390/en18143818.

### BibTeX

```bibtex
@article{casado2022rpi,
  author  = {Casado, Pablo and Blanes, J. M. and Torres, C. and Orts, C. and Marroqu{\\'i}, D. and Garrig{\\'o}s, A.},
  title   = {Raspberry Pi based photovoltaic {I-V} curve tracer},
  journal = {HardwareX},
  volume  = {11},
  pages   = {e00262},
  year    = {2022},
  doi     = {10.1016/j.ohx.2022.e00262}
}
@article{deriso2024portable,
  author  = {De Riso, Monica and Dhimish, Mahmoud and Guerriero, Pierluigi and Daliento, Santolo},
  title   = {Design of a Portable Low-Cost {I-V} Curve Tracer for On-Line and In Situ Inspection of {PV} Modules},
  journal = {Micromachines},
  volume  = {15},
  number  = {7},
  pages   = {896},
  year    = {2024},
  doi     = {10.3390/mi15070896}
}
@article{machado2025arduino,
  author  = {Machado, Pedro Leineker Ochoski and Fachini, Luis V. Gulineli and Tiuman, Erich T. and Barchi, Tathiana M. and Stevan Jr., Sergio L. and Siqueira, Hugo V. and Szmoski, Romeu M. and Alves, Thiago Antonini},
  title   = {A Low-Cost Arduino-Based {I--V} Curve Tracer with Automated Load Switching for {PV} Panel Characterization},
  journal = {Applied Sciences},
  volume  = {15},
  number  = {15},
  pages   = {8186},
  year    = {2025},
  doi     = {10.3390/app15158186}
}
@article{gonzalez2021iot,
  author  = {Gonz{\\'a}lez, Isa{\\'i}as and Portalo, Jos{\\'e} Mar{\\'i}a and Calder{\\'o}n, Antonio Jos{\\'e}},
  title   = {Configurable {IoT} Open-Source Hardware and Software {I-V} Curve Tracer for Photovoltaic Generators},
  journal = {Sensors},
  volume  = {21},
  number  = {22},
  pages   = {7650},
  year    = {2021},
  doi     = {10.3390/s21227650}
}
@misc{satterlee2017ivswinger2,
  author       = {Satterlee, Chris},
  title        = {{IV} Swinger 2 --- a \\$50 {IV} Curve Tracer},
  howpublished = {Instructables / GitHub},
  year         = {2017},
  url          = {https://github.com/csatt/IV_Swinger}
}
@misc{pearce2011wireless,
  author       = {Pearce, Joshua M.},
  title        = {Open source wireless {IV} curve tracer for long term field testing},
  howpublished = {Appropedia},
  year         = {2011},
  url          = {https://www.appropedia.org/Open_source_wireless_IV_curve_tracer_for_long_term_field_testing}
}
```

## Addendum 2026-11-09 — correcciones verificadas

La actualización del estado del arte (`06_Investigacion/2026-11_Actualizacion_SoA/proyectos/`)
verificó estos datos contra catálogo y tienda; corrigen la tabla anterior:

1. **IV Swinger 2** es **80 V / 10 A / 450 W**, no 45 V: 45 V es el límite de sus diodos de
   protección, no el rango del instrumento. Licencia TAPR OHL + GPLv3; última release v2.8.2
   (commit 2025, 2 issues abiertos). **No existe IV Swinger 3.**
2. **Fluke PVA-1500HE2**: 18 961 USD (base). Los 24 105 USD corresponden al kit FPC de 3 años.
   El PVA-1500T2 se verificó en 15 051 USD (13 250 en TestEquity).
3. **Seaward PV210**: 3 799 USD en EE. UU. (el precio de 3 330 USD era de otra tienda/fecha).
4. **PVTrace (2026)**: proyecto abierto nuevo, 100 V/20 A, 6,6 mF, ESP32, 2 ADC de 12 bits,
   ~192 USD, licencia CERN-OHL-S, TRL 3 (sin prototipo). Es el más cercano al V7 y hay que
   seguirlo: su README admite legibilidad y aislamiento sin verificar.
5. **Uni-T UT673PV+**: ~47 €, pero es un **medidor de MPPT, no un trazador**: no entrega curva
   ni FF. No compite en la misma categoría.
6. El mercado se polarizó: trazadores de string de 1500 V con STC desde ~3 800 USD, y medidores
   MPPT de 40–60 USD sin curva. Ningún instrumento bajo 1 000 USD publica incertidumbre.

