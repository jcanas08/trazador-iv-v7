# Arquitectura P1 — placa única P+S+C+X del Trazador I-V V7

**Versión:** 1.0 (2026-12-10) · **Fase:** P1a · **Rama:** `p1a-arquitectura` · **Estado:** arquitectura
física y eléctrica de la placa única, cerrada para captura de esquemático; mecánica **PROVISIONAL**.

**Base:** `REQUISITOS_V7.md` v1.18; `DECISIONES.md` D-001…D-039 (D-036 corriente en PANEL+, D-037
mecánica, D-038 PCBA parcial, D-039 autonomía/visión); `ARQUITECTURA_BLOQUES_V7.md`;
`POTENCIA_V7.md`; `POTENCIA_VERIFICACION.md`; netlists de `Mod_MED_V7` y de la hoja de potencia.

---

## 1. Alcance y criterio

Una sola PCB integra los cuatro bloques P (potencia), S (instrumentación), C (control) y X
(periféricos y alimentación). `Mod_MED_V7` y la hoja `Trazador_V7.kicad_sch` son **insumos** de
topología, cálculos y piezas confirmadas; no se copian como placas definitivas (D-018).

La arquitectura se cierra con tres reglas:

1. **Una sola verdad por tema:** las decisiones cerradas mandan; si un documento las contradice,
   se corrige el documento (D-031, playbook §Verdad documental).
2. **Ninguna afirmación sin evidencia:** datasheet, cálculo, simulación, netlist o ERC/DRC. Lo no
   verificado se marca como tal.
3. **La seguridad no depende del firmware:** corte abierto sin alimentación o sin comando, OCP
   hardware, OVP hardware, descarga verificada y testigo de banco cargado (REQ-SEG-02/03/08).

## 2. Arquitectura física

- **Contorno provisional:** 150 × 230 mm, 4 capas, FR4 1,6 mm, cobre exterior 2 oz (D-037). El
  presupuesto de área (27.384 mm² necesarios) descarta 100 × 150 mm (−50,6 % de área útil) y deja
  +17,8 % de margen en 150 × 230. Fallback documentado: 140 × 220 mm (+4,7 %) si el costo de P1c
  obliga a comprimir.
- **Zonas:** HV/potencia a la izquierda (≈85 mm); control/medida a la derecha (≈59 mm); banda de
  separación de 6 mm y ranuras locales en las dos islas aisladas (HGND_I y SRC_COM).
- **Altura máxima:** 50 mm (banco snap-in y disipadores TO-247). Zona de control ≤10 mm; USB-C
  ≤4 mm; SMA ≤12 mm.
- **Conectores en bordes:** J_PANEL (2P, 7,62 mm) borde izquierdo superior; J_RD (2P, 7,62 mm)
  borde izquierdo inferior; USB-C borde derecho inferior; SMA borde superior derecho; headers de
  TFT/microSD/RTC/UART en el borde derecho/inferior. Detalle en `MECANICA_PROVISIONAL.md`.

![Diagrama de bloques P1](figuras/arquitectura_p1.png)

*Figura 1. Arquitectura de bloques de la placa única. La banda vertical separa la zona HV de la
zona de control; las islas HGND_I y SRC_COM son los dos dominios flotantes que exigen ranura y
creepage propios.*

## 3. Árbol de potencia

```
PANEL 0–100 V
  │
  ├─ F1 KLKD030 (30 A/600 VDC, portafusible externo) ── PANEL+
  │     ├─ D1 SMCJ110A (PANEL+ ↔ PANEL−)
  │     ├─ D_REV MBR30200CT (PGND → BANCO+)
  │     ├─ RS 2 mΩ Kelvin ── Q1A ── SRC_COM ── Q1B ── BANCO+ ── banco 3×2200 µF/100 V
  │     │                                      │
  │     │                                      └─ RD 33 Ω/200 W ── Q2 ── PGND
  │     └─ OPTO de inversa + OCP (AMC3301 → INA132 → TLV3201)
  │
  ├─ Buck 3,3 V (LM5164, 100 V → 3,3 V/0,7 A) ── +3V3
  ├─ Buck 12 V (LM5164, 100 V → 12 V/0,2 A) ── +12V_SYS
  │     ├─ PS1A B1212S ── +12V_Q1 (flotante en SRC_COM)
  │     └─ PS1B B1212S ── +12V_Q2 (referido a PGND)
  ├─ B0303S (3,3 V → 3,3 V aislado, 1 W) ── +3V3_ISO (GND1_HV = PANEL−)
  └─ USB-C 5 V ── LDO 3,3 V ── OR ideal ── +3V3 (bring-up sin panel)
```

| Rail | Fuente | Carga de diseño | Consumidor | Secuencia |
|---|---|---|---|---|
| +3V3 | LM5164 desde PANEL+ (UVLO ≈8 V) | 0,7 A | ESP32-S3, ADC, oscilador, SD/TFT, RTC | Primero; habilita el MCU |
| +12V_SYS | LM5164 desde PANEL+ (UVLO ≈15 V) | 0,2 A | PS1A/PS1B | Después de +3V3; sin 12 V no hay compuerta |
| +12V_Q1 | B1212S desde +12V_SYS | 50 mA | CA-IS3211 de Q1 | Cuando hay 12 V_SYS |
| +12V_Q2 | B1212S desde +12V_SYS | 50 mA | CA-IS3211 de Q2 | Cuando hay 12 V_SYS |
| +3V3_ISO | B0303S desde +3V3 | 30 mA | 2× AMC1311B (lado aislado) | Con +3V3 |
| +3V3 (USB) | LDO desde VBUS + OR ideal | 0,5 A | Bring-up/programación | Solo con USB; no alimenta 12 V |

**Presupuesto de entrada:** 3,3 V × 0,7 A + 12 V × 0,2 A ≈ 4,7 W; a 100 V son ≈47 mA y a 30 V
≈157 mA, dentro del fusible y del buck. El buck de 12 V exige Vpanel ≥15 V; con paneles de 12 V
nominales el instrumento no arma (no hay compuerta), lo que es un estado seguro y se documenta
como limitación de alcance.

**Por qué dos LM5164 y no un solo convertidor:** el LM5164 es el buck de 100 V ya usado en
`Mod_MED_V7` (U5), con UVLO y PGOOD; repetir el mismo circuito reduce riesgo y variantes. Un
convertidor de 12 V y otro de 3,3 V permiten secuenciar y aislar la carga de compuerta de la
carga digital. El PN y el stock se verifican en P1c; no se declara LCSC en esta fase.

## 4. Plan de tierras y aislamiento

### 4.1 Dominios

| Dominio | Potencial | Qué contiene | Unión |
|---|---|---|---|
| **HGND_I** | PANEL+ (lado alto del shunt) | Shunt (terminal Q1A), entradas del AMC3301, VDD1 y desacople | Flota; la barrera del AMC3301 la separa de GND. Sin unión a PGND/GND |
| **SRC_COM** | Nodo conmutado (PANEL+ o BANCO+ según estado) | Fuentes de Q1A/Q1B, GATE_Q1, retorno de +12V_Q1 | Flota; la separan CA-IS3211 y PS1A. Sin unión a PGND/GND |
| **GND1_HV** | PANEL− = PGND | Lado de entrada de los 2× AMC1311B, +3V3_ISO, divisor de Vpanel y Vbanco | Unida a PGND en el punto de retorno de U16; el B0303S la aísla de +3V3 |
| **PGND** | Retorno de potencia | Banco−, Q2 source, D_REV, TVS D1/D2, bleed, entrada de los buck, J_PANEL− | Unida a GND en **NT_PGND**, un solo punto |
| **GND** | 0 V de control/medida | ADS131M04, ESP32-S3, USB, oscilador, salidas de AMC3301/AMC1311B, buck de salida | Unida a PGND solo en NT_PGND |

### 4.2 Reglas duras

1. **Un solo punto PGND–GND:** NT_PGND en el retorno del capacitor de salida del buck de 3,3 V.
   Ninguna otra unión; prohibido puentear con vías o cobre.
2. **HGND_I:** isla de cobre independiente; ranura de 8 mm a GND/PGND; sin plano de GND debajo
   del cuerpo del AMC3301 que cruce la barrera; creepage ≥8 mm entre pines de entrada y salida.
3. **SRC_COM:** isla independiente alrededor de Q1; ranura de 8 mm a GND/PGND; el retorno de
   +12V_Q1 y GATE_Q1 solo dentro de la isla; el CA-IS3211 y el B1212S son los únicos cruces.
4. **HV vs control:** clearance ≥1,0 mm y creepage ≥2,0 mm para 100 V (IEC 61010-1, funcional,
   pollution degree 2, material group IIIa); banda de 6 mm y ranura donde el cobre quede a menos
   de 2 mm. Ensayo práctico a 85 V (D-023).
5. **Kelvin:** cuatro hilos desde el centro de los pads del shunt; traza ≤15 mm; guard ring a
   HGND_I; sin vías en el lazo de sensado.
6. **Retorno de potencia:** PANEL− y PGND son el mismo cobre; la corriente de 30 A no pasa por
   GND ni por el plano de control. La corriente de descarga (RD/Q2) vuelve a PGND, no al shunt.
7. **Tierra de chasis:** no hay PE en V7-A; envolvente plástica. Si en V7-B hay partes metálicas,
   se reevalúa (REQ-SEG-04).

### 4.3 Verificación de B11 (corriente en PANEL+)

- El shunt va entre **PANEL+** y el **drenador de Q1A**, no en el retorno. El terminal del lado
  Q1A es **HGND_I**; el otro terminal es la entrada **INP** del AMC3301. El común de operación es
  +30 mV a 30 A, dentro de −0,16…+1 V del datasheet; los 100 V quedan sobre la barrera de 5 kVrms.
- **Camino de descarga:** BANCO+ → RD → Q2 → PGND; no pasa por RS. El OCP ve corriente de panel.
- **Consecuencia de layout:** isla HGND_I, ranura y creepage; el shunt disipa 1,8 W y se conecta
  con cobre de 3 mm o pour en los pads de potencia.
- **Lo que se elimina:** el shunt de retorno de la hoja de potencia y la red SHUNT_HI/LO duplicada;
  el AMC3301 de `Mod_MED_V7` se reutiliza como único canal de corriente.

## 5. Bloques P — potencia

### P1 · Entrada, protección y detección

- J_PANEL 2P 7,62 mm, 30 A; F1 KLKD030 externo (portafusible fuera de placa); D1 SMCJ110A;
  D_REV MBR30200CT (dos mitades en paralelo); opto LTV-817 + 1N4148 + 22 kΩ/2 W para REV_FLAG.
- Detección: Vpanel por el divisor de S; REV_FLAG por el opto; el firmware exige 5 V ≤ Vpanel ≤
  100 V y REV_FLAG alto antes de cerrar Q1.
- **No** se declara el fusible como protección del MOSFET: el OCP es la protección primaria; el
  fusible respalda cableado y banco (POTENCIA_V7 §4.6).

### P2 · Corte bidireccional

- Q1A/Q1B = 2× IRFP4568PBF 150 V en el prototipo (V7-B: 2× IRFP4668PBF 200 V, D-025), surtidores
  comunes en SRC_COM, drenadores a PANEL+ y BANCO+.
- Driver por referencia flotante: CA-IS3211VBJ + B1212S; R_G_ON 10 Ω con D_G1 BAT54WS en serie;
  R_G_OFF 2×220 Ω = 110 Ω; pull-down 10 kΩ a SRC_COM; UVLO 8 V.
- Snubber 10 Ω + 10 nF en Q1A (PANEL+ ↔ SRC_COM), errata 3 de D-009.
- Ciss 10,47 nF en las notas y en el modelo; la apertura con 30 A y 1 µH se verificó en 108 V con
  el snubber (POTENCIA_VERIFICACION §12.2).

### P3 · Banco y techo

- 3× 2200 µF/100 V C134576 (6,6 mF, 33 J a 100 V); D2 SMCJ110A; bleed 4×100 kΩ; RD 33 Ω/200 W
  externa (J_RD); OVP hardware a 100,0 V.
- El banco se referencia a PGND; la tensión se mide con el segundo AMC1311B (canal Vbanco).

### P4 · Descarga

- RD 33 Ω/200 W (RXLG, fuera de placa), Q2 IRFP250N, bleed permanente; t5 = 330–654 ms en los 8
  casos; la FSM no declara fin de ciclo sin Vbanco <5 V.

### P5 · Accionamiento

- 2× CA-IS3211VBJ + 2× B1212S-1WR3; un driver por referencia; UVLO y pull-down; sin comando o sin
  12 V, Q1 y Q2 abiertos.

### P6 · Camino de corriente y térmica

- Caída del lazo 0,564 V en frío y 0,741 V en caliente a 30 A (D-024); Q1 con disipador 2 K/W;
  Tj 88,6 °C; cobre de 3 mm o pour en PANEL+/BANCO+/PGND; vías térmicas en el shunt y los FET.
- Reglas de layout de POTENCIA_V7 §9.3 se incorporan al DRC de P2a.

### P7 · Estado y enclavamientos

- SAFE5 (Vbanco <5 V), OV_OK (Vbanco <100 V), OCP_OK (I <33,8 A), REV_FLAG; AND de habilitación
  (74LVC1G08 ×3) y Q3/Q4 para el testigo; interlock de Q2; FSM con verificación de banco descargado.

## 6. Bloque S — instrumentación

### S1 · Tensión de panel

- Divisor 1 MΩ/18,2 kΩ (55,95:1, 0,1 %, 25 ppm) desde PANEL+ a PANEL−; tap a AMC1311BDWVR;
  atenuador diferencial 0,5 (4×10 kΩ 0,1 %) a la entrada del ADS131M04 (AIN0); filtro 1 kΩ/10 nF.
- AMC1311B alimentado por +3V3_ISO/GND1_HV (B0303S); salida diferencial referida a GND.
- A 100 V: 1,787 V en el tap; con atenuador 0,5 → 0,894 V, dentro de ±1,2 V del ADC.

### S2 · Corriente de panel (B11)

- Shunt HoSRX3920 2 mΩ en PANEL+; AMC3301 con entradas ±250 mV; 60 mV a 30 A; salida diferencial
  1,44 V ± 0,246 V; filtro y atenuador si hace falta; AIN1.
- OCP: INA132 (diferencial, ganancia 1) + TLV3201, umbral 33,8 A (0,554 V), respuesta ≈8 µs;
  salida OCP_OK al AND de Q1.
- El shunt no ve la descarga; el OCP no dispara durante la descarga.

### S3 · Tensión de banco

- Divisor 499 kΩ + 499 kΩ + 18,2 kΩ desde BANCO+ a PANEL−; tap a AMC1311B; atenuador 0,5; AIN3.
- Rango 0–100 V; SAFE5 y OV_OK se derivan de comparadores TLV3012B con histéresis (1 MΩ/100 kΩ).

### S4 · Temperatura e irradiancia

- DS18B20+ en GPIO5 (1-Wire) para temperatura de panel/ambiente (D-016 enmendada); conector de
  3 pines.
- Irradiancia: piranómetro del laboratorio UAM por entrada analógica/RS-485 externa; el
  presupuesto GUM y el certificado se cierran en P1d (D-026). En la placa se deja un conector y
  un divisor/adaptador; no se inventa el modelo.

### S5 · Adquisición y reloj

- ADS131M04IPWR, 24 bits, 4 canales simultáneos, 64 kSPS, SPI; AIN0 Vpanel, AIN1 I, AIN2
  diagnóstico (VDD/2), AIN3 Vbanco; filtros 1 kΩ/10 nF; CAP 220 nF; oscilador 8,192 MHz
  (3N08192G33YC) con 33 Ω en serie; SYNC/DRDY/RESET al MCU.
- La simultaneidad V/I es obligatoria; el desfase secuencial sobreestima P (D-003).

## 7. Bloque C — control

- ESP32-S3FH4R2 (QFN-56, 4 MB flash + 2 MB PSRAM), cristal 40 MHz, red π y SMA; USB-C para
  programación y alimentación de bring-up; reset/boot; header UART/JTAG DNP.
- FSM: arranque/autodiagnóstico, reposo, armado, verificación de banco, barrido, cierre, descarga,
  proceso, resultado, error, mantenimiento. Verifica transiciones; no solo temporiza.
- A bordo: Isc, Voc, MPP por interpolación, FF y flags; el ajuste de un diodo e IEC 60891 van al
  PC (D-006).
- Watchdog y `safetyStop()`; si el control se resetea, Q1/Q2 quedan abiertos por hardware.

## 8. Bloque X — periféricos y alimentación

- **MicroSD** en SPI (socket SMT o header, según BOM de P1c) para CSV crudo; **TFT IPS 2,4"**
  por header (módulo fuera de placa); **RTC DS3231** por header I2C (módulo con batería);
  **DS18B20** por conector de 3 pines; buzzer/LED de estado.
- **USB-C:** ESD USBLC6, CC1/CC2 con 5,1 kΩ, D+/D− al ESP32-S3; LDO 3,3 V y OR ideal para
  bring-up sin panel.
- **Alimentación:** dos LM5164 (3,3 V y 12 V) desde PANEL+, B0303S, 2× B1212S; PGOOD de ambos
  buck a GPIO; UVLO y secuencia de encendido.
- **Ningún periférico bloquea la FSM:** SD/TFT/RTC se reportan, no detienen el barrido.

## 9. Mapa de nets

El mapa completo, con dirección, origen, destino, conector/TP y clase, está en
`MAPA_NETS_P1.md`. Reglas de nombre:

- HV de potencia en mayúsculas (`PANEL+`, `BANCO+`, `SRC_COM`, `RD_Q2`).
- Dominios aislados con sufijo `_ISO` o prefijo `HGND_`/`GND1_`.
- Sensado con prefijo del canal (`I_`, `V_`, `V2_`) y `_FILT_` para el lado ADC.
- Control en minúsculas con prefijo funcional (`ADC_`, `USB_`, `SD_`, `TFT_`, `CMD_`, `SAFE`).

## 10. Interfaz mecánica y presupuesto de área

| Bloque | Zona | Área (mm²) |
|---|---|---:|
| Entrada, fusible y TVS | HV | 1.020 |
| Shunt + AMC3301 | HV/ISO | 572 |
| Q1A/Q1B + disipador | HV | 2.320 |
| Banco 3×2200 µF | HV | 3.040 |
| Q2 + disipador | HV | 1.280 |
| RD externa (header) | HV | 352 |
| Drivers + 2× B1212S | HV/ISO | 1.632 |
| Vbanco (divisor + AMC1311B) | ISO | 952 |
| Vpanel (divisor + AMC1311B + B0303S) | ISO | 1.080 |
| ADS131M04 + filtros + reloj | CTRL | 1.280 |
| ESP32-S3 + RF + antena | CTRL | 2.024 |
| USB-C + ESD | CTRL | 396 |
| Buck 3,3 V | CTRL/HV | 672 |
| Buck 12 V | CTRL/HV | 672 |
| LDO USB + OR | CTRL | 192 |
| Headers TFT/SD/RTC | CTRL | 1.056 |
| Test points (22) | — | 352 |
| **Componentes** | | **18.892** |
| Overhead 35 % (ruteo, creepage, desacople) | | 6.612 |
| Ranuras y banda HV/CTRL | | 1.880 |
| **Total necesario** | | **27.384** |

Contorno 150×230: 34.500 mm², útil 32.256 mm² con borde de 3 mm → **+17,8 %** de margen.
Contorno 140×220: útil 28.676 mm² → +4,7 %. Contorno 100×150: útil 13.536 mm² → −50,6 %.

Script reproducible: `07_Diseno_V7/scripts/area_budget_p1a.py` → `area_budget_p1a.csv`.

## 11. Supuestos y pendientes de P1a

| ID | Supuesto / pendiente | Impacto | Cómo se cierra |
|---|---|---|---|
| A-01 | Segundo LM5164 para 12 V; PN y stock sin verificar | Alimentación de drivers | P1c: LCSC/stock o buck equivalente |
| A-02 | LDO USB + OR ideal; PN sin verificar | Bring-up sin panel | P1c: LCSC/stock; si no hay, diodo Schottky y aceptar 3,0 V |
| A-03 | Piranómetro UAM: modelo/certificado por confirmar | Presupuesto GUM | P1d: certificado; si U_G >1 %, caracterización |
| A-04 | MicroSD socket vs header; TFT/RTC por módulo | BOM y mecánica | P1c: costo/stock; P2a: colocación |
| A-05 | Contorno 150×230 y altura 50 mm | Costo y envolvente | Revisión del solicitante antes de fabricar (D-037) |
| A-06 | RD externa (J_RD), F1 externo | Mecánica y seguridad | Se mantiene D-030; se documenta en el plan de ensayo |
| A-07 | AIN2 diagnóstico (VDD/2) | Autotest del ADC | P1b: implementar divisor y flag |

## 12. Evidencia y QA visual

- Diagrama de bloques: `figuras/arquitectura_p1.pdf` y `.png`; revisado con visión (hallazgos en
  `00_Gestion/qa_visual/p1a/`).
- Contorno y zonas: `figuras/mecanica_p1.pdf` y `.png`; revisado con visión.
- Netlists de entrada: `Mod_MED_V7` (133 componentes, 109 redes) y hoja de potencia (103
  componentes, 60 redes); el mapa de nets de P1 es la fusión curada, no una copia.
- ERC de la hoja de potencia: 0 errores, 8 advertencias (7 de huellas + GND1); se triarán en P1b.

## 13. Criterio de gate G1

- Sin contradicciones entre D-036…D-039, este documento, `MAPA_NETS_P1.md` y
  `MECANICA_PROVISIONAL.md`.
- B11 cerrado con la verificación del AMC3301 y del camino de descarga.
- Mecánica provisional documentada, con contorno, agujeros, conectores, alturas, keep-outs y
  ranuras.
- Diagrama y contorno renderizados y revisados con visión; área compatible con el contorno.
