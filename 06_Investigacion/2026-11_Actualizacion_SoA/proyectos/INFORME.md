# Trazadores I-V: proyectos abiertos y equipos comerciales (2025–2026)

*Trazador I-V UAM · consulta 9-nov-2026*

## Veredicto

El ecosistema abierto sigue dominado por la **carga capacitiva**, con diseños 2017–2022 y mantenimiento escaso. El mercado se polarizó: trazadores de string de 1500 V con corrección STC (desde ~3 800 USD) y medidores MPPT de 40–60 USD **sin curva**. El trazador comercial completo más barato verificado es el PV210 (3 799 USD); ningún diseño abierto documenta incertidumbre a 100 V/30 A. La V7 no compite por precio con Uni-T sino por trazabilidad (curva, CSV, IEC 60891) a <100 USD.

Correcciones: el IV Swinger 2 es 80V/10A/450W (45 V es el límite de sus diodos); los 24 105 USD del HE2 son el kit FPC de 3 años (base 18 961 USD); el PV210 sigue en EE. UU. a 3799 USD.

## 1. Proyectos abiertos

| Proyecto | Carga / MCU-ADC | Rango | Costo · licencia | Estado |
|---|---|---|---|---|
| IV Swinger 2 [1] | Capacitiva; UNO+MCP3202 12bit | 80V/10A/450W | ~50USD · TAPR OHL+GPLv3 | v2.8.2; commit 2025; 2 issues |
| Casado 2022 [2] | Capacitiva 2200µF; RPi4+AD2 | 200V/20A | 1152€ · LGPL3, OSHWA ES000026 | Publicado; OSF |
| De Riso 2024 [3] | Lineal Darlington; dsPIC33EP | 40V; ≤100Wp | ~355€ · abierto | Medición *on-line* |
| Machado 2025 [4] | Banco R por relés; Arduino Mega | 35V/5A | <100USD | 45s; MAPE 4,4% |
| Cáceres 2020 [5] | Capacitiva; TivaC+LabVIEW | módulos/strings | <200€ | Incertidumbre certificada |
| PVTrace 2026 [6] | Capacitiva 6,6mF; ESP32, 2 ADC 12bit | 100V/20A | ~192USD · CERN-OHL-S | TRL 3, sin prototipo |

No existe IV Swinger 3: sin tag, carpeta ni hardware v3; solo una errata en `python3/README`. Última release v2.8.2; issues de 2021 y 2023 [1]. PVTrace es el más cercano a la V7 (100V/20A, 6,6mF, ESP32, IEC 60891, <200USD), pero su README admite legibilidad y aislamiento sin verificar [6].

## 2. Equipos comerciales

| Equipo | Carga | Rango | Puntos/barrido | Exactitud | Precio |
|---|---|---|---|---|---|
| PVA-1500T2 [7] | Capacitiva | 1500V; 30A (<19% ef.) / 10A (≥19%) | 100–500; 0,05–2s | ±(0,5%+0,25V); ±(0,5%+0,04A) | 15 051 USD [8]; 13 250 TestEquity |
| PVA-1500HE2 [7] | Capacitiva reforzada | 1500V/30A | 100–500; 9s entre barridos | ídem | 18 961 USD [8] |
| Seaward PV:1525-IV [9] | Capacitiva | 1500V/25A | dinámicos | no publicada | 3305 GBP sin IVA |
| HT I-V500w [10] | Capacitiva/STD | 1500V/10A o 1000V/15A | 128 | ±(0,5%+2) V; ±(1,0%+2) I | 4500 TestEquity; 5500 TEquipment |
| HT I-V600 [11] | Capacitiva | 1500V/40A | n.d.; 6,5MWh/h | no publicada | 12 000 USD |
| EKO MP-160 [12] | Carga electrónica | 300V/10A | 256; 2–330s | ±0,5% FS | cotización [NO VERIFICADO] |
| Uni-T UT673PV+ [13] | MPPT (sin curva) | 150V/20A/2200W | 5 escalares | ±(1,0%+10) Pmax | ~47€ (+); 60 USD base |

Un modelo varía hasta 30% entre tiendas (I-V500w: 4369–6325 USD). Megger no tiene trazador (PVK320/350: piranómetro+pinza+cables) [14]; Keysight usa SMU 210V/3A [15]; Applent no lista trazador I-V [16].

## 3. Arquitecturas dominantes

- **Campo (≤1500 V, ≤40 A): capacitiva.** Barrido en 0,05–2 s, sin red ni disipación; la usan Fluke, Seaward, HT y EKO MP-11 [7], [9]–[12]. Límite: la capacitancia del módulo; Fluke limita el T2 a 10 A en módulos >19% y crea el HE2 por eso [7].
- **Laboratorio: carga electrónica o SMU de 4 cuadrantes.** Permite polarización inversa, oscuridad y 256+ puntos [12], [15].
- **Utility-scale: capacitiva con capacidad térmica.** El criterio es throughput: 3,5MW/h (HE2) y 6,5MWh/h sin cool-down (I-V600) [7], [11].
- **Gama baja: medidor MPPT, no trazador.** Sin curva ni FF [13].

## 4. Implicaciones para la V7

1. El enemigo es la capacitancia del módulo y el tiempo de barrido, no el ADC: un banco pequeño concentra puntos en el codo y subestima el MPP.
2. Nadie bajo 1000 USD publica incertidumbre: ahí está la contribución [5].
3. El precio ya no basta: PVTrace (192 USD) y Uni-T (60 USD) existen; el diferencial es curva+STC+CSV a <100 USD.

## 5. Limitaciones

EKO y Keysight: precio sin verificar. Seaward, I-V600 y MP-160 no publican exactitud I-V: se marca n.d., no «buena». Datos de [2]–[5] de septiembre de 2026. Listados chinos de marketplace (GDPV) no verificables.

## Referencias

[1] C. Satterlee, "IV Swinger 2," GitHub, 2017.
[2] P. Casado *et al.*, "Raspberry Pi based photovoltaic I-V curve tracer," *HardwareX*, vol. 11, e00262, 2022, doi: 10.1016/j.ohx.2022.e00262.
[3] M. De Riso *et al.*, "Design of a portable low-cost I-V curve tracer," *Micromachines*, vol. 15, 896, 2024, doi: 10.3390/mi15070896.
[4] P. L. O. Machado *et al.*, "A low-cost Arduino-based I–V curve tracer," *Appl. Sci.*, vol. 15, 8186, 2025, doi: 10.3390/app15158186.
[5] M. Cáceres *et al.*, "Low-cost I–V tracer for PV modules," *Energies*, vol. 13, 4320, 2020, doi: 10.3390/en13174320.
[6] BoujeeEnjinia1701, "PVTrace," GitHub, 2026.
[7] Fluke, "PVA-1500 Series PV Analyzer," 2026.
[8] MyFlukeStore, "Solmetric I-V Curve Tracer Kits," 9-nov-2026.
[9] Seaward, "PV:1525 Series," ficha técnica, 2026.
[10] HT Instruments, "I-V500w," ficha técnica, rev. 1.09.
[11] HT Instruments, "I-V600," 2026.
[12] EKO Instruments, "PV evaluation systems," catálogo, 2021.
[13] UNI-T, "UT673PV / UT673PV+," 2026.
[14] Megger, "PVK320 / PVK350," catálogo, 2026.
[15] Keysight, "IV characterizations of solar cells," nota de aplicación 3125-1281, 2024.
[16] Applent Instruments, "Catálogo de instrumentos," 2026.