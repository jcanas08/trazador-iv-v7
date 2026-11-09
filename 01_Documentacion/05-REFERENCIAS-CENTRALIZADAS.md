---
title: Referencias Centralizadas — Trazador I-V Capacitivo
tags:
  - project/iv-tracer
  - references
  - datasheets
  - bibliography
status: en-desarrollo
version: 4
date: 2026-06-29
aliases:
  - Referencias Trazador
  - Datasheets Trazador
  - Bibliografía IV Tracer
---

# Referencias Centralizadas

> [!info] Fuente única de enlaces
> Todos los datasheets, papers, modelos 3D y recursos del proyecto se centralizan aquí. Otros documentos deben enlazar a esta página (p. ej. `[[05-REFERENCIAS-CENTRALIZADAS#1. Datasheets de componentes (inventario del proyecto)]]`) en lugar de repetir URLs.

---

## 1. Datasheets de componentes (inventario del proyecto)

Inventario completo de las **18 carpetas de datasheets/modelos 3D** que tienes en el proyecto. Cada fila corresponde a una carpeta; pega el enlace local 📌 cuando lo tengas.

| Referencia / carpeta              | Componente                                                    | Enlace público                                                                                                                  | Enlace local 📌            |
| --------------------------------- | ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- | -------------------------- |
| `B0303S-1W(DC-DC_Insolator_3.3v)` | Convertidor DC-DC aislado 3.3 V (aislamiento de alimentación) | 📌 datasheet pendiente                                                                                                          | [[C512034.pdf]]            |
| `BQ27421YZFR-G1A(BatteryMonitor)` | Fuel gauge / monitor de batería BQ27421-G1A                   | [TI — BQ27421-G1](https://www.ti.com/product/BQ27421-G1)                                                                        | [[bq27421-g1.pdf]]         |
| `CD2946800UF63V169(CapCD)`        | Condensador electrolítico de descarga (banco capacitivo)      | 📌 datasheet pendiente                                                                                                          | [[C3975295.pdf]]           |
| `G3F-12MV3(Rele)`                 | Relé de estado sólido G3F-12MV3 (conmutación carga/descarga)  | [Omron — G3F](https://www.omron.com/global/en/products/)                                                                        | [[C771743.pdf]]            |
| `HS96L03W2C03(OledDisplay)`       | Pantalla OLED HS96L03 (interfaz local)                        | 📌 datasheet pendiente                                                                                                          | [[C5248080.pdf]]           |
| `INA228AIDGSR(Ina228)`            | Monitor de potencia/corriente INA228 (medición principal)     | [Datasheet TI SBOS948C (2023)](https://www.ti.com/lit/ds/symlink/ina228.pdf) · [Producto TI](https://www.ti.com/product/INA228) | [[ina228.pdf]]             |
| `IRF630NSTRLPBF(Nmos)`            | MOSFET de potencia N-channel IRF630N                          | [Datasheet Infineon/IR — IRF630N](https://www.infineon.com/dgdl/irf630n.pdf)                                                    | [[C520651.pdf]]            |
| `ISO1540DR(I2C_Insolator)`        | Aislador digital de bus I²C ISO1540                           | [Datasheet TI — ISO1540](https://www.ti.com/lit/ds/symlink/iso1540.pdf) · [Producto TI](https://www.ti.com/product/ISO1540)     | [[iso1541.pdf]]]           |
| `L7812CV(Linear_Regulator)`       | Regulador lineal +12 V L7812CV                                | [Datasheet ST — L78xx](https://www.st.com/resource/en/datasheet/l78.pdf)                                                        | [[C2914.pdf]]              |
| `LM5164DDAR(Buck_Regulator)`      | Regulador conmutado buck LM5164                               | [Datasheet TI — LM5164](https://www.ti.com/lit/ds/symlink/lm5164.pdf) · [Producto TI](https://www.ti.com/product/LM5164)        | [[lm5164.pdf]]             |
| `PC817X2CSP9F(Octo)`              | Optoacoplador PC817 (aislamiento de señal)                    | [Datasheet Sharp — PC817](https://www.sharp-world.com/products/device/lineup/data/pdf/datasheet/pc817_e.pdf)                    | [[C66405.pdf]]             |
| `R_SHUNT(Ina_shunt)`              | Resistencia shunt de medición del INA228                      | 📌 datasheet pendiente                                                                                                          | 📌 datasheet pendiente     |
| `R100W10RJ(ResPot)`               | Resistencia de potencia 100 W 10 Ω (descarga)                 | 📌 datasheet pendiente                                                                                                          | [[ENG_DS_1773035_E.pdf]]   |
| `SD-Card(Memory_slot)`            | Conector / ranura microSD (almacenamiento de capturas)        | 📌 datasheet pendiente                                                                                                          | [[C116683.pdf]]            |
| `SF5015SM12(CoolingFan)`          | Ventilador de refrigeración 12 V SF5015SM12                   | 📌 datasheet pendiente                                                                                                          | [[C729751.pdf]]            |
| `XB5353A(BMS_Ext)`                | Protección de batería / BMS externo XB5353A                   | 📌 datasheet pendiente                                                                                                          | [[C80628.pdf]]             |
| `XiaoEsp32C3(MCU)`                | Microcontrolador Seeed XIAO ESP32-C3 (MCU principal)          | [Guía Seeed — Getting Started](https://wiki.seeedstudio.com/XIAO_ESP32C3_Getting_Started/)                                      | [[esp32-c3_datasheet.pdf]] |
| `XSD(HeatSink)`                   | Disipador térmico (gestión térmica de potencia)               | 📌 datasheet pendiente                                                                                                          | [[C4648.pdf]]              |

> [!warning] Enlaces S3 temporales
> Varios datasheets se referenciaban antes mediante enlaces S3 con caducidad. **No son permanentes.** Usa siempre los enlaces locales de la columna 📌 (archivos guardados en la carpeta `Datasheets/` de la bóveda) o los enlaces públicos del fabricante.

---

## 2. Códigos LCSC

> 📌 **Pendiente:** Completar los códigos LCSC (`Cxxxxx`) de cada componente de la BOM con su datasheet correspondiente. Ver BOM en [[01-DESARROLLO-HARDWARE#10. Lista de materiales (BOM) — resumen]].

| Código LCSC | Componente | Datasheet local |
|---|---|---|
| 📌 Cxxxxx | 📌 | 📌 |

---

## 3. Modelos 3D de componentes

> [!info] Modelos 3D (STEP/STL/WRL)
> Estos modelos están en la carpeta de documentación y se deja claro donde y de que componentes son

| Referencia / carpeta              | Componente                            |
| --------------------------------- | ------------------------------------- |
| `B0303S-1W(DC-DC_Insolator_3.3v)` | Convertidor DC-DC aislado 3.3 V       |
| `BQ27421YZFR-G1A(BatteryMonitor)` | Fuel gauge BQ27421-G1A                |
| `CD2946800UF63V169(CapCD)`        | Condensador electrolítico de descarga |
| `G3F-12MV3(Rele)`                 | Relé de estado sólido                 |
| `HS96L03W2C03(OledDisplay)`       | Pantalla OLED                         |
| `INA228AIDGSR(Ina228)`            | Monitor INA228                        |
| `IRF630NSTRLPBF(Nmos)`            | MOSFET IRF630N                        |
| `ISO1540DR(I2C_Insolator)`        | Aislador I²C ISO1540                  |
| `L7812CV(Linear_Regulator)`       | Regulador lineal L7812CV              |
| `LM5164DDAR(Buck_Regulator)`      | Regulador buck LM5164                 |
| `PC817X2CSP9F(Octo)`              | Optoacoplador PC817                   |
| `R_SHUNT(Ina_shunt)`              | Resistencia shunt                     |
| `R100W10RJ(ResPot)`               | Resistencia de potencia               |
| `SD-Card(Memory_slot)`            | Ranura microSD                        |
| `SF5015SM12(CoolingFan)`          | Ventilador de refrigeración           |
| `XB5353A(BMS_Ext)`                | Protección de batería XB5353A         |
| `XiaoEsp32C3(MCU)`                | XIAO ESP32-C3                         |
| `XSD(HeatSink)`                   | Disipador térmico                     |

---

## 4. Bibliografía académica

1. Y. Zhu y W. Xiao, "A comprehensive review of topologies for photovoltaic I-V curve tracer," *Solar Energy*, vol. 196, pp. 346–357, 2020.
2. F. Spertino, J. Ahmad, A. Ciocia, P. Di Leo, A. F. Murtaza y M. Chiaberge, "Capacitor charging method for I-V curve tracer and MPPT in photovoltaic systems," *Solar Energy*, vol. 119, pp. 461–473, 2015.
3. "A capacitor based fast I-V characteristics tester for photovoltaic arrays," *Energy Procedia*, 2018.
4. "Development of a capacitor charging based quick I-V curve tracer with automatic parameter extraction for photovoltaic arrays," *Energy Conversion and Management*, 2020.
5. P. Casado, J. M. Blanes, A. Garrigós y otros, "A Raspberry Pi based photovoltaic I-V curve tracer," *HardwareX*, vol. 11, e00262, 2022.
6. M. Cáceres y otros, "A Low-Cost I-V Tracer for PV Modules under Real Operating Conditions," *Energies*, 2020.
7. "Design and implementation of a photovoltaic I-V curve tracer," *Energy Conversion and Management*, 2018.
8. "Design of a Portable Low-Cost I-V Curve Tracer for On-Line Diagnosis of PV Modules," *Micromachines*, 2024.

> [!note] Documento académico del proyecto
> | Recurso | Detalle |
> |---|---|
> | Artículo técnico-académico | Documento integral del proyecto (usado para XVIII RREDSI — Nodo Caldas) [[Trazador_IV_2026.docx.pdf]]|
> | Institución | Universidad Autónoma de Manizales (UAM) — Semillero de Energías Renovables |
> | Autores | Juan Esteban Cañas Gómez · Iván Alberto Arias Galvis · Juan Camilo Velásquez Micolta |

---

## 5. Recursos de firmware y foros

| Recurso | Enlace | Uso |
|---|---|---|
| arduino-esp32 (soporte de placa) | [GitHub — espressif/arduino-esp32, issue #6237](https://github.com/espressif/arduino-esp32/issues/6237) | Depuración de soporte ESP32 |
| Foro Seeed Studio | [Hilo #275993](https://forum.seeedstudio.com/t/275993) | Soporte XIAO ESP32-C3 |
| Adafruit INA228 (librería) | 📌 enlace pendiente | Driver del sensor |
| Adafruit SSD1306 (librería) | 📌 enlace pendiente | Pantalla OLED |

---

## 6. Recursos de MPPT y referencia (concepción)

- [TI INA228 — página de producto (ES-MX)](https://www.ti.com/product/es-mx/INA228)
- [cirkitdesigner — componente INA228](https://docs.cirkitdesigner.com/component/c6fc457b-44c5-f195-5755-4a8531f33c6b/ina228)
- [Instructables — ESP32 Dual-Phase Interleaved MPPT](https://www.instructables.com/DIY-ESP32-Based-Dual-Phase-Interleaved-MPPT/)
- [how2electronics — MPPT con Arduino](https://how2electronics.com/designing-of-mppt-solar-charge-controller-using-arduino/)
- [Nature — artículo MPPT (s41598-025-95136-1)](https://www.nature.com/articles/s41598-025-95136-1)
- [Repositorio UNAD — tesis MPPT](https://repository.unad.edu.co/jspui/bitstream/10596/63851/1/hesegurag.pdf)
- [SciELO Colombia — artículo MPPT](http://www.scielo.org.co/scielo.php?script=sci_arttext&pid=S0121-750X2023000200206)

---

## 7. Herramientas de desarrollo

| Herramienta | Versión | Uso |
|---|---|---|
| Arduino IDE | 2.x | Firmware |
| LTspice | XVII | Simulación de circuitos |
| KiCad | 8.0 | Esquemático y PCB (proyecto `Curve_Tracer_IV`) |
| Python | 3.11+ | Software de análisis (ver [[04-SOFTWARE-ANALYZER]]) |
| PyInstaller | — | Empaquetado del ejecutable portable del Analyzer |
