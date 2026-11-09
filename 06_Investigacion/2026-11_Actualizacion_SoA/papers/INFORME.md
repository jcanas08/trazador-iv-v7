# Actualización del estado del arte 2023–2026: trazadores de curva I-V fotovoltaica

**Veredicto.** La literatura 2023–2026 confirma la carga capacitiva como la opción de menor coste y mayor velocidad para un trazador portátil, con error relativo medio <3 % en un prototipo de 40 V/10 A [1] y 163 € de materiales para 100 V/12 A [2]. El frente activo es la medición en línea: carga lineal a nivel de módulo [3] y strings de hasta 1500 V/20 A con IGBT [4]. Para el V7 (0–100 V/0–30 A, <100 USD) ningún trabajo cumple las tres condiciones: el único <100 USD verificado se queda en 35 V/5 A [5] y el de 100 V llega a 12 A por 163 € [2]. La tensión es alcanzable; 30 A/<100 USD no.

## 1. Verificación de la línea base

Las ocho referencias existen; siete coinciden en DOI, volumen y páginas. **Spertino et al. 2015 está mal citado**: el DOI 10.1016/j.solener.2015.07.041 corresponde a Ajanovic y Haas, *Solar Energy* 121:169–180; el correcto es 10.1016/j.solener.2015.06.032, *Solar Energy* 119:461–473, con Murtaza y Chiaberge como coautores (no Mwangi ni Russo) [6]. Zhu y Xiao 2020 es *Solar Energy* 196:346–357, DOI 10.1016/j.solener.2019.12.020 [7]; las otras cinco coinciden [8][2][1][9][10]. Cox y Warner es DOE/ET/20279-215, 29 pp., OSTI 6764879 [11].

## 2. Evidencia comparada (2020–2026)

| Ref | Arquitectura | V/I | P máx | Exactitud | Validación | Coste | MCU/ADC |
|---|---|---|---|---|---|---|---|
| [12] | Capacitiva 220 µF/450 V | 228,6 V/1,86 A | 309 W | n.r. | 4 strings, campo | n.r. | PIC18F4550 |
| [3] | Darlington lineal | 40 V/10 A | 400 W | RSD <10 % | Campo, en línea | 355 € | dsPIC33E 12 bit |
| [13] | Ídem vs PV200 | 40 V/10 A | 400 W | Voc 98,7 %; Isc 99,2 % | Laboratorio | n.r. | dsPIC33E 500 kS/s |
| [4] | IGBT dual | 1500 V/20 A | 3,6 kW | <2 % vs modelo | String 15 módulos, en línea | <35 000 INR | STM32 |
| [14] | Buck CN3722 | 22 V | 5 W | Pm −1,3 % vs SMU | Indoor | <15 € placa | ADS1115 |
| [5] | Banco R con relés | 35 V/5 A | 175 W | MAPE 4,40 % | Campo, 23 puntos | <100 USD | Mega 10 bit |
| [15] | MOSFET lineal | 36 V/±15 A | 540 W | <1 % | Campo, 100 W | ~700 USD | ESP32 + INA260 |
| [2] | Capacitiva | 100 V/12 A | 245 W | Incertidumbre certificada | 2 laboratorios | 163 € | PSoC 5LP 20 bit |

## 3. Hallazgos por familia

**Carga capacitiva.** Rivai 2025 usa 220 µF/450 V e IGBT para medir cuatro strings de 228,6 V/1,86 A a la vez [12]; Ki 2024 suprime el sensor de corriente y calcula I desde dV/dt con 1–2 mF [16]. La limitación clásica —Isc real exige R=0— la documenta JINST 2023: ninguno de sus dos sistemas capacitivos obtiene Isc [17]. Gulkowski 2024 usa un PVPM 2540C comercial (25–250 V, 2–40 A, ±5 % Pmax) en CdTe y CIGS [18].

**Carga lineal (MOSFET/IGBT).** Es la familia que más creció. De Riso 2024 usa Darlington en dos ramas, 40 V/10 A, <1 s y 355 €, con desconexión para medir en línea [3]; frente al PV200 obtiene Voc 98,7 % e Isc 99,2 % [13]. Appana 2026 la lleva al string: IGBT dual, 1500 V/20 A, <1 s, <2 % y <35 000 INR, sin interrumpir la planta [4]. El límite es térmico (3,6 kW); SAS 2026 compara carga capacitiva y MOSFET para medir in-situ sin desconectar el módulo [19].

**Banco resistivo conmutado.** Machado 2025 automatiza ocho resistencias con relés: 35 V/5 A, 23 puntos, 45 s, <100 USD y MAPE 4,40 % [5]. Única propuesta <100 USD del periodo, pero su ADC de 10 bits y lentitud no sirven para 30 A.

**Convertidor DC-DC.** Muñoz 2024 usa un buck CN3722 de <15 € con ADS1115 y logra Pm −1,3 % frente a un SMU Keysight [14]; Rhiat 2026 usa un boost síncrono de 300 W con ADS1115/ACS712 y desviación máxima de 41,5 mA, aunque su Pmax reconstruida es 27 W frente a 30 W nominales [20]. Labiod 2025 usa buck-boost con TMS320F28379D para IA, sin exactitud declarada [21]. Permite medir en línea, pero el ripple y el punto cercano a Isc son su debilidad [7][9].

**Cuatro cuadrantes.** No apareció un trazador dedicado de esta familia en las revistas objetivo. Persiste como referencia de laboratorio (SMU) [22] y en analizadores comerciales limitados a 14 V/250 mA [23]. Drif 2024 evita el instrumento: deriva la curva en polarización inversa (QII) a partir de dos curvas directas, una con una célula sombreada [24].

## 4. Implicaciones para V7/V8

1. Mantener la carga capacitiva: evita disipar 3 kW y logra 100 V/12 A por 163 € [2].
2. Los 30 A son el diferenciador: solo los trazadores de string llegan a 20 A [4][25]. A 30 A un shunt de 5 mΩ disipa 4,5 W.
3. El coste <100 USD no está respaldado a 100 V/30 A: la referencia más cercana es 163 € a 100 V/12 A [2]; a 35 V/5 A sí se cumple [5]. Sepárese coste de prototipo y coste por placa; desglosar el banco.
4. Para V8 en línea, el patrón es desconexión temporal con bypass (De Riso) o IGBT dual no intrusivo (Appana); ambos renuncian al capacitor [3][4].

## 5. Limitaciones

Se accedió al texto completo de 23 de las 36 fuentes inventariadas en fuentes.csv; las de pago (IEEE conferencias, Springer, JINST, Applied Solar Energy) se evaluaron por resumen y metadatos [NO VERIFICADO en texto completo]. No se localizó ningún trabajo con 30 A en módulo individual ni incertidumbre calibrada a 100 V/30 A. La exactitud no es comparable (MAPE, error vs SMU, RSD). La columna nota de fuentes.csv detalla aporte, rango y BOM de cada trabajo.

## Referencias

[1] M. De Riso, M. Dhimish, P. Guerriero y S. Daliento, "Design of a portable low-cost I-V curve tracer for on-line and in situ inspection of PV modules," *Micromachines*, vol. 15, no. 7, art. 896, 2024, doi: 10.3390/mi15070896.
[2] M. Cáceres *et al.*, "Low-cost I–V tracer for PV modules under real operating conditions," *Energies*, vol. 13, no. 17, art. 4320, 2020, doi: 10.3390/en13174320.
[3] M. De Riso, I. Matacena, P. Guerriero y S. Daliento, "A wireless self-powered I-V curve tracer for on-line characterization of individual PV panels," *IEEE Trans. Ind. Electron.*, vol. 71, no. 9, pp. 11508–11518, 2024, doi: 10.1109/TIE.2023.3344843.
[4] N. S. Appana *et al.*, "Adaptive dual-IGBT architecture with wireless control for rapid I–V characterization and fault detection in utility-scale PV strings," *Int. Trans. Electr. Energy Syst.*, vol. 2026, art. 8769951, 2026, doi: 10.1155/etep/8769951.
[5] P. L. O. Machado *et al.*, "A low-cost Arduino-based I–V curve tracer with automated load switching for PV panel characterization," *Appl. Sci.*, vol. 15, no. 15, art. 8186, 2025, doi: 10.3390/app15158186.
[6] F. Spertino *et al.*, "Capacitor charging method for I–V curve tracer and MPPT in photovoltaic systems," *Solar Energy*, vol. 119, pp. 461–473, 2015, doi: 10.1016/j.solener.2015.06.032.
[7] Y. Zhu y W. Xiao, "A comprehensive review of topologies for photovoltaic I–V curve tracer," *Solar Energy*, vol. 196, pp. 346–357, 2020, doi: 10.1016/j.solener.2019.12.020.
[8] J. I. Morales-Aragonés *et al.*, "A review of I–V tracers for photovoltaic modules: Topologies and challenges," *Electronics*, vol. 10, no. 11, art. 1283, 2021, doi: 10.3390/electronics10111283.
[9] W. Xiao, "Comparison study of converter-based I–V tracers in photovoltaic power systems for outdoor detection," *Energies*, vol. 18, no. 14, art. 3818, 2025, doi: 10.3390/en18143818.
[10] M. Piliougine, P. Sánchez-Friera y G. Spagnuolo, "Comparative of IEC 60891 and other procedures for temperature and irradiance corrections to measured I–V characteristics of photovoltaic devices," *Energies*, vol. 17, no. 3, art. 566, 2024, doi: 10.3390/en17030566.
[11] C. H. Cox y T. H. Warner, "Photovoltaic I-V curve measurement techniques," MIT Electric Power Systems Engineering Laboratory, Rep. DOE/ET/20279-215, 1982. [En línea]. Disponible: https://doi.org/10.2172/6764879
[12] A. Rivai *et al.*, "A multi-string photovoltaic current-voltage (I-V) curve tracer," *J. Phys. Conf. Ser.*, vol. 2942, art. 012001, 2025, doi: 10.1088/1742-6596/2942/1/012001.
[13] M. De Riso *et al.*, "Enhanced photovoltaic panel diagnostics: Advancing a high-precision and low-cost I–V curve tracer," *IEEE Trans. Instrum. Meas.*, vol. 73, art. 9006110, pp. 1–10, 2024, doi: 10.1109/TIM.2024.3484517.
[14] J. V. Muñoz *et al.*, "Novel indoor educational I-V tracer for photovoltaic modules," *Electronics*, vol. 13, no. 24, art. 4932, 2024, doi: 10.3390/electronics13244932.
[15] C. K. Madsen y B. Jiang, "PV-Scope test system: Photovoltaic module characterization with maximum power, efficiency, and environmental sensing," *Electronics*, vol. 14, no. 21, art. 4305, 2025, doi: 10.3390/electronics14214305.
[16] S.-D. Ki *et al.*, "Current-sensorless method for photovoltaic system using capacitor charging characteristics," *Energies*, vol. 17, no. 19, art. 4971, 2024, doi: 10.3390/en17194971.
[17] W. Xiao *et al.*, "Two sets of capacitor load based I-V curve tracer for photovoltaic cell," *J. Instrum.*, vol. 18, no. 9, art. P09028, 2023, doi: 10.1088/1748-0221/18/09/P09028.
[18] S. Gulkowski y E. Krawczak, "Thin-film photovoltaic modules characterisation based on I-V measurements under outdoor conditions," *Energies*, vol. 17, no. 23, art. 5853, 2024, doi: 10.3390/en17235853.
[19] T. Michelon *et al.*, "Embedded measurement techniques for in-situ I-V characterization of photovoltaic modules," in *Proc. IEEE Sensors Appl. Symp. (SAS)*, 2026, pp. 1–6, doi: 10.1109/SAS70013.2026.11744188.
[20] M. Rhiat *et al.*, "An innovative power converter based technique for on-site photovoltaic I-V characterization under natural irradiance," *Sci. Rep.*, vol. 16, art. 7902, 2026, doi: 10.1038/s41598-026-39626-w.
[21] C. Labiod *et al.*, "Enhanced photovoltaic panel diagnostics through AI integration with experimental DC to DC buck boost converter implementation," *Sci. Rep.*, vol. 15, art. 295, 2025, doi: 10.1038/s41598-024-84365-5.
[22] J. A. Villarejo y R. García Valverde, "Source measure unit for photovoltaic device characterization: Scientific instrumentation developed for experimental research," Universidad Politécnica de Cartagena, 2024. [En línea]. Disponible: https://hdl.handle.net/10317/21459
[23] S. J. Martínez-Deusa, C. A. Gómez-García y J. Velasco-Medina, "A platform for outdoor real-time characterization of photovoltaic technologies," *Energies*, vol. 16, no. 6, art. 2907, 2023, doi: 10.3390/en16062907.
[24] M. Drif *et al.*, "A novel method to obtain reverse bias I–V curves for single cells integrated in photovoltaic modules," *Power Electron. Drives*, vol. 9, no. 1, pp. 412–427, 2024, doi: 10.2478/pead-2024-0027.
[25] N. S. Appana, N. Basa y K. Dusarlapudi, "Design and implementation of cost-effective PV string I-V and P-V curve tracer by using IGBT as a power electronic load," in *Proc. 6th Int. Conf. Energy, Power Environ. (ICEPE)*, 2024, pp. 1–7, doi: 10.1109/ICEPE63236.2024.10668943.
