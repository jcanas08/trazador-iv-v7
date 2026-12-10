# Biblioteca del Trazador I-V

Documentos catalogados: **69**. Generado el 2026-11-18.

| ID | Año | Tipo | Título | Uso |
|---|---|---|---|---|
| D-0001 | 2015 | datasheet | INA219: Zero-Drift, Bidirectional Current/Power Monitor With I2C Interface | Sensor del diseño previo a la V5; comparativa de exactitud con INA228. |
| D-0011 | 2016 | datasheet | ISO1540: Bidirectional I2C Isolator | Aislador I2C del V6; alternativa para auxiliares lentos del V7. |
| D-0006 | 2018 | datasheet | ISO7741: High-Speed, Robust-EMC Reinforced Quad-Channel Digital Isolator | SPI aislado entre ADC de potencia y MCU; 3 kVrms. |
| D-0008 | 2018 | datasheet | TLP5702: Photocoupler for IGBT/MOSFET Gate Drive | Driver de gate aislado para la conmutación del banco. |
| D-0009 | 2019 | datasheet | HF105F: Miniature High-Power Relay | Relé principal del banco (30 A); variante de 12 V por confirmar. |
| D-0012 | 2019 | datasheet | LM5164: 6-V to 100-V Input, 1-A Synchronous Buck Converter | Buck de la cadena de alimentación del V6; candidato para el V7. |
| D-0005 | 2020 | datasheet | ADS131M04: 4-Channel, Simultaneously-Sampling, 24-Bit, Delta-Sigma ADC | ADC de la cadena aislada; 32 kSPS por canal, 4 canales. |
| D-0007 | 2020 | datasheet | B0505S-1WR3: 1 W Isolated DC-DC Converter | Alimentación aislada del lado HV (5 V, 1 W). |
| D-0004 | 2021 | datasheet | AMC3301: Reinforced Isolated Amplifier With Integrated DC/DC Converter | Canal de corriente/tensión aislado del V7-A; exactitud de ganancia ±0,2 %. |
| D-0016 | 2021 | datasheet | AMC1311B: Isolated Amplifier 0-2V 1GOhm SOIC-8 | PCBA medicion JPCC - canal tension confirmado U3 |
| D-0002 | 2022 | datasheet | INA228: 85-V, 20-Bit, Ultra-Precise Power/Energy/Charge Monitor With I2C Interface | Sensor del V6 y candidato del V7; fuente de LSB, calibración y límites de bus. |
| D-0010 | 2023 | datasheet | XIAO ESP32-C3 — ESP32-C3-based microcontroller module | MCU del V6; línea base de comparación con el S3. |
| D-0015 | 2023 | datasheet | RGA222M2ABK-2245: 2200uF 100V snap-in | PCBA conmutacion JPCC - banco 3x2200uF 100V 33J confirmado C1-C3 |
| D-0017 | 2023 | datasheet | B0303S-1WR3: DC-DC aislado 3.3V 1W | PCBA medicion JPCC - alimenta lado alto AMC1311B confirmado PS2 |
| D-0018 | 2023 | datasheet | 3N08192G33YC: oscilador 8.192MHz SMD3225 | PCBA medicion JPCC - reloj ADS131M04 confirmado CLK |
| D-0019 | 2023 | datasheet | ESP32-S3FH4R2: MCU QFN-56 4MB flash 2MB PSRAM | PCBA control JPCC - MCU confirmado U7 |
| D-0003 | 2024 | datasheet | XIAO ESP32-S3 — ESP32-S3-based microcontroller module | MCU candidato del V7: doble núcleo, PSRAM, USB-OTG, GDMA. |
| D-0013 | 2024 | datasheet | HS24S010B: TFT 2.4in 320x240 SPI ST7789 | PCBA HMI JPCC - display confirmado LISTA_CONFIRMADA DISP1 |
| D-0014 | 2024 | datasheet | FRTC1337S: RTC I2C SOP-8 | PCBA control JPCC - RTC confirmado U-RTC |
| D-0020 | 2024 | datasheet | HoSRX3920 2mOhm 5W 0.5% 25ppm shunt 3920 | PCBA medicion JPCC - shunt corriente 30A confirmado RS |
| D-0021 | 2024 | datasheet | B1212S-1WR3: DC-DC aislado 12V 1W DEXU | PCBA conmutacion JPCC - alimenta drivers gate confirmado |
| N-0009 | 2010 | norma | NTC 5513:2010 | Adopción colombiana de IEC 60904-1. Procedimiento de medida de la curva I-V de m |
| N-0011 | 2011 | norma | NTC 5679:2011 | Adopción colombiana de IEC 60891. Corrección de curvas I-V medidas a STC. Vigent |
| N-0004 | 2015 | norma | IEC 61829:2015 | Norma específica de medición en campo: exactitud ±1 % de Voc e Isc, sensado en t |
| N-0008 | 2016 | norma | IEC 61010-1:2010+AMD1:2016 | Seguridad del equipo de medida: distancias, categoría de medida, aislamiento a 1 |
| N-0006 | 2018 | norma | IEC 62446-1:2016+AMD1:2018 | Comisionado y documentación; la curva I-V es evidencia del acta. |
| N-0002 | 2019 | norma | IEC 60904-3:2019 | Define el espectro de referencia AM1.5G y las condiciones STC (1000 W/m², 25 °C) |
| N-0001 | 2020 | norma | IEC 60904-1:2020 | Procedimiento de medida I-V. Exige documentar el error capacitivo del barrido (≤ |
| N-0005 | 2021 | norma | IEC 60891:2021 | Procedimientos 1, 2 y 3 de traslado a STC; el proyecto implementa el Procedimien |
| N-0007 | 2021 | norma | IEC 61724-1:2021 | Clases de exactitud de monitorización; referencia para la metrología de irradian |
| N-0003 | 2022 | norma | IEC 60904-10:2022 | Linealidad de la respuesta con la irradiancia; base para justificar el uso de la |
| N-0010 | 2025 | norma | NTC 5678:2025 | Adopción colombiana de IEC 61829. Medida de curvas I-V de arreglos fotovoltaicos |
| P-0001 | 1982 | paper | Photovoltaic I-V Curve Measurement Techniques | Origen del método capacitivo; base histórica de la topología del trazador. |
| P-0024 | 1982 | paper | A high power current-voltage curve tracer employing a capacitive load | Alta 2026-11-09; pendiente de clasificar |
| P-0018 | 2015 | paper | Capacitor charging method for I–V curve tracer and MPPT in photovoltaic systems | Alta 2026-11-09; pendiente de clasificar |
| P-0002 | 2017 | paper | Photovoltaic Device Performance Evaluation Using an Open-Hardware System and Standard Calibrated Laboratory Instruments | Clasificación de los cinco principios de polarización y validación contra patron |
| P-0017 | 2017 | paper | IV Swinger 2 — Design Document | Diseño abierto más replicado; referencia de UX, protecciones y documentación de  |
| P-0025 | 2018 | paper | Flexible and Scalable Photovoltaic Curve Tracer | Alta 2026-11-09; pendiente de clasificar |
| P-0011 | 2019 | paper | PV Shading Fault Detection and Classification Based on I-V Curve Using Principal Component Analysis: Application to Isolated PV System | Firmas de sombreado y clasificación por PCA sobre la curva I-V. |
| P-0006 | 2020 | paper | Low-Cost I–V Tracer for PV Modules under Real Operating Conditions | Dimensionamiento del banco capacitivo y análisis de error en condiciones reales. |
| P-0019 | 2020 | paper | A comprehensive review of topologies for photovoltaic I–V curve tracer | Alta 2026-11-09; pendiente de clasificar |
| P-0022 | 2020 | paper | Development of a capacitor charging based quick I-V curve tracer with automatic parameter extraction for photovoltaic arrays | Alta 2026-11-09; pendiente de clasificar |
| P-0023 | 2020 | paper | Implementation of a plug and play I-V curve tracer dedicated to characterization and diagnosis of PV modules under real operating conditions | Alta 2026-11-09; pendiente de clasificar |
| P-0003 | 2021 | paper | A Review of I–V Tracers for Photovoltaic Modules: Topologies and Challenges | Revisión maestra de topologías; justifica la elección capacitiva y la comparació |
| P-0005 | 2021 | paper | Low-Cost Electronics for Online I-V Tracing at Photovoltaic Module Level: Development of Two Strategies and Comparison between Them | Comparativa MOSFET vs capacitor a nivel de módulo; coste 80–90 % menor que comer |
| P-0008 | 2021 | paper | Correction Procedures for Temperature and Irradiance of Photovoltaic Modules: Determination of Series Resistance and Temperature Coefficients by Means of an Indoor Solar Flash Test Device | Determinación experimental de Rs' y κ' para IEC 60891 con flash solar. |
| P-0012 | 2021 | paper | Performance Improvement of Perturb and Observe Maximum Power Point Tracking Technique for Solar PV Applications | Limitaciones del P&O clásico frente al barrido completo; contexto de comparación |
| P-0016 | 2021 | paper | Configurable IoT Open-Source Hardware and Software I-V Curve Tracer for Photovoltaic Generators | Arquitectura IoT madura (MQTT/Modbus/Grafana); referencia para la telemetría de  |
| P-0020 | 2021 | paper | Design and Development of Low Cost, Portable, On-Field I-V Curve Tracer Based on Capacitor Loading for High Power Rated Solar Photovoltaic Modules | Alta 2026-11-09; pendiente de clasificar |
| P-0014 | 2022 | paper | Impact Analysis of Potential Induced Degradation on Crystalline Silicon Solar Cell Performance by Correlating Practical Diagnosis with MATLAB Simulation | Firma de PID en la curva: caída de FF y colapso de Rsh. |
| P-0009 | 2023 | paper | Inductor Based I-V Curve Tracer for Photovoltaic Panels | Topología inductiva alternativa a la capacitiva; se revisa como contraste de arq |
| P-0010 | 2023 | paper | Extraction of Single Diode Model Parameters of Solar Cells and PV Modules by Combining an Intelligent Optimization Algorithm with Simplified Explicit Equation Based on Lambert W Function | Extracción de los cinco parámetros del modelo un diodo en PC (no en el MCU). |
| P-0034 | 2023 | paper | A Platform for Outdoor Real-Time Characterization of Photovoltaic Technologies | Investigación 2026-11; clasificar al citar |
| P-0004 | 2024 | paper | Design of a Portable Low-Cost I-V Curve Tracer for On-Line and In Situ Inspection of PV Modules | Benchmark de arquitectura: carga lineal de doble rama y medición en línea; refer |
| P-0013 | 2024 | paper | Comparative of IEC 60891 and Other Procedures for Temperature and Irradiance Corrections to Measured I–V Characteristics of Photovoltaic Devices | Fuente principal del algoritmo de corrección a STC (Procedimiento 1). |
| P-0021 | 2024 | paper | A Wireless Self-Powered I-V Curve Tracer for On-Line Characterization of Individual PV Panels | Alta 2026-11-09; pendiente de clasificar |
| P-0026 | 2024 | paper | A Cost-Effective Wireless Diagnostic Instrument for On-Line Characterization of PV Strings | Investigación 2026-11; clasificar al citar |
| P-0028 | 2024 | paper | A Wireless Self-Powered I-V Curve Tracer for On-Line Characterization of Individual PV Panels | Investigación 2026-11; clasificar al citar |
| P-0029 | 2024 | paper | A Novel Method to Obtain Reverse Bias I–V Curves for Single Cells Integrated in Photovoltaic Modules | Investigación 2026-11; clasificar al citar |
| P-0030 | 2024 | paper | Thin-Film Photovoltaic Modules Characterisation Based on I-V Measurements Under Outdoor Conditions | Investigación 2026-11; clasificar al citar |
| P-0031 | 2024 | paper | Current-Sensorless Method for Photovoltaic System Using Capacitor Charging Characteristics | Investigación 2026-11; clasificar al citar |
| P-0035 | 2024 | paper | Novel Indoor Educational I-V Tracer for Photovoltaic Modules | Investigación 2026-11; clasificar al citar |
| P-0007 | 2025 | paper | Comparison Study of Converter-Based I–V Tracers in Photovoltaic Power Systems for Outdoor Detection | Evidencia de que el rizado de los trazadores con convertidor degrada la precisió |
| P-0015 | 2025 | paper | A Low-Cost Arduino-Based I–V Curve Tracer with Automated Load Switching for PV Panel Characterization | Protocolo de validación publicable: MAPE 4,4 % contra datasheet, banco resistivo |
| P-0032 | 2025 | paper | Enhanced photovoltaic panel diagnostics through AI integration with experimental DC to DC Buck Boost converter implementation | Investigación 2026-11; clasificar al citar |
| P-0033 | 2025 | paper | PV-Scope Test System: Photovoltaic Module Characterization with Maximum Power, Efficiency, and Environmental Sensing | Investigación 2026-11; clasificar al citar |
| P-0037 | 2025 | paper | A Multi-String Photovoltaic Current-Voltage (I-V) Curve Tracer | Investigación 2026-11; clasificar al citar |
| P-0038 | 2025 | paper | Review of I–V Electrical Characterization Techniques for Photovoltaic Modules Under Real Installation Conditions | Investigación 2026-11; clasificar al citar |
| P-0036 | 2026 | paper | An innovative power converter based technique for on-site photovoltaic I-V characterization under natural irradiance | Investigación 2026-11; clasificar al citar |
