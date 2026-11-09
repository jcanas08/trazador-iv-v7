# Recuento de hardware — Trazador I-V

**Fecha:** 2026-11-04 · **Alcance:** todo lo construido, verificado o decidido en la parte física (electrónica) del Trazador IV: V5 → V6 (banco de pruebas real) → V7 (diseño).
**Fuentes primarias:** `~/Projects/Trazador/` (hub), `~/Projects/KiCad/9.0/projects/Curve_Tracer{,_VI_V6}` (KiCad vivo), netlist y BOM de fabricación del V6, reportes ERC/DRC, JSON de análisis LTspice, paper RREDSI.

---

## 0. Resumen en una tabla

| Bloque | Estado | Evidencia |
|---|---|---|
| V5 — placa modular INA228 | **Fabricable / superada** | 39 componentes, gerbers + ODB++ + CPL + iBOM, 4 capas |
| V6 — placa integrada ESP32-C3 + INA228 | **Diseñada, documentada y con prototipo ensamblado** | Esquemático 8 hojas, PCB 113,4×168,8 mm 4 capas, gerbers JLCPCB, STEP, ERC/DRC 0 errores |
| V6 — firmware de medida | **Parcial / desactualizado** | Copias en el hub de nov-2025, no la versión del ensayo de jun-2026 |
| V6 — ensayo con panel 150 W | **Reporte sí, datos crudos no** | `06_Panel_Probado/Reporte_TrazadorIV_20260701_002749.pdf` (Pmax ≈145 W) |
| V7 — requisitos | **Congelados (v1.2 + enmienda v1.3)** | `11_Disenio_V7/REQUISITOS_V7.md` |
| V7 — factibilidad económica | **Cerrada: V7-A 73,53 USD** | `ESTUDIO_FACTIBILIDAD_V7.md`, `BOM_B_V7A_valorizado.csv` |
| V7 — arquitectura (3 notas) | **Decidida a nivel de nota** | `NOTA_AISLAMIENTO.md`, `NOTA_SENSOR.md`, `NOTA_MCU_PERIFERICOS.md` |
| V7 — piezas compradas/confirmadas | **2 piezas, 5,95 USD** | `LISTA_CONFIRMADA.md` |
| V7 — esquemático / PCB / BOM cerrado | **No existe** | 0 archivos `.kicad_sch` / `.kicad_pcb` de V7 en la máquina |

---

## 1. V6 — hardware construido (la base real del proyecto)

### 1.1 Arquitectura implementada

Dos dominios de tierra separados (potencia `GND_Panels` ↔ control `GND_Low`) con cuatro barreras:

1. **Datos:** ISO1540DR (I²C aislado 3 kVrms) hacia el INA228 y periféricos.
2. **Accionamiento:** 2× PC817 disparando 2× MOSFET IRF630N (200 V) que conmutan 2× relé G3F-12MV3 (bobina 12 V).
3. **Alimentación:** L7812CV (+12 V), buck LM5164DDAR y DC-DC aislado B0303S-1WR3 (3,3 V, 1 W).
4. **Batería:** XB5353A (protección) + BQ27421 (fuel gauge).

Carga capacitiva: **CD294 6800 µF** (el BOM de fabricación lo rotula 63 V). La descarga se hace sobre una **R de 10 Ω / 100 W que NO está en el netlist del V6**: va fuera de placa a través de los bornes J1/J2. El disipador XSD y el ventilador SF5015SM12 aparecen en la documentación pero tampoco están en el BOM de fabricación.

Medida: **INA228AIDGSR** (20 bits, bus 85 V, I²C 0x40, INT→GPIO20) con shunt **PCSR2512BR010M6** (10 mΩ ±0,1 %, 2 W, 2512).

Control y periféricos: **XIAO ESP32-C3**, OLED **HS96L03W2C03** (SSD1306 128×64, 0x3C), zócalo microSD **SD-002**, fusible de polímero, conectores atornillados J1/J2.

### 1.2 Números del diseño (netlist + analizador de esquemático)

| Métrica | Valor |
|---|---|
| Componentes totales | 74 |
| Partes únicas | 49 |
| Nets | 52 |
| Raíles de potencia | +12 V, +14 V, +3,3 V, +3,3 V_Inso |
| Hojas de esquemático | 8 (raíz, Block Diagram, Project Architecture, CircuitoPotencia, MCU_Xiao, Periféricos, Power-Sequencing, Revision History) |
| PCB | 113,4 × 168,8 mm, 4 capas (F.Cu, In1.Cu, In2.Cu, B.Cu) |
| Cobertura de MPN en el BOM | 12,2 % (6/49) → **no listo para ensamble automático** |

### 1.3 Artefactos generados y disponibles

- Esquemático completo en PDF (8 páginas sueltas + compilado) en `03_Hardware/`.
- Layout de fabricación en PDF (`Layout_fabricacion/`).
- **Gerbers JLCPCB** en `Curve_Tracer_VI_V6/gerber_to_order/…113.4x168.8mm_for_JLCPCB.zip` (25-may-2026).
- Salidas KiBot: BOM CSV/HTML, iBOM interactivo, CPL, ODB++, gerbers, STEP 3D (15,8 MB), HTML navegable.
- Renders 3D superior/inferior/angled en `05_Imagenes_Canvas/`.
- Reglas de diseño propias en `Curve_Tracer_VI.kicad_dru`.

### 1.4 Verificación eléctrica ya ejecutada

| Comprobación | Resultado |
|---|---|
| ERC (2026-07-01) | **123 avisos, 0 errores** (85 pin_to_pin, 30 off-grid, 2 no_connect, 2 net_not_bus, 2 lib_symbol_mismatch, 1 multiple_net_names, 1 footprint_link) |
| DRC (2026-07-01) | **245 avisos, 0 errores** (174 silk_overlap, 56 lib_footprint_mismatch, 8 track_dangling, 5 silk_over_copper, 1 missing_footprint, 1 lib_footprint_issues) |
| Analizador de esquemático | 33 hallazgos: **1 error** (MPN <50 % → *not pre-fab ready*), 3 avisos (+3.3V_Inso sin fuente declarada; R11 109 mW en 0805 de 125 mW; sin carpeta de datasheets) |
| Simulación LTspice (5 filtros RC del diseño) | **5 PASS, 0 FAIL, 11 SKIP**, error de frecuencia de corte 0,24 % |

### 1.5 Ensayo con panel (la única evidencia de campo)

- Panel: **RESUN RS6E-150P** (150 W, Voc 22,68 V, Isc 8,82 A, Vmp 18,54 V, Imp 8,09 A, 36 celdas).
- Reporte del *TrazadorIV Analyzer* del **2026-07-01 00:28**.
- Lecturas: **Isc ≈ 8,8 A, Voc ≈ 22 V, Pmax ≈ 145 W a 17–18 V** (coherente con el datasheet).
- **Salvedades:** el reporte trae los cuatro subsistemas en `UNKNOWN`, la versión de firmware vacía y el eje de tiempo en 0–0,4 ms; no hay CSV/JSON crudo del ensayo en el hub. Es una salida del analizador, no evidencia primaria.
- Fotos: prototipo sobre placa perforada con OLED “TrazadorIV / I-U Curve Tracer / MCH ESP32-C3 v2.0” (`004.jpg`) y PCB en caja blanca dentro de un tablero solar real con MPPT Victron (`001.jpg`, `002.jpg`).

### 1.6 Documentación que respalda el V6

- Paper RREDSI 2026, 12 páginas (metodología, arquitectura de 5 bloques, tiempos de ciclo, resolución del INA228).
- Exposición RREDSI (PDF).
- Ficha YCAF (Anexo F) que declara el proyecto “ya validado en campo con un panel de 150 W”.

---

## 2. V5 — predecesora (contexto)

- 39 componentes, INA228 como **módulo Adafruit** (no chip desnudo), 4 capas.
- Salidas completas de fabricación (gerbers, ODB++, CPL, iBOM) y simulaciones LTspice del relé.
- Aporta el esquema de conmutación (R serie + Zener 12 V + PC817 + relés) que heredó el V6.

---

## 3. V7 — lo que está decidido

### 3.1 Requisitos congelados (`REQUISITOS_V7.md` v1.2 + enmienda v1.3)

- **Rango:** 0–100 V / 0–30 A (panel individual; el string de 1500 V pasa a V8).
- Error en Pmax < 3 % corregido a STC; MPP con error de cuantización < 0,5 %.
- ≥ 200 puntos por barrido en ≤ 1 s; extracción de Isc, Voc, Vmpp, Impp, Pmax, FF.
- Metrología G (celda de referencia o piranómetro ±2 %) y Tc de backsheet (±1 °C) por curva.
- Corrección IEC 60891 Proc. 1; normas IEC 60904-1:2020 y IEC 61829:2015 añadidas en v1.3.
- Seguridad: descarga automática + bleed + testigo de banco cargado (E máx ≈ 26 J), fusible, TVS, MC4, IP65/67.
- **Costo < 100 USD/placa** sin gabinete; validación publicable (N ≥ 30 curvas, ≥ 3 irradiancias).

### 3.2 Factibilidad económica (cerrada)

| Escenario | Total | Veredicto |
|---|---|---|
| A — 1500 V/30 A | 261,15 USD (159,55 con SCR) | **No factible** bajo el techo de 100 USD; la física del banco (400 µF/1600 V = 450 J) tampoco cierra |
| B — V7-A 100 V/30 A | **73,53 USD** | **Factible**, con 26,47 USD de margen |

### 3.3 BOM del V7-A (24 líneas, `BOM_B_V7A_valorizado.csv`)

Banco conmutado **2200 + 4700 µF / 100 V** (combinable ≈ 6900 µF) · 3 relés (HF105F 30 A, HF49FD 5 A, HFD4) · descarga 10 Ω/100 W + bleed 2×47 k · fusible MIDI 30 A/32 VDC · TVS SMBJ90A · INA228 + shunt 1 mΩ 3 W 0,5 % · ISO1540DR · XIAO ESP32-C3 · OLED SSD1306 · zócalo microSD · BPW34 + NTC 10 k · par MC4 · gabinete IP65 150×110×70 · PCB 4L + SMT.

### 3.4 Notas de arquitectura (decisiones técnicas documentadas)

- **Aislamiento:** tratar las 4 barreras como reforzadas de facto (≥ 2,5 kVrms, creepage ≥ 4 mm, slot ≥ 1 mm); SPI aislado ISO7741DWR para el ADC; B0505S-1WR3 (lado HV) y B1212S-1WR3 por canal de gate; TLP5702 como driver. Coste ≈ 2,7 USD por canal.
- **Sensor:** cadena aislada **2× AMC3301DWER + ADS131M04IPWR** (100 V por divisor, 30 A por shunt 2 mΩ, < 0,5 % con calibración de 1 punto, 200 pts en 6,3 ms). Alternativa barata: INA239/INA228 en low-side + divisor (sin aislamiento, barrido ≥ 20 ms).
- **MCU y periféricos:** migrar a **XIAO ESP32-S3** (dual-core, GDMA, USB-OTG, más GPIO); **TFT IPS 2,4" 320×240 SPI** como pantalla principal y OLED solo como estado; 3 botones sellados + START, buzzer piezo, LED RGB, USB-C + microSD, BLE para campo y WiFi a demanda.

### 3.5 Piezas confirmadas por el solicitante

| # | Designador | MPN | LCSC | Precio | Estado |
|---|---|---|---|---|---|
| 1 | DISP-TFT | HS24S010B | C5329587 | 5,63 USD | confirmado (stock 36) |
| 2 | U-RTC | FRTC1337S | C42413383 | 0,32 USD | confirmado (stock 955) |

**Total: 5,95 USD.** Nada comprado aún.

---

## 4. Lo que NO está hecho en V7

- **No existe proyecto KiCad V7**: ni esquemático, ni símbolos, ni PCB, ni reglas de diseño.
- **No hay BOM cerrado**: `BOM_V7.csv` es un esqueleto de 28 filas; el BOM del V7-A tiene 6 precios marcados `EST` y 2 pendientes de verificar (C1/C2, fusible MIDI, TVS, shunt).
- **No hay decisión final de sensor ni de MCU** (ver §5.1 y §5.2).
- **No hay compra**: solo 2 piezas confirmadas, ninguna recibida.
- **No hay plan de ensayo ni protocolo de calibración** escrito para V7 (REQ-VAL-01 sigue abierto).
- La lista de piezas confirmadas no está integrada al BOM (el TFT y el RTC no aparecen en `BOM_B_V7A_valorizado.csv`).

---

## 5. Discrepancias detectadas (a resolver antes de fabricar)

### 5.1 Sensor: tres decisiones incompatibles entre sí

| Documento | Sensor propuesto |
|---|---|
| `REQUISITOS_V7.md` REQ-HW-02 | 2× AMC3301 + ADS131M04 (INA228 **descartado** a 100 V) |
| `NOTA_SENSOR.md` | AMC3301 + ADS131M04 (principal); INA239/INA228 low-side (alternativa) |
| `BOM_B_V7A_valorizado.csv` | **INA228AIDGSR** + shunt 1 mΩ |

No se puede fabricar sin elegir. La restricción real: el bus del INA228 llega a 85 V y el requisito es 100 V, así que con INA228 hace falta divisor (pierde exactitud y aislamiento) o bajar el rango.

### 5.2 MCU: C3 o S3

`NOTA_MCU_PERIFERICOS.md` recomienda **ESP32-S3** y el BOM del V7-A usa **ESP32-C3**. Impacta pinout, PCB y precio (+3 USD).

### 5.3 Shunt del V6: 10 mΩ vs 1 mΩ

- Esquemático y BOM de fabricación: **PCSR2512BR010M6 = 10 mΩ** ±0,1 %, 2 W.
- Firmware archivado y `02-DESARROLLO-TEORIA-FIRMWARE.md`: **1 mΩ** (SHUNT_CAL = 500).
- El código calcula SHUNT_CAL = 125 (divide por 4 asumiendo ADCRANGE = 1, pero escribe CONFIG = 0x8000 → ADCRANGE = 0).
- Con 10 mΩ y ADCRANGE = 0 el valor correcto sería **SHUNT_CAL = 5000**. Hay que medir el resistor de la placa y fijar un único valor.

### 5.4 Condensador del V6: 63 V o 100 V

El BOM real dice **CD2946800UF63V169** (6800 µF / 63 V); la documentación dice 100 V. Con Voc 22,68 V no hay riesgo, pero invalida la afirmación de “hasta 100 V” del V6.

### 5.5 Firmware archivado no es el del ensayo

Los 9 archivos de `02_Firmware/` son del **2025-11-27**; el ensayo es de jul-2026. Además el “final” escribe `ADC_CONFIG = 0x0000` (MODE = shutdown) y usa `millis()` como timestamp (resolución 1 ms para un barrido de decenas de ms). No sirve como referencia de calibración.

### 5.6 BOM de fabricación no apto para ensamble

Todos los resistores salen con el mismo MPN (`CFR-25JR-52-4K7`, 4,7 kΩ) aunque sus valores sean 53,6 k, 604 k, 1 M… La columna MPN está copiada. Ensamble manual sí, automático no.

### 5.7 El “validado 150 W” es una afirmación, no un dato

- El paper dice **“resultados preliminares”** y describe el circuito de potencia como simulado.
- La ficha YCAF afirma “ya validada en campo con un panel de 150 W”.
- El reporte existe, pero sin CSV crudo, con diagnósticos `UNKNOWN` y eje de tiempo inconsistente (0–0,4 ms para un barrido de ~17–350 ms).
- **Conclusión:** hay un ensayo con resultado plausible, pero no hay evidencia primaria que lo respalde. Para RREDSI/YCAF conviene regenerar el ensayo con CSV y metadatos.

### 5.8 Otras

- **La R de descarga de 10 Ω/100 W, el disipador y el ventilador no están en el BOM del V6**, aunque la documentación los presente como parte de la placa. La descarga es externa (por J1/J2).
- `FASES_COSTOS_B.md` está titulado “escenario A 1500 V” (copy-paste; el contenido sí es del V7-A).
- El proyecto KiCad V6 tiene cambios sin commitear (`git status` con decenas de `M`).
- `+3.3V_Inso` no tiene fuente declarada (PWR_FLAG) en el esquemático.

---

## 6. Próximos pasos sugeridos (orden de dependencia)

1. **Cerrar la auditoría del V6 en banco** (1 sesión): medir el shunt real, corregir SHUNT_CAL, verificar el capacitor, reejecutar un barrido con CSV y metadatos G/T.
2. **Decidir sensor y MCU del V7** (documento de 1 página con la comparación económica y de exactitud ya hecha en las notas).
3. **Crear el proyecto KiCad V7** con la arquitectura elegida y el banco 2200/4700 µF.
4. **Integrar la lista confirmada al BOM** y verificar los 6 precios `EST`.
5. **Prototipo V7-A**: esquemático → layout → fabricación (objetivo 73,53 USD + 26,47 de margen).

---

*Documento generado por Atenea a partir de los archivos del hub y del proyecto KiCad. No se inventó ningún valor: cada cifra tiene ruta de origen en el texto.*
