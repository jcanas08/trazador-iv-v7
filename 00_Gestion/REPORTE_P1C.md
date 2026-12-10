# Reporte de fase P1c — BOM unificado, CPL y costo

**Fecha:** 2026-12-10 · **Rama:** `p1c-bom` (desde `v7-p1b`) · **Tag:** `v7-p1c`
**Gate G2b:** costo manual 96,18 USD/placa (cabe en 100); 88/136 líneas con LCSC y stock;
15 excepciones heredadas/mecánicas y 3 líneas con stock 0 documentadas con alternativa.

## Entregables

| Entregable | Ruta | Estado |
|---|---|---|
| BOM unificado | `07_Diseno_V7/BOM_V7_UNIFICADO.csv` | 136 líneas, una por MPN/LCSC o grupo sin PN |
| BOM verificado | `07_Diseno_V7/BOM_V7_UNIFICADO_verificado_final.csv` | Consulta LCSC/JLCPCB en vivo |
| CPL | `07_Diseno_V7/CPL_V7_P1C.csv` | 106 líneas SMT/MANUAL; X/Y se llenan en P2a |
| Costos | `07_Diseno_V7/COSTO_P1C_ESCENARIOS.csv` | 4 escenarios |
| Mapa de valores | `07_Diseno_V7/scripts/lcsc_map_p1c.json` | 58 claves valor/huella → LCSC |
| Scripts | `07_Diseno_V7/scripts/{bom_p1c_final,cierre_p1c}.py` | Reproducibles |

## Decisión de costo (D-041)

El usuario autorizó sustituir los 2× LM5164 por LM5017 y ensamblaje manual. Al revisar el
pinout se encontró el **LM5169FNGUR** (LCSC C43351170): 120 V absolutos, 0,65 A, **pinout
idéntico al LM5164** (GND/VIN/EN/RON/FB/PGOOD/BST/SW/EP), **conserva PGOOD** y cuesta 5,0319 USD
con stock 19. Se implementó el LM5169 en U5 y U22; el LM5017 (1,7546 USD, stock 11.629) queda
como alternativa si el stock del LM5169 no alcanza, pero pierde PGOOD y exigiría un supervisor
externo. La diferencia de costo es 6,55 USD/placa; el total manual sigue bajo 100.

| Escenario | Componentes | PCB 150×230 | Stencil | Ensamble | Total | ¿Cabe 100? |
|---|---:|---:|---:|---:|---:|---|
| Manual, LM5169 | 80,09 | 15,78 | 0,31 | 0,00 | **96,18** | **sí** |
| PCBA parcial, LM5169 | 80,09 | 15,78 | 0,31 | 26,20 | 122,38 | no |
| Manual, LM5017 | 73,54 | 15,78 | 0,31 | 0,00 | 89,63 | sí |
| PCBA parcial, LM5017 | 73,54 | 15,78 | 0,31 | 26,20 | 115,83 | no |

El PCB de 150×230 se estima escalando por área el dato de 100×150 (6,86 → 15,78 USD); la
cotización real se hace en P2c. El fee de ensamble es la cota superior Economic (40 extended sin
exención preferred); una cotización real puede bajarlo, pero el escenario PCBA no cabe en 100.

## Carga de 3,3 V (verificación de criterio del usuario)

| Carga | Media | Pico |
|---|---:|---:|
| ESP32-S3 (WiFi) | 100 mA | 355 mA |
| ADS131M04 + oscilador | 22 mA | 22 mA |
| INA132, comparadores, lógica | 2 mA | 2 mA |
| LEDs de driver (2) | 19 mA | 19 mA |
| B0303S (2, carga real 30 mA c/u) | 70 mA | 70 mA |
| PGOOD, divisores | 2 mA | 2 mA |
| **Total** | **≈215 mA** | **≈470 mA** |

LM5169: 0,65 A continuos → 72 % en el pico, 33 % en media. Margen 28 % en pico; el bulk de
salida (22 µF + 10 µF) cubre los transitorios de WiFi. **Diseñado para**; se mide en P1d con
el ESP32 transmitiendo. Si el pico real supera 0,6 A, se vuelve al LM5164 (1 A) o se añade
supervisor al LM5017.

## BOM: composición y excepciones

- 88 líneas OK (LCSC, stock > 0 y precio).
- 30 líneas COBRE (25 test points + 5 net ties): sin PN ni colocación (D-030).
- 15 líneas EXCEPCIÓN: R1 (1 MΩ 0,1 % 2512), R26 (49,9 kΩ), C42/C43 (1,2/1,8 pF), C31/C32/
  C61/C62 (4,7 µF 100 V), L1 (150 µH), L3 (100 µH 1 A), SW1/SW2 (B3S-1000), J3, J5, J6, J7,
  J8, J9 (headers/SMA). Las de señal son herencia de Mod_MED (V6 validado); las mecánicas se
  fijan en P2c.
- 3 líneas SIN_STOCK con alternativa propuesta:
  - C2 (10 nF 0603 C0G, C53084448): usar 10 nF 0603 X7R o C277500 0402 (cambia huella).
  - C33/C63 (100 nF 100 V 0805, C3151888): C597289 (stock 15; alcanza para 10 unidades).
  - R29 (39,2 kΩ 0,1 %, C723512): 39 kΩ 1 % C25783 (desvío 0,5 % en el umbral UVLO).

Ninguna línea quedó sin identificar: las 15 excepciones y las 3 sin stock tienen PN propuesto
o razón documentada. La aprobación de la lista de excepciones queda para el usuario.

## Suministro crítico

| Parte | LCSC | Stock | Necesidad (5 placas) | Riesgo |
|---|---|---:|---:|---|
| LM5169FNGUR | C43351170 | 19 | 10 | Bajo; pedir 10 al aprobar |
| AMC3301DWER | C2869778 | 295 | 5 | Bajo |
| ADS131M04IPWR | C2862562 | 3.369 | 5 | Bajo |
| ESP32-S3FH4R2 | C3013940 | 4.240 | 5 | Bajo |
| IRFP4568PBF | C2920 | 12.550 | 10 | Bajo |
| Shunt HoSRX3920 | C18724174 | 75 | 5 | Bajo |
| KLKD030.T | C142957 | 5 | 5 | Exacto; segunda fuente DigiKey |
| RD 33 Ω/200 W | C47278851 | 37 | 5 | Bajo |
| C723512 39,2 kΩ | C723512 | 0 | 1 | Alto; usar 39 kΩ 1 % |

## CPL

106 líneas: 86 SMT y 20 MANUAL. Las 30 de cobre (TP/NT) no se colocan. El CPL no lleva X/Y,
rotación ni lado hasta que exista el PCB de P2a; el formato ya incluye esas columnas. Las
líneas MANUAL son borneras, headers, SMA, pulsadores y el shunt; el usuario las ensambla.

## Correcciones de esquemático hechas en P1c

- U5/U22: LM5164 → LM5169 (pinout idéntico, PGOOD conservado, WSON-8 4×4).
- C73: 10 nF 1206 → 10 nF 630 V film THT (snubber; el 1206 no soporta el ringing de 100 V).
- R53: 10 Ω 1206 → 10 Ω 2 W 2512 (snubber).
- L3: huella de condensador 1210 → inductor 6,3×6,3.
- DNP corregidos: D3 (USB ESD), J3, J5-J9 pasan a poblados; no hay DNP en el BOM.
- ERC se mantiene 0/0 tras los cambios.

## Pendientes que pasan a P1d/P2

- P1d: medir/validar la carga de 3,3 V con WiFi; elegir C2, C33/C63, R29 y los inductores;
  confirmar que el LM5169 no se queda corto en el pico; DFMEA de la pérdida de los 1 A del
  LM5164.
- P2a: huella WSON-8 4×4 del LM5169 y del shunt; CPL con X/Y/rotación.
- P2c: cotización real del PCB 150×230 y del ensamble; confirmar el fee Economic.
