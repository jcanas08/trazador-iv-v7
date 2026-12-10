# Revisión del esquemático P1b — placa única V7-A

**Proyecto:** `03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_pro`
**Fecha:** 2026-12-10 · **Rama:** `p1b-esquematico` · **Base:** tag `v7-p1a` (0868c81)
**Estado:** ERC 0 errores / 0 warnings; netlist exportado sin avisos de anotación; PDF de 10 páginas revisado con visión.

## 1. Estrategia de integración

Se partió de `Mod_MED_V7/` (rama `dev`, commit `9f58650`, ERC 0/0) y se injertó la hoja de
potencia `03_Hardware/V7/kicad/Trazador_V7.kicad_sch` como `07_Power.kicad_sch`, más dos hojas
nuevas: `08_Supplies` (buck de 12 V + LDO USB + OR ideal) y `09_TestPoints` (16 test points
nuevos y el conector DS18B20). La hoja `01_Input` se regeneró con solo el divisor 55,95:1; la
entrada y la protección viven en `07_Power`.

Las hojas nuevas se generan con `03_Hardware/V7/tools_p1b/gen_sheets_p1b.py` (kgen.py), que
produce símbolos embebidos, librería `lib/V7A.kicad_sym`, tablas de librerías y etiquetas
globales. Las hojas copiadas se editan con `03_Hardware/V7/tools_p1b/edit_p1b.py`, que localiza
pines por geometría (transformación KiCad) y cambia etiquetas/cables sin tocar el resto.

## 2. Correcciones de integración aplicadas

| # | Antes (insumo) | Ahora (placa única) | Razón | Evidencia |
|---|---|---|---|---|
| 1 | Dos cadenas de entrada: J1/F1/D1 en `01_Input` y J_PANEL_IN/F1/D1 en `07_Power` | Una sola: `J_PANEL` (2P 7,62 mm) → `F1` KLKD030 externo → `PANEL+` → `D1` SMCJ110A | D-013: un fusible externo KLKD030 y una TVS; dos en serie no aportan y confunden el BOM | Netlist: `PANEL_IN+` = J_PANEL.1, F1.1; `PANEL+` = F1.2, D1.1 |
| 2 | `PANEL+` era el nodo crudo del conector en Mod_MED; `VIN_FUSED` el protegido | `PANEL_IN+` = crudo; `PANEL+` = protegido (tras F1) | MAPA_NETS §2: `PANEL+` es el nodo protegido | Netlist: 18 nodos en `PANEL+`, ninguno en el conector |
| 3 | Shunt de retorno `RS` en la hoja de potencia | Eliminado; el único shunt es `RS1` (2 mΩ) en `02_Sense_I` | D-036 y B11 | `SHUNT_PWR_N` = RS1.4, NT4.1, NT5.2, Q5.2 |
| 4 | Q1A drenaba `PANEL+` | Q1A drena `SHUNT_PWR_N` (salida del shunt) | D-036: el shunt queda entre PANEL+ y Q1A; si Q1A drenara PANEL+ el shunt se puentea | Netlist: Q5.2 = SHUNT_PWR_N; RS1.1 = PANEL+ |
| 5 | `HGND_I` flotaba (solo AMC3301 y desacoples) | `NT5` une `HGND_I` a `SHUNT_PWR_N` en el terminal del shunt del lado Q1A | D-036: el común del AMC3301 se referencia al terminal del shunt; sin la unión el canal de corriente no tiene común | Netlist: HGND_I = U2.2/4/8, C6-C10, NT5.1, TP13 |
| 6 | `GND1` del AMC1311B de Vbanco (U3B) a `PANEL-` | `U19` pines 3/4 a `GND1_HV`; atenuador de salida R_ATT3/4 a `GND` (GND2) | D-033: GND1 es el 0 V aislado, no GND; el atenuador de salida pertenece al lado de control | Netlist: GND1_HV = U19.3/4, U16.3, R66.2, C86/87.2, C90-92.2 |
| 7 | Un solo nombre `+3V3_ISO` para dos B0303S (PS2 y U16) | `+3V3_ISO_V` (PS2, U3) y `+3V3_ISO_B` (U16, U19) | Cada AMC1311B tiene su B0303S; nombrar igual dos rieles aislados distintos crea una segunda verdad y sugiere paralelaje | Netlist: dos rieles separados, cada uno con su TP |
| 8 | `D_G1` en paralelo con `R_G_ON1` | `D22` BAT54WS en serie: U20_VOUT → R50 (10 Ω) → GATE_ON_A → D22 → GATE_Q1 | Errata 3 de D-009: el diodo en paralelo anulaba la limitación de encendido | Netlist: GATE_ON_A = R50.2, D22.2 (ánodo); GATE_Q1 = D22.1 (cátodo) |
| 9 | Sin snubber en Q1A | `R53` 10 Ω + `C73` 10 nF entre `SHUNT_PWR_N` y `SRC_COM` | Errata 3: snubber en Q1A; se referencia al drenador real (SHUNT_PWR_N), no a PANEL+ | Netlist: SHUNT_PWR_N → R53 → C73 → SRC_COM |
| 10 | `C1/C2/C3` de la hoja de potencia colisionaban con C1-C3 de Mod_MED y con C50-C52 de 06_MCU | `C58/C59/C60` (2200 µF/100 V) | La re-anotación propuesta en el handoff (C50-C52) también colisionaba; se usan los números libres tras C57 | Netlist: C58-C60 en BANCO+/PGND |
| 11 | Referencias con sufijo de unidad (`U3B`, `U6A`, `U6B`) sobre símbolos de una sola unidad | `U19` (AMC1311B Vbanco), `U20`/`U21` (CA-IS3211 de Q1/Q2) | KiCad marca error de anotación con sufijos de unidad en símbolos de una unidad; los drivers son dos encapsulados distintos | Exportación de netlist sin aviso de anotación |
| 12 | Designadores alfanuméricos (`Q1A`, `R_ATT1`, `C_VCC1A`, `PS1A`, `J_PANEL`...) | `Q5/Q6`, `R47-R89`, `C73-C98`, `PS3/PS4`, `J10/J11/J12`, `NT5`, `RD1`, `D25/D26` | KiCad acepta el archivo pero el exportador avisa "errores de anotación"; el layout P2 exige designadores estándar | Tabla de normalización en §3; netlist sin aviso |
| 13 | `U2.16` (DCDC_IN) a +3V3; `U2.13` (LDO_OUT) sin conectar | `U2.13` → `U2.16` (`LDO_OUT`), `C72` 100 nF a GND | Datasheet AMC3301 D-0004 §9: LDO_OUT se conecta a DCDC_IN y no se carga externamente; el desacople de DCDC_IN es 100 nF | Netlist: LDO_OUT = C72.1, U2.13, U2.16 |
| 14 | `AIN3` conectado a `T_G` (termistor) y `GND` | `AIN3` = `V2_ATTP`/`V2_ATTN` (Vbanco diferencial) | D-016: AIN3 es Vbanco; la temperatura pasa a DS18B20 | Netlist: R14.1 = V2_ATTP; R15.1 = V2_ATTN; AIN3P/N al ADS |
| 15 | `J3.2` = T_G (sin función tras D-016) | `J3.2` = GND (retorno de la celda de referencia G) | La celda de referencia se conecta entre G_G y GND; T va por el DS18B20 | Netlist: J3.1 = G_G (AIN2), J3.2 = GND |
| 16 | GPIO5 ocupado por `ADC_DRDY` | GPIO5 = `DS18B20`; `ADC_DRDY` = GPIO37 (antes SPARE_GPIO37) | D-016 exige DS18B20 en GPIO5; ADC_DRDY se mueve a un GPIO libre | Netlist: DS18B20 = U7.10; ADC_DRDY = R21.2, U7.42 |
| 17 | `CMD_Q1`, `CMD_Q2`, `REV_FLAG` solo en la hoja de potencia (conectores entre placas) | `CMD_Q1` = GPIO38; `CMD_Q2` = GPIO46; `REV_FLAG` = MTDI (GPIO41) | Sin estas señales el MCU no puede mandar ni leer la seguridad; el bus JTAG queda repurpuesto (USB-JTAG disponible) | Netlist: CMD_Q1 = U7.43; CMD_Q2 = U7.52; REV_FLAG = U7.47 |
| 18 | `RTC_INT`/`RTC_SQW` solo en el header J9 | `RTC_INT` = MTCK (GPIO39); `RTC_SQW` = MTDO (GPIO40) | Evita pines de header sin función y permite interrupción/1 Hz del RTC; USB-JTAG sigue disponible | Netlist: RTC_INT = U7.44, J9.4; RTC_SQW = U7.45, J9.5 |
| 19 | `TFT_BL` solo en el header J7 | `TFT_BL` = +3V3 (retroiluminación permanente del módulo) | El módulo TFT es externo y DNP; sin GPIO dedicado, la retroiluminación queda encendida con el rail | Netlist: J7.7 en +3V3 |
| 20 | `PGOOD_3V3`/`PGOOD_12V` sin GPIO | GPIO35 = PGOOD_3V3; GPIO36 = PGOOD_12V | El firmware debe conocer el estado de ambos rieles | Netlist: PGOOD_3V3 = U7.40; PGOOD_12V = U7.41 |

## 3. Normalización de designadores

La tabla completa está en el commit y en el script `gen_sheets_p1b.py` (diccionario `mapping`).
Resumen: `Q1A→Q5`, `Q1B→Q6`, `PS1A→PS3`, `PS1B→PS4`, `NT_HGND→NT5`, `J_PANEL→J10`,
`J_RD→J11`, `J_DS18B20→J12`, `D_OPTO→D25`, `D_LED→D26`, `RD→RD1`, `R_*→R47…R89`,
`C_*→C73…C98`. El BOM de P1c usa estos designadores.

## 4. ERC y anotación

- `kicad-cli sch erc Trazador_V7A_Unica.kicad_sch -o ERC_P1B.rpt` →
  **0 errores, 0 warnings** (2026-12-10 01:53).
- `kicad-cli sch export netlist` → sin el aviso "errores de anotación".
- Comprobaciones ignoradas por configuración (no ocultan errores reales): etiqueta con un solo
  pin, etiqueta global con una sola aparición, cuatro puntos unidos, modelo SPICE, huella que no
  coincide con el filtro.

## 5. Verificación de B11 (netlist)

- `PANEL+` (18 nodos): F1.2, RS1.1, D1.1, R1.1, R28.1, R43.1, U5.2, U22.2, U13.2, D25.1,
  NT3.1, C31-C33.1, C61-C63.1, TP3.
- `SHUNT_PWR_N` (5): RS1.4, NT4.1, NT5.2, Q5.2, R53.1.
- `SHUNT_HI` (3): RS1.2, NT3.2, R3.1 (Kelvin +).
- `SHUNT_LO_S` (3): RS1.3, NT4.2, R4.1 (Kelvin −).
- `HGND_I` (10): U2.2/4/8, C6-C10.2, NT5.1, TP13.
- Descarga: `BANCO+` → J11/RD1 → Q2 → PGND; el shunt no aparece en esa ruta.
- Conclusión: un solo shunt en PANEL+, un solo AMC3301, OCP sobre su salida (U18), y la
  descarga del banco no pasa por el shunt. **Verificado en netlist.**

## 6. Verificación de la errata 3 (D-009)

- Snubber: `SHUNT_PWR_N` → R53 (10 Ω) → C73 (10 nF) → `SRC_COM`.
- Encendido: U20.5 (VOUT) → R50 (10 Ω) → `GATE_ON_A` → D22 (BAT54WS, ánodo en GATE_ON_A,
  cátodo en GATE_Q1).
- Apagado: R51/R52 (2×220 Ω = 110 Ω) de U20.5 a `GATE_Q1`.
- Pull-down: R49 10 kΩ de `GATE_Q1` a `SRC_COM`.
- Enclavamiento: `SAFE5` (Vbanco < 5 V) entra a U10 y habilita el AND de Q1; `OV_OK` y `OCP_OK`
  entran a U11; el AND final U12 gobierna `EN_Q1`.
- Nota de Ciss 10,47 nF y del riesgo de 199,4 V con panel invertido en la hoja 07.

## 7. Verificación de D-033

- `GND1_HV` (21 nodos): U19.3/4, U16.3, U3.4, PS2.3, R2.2, R7.2, R66.2, C1.2, C11-C13.2,
  C18/C19.2, C86/C87.2, C90-C92.2, NT1.1, TP14.
- `GND1_HV` se une a `PGND` solo en `NT1` (retorno de U16). No hay unión a `GND`.
- `+3V3_ISO_V` y `+3V3_ISO_B` no se puentean a `+3V3` (cada una nace de su B0303S).
- Conclusión: la barrera de los AMC1311B queda intacta y el 0 V aislado no se confunde con GND.

## 8. Mapa de GPIO del ESP32-S3 (integrado)

| Señal | GPIO / pin U7 | Uso |
|---|---|---|
| DS18B20 | GPIO5 / pin 10 | 1-Wire de temperatura (D-016) |
| ADC_DRDY | GPIO37 / pin 42 | Interrupción del ADS131M04 |
| PGOOD_3V3 | GPIO35 / pin 40 | Estado del buck de 3,3 V |
| PGOOD_12V | GPIO36 / pin 41 | Estado del buck de 12 V |
| CMD_Q1 | GPIO38 / pin 43 | Cierre de Q1 (entra al AND de seguridad) |
| CMD_Q2 | GPIO46 / pin 52 | Cierre de Q2 (interlock con Q3) |
| REV_FLAG | MTDI (GPIO41) / pin 47 | Polaridad inversa del panel |
| RTC_INT | MTCK (GPIO39) / pin 44 | Interrupción del RTC |
| RTC_SQW | MTDO (GPIO40) / pin 45 | 1 Hz del RTC |
| TFT_BL | +3V3 (header J7.7) | Retroiluminación permanente |
| JTAG_TMS | MTMS / pin 48 | Único pin JTAG que queda en el header J6; depuración por USB-JTAG |

## 9. Rieles y secuencia

| Riel | Fuente | Carga | Consumidor |
|---|---|---|---|
| +3V3 | U5 (LM5164 3,3 V desde PANEL+) | 0,7 A | ESP32-S3, ADS131M04, oscilador, periféricos |
| +3V3 (USB) | U23 AP2112K-3.3 desde VBUS → U24 LM66100 (OR) | 0,5 A | Bring-up sin panel |
| +12V_SYS | U22 LM5164 desde PANEL+ (UVLO 15 V, FB 100k/11k, L3 100 µH) | 0,2 A | PS3/PS4 (B1212S) |
| +12V_Q1 / +12V_Q2 | PS3 / PS4 B1212S | 50 mA | U20 / U21 (CA-IS3211) |
| +3V3_ISO_V | PS2 B0303S desde +3V3 | 30 mA | U3 (AMC1311B de Vpanel) |
| +3V3_ISO_B | U16 B0303S desde +3V3 | 30 mA | U19 (AMC1311B de Vbanco) |

El buck de 12 V no se genera con USB; con Vpanel < 15 V no hay 12 V y, por tanto, no hay
compuerta (estado seguro). `PGOOD_12V` se divide 100k/22k para que sea 3,3 V seguro.

## 10. QA visual

- PDF de 10 páginas A1 generado en `PDF/Trazador_V7A_Unica.pdf`; imágenes en
  `00_Gestion/qa_visual/p1b/hoja-01.png` … `hoja-10.png`.
- Revisión con visión de las 10 páginas y recortes a resolución nativa de Q1, banco, buck,
  LDO/OR, AIN3 y GPIO del MCU.
- Sin defectos bloqueantes: no hay símbolos cortados, cables que no lleguen a un pin, etiquetas
  huérfanas ni solapes texto-sobre-texto en las zonas revisadas.
- Observaciones menores (triadas, no bloquean G2a): en 08 los valores de R39-R46 quedan cerca
  de las etiquetas verticales; en 04 las etiquetas V2_ATTP/V2_ATTN tocan el cuerpo de R14/R15.
  Se corrigen en el refinamiento de P2a si el layout lo permite; no afectan la conectividad.

## 11. Pendientes que pasan a P1c/P1d/P2

- P1c: LCSC/stock/precio de las partes nuevas (`R53`, `C73`, `C72`, `R41`, `R44`, `R46`, `C61-C68`,
  `U22`, `U23`, `U24`, `L3`, `R45`, `R89`, `J12`) y CPL SMT/MANUAL/DNP.
- P1c: confirmar la huella real de la bornera 7,62 mm (se usó Wuerth 691311400102 como
  placeholder) y la del módulo SIP4 (ModP_Local:SIP4_2.54mm).
- P1d: térmica del shunt (1,8 W a 30 A), DFMEA de las señales nuevas (CMD, REV, RTC) y
  presupuesto GUM con el UT381PV.
- P2a: colocar `C72` junto a U2 y `R53/C73` junto a Q5; verificar el creepage de `HGND_I`,
  `SRC_COM` y `GND1_HV`.
