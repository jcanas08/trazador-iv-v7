# Métodos de medición de curva I-V fotovoltaica

**Proyecto Trazador I-V — UAM Manizales · Hub 10_Investigacion_Literatura/metodos/**
**Fecha:** 2026-09-12 · **Enfoque V7:** instrumento capacitivo 6800 µF + XIAO ESP32-C3 + INA228, hasta 800 W, error < 3 %.

## 1. Fundamento común

Todos los métodos barren el punto de operación del generador FV desde cortocircuito (Isc, V≈0) hasta circuito abierto (Voc, I≈0), registrando pares (V, I) con irradiancia G y temperatura de célula T estables durante el barrido. La clasificación aceptada de principios de polarización es: resistencia variable, carga capacitiva, carga electrónica, fuente de cuatro cuadrantes y convertidor DC-DC [2], [3].

## 2. Tabla comparativa de métodos

| Método | Principio | Velocidad típica de barrido | Costo | Precisión típica | Pros | Contras | Aptitud para V7 |
|---|---|---|---|---|---|---|---|
| Carga capacitiva | El condensador descargado parte de Isc y se carga hasta Voc; I=C·dV/dt | 10–100 ms (barrido rápido, congela G y T) [7] | Muy bajo (C electrolítico + relé/MOSFET de descarga) | Alta si C bien dimensionada; error medio < 3 % demostrado [5] | Simple, barato, rapidísimo, sin disipación continua; el más usado en la industria [3] | C debe escalarse con Isc/Voc; no sirve en operación en línea (desconecta el módulo); punto Isc sensible a carga residual | **Método elegido V7** |
| Resistiva variable (banco de R / reóstato) | Escalones discretos de R entre 0 y ∞ | Lento (segundos; deriva de G/T contamina) | Muy bajo | Media-baja (pocos puntos, resolución irregular) | Trivial, robusto | Puntos mal distribuidos, calentamiento, barrido lento; solo valor didáctico [2] | Descartado (lento, impreciso) |
| Carga electrónica (MOSFET en zona lineal) | MOSFET con Vgs controlada impone I de Isc a 0 | 100 ms–1 s | Bajo-medio (MOSFET + driver + disipador) | Alta con buen control térmico y de gate | Barrido controlable, puntos equidistantes programables, apto en línea con desconexión corta [6] | Disipa **toda** la potencia del módulo [3]; deriva térmica del punto de trabajo; control de gate exigente; costo ×2 estrategias vs capacitor [6] | Alternativa si se requiere barrido lento controlado; penaliza a 800 W (disipador grande) |
| Convertidor DC-DC (buck/boost/buck-boost) | Se varía el ciclo de trabajo D para recorrer la curva; aprovecha MPPT del inversor | 100 ms–varios s | Medio (L, switches, control) | Alta; tendencia actual por modularidad y precisión [3], [4] | Medición **en línea sin desconexión**, reutiliza hardware MPPT, modular | El elemento de conmutación disipa la mayor potencia; en buck-boost el inductor disipa ~0.92 p.u. [3]; diseño y control complejos | Interesante para V8 en línea; sobredimensionado para V7 portátil |
| Fuente de cuatro cuadrantes | Fuente programable impone V/I en los 4 cuadrantes | Lento-medio | Muy alto (equipo de laboratorio) | Referencia (patrón de calibración) | Máxima exactitud, sirve de referencia [2] | Precio prohibitivo en campo | Solo como referencia de laboratorio |
| Barrido rápido / flash solar (indoor) | Flash clase A+ AM1.5 + carga rápida; curva en ms a G,T controladas | ~ms | Alto (simulador) | Referencia STC directa | Obtiene Rs', κ' y coeficientes según IEC 60891 [9] | Solo laboratorio | Útil para caracterizar y validar el V7, no para campo |

## 3. Fichas por método

### 3.1 Carga capacitiva (base del V7)
Origen documentado en el reporte NREL/DOE de Cox y Warner (MIT, 1982, DOE/ET/20279-215), que presenta el trazador capacitivo de 10 kW como alternativa de barrido rápido [1]. Spertino et al. formalizan el doble uso —trazado I-V y MPPT— por carga de condensador [10].
Dimensionamiento: el tiempo de barrido resulta de t ≈ C·Voc/Isc. La práctica validada es fijar t ≈ 100 ms (peor caso) y elegir C según el Isc mínimo esperado: 2200 µF/100 V (thin-film), 3300 µF/100 V (poli-cristalino) y 10 000 µF/100 V (mono-cristalino), con 5 kS/s para 500 puntos por curva [7]. Con 6800 µF el V7 cubre p. ej. un string de 74 Voc/13 Isc en ~39 ms, bien dentro del margen rápido. Requisito: descarga completa previa (carga residual negativa falsea el punto Isc [7]) y muestreo simultáneo V–I.

### 3.2 Carga electrónica con MOSFET
Leite et al. y trabajos recogidos en [2] usan el MOSFET en zona activa con Vgs controlada por programa (LabVIEW/embebido). El benchmark directo MOSFET vs. condensador a nivel de módulo [6] muestra que ambas estrategias trazan la curva individual y la envían a un host central con mínima afectación a la producción, con reducciones de costo del 80–90 % frente a trazadores comerciales; el MOSFET exige control fino de gate y gestión térmica porque la deriva de Vth desplaza el barrido. Conclusión para V7: viable, pero a 800 W obliga a disipador sobredimensionado (toda la potencia del módulo pasa por el transistor [3]).

### 3.3 Convertidor DC-DC
La comparativa de topologías de Xiao [4] y la revisión de Durán [3] coinciden: buck, boost y buck-boost permiten trazado en exteriores reutilizando la etapa MPPT; el precio es la disipación en el switch y (buck-boost) ~0.92 p.u. en el inductor, con impacto en refrigeración y vida útil [3]. Recomendado como evolución V8 para monitoreo en línea.

### 3.4 Resistiva variable y fuente de cuatro cuadrantes
La resistiva (banco de resistencias/reóstato conmutado) es la más barata pero lenta y de resolución irregular [2]. La fuente de cuatro cuadrantes es el patrón de laboratorio contra el que se validan los instrumentos de bajo costo [2], [7].

## 4. Normas IEC aplicables

### 4.1 IEC 60904 — cómo medir
Define el procedimiento de medición de características I-V (dispositivos mono y bifaciales), los requisitos de instrumentación y las condiciones estándar de ensayo **STC: G = 1000 W/m², T_célula = 25 °C, AM1.5**. Toda curva de campo (OPC) debe trasladarse a STC para compararse con la placa del fabricante.

### 4.2 IEC 60891 — cómo corregir a STC
Procedimiento 1 (2021, el más usado; válido si G2 está dentro de ±40 % de G1), por punto j [8]:

I2 = I1 + Isc1·(G2/G1 − 1) + α·(T2 − T1)
V2 = V1 − Rs·(I2 − I1) − κ·I2·(T2 − T1) + β·(T2 − T1)

con α escalado a la irradiancia objetivo (α = αSTC·G2/GSTC) y Rs corregida por temperatura (Rs = RsSTC + κ·(T1 − 25 °C)). Si no se dispone de Rs y κ (lo habitual en fichas comerciales), se usa la forma simplificada con Rs = 0, κ = 0 [8]. La edición 2021 define **cuatro procedimientos**: (1) corrección algebraica con Rs, κ, α y β, válida dentro de ±40 % de irradiancia; (2) corrección algebraica con los coeficientes B1/B2 para desviaciones mayores; (3) interpolación entre 2–4 curvas medidas a distintas G/T; (4) traslado mediante el modelo de un diodo. El antiguo procedimiento 2 de la edición 2009 (término logarítmico δ·ln(G2/G1)) no se mantiene como tal en la 2021. La determinación experimental de Rs' y κ' se hace con flash solar indoor según IEC 60891 [9] (factor de corrección de Voc por irradiancia α ≈ 0.06 sugerido por la norma). La comparativa de Piliougine et al. [8] evalúa decenas de variantes y confirma al procedimiento 1 como referencia algebraica. Implicación V7: el firmware debe registrar G (piranómetro/célula calibrada) y T (trasera de módulo) junto a cada curva y aplicar el procedimiento 1 simplificado si Rs no está caracterizada.

### 4.3 IEC 61829:2015 — medición en campo (la norma que rige un trazador portátil)
IEC 61829:2015 «Photovoltaic (PV) array – On-site measurement of current-voltage characteristics» (ed. 2.0, 2015-10) es la norma específica para medir curvas I-V en campo sobre módulos, strings y arrays; su edición 2015 se reescribió justamente para acomodar los trazadores comerciales. Requisitos que impactan el diseño del V7:

- **Exactitud de ±1 % de Voc e Isc**, medida con cables independientes (4 hilos) desde los terminales del array; si solo se usan dos cables, ese error debe entrar en el presupuesto de incertidumbre. → confirma el Kelvin del shunt y obliga a sensar la tensión en los terminales del módulo, no en la PCB.
- El barrido debe ser **rápido frente a la variación de irradiancia y lento frente al tiempo de establecimiento** del módulo; la norma no fija un tiempo, exige justificar el elegido. → con 6800 µF el V7 barre en decenas de ms: documentar el criterio y el ensayo de doble barrido (§4.4).
- Para trasladar a STC se exige irradiancia suficiente (la práctica comercial rechaza por debajo de ~700 W/m²) → el firmware debe fijar G mínima y descartar la curva.
- Registro de G y T junto a cada curva y **análisis de incertidumbre explícito** en el informe de medición.

### 4.4 Qué norma aplica a un trazador (y cuáles no)
Criterios de aceptación derivados, con corrección de una cita que circula en las notas de captura (EN 50530 / IEC 62816 / ASTM E2848):

- **Aplican**: IEC 60904-1:2020 (procedimiento de medida; el error capacitivo por velocidad de barrido no debe superar 0,5 %, verificado repitiendo el barrido al doble de velocidad, y si se usa módulo de referencia para fijar G las desviaciones de Isc y Pmax deben quedar dentro de 1 %), IEC 61829:2015 (campo), IEC 60891:2021 (traslado a STC), IEC 62446-1 (documentación del comisionado).
- **No son norma del trazador**: EN 50530 (rendimiento global de inversores conectados a red; su criterio de ±1 % alrededor de ±10 % de Vmpp sirve como *patrón de comparación* entre curvas, no como norma de instrumentos de medida) y ASTM E2848 (reporte de desempeño de sistemas FV, no de curvas I-V).
- **IEC 62816**: no aparece en el catálogo del TC 82 ni en las revisiones de normas FV consultadas; no citarla hasta verificar la referencia primaria.

## 5. Sensado de corriente: shunt + INA219/INA228 (high-side)

Arquitectura V7: shunt en lado alto + monitor I2C. Comparativa:

| | INA219 (referencia previa) | INA228 (V7) |
|---|---|---|
| ADC | Programable hasta 12 bits, shunt + bus, valor de calibración programable con lectura directa en A y W | ΔΣ de 20 bits |
| Fondo de escala shunt | ±320 mV (típ.) | ±163.84 mV / ±40.96 mV |
| Modo común | Hasta +26 V | −0.3 a +85 V (cubre strings de 60–80 Voc) |
| Exactitud | Deriva Zero-Drift, suficiente para prototipos | Offset ±1 µV, deriva ±0.01 µV/°C, error de ganancia ±0.05 %, CMRR 154 dB mín. |

Dimensionamiento V7 (30 A pico, fondo de escala 163.84 mV): Rshunt ≈ 5 mΩ → 150 mV a 30 A, disipación I²R ≈ 4.5 W (usar 5–10 W, tolerancia ≤ 0.5 %). Presupuesto de error: shunt 0.5 % + ganancia INA228 0.05 % + cuantización despreciable (20 bits) + G/T y corrección STC ~1–2 % ⇒ total < 3 % alcanzable, coherente con el < 3 % reportado en trazadores capacitivos de referencia [5], [7]. Recomendaciones: Kelvin de 4 hilos al shunt, pista corta entre shunt e INA228, promedio de 4–16 muestras por punto, y calibración contra patrón (fuente de 4 cuadrantes o instrumento certificado [2], [7]).

## 6. Aptitud para V7 y recomendaciones

1. **Mantener carga capacitiva** como método V7: es la topología de menor costo y mayor velocidad, dominante en la industria [3], con error < 3 % demostrado en diseños equivalentes [5].
2. Verificar C = 6800 µF contra el peor caso (mayor Voc/Isc del parque objetivo) con t ≈ C·Voc/Isc ≥ 20 ms y ADC ≥ 5 kS/s para ≥ 200 puntos [7].
3. Implementar corrección IEC 60891 procedimiento 1 (simplificado si no hay Rs) con G y T por curva [8].
4. Calibrar el canal INA228 + shunt 5 mΩ contra referencia y documentar el budget de error para la ponencia RREDSI.
5. Reservar MOSFET/DC-DC para V8 en línea [4], [6].
6. **Ensayo de doble barrido** (criterio de IEC 60904-1 [13]): repetir la misma curva al doble de velocidad de muestreo y exigir que Isc, Voc y Pmax no difieran más de 0,5 %. Si falla, aumentar C o reducir la tasa; es el ensayo que demuestra que el método capacitivo no introduce error por efecto capacitivo del módulo.
7. **Umbral de irradiancia**: rechazar y marcar la curva si G < 700 W/m² (no hay traslado a STC defendible) e informar la incertidumbre combinada del punto Pmax, no solo el error del ADC.
8. Verificar la exactitud **±1 % de Voc e Isc con 4 hilos** que exige IEC 61829 [14]; si el banco de ensayo usa 2 cables, incluir su caída en la incertidumbre.

## 7. Referencias (IEEE)

[1] C. H. Cox y T. H. Warner, «Photovoltaic I-V curve measurement techniques,» DOE/ET/20279-215, MIT Electric Power Systems Eng. Lab., Ago. 1982. [En línea]. Disponible: https://www.osti.gov/servlets/purl/6764879
[2] J. Montes-Romero, M. Piliougine, J. V. Muñoz, E. F. Fernández y J. de la Casa, «Photovoltaic device performance evaluation using an open-hardware system and standard calibrated laboratory instruments,» *Energies*, vol. 10, n.º 11, 1869, 2017. doi: 10.3390/en10111869.
[3] J. I. Morales-Aragonés, M. Dávila-Sacoto, L. G. González, V. Alonso-Gómez, S. Gallardo-Saavedra y L. Hernández-Callejo, «A review of I–V tracers for photovoltaic modules: Topologies and challenges,» *Electronics*, vol. 10, n.º 11, 1283, 2021. doi: 10.3390/electronics10111283.
[4] W. Xiao, «Comparison study of converter-based I–V tracers in photovoltaic power systems for outdoor detection,» *Energies*, vol. 18, n.º 14, 3818, 2025. doi: 10.3390/en18143818.
[5] M. De Riso, M. Dhimish, P. Guerriero et al., «Design of a portable low-cost I-V curve tracer for on-line and in situ inspection of PV modules,» *Micromachines*, vol. 15, n.º 7, 896, 2024. doi: 10.3390/mi15070896.
[6] J. I. Morales-Aragonés, S. Gallardo-Saavedra, V. Alonso-Gómez et al., «Low-cost electronics for online I-V tracing at photovoltaic module level: Development of two strategies and comparison between them,» *Electronics*, vol. 10, n.º 6, 671, 2021. doi: 10.3390/electronics10060671.
[7] M. Cáceres, A. Firman, J. Montes-Romero et al., «Low-cost I–V tracer for PV modules under real operating conditions,» *Energies*, vol. 13, n.º 17, 4320, 2020. doi: 10.3390/en13174320.
[8] M. Piliougine, P. Sánchez-Friera y G. Spagnuolo, «Comparative of IEC 60891 and other procedures for temperature and irradiance corrections to measured I–V characteristics of photovoltaic devices,» *Energies*, vol. 17, n.º 3, 566, 2024. doi: 10.3390/en17030566.
[9] S. Luciani, G. Coccia, S. Tomassetti, M. Pierantozzi y G. Di Nicola, «Correction procedures for temperature and irradiance of photovoltaic modules: Determination of series resistance and temperature coefficients by means of an indoor solar flash test device,» *Tecnica Italiana – Ital. J. Eng. Sci.*, vol. 65, n.º 2-4, pp. 264–270, 2021. doi: 10.18280/ti-ijes.652-419.
[10] F. Spertino, J. Ahmad, A. Ciocia, P. Di Leo, A. F. Murtaza y M. Chiaberge, «Capacitor charging method for I–V curve tracer and MPPT in photovoltaic systems,» *Solar Energy*, vol. 119, pp. 461–473, 2015. doi: 10.1016/j.solener.2015.06.032. Preprint: https://iris.polito.it/handle/11583/2620407
[11] Texas Instruments, «INA228: 85-V, 20-bit, ultra-precise power/energy/charge monitor with I2C interface,» SLYS021A, 2022.
[12] Texas Instruments, «INA219: Zero-drift, bidirectional current/power monitor with I2C interface,» SBOS448G, 2015.
[13] IEC, «IEC 60904-1:2020 Photovoltaic devices – Part 1: Measurement of photovoltaic current-voltage characteristics,» Ginebra, Suiza, 2020.
[14] IEC, «IEC 61829:2015 Photovoltaic (PV) array – On-site measurement of current-voltage characteristics,» Ginebra, Suiza, 2015.

```bibtex
@techreport{Cox1982,
  author      = {Cox, C. H. and Warner, T. H.},
  title       = {Photovoltaic {I-V} curve measurement techniques},
  institution = {MIT Electric Power Systems Engineering Laboratory},
  number      = {DOE/ET/20279-215},
  year        = {1982},
  url         = {https://www.osti.gov/servlets/purl/6764879}
}
@article{MontesRomero2017,
  author  = {Montes-Romero, Jes{\'u}s and Piliougine, Michel and Mu{\~n}oz, Jos{\'e} Vicente and Fern{\'a}ndez, Eduardo F. and de la Casa, Juan},
  title   = {Photovoltaic Device Performance Evaluation Using an Open-Hardware System and Standard Calibrated Laboratory Instruments},
  journal = {Energies}, volume = {10}, number = {11}, pages = {1869}, year = {2017},
  doi     = {10.3390/en10111869}
}
@article{Morales2021review,
  author  = {Morales-Aragon{\'e}s, Jos{\'e} Ignacio and D{\'a}vila-Sacoto, Miguel and Gonz{\'a}lez, Luis G. and Alonso-G{\'o}mez, V{\'i}ctor and Gallardo-Saavedra, Sara and Hern{\'a}ndez-Callejo, Luis},
  title   = {A Review of {I--V} Tracers for Photovoltaic Modules: Topologies and Challenges},
  journal = {Electronics}, volume = {10}, number = {11}, pages = {1283}, year = {2021},
  doi     = {10.3390/electronics10111283}
}
@article{Xiao2025,
  author  = {Xiao, Weidong},
  title   = {Comparison Study of Converter-Based {I--V} Tracers in Photovoltaic Power Systems for Outdoor Detection},
  journal = {Energies}, volume = {18}, number = {14}, pages = {3818}, year = {2025},
  doi     = {10.3390/en18143818}
}
@article{DeRiso2024,
  author  = {De Riso, Monica and Dhimish, Mahmoud and Guerriero, Pierluigi and others},
  title   = {Design of a Portable Low-Cost {I-V} Curve Tracer for On-Line and In Situ Inspection of {PV} Modules},
  journal = {Micromachines}, volume = {15}, number = {7}, pages = {896}, year = {2024},
  doi     = {10.3390/mi15070896}
}
@article{Morales2021online,
  author  = {Morales-Aragon{\'e}s, Jos{\'e} Ignacio and Gallardo-Saavedra, Sara and Alonso-G{\'o}mez, V{\'i}ctor and S{\'a}nchez-Pacheco, Francisco Jos{\'e} and Gonz{\'a}lez, Miguel Angel and Mart{\'i}nez, Oscar and Mu{\~n}oz-Garc{\'i}a, Miguel Angel and Alonso-Garc{\'i}a, Mar{\'i}a del Carmen and Hern{\'a}ndez-Callejo, Luis},
  title   = {Low-Cost Electronics for Online {I-V} Tracing at Photovoltaic Module Level: Development of Two Strategies and Comparison between Them},
  journal = {Electronics}, volume = {10}, number = {6}, pages = {671}, year = {2021},
  doi     = {10.3390/electronics10060671}
}
@article{Caceres2020,
  author  = {C{\'a}ceres, Manuel and Firman, Andr{\'e}s and Montes-Romero, Jes{\'u}s and Gonz{\'a}lez Mayans, Alexis Ra{\'u}l and Vera, Luis Horacio and Fern{\'a}ndez, Eduardo F. and de la Casa Higueras, Juan},
  title   = {Low-Cost {I--V} Tracer for {PV} Modules under Real Operating Conditions},
  journal = {Energies}, volume = {13}, number = {17}, pages = {4320}, year = {2020},
  doi     = {10.3390/en13174320}
}
@article{Piliougine2024,
  author  = {Piliougine, Michel and S{\'a}nchez-Friera, Paula and Spagnuolo, Giovanni},
  title   = {Comparative of {IEC} 60891 and Other Procedures for Temperature and Irradiance Corrections to Measured {I--V} Characteristics of Photovoltaic Devices},
  journal = {Energies}, volume = {17}, number = {3}, pages = {566}, year = {2024},
  doi     = {10.3390/en17030566}
}
@article{Luciani2021,
  author  = {Luciani, Silvia and Coccia, Gianluca and Tomassetti, Sebastiano and Pierantozzi, Mariano and Di Nicola, Giovanni},
  title   = {Correction Procedures for Temperature and Irradiance of Photovoltaic Modules: Determination of Series Resistance and Temperature Coefficients by Means of an Indoor Solar Flash Test Device},
  journal = {Tecnica Italiana -- Italian Journal of Engineering Science}, volume = {65}, number = {2-4}, pages = {264--270}, year = {2021},
  doi     = {10.18280/ti-ijes.652-419}
}
@article{Spertino2015,
  author  = {Spertino, Filippo and Ahmad, Jawad and Ciocia, Alessandro and Di Leo, Paolo and Murtaza, Ali F. and Chiaberge, Marcello},
  title   = {Capacitor charging method for {I--V} curve tracer and {MPPT} in photovoltaic systems},
  journal = {Solar Energy}, volume = {119}, pages = {461--473}, year = {2015},
  doi     = {10.1016/j.solener.2015.06.032},
  note    = {Preprint: https://iris.polito.it/handle/11583/2620407}
}
@manual{TIINA228,
  organization = {Texas Instruments},
  title        = {{INA228}: 85-V, 20-Bit, Ultra-Precise Power/Energy/Charge Monitor With {I2C} Interface},
  number       = {SLYS021A}, year = {2022}
}
@manual{TIINA219,
  organization = {Texas Instruments},
  title        = {{INA219}: Zero-Drift, Bidirectional Current/Power Monitor With {I2C} Interface},
  number       = {SBOS448G}, year = {2015}
}
```

## Anexo A — PDFs locales (papers/M_*)

| Archivo | Contenido | Págs. | Estado |
|---|---|---|---|
| M_01_osti_nrel_iv_measurement_techniques.pdf | Cox y Warner 1982, trazador capacitivo 10 kW (OSTI) | 29 | PDF válido |
| M_02_openhardware_energies2017.pdf | Evaluación open-hardware vs patrones (clasificación 5 principios) | 19 | PDF válido |
| M_03_review_topologies_duran_electronics2021.pdf | Revisión de topologías y potencia disipada | 21 | PDF válido |
| M_04_whiterose.pdf | De Riso et al. 2024, trazador portátil en línea, error < 3 % | 18 | PDF válido |
| M_05_online_tracing_electronics2021.pdf | Dos estrategias en línea + comparativa MOSFET/capacitor | 22 | PDF válido |
| M_06_lowcost_tracer_energies2020.pdf | Cáceres et al., dimensionamiento C y análisis de error | 17 | PDF válido |
| M_07_converter_tracers_energies2025.pdf | Xiao, comparativa de trazadores con convertidor | 13 | PDF válido |
| M_08_correction_procedures_iipta2022.pdf | Luciani et al., Rs'/κ' por flash solar según IEC 60891 | 7 | PDF válido |
