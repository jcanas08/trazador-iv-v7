# Bloque de potencia — Trazador I-V V7

**Versión:** 1.0 · **Fecha:** 2026-12-07 · **Estado:** diseño completo; P1–P7 con cierre y
pendientes explícitos · **Alcance:** panel individual 0–100 V / 0–30 A, barrido capacitivo con
banco fijo de 6,6 mF, topología variante B.

**Regla de verdad:** el artefacto medido y la simulación reproducible ganan sobre el README y
sobre este documento. Los cálculos de este documento están en
`04_Simulacion/potencia_v7/` (scripts, CSV y figuras) y se pueden repetir con los comandos de
`POTENCIA_VERIFICACION.md`.

> **Nota 2026-12-09 (D-018):** la arquitectura vigente es una sola PCB P+S+C+X. Esta hoja de
> potencia se conserva como insumo del rediseño; no es una placa independiente. Las cifras de
> costo de este documento quedan sujetas a C3.

---

## 1. Resumen ejecutivo

El bloque de potencia queda diseñado, calculado, simulado, con BOM verificado en LCSC y con hoja
KiCad que pasa ERC con **0 errores**. Los números principales:

| Magnitud | Valor | Evidencia |
|---|---:|---|
| Banco | 6,6 mF (3×2200 µF/100 V), 33,0 J a 100 V | `envelope.csv`; D-010 |
| Barrido 0–95 % Voc | 8,4–125,5 ms en los 8 casos | `envelope.csv`; `verificacion_secuencia.csv` |
| Puntos a 64 kSPS | 535 (40 V/30 A nominal) a 8030 (5 A/100 V); mínimo 428 con C −20 % | `envelope.csv`; auditoría |
| Descarga a <5 V | 330–654 ms; todos <1 s | `verificacion_secuencia.csv` |
| Error de descarga vs exponencial | 0,0002 % en la zona útil | `verificacion_secuencia.csv` |
| RD | 33 Ω/200 W; 50,5 W medios (25,3 %), 303 W pico, 33 J | `descarga_RD.csv` |
| Caída de lazo a 30 A | 0,564 V a 25 °C; 0,741 V a 125 °C | sección 9 |
| Tj de Q1 (peor caso, 50 °C ambiente, disipador 2 K/W) | 88,6 °C (<140 °C = 80 % de 175 °C) | sección 9 |
| Error de Vbanco a 5 V | ±0,14 V (RSS) | sección 10 |
| BOM de potencia | 49 líneas, 0 problemas de stock, 47,07 USD/placa de componentes a q1 (235,36 USD/5; D-029) | `BOM_POTENCIA_V7.csv` |
| ERC hoja de potencia | 0 errores, 8 advertencias (huellas + GND1; triaje D-033, no congelar) | `03_Hardware/V7/kicad/ERC_POTENCIA.rpt` |

### 1.1 Estado final por sub-bloque

| Sub-bloque | Estado | Qué falta / dueño |
|---|---|---|
| **P1 · Entrada, protección y detección** | Cerrado con pendientes | Fusible KLKD030 30 A/600 VDC (C142957) en prototipo y V7-B (B4); a 30 A queda al 100 % de Isc y el OCP es la protección primaria. Pendiente: segunda fuente del B1212S. Dueño: compras/diseño. |
| **P2 · Corte bidireccional** | Cerrado (aprobado 2026-12-10, D-009) | Variante B aprobada con **errata 3** (snubber en Q1A, D_G1 en serie, Vds de un solo FET, Ciss 10,47 nF, redacción P2). Prototipo: 2× IRFP4568PBF 150 V; V7-B: 2× IRFP4668PBF 200 V con **enclavamiento duro Vbanco<5 V** y ensayo de polaridad inversa. |
| **P3 · Banco y techo** | Cerrado con pendiente de verificación | 3×2200 µF/100 V + TVS 110 V; derating de tensión 1,0×. Verificar en ensayo la tensión de surge del C134576 y aceptar que la TVS no es un dump. Dueño: ensayo. |
| **P4 · Descarga segura y bleed** | Cerrado | RD 33 Ω/200 W, Q2 IRFP250N (200 V), bleed 4×100 kΩ. Cálculo térmico y de tiempos completo. |
| **P5 · Accionamiento y alimentación aislada** | Cerrado con pendiente de segunda fuente | 2× CA-IS3211VBJ + 2× B1212S. B1212S C474031 stock 1311; segunda fuente Mornsun/DigiKey pendiente. |
| **P6 · Camino de corriente y térmica** | Cerrado (B5) | Caída 0,564 V a 25 °C y 0,741 V a 125 °C aceptada; criterio 0,6 V objetivo, ≤0,75 V aceptado. Tj Q1 88,6 °C. La tensión de avalancha de Q1 en V7-B se decide en B5b. Reglas de layout entregadas. |
| **P7 · Estado, enclavamientos y secuencia** | Cerrado | Canal de Vbanco con segundo AMC1311B, comparadores de 5 V/100 V/33,8 A, AND de habilitación, interlock de Q2, testigo de banco cargado y tabla de estados. |

### 1.2 Hallazgos que cambian la baseline

| ID | Hallazgo | Archivo / línea | Consecuencia |
|---|---|---|---|
| H-01 | La regla `t ≈ C·Voc/(0,55·Isc)` sobreestima el barrido 1,8–1,9×. La integral exacta da 8,4–125,5 ms, no 16–240 ms. Cuatro de los ocho casos quedan fuera de 20–45 ms. | `REQUISITOS_V7.md:25`; `ARQUITECTURA_BLOQUES_V7.md:44`; `envelope.csv` | **Enmienda aprobada y corregida por tolerancia:** REQ-EL-05 pasa a **5–200 ms** con **≥200 puntos a 64 kSPS** y verificación IEC 60904-1 al doble de velocidad. Se mantiene D-010 (6,6 mF). El límite de 130 ms no cubre el +20 % de capacitancia (150,6 ms) y la tasa del borrador no es una tasa del ADS131M04 (solo 64/32/16 kSPS). |
| H-02 | Q2 IRF540NPBF es de 100 V y el banco trabaja a 100 V con TVS de 110 V (clamp 177 V). No hay margen de Vds. | `DECISIONES.md:100`; `NOTA_CONMUTACION_MOSFET.md:21` | Se cambia Q2 a **IRFP250NPBF, 200 V/30 A/75 mΩ**, TO-247, 1,00 USD. D-009 requiere errata 2. |
| H-03 | El fusible del BOM es “30 A 32 VDC”: un fusible de 32 V en un circuito de 100 V DC no es una protección válida. | `BOM_B_V7A_D010.csv:23` | Se elige **KLKD030.T, 30 A, 600 VAC/VDC, I²t 1409 A²s**. A 30 A queda al 100 % de su corriente nominal; la producción debe usar 35 A/300 VDC o aceptar el riesgo. |
| H-04 | La TVS SMCJ110A no “fija” el techo en 110 V: rompe a 122 V y abarca 177 V a 8,5 A. No puede absorber los 33 J del banco. | `NOTA_CONMUTACION_MOSFET.md:16`; `DECISIONES.md:132` | La TVS es barrera transitoria, no dump: a 800 A de falla su tensión sería ~5,6 kV y a 30 A de apertura ~317 V, por encima del Q1 de 150 V. El Q1 es el clamp por avalancha; la protección primaria de sobretensión es el comparador de 100 V. La V7-B usa **Q1 de 200 V (IRFP4668, D-025)**; el prototipo usa 150 V con cable ≤2 m/1 µH. |
| H-05 | La caída de lazo de 0,56 V usa Rds_on a 25 °C. A 125 °C el par de Q1 sube a 17,7 mΩ y la caída a 0,741 V. | `NOTA_CONMUTACION_MOSFET.md:42` | El criterio ≤0,6 V se cumple en frío, no en caliente. Se acepta 0,741 V (B5); la opción de FET de 200 V queda para la decisión de avalancha B5b. |
| H-06 | Los cuatro canales del ADS131M04 están asignados a Vpanel, I, G y T; no queda canal para Vbanco. | `MAPA_NETS.md:65-72`; `ARQUITECTURA_BLOQUES_V7.md:71` | Se añade un **segundo AMC1311B** para Vbanco en AIN3 y la temperatura pasa al ADC del ESP32-S3. Cambio de asignación documentado en §10. |
| H-07 | El detector de polaridad inversa no existía; el divisor de tensión no lee tensiones negativas. | `ARQUITECTURA_BLOQUES_V7.md:65` | Se añade optoacoplador LTV-817 + diodo antiparalelo + clamp MBR30200CT en el banco. La protección primaria es el back-to-back apagado y la inhabilitación por hardware. |
| H-08 | El fusible no protege a Q1 de un cortocircuito franco: a 1600 A el fusible tarda ~1 ms y Q1 no soporta esa energía. | `jlcpcb` skill, regla 7; cálculo §4.3 | Se añade **OCP hardware** a 33,8 A con INA132 + **TLV3201** (40 ns), que abre Q1 en ~8 µs; el fusible queda como respaldo de cableado/banco. |
| H-09 | D-002 dice 6900 µF y 34,5 J; el banco real es 6600 µF y 33,0 J. | `DECISIONES.md:17,21` | Se corrige la referencia histórica; el cálculo vigente es 6,6 mF/33 J. |
| H-10 | El README de conmutación habla de “RD 10 Ω/100 W”; a 33 J la RD de 100 W trabaja al 166 % de su nominal. | `NOTA_CONMUTACION_MOSFET.md:107` | Se cambia a **RD 33 Ω/200 W**: 50,5 W medios (25,3 %), 303 W pico, t5 = 653 ms a 100 V. |
| H-11 | El ADS131M04 tiene FSR ±1,2 V (VREF 1,2 V, ganancia 1); el AMC1311B entrega 2 V diferenciales a 2 V de entrada. La conexión directa satura el ADC a **67 V** de panel/banco. | `D-0005` (ADS131M04), `D-0016` (AMC1311B); `auditoria_numerica.out` §2 | Se añade **atenuador diferencial 0,5** (4×10 kΩ 0,1 %) en el canal Vbanco; se exige el mismo atenuador en el canal Vpanel de S. |
| H-12 | La tasa del borrador no es una tasa del ADS131M04: el datasheet solo ofrece 64 kSPS (8,192 MHz), 32 kSPS (4,096 MHz) y 16 kSPS (2,048 MHz). Con esa tasa, el caso 40 V/30 A con C −20 % daba 167 puntos (<200). | `D-0005` tabla de data rate; `auditoria_numerica.out` §1 | Se adopta **64 kSPS** (8,192 MHz, OSR 64): 428 puntos en el peor caso; timeout 200 ms. |
| H-13 | El divisor real es (998 k + 18,2 k)/18,2 k = **55,835:1**, no 54,835:1. Con el umbral de 1,924 V el OV disparaba a **107,4 V**, por encima de las tapas de 100 V. | `POTENCIA_V7.md` §10.1; `auditoria_numerica.out` §2 | R superior 8,45 kΩ 0,1 % → OV a **100,0 V**; la tapa de 160 V se descartó (D-023): se usan 100 V en prototipo y V7-B, con ensayo práctico a 85 V. |
| H-14 | El OCP con TLV3012 (15 µs) deja a Q1 en ~1500 A, fuera de la SOA de 10 µs; el fusible no llega a tiempo. | `auditoria_numerica.out` §5 | Se cambia U17 a **TLV3201** (40 ns): OCP ~8 µs, ~846 A, 0,38 J, dentro de SOA; el fusible queda de respaldo. La TVS no puede clampar la falla (5,6 kV a 800 A); el Q1 es el clamp por avalancha. |
| H-15 | Huellas incorrectas: TLV3012 en SOT-23 de 3 pines (es SOT-23-6), TLV3201 sin huella SOT-23-5, bornes de 30 A en Phoenix 3,81 mm (el BOM es DB910 7,62 mm), F1/RD como si se soldaran en la PCB (son externos). | `gen_power.py`; auditoría de huellas | Corregidas: SOT-23-6, SOT-23-5, TerminalBlock 7,62 mm, F1/RD con header de 2 pines (off-board). ERC 0 errores. |
| H-16 | La simulación de inversa (panel −100 V, Q1 cerrado 20 µs) muestra que el banco absorbe la corriente (se carga a −0,09 V) y el D_REV solo la clampa (38 µA); el Q1 lleva 30 A/20 µs (5,3 W, 0,1 J). El D_REV no es el punto débil; si el opto falla, el Q1 sostiene 5,3 W (Tj ~65 °C). | `reversa.log`; `auditoria_numerica.out` §4 | Se corrige la nota anterior (decía 27 W en el D_REV); el manual exige desconectar ante REV_FLAG bajo. El D_REV no necesita disipador. |
| H-17 | Cuatro piezas críticas sin segunda fuente LCSC: banco, RD, Q1 y fusible. La tapa de 160 V se evaluó y se descartó (D-023); el fusible de 35 A es de 39–62 USD; el Q1 de 200 V de baja Rds cuesta 19–24 USD. | `busqueda_lcsc.out`; `busqueda_lcsc2.out`; búsquedas web | Se añaden alternativas y se deja la decisión de producción al solicitante; no se congela el BOM. |

---

## 2. Envelope, método y enmienda de REQ-EL-05

### 2.1 Envelope de diseño

| Caso | Isc (A) | Voc (V) | Rs (Ω) | Rp (Ω) | t95 (ms) | t99 (ms) | t99.9 (ms) | Puntos a 64 kSPS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 A/60 V | 5 | 60 | 0,600 | 12 000 | 75,28 | 81,76 | 90,99 | 4818 |
| 5 A/100 V | 5 | 100 | 1,000 | 20 000 | 125,47 | 136,20 | 151,51 | 8030 |
| 10 A/60 V | 10 | 60 | 0,300 | 6 000 | 37,64 | 40,88 | 45,50 | 2409 |
| 10 A/100 V | 10 | 100 | 0,500 | 10 000 | 62,73 | 68,10 | 75,75 | 4015 |
| 15 A/60 V | 15 | 60 | 0,200 | 4 000 | 25,09 | 27,25 | 30,33 | 1606 |
| 15 A/100 V | 15 | 100 | 0,333 | 6 667 | 41,82 | 45,40 | 50,50 | 2677 |
| 22,7 V/8,8 A | 8,8 | 22,7 | 0,129 | 2 580 | 16,19 | 17,62 | 19,64 | 1036 |
| 40 V/30 A | 30 | 40 | 0,0667 | 1 333 | 8,37 | 9,09 | 10,12 | **535** |

Modelo: un diodo con `N = 1,3`, `Vt = 25,85 mV`, `Rs = 0,05·Voc/Isc`, `Rp = 1000·Voc/Isc`.
La integral exacta `t = C∫dV/I(V)` se resolvió con `solve_ivp` (LSODA) y se verificó contra
ngspice; la coincidencia de t95 es mejor que 0,05 % en los ocho casos. La regla de 0,55 se
incluye solo para mostrar su error: sobreestima 1,8–1,9×.

### 2.2 Enmienda REQ-EL-05 (aprobada por el solicitante el 2026-12-07)

El banco fijo de 6,6 mF no puede dar 20–45 ms en todo el envelope: 5 A/100 V tarda 125,5 ms y
40 V/30 A tarda 8,4 ms. El solicitante aprobó:

> REQ-EL-05 se enmienda a **5–200 ms** con **≥200 puntos a 64 kSPS** y verificación
> IEC 60904-1 al doble de velocidad. Se mantiene D-010 (6,6 mF).

Consecuencias:

- La ventana útil de la curva es 0–95 % Voc. El último 5 % no aporta a Isc, Voc ni al MPP y se
  adquiere solo para verificar el fin de carga.
- La tasa de adquisición de trabajo es **64 kSPS** (ADS131M04 en modo alta resolución con CLKIN de 8,192 MHz; el datasheet solo ofrece 64/32/16 kSPS); a 32 kSPS el
  caso 40 V/30 A con C −20 % daría 214 puntos, al límite; a 64 kSPS da 428. El timeout se fija en **200 ms** porque 5 A/100 V con C +20 % tarda 181,8 ms hasta 99,9 % Voc.
- La verificación IEC 60904-1 al doble de velocidad se hará en el prototipo (ensayo), no en esta
  simulación. El modelo predice que el error por capacidad del panel es <0,1 %: con `Cpanel ≈ 1 µF`
  y `dV/dt = 11,9 kV/s` (40 V/30 A), la corriente de desplazamiento es 12 mA, 0,04 % de 30 A.

### 2.3 Por qué no se cambia el banco

Un banco conmutado 2,2/6,6/15,7 mF acercaría los extremos a 20–45 ms, pero rompe D-010, añade
relés/MOSFET de conmutación, lógica de selección y una fuente de fallo nueva. La enmienda
mantiene el instrumento simple y el error de desfase V–I bajo. La decisión es del solicitante y
queda registrada como D-015.

---

## 3. Topología variante B

```
PANEL+ ──[F1]──┬──[RS 2 mΩ]──[Q1A]──[Q1B]──┬── BANCO+ ──┬── C1||C2||C3 ──┬── PGND
               │   (Kelvin)   (back-to-back)│             │                 │
              D1 TVS                        │            D2 TVS             │
               │                            │             │                 │
PANEL− ────────┴────────────────────────────┴─────────────┴──[RD]──[Q2]─────┘
               │                 │
          AMC3301 (I)       AMC1311B (Vbanco)
               │                 │
          ADS131M04 AIN1     ADS131M04 AIN3
```

- **Q1A/Q1B en panel+**, surtidores comunes en `SRC_COM`; drenadores a `PANEL+` (a través del shunt) y `BANCO+`. Apagados, los diodos de cuerpo quedan enfrentados y bloquean en ambos sentidos.
- **Q2/RD en el banco** (`BANCO+ → RD → Q2 → PGND`). Al abrir Q1, el banco queda referenciado a
  PGND y se descarga; el panel queda a su Voc, aislado. La variante A (Q1 en el retorno) dejaba
  el banco a 64 V a 500 ms y está descartada.
- **Shunt en PANEL+ (lado alto, D-036)**: `PANEL+ → RS → Q1A`, Kelvin de 4 hilos, `HGND_I` en el
  terminal del lado Q1A. El común operativo del AMC3301 es ≈+30 mV respecto a HGND (rango −0,16…+1 V);
  los 100 V quedan sobre la barrera de 5 kVrms, no sobre la entrada. La nota anterior («admite
  −2…+3,4 V; por eso el shunt va en el retorno») confundía el común absoluto con el operativo y
  queda corregida. La descarga `BANCO+ → RD → Q2 → PGND` no pasa por el shunt: el OCP ve corriente
  de panel, no de descarga.
- **Banco− = PGND**. El divisor de Vbanco se referencia a `PANEL−` (GND1_HV), que está a 60 mV de
  PGND a 30 A; el error de 60 mV es 0,06 % de 100 V y se incluye en el presupuesto.
- **Barrera:** funcional, no reforzada. AMC3301/AMC1311B 5 kVrms; B0303S/B1212S 1,5 kV; la
  barrera efectiva es 1,5 kV, suficiente para 100 V funcionales (REQ-SEG-01). El V8 de 1500 V
  exigirá barrera reforzada y otro DC-DC.

### 3.1 Interfaces con S y C

| Conector | Pin | Señal | Dirección | Nota |
|---|---:|---|---|---|
| J_S (2×5) | 1 | PANEL+ | P→S | Divisor de tensión del panel (S) |
| | 2 | PANEL− | — | Referencia alta |
| | 3 | SHUNT_HI | P→S | Kelvin del shunt, lado panel− |
| | 4 | SHUNT_LO | P→S | Kelvin del shunt, lado PGND |
| | 5 | I_OUTP | S→P | Salida diferencial del AMC3301 (OCP) |
| | 6 | I_OUTN | S→P | Salida diferencial del AMC3301 (OCP) |
| | 7 | V2_OUTP | P→S | Vbanco diferencial al ADS131M04 AIN3 |
| | 8 | V2_OUTN | P→S | Vbanco diferencial al ADS131M04 AIN3 |
| | 9 | GND | — | Referencia de control |
| | 10 | GND | — | Reserva |
| J_C (2×5) | 1 | CMD_Q1 | C→P | Cerrar corte (activo alto) |
| | 2 | CMD_Q2 | C→P | Cerrar descarga (activo alto) |
| | 3 | SAFE5 | P→C | Vbanco < 5 V |
| | 4 | OV_OK | P→C | Vbanco < 100 V |
| | 5 | OCP_OK | P→C | I < 33,8 A |
| | 6 | REV_FLAG | P→C | Polaridad correcta |
| | 7 | +3V3 | X→P | Lógica |
| | 8 | +12V_SYS | X→P | Drivers |
| | 9 | GND | — | Referencia |
| | 10 | GND | — | Reserva |

---

## 4. P1 · Entrada, protección y detección

### 4.1 Entrada y fusible

- **J_PANEL_IN / J_PANEL:** bornera de 2 posiciones, 7,62 mm, 30 A/300 V (DB910-7.62-2P-GN-S,
  C395876). Los MC4 son externos (D-012 excluye conectores y carcaza).
- **F1:** KLKD030.T, 30 A, 600 VAC/VDC, 10×38 mm, fast-acting, I²t 1409 A²s, 50 kA DC
  (Littelfuse KLKD, ficha en LCSC C142957). Portafusible de panel externo (Littelfuse L60030M o
  equivalente), fuera de la placa.
- **Verificación contra Isc sostenida:** el panel entrega 30 A a STC; el fusible de 30 A queda al
  100 % de su corriente nominal. El KLKD es un fusible de 100 % (no requiere derating UL), pero
  trabajar al 100 % durante horas en un día de alta irradiancia es marginal. **Recomendación de
  producción:** fusible de 35 A/300 VDC clase J (JJS-35) o 40 A gPV; no está en LCSC con stock,
  por eso el prototipo usa KLKD030. Esta es la pendiente de P1.
- **Verificación contra la energía del banco:** un cortocircuito franco en los bornes del panel
  con el banco cargado ve una resistencia de lazo de ~20 mΩ (Q1 11,8 + shunt 2 + cable 5 + contacto),
  es decir ~5000 A de pico. El fusible KLKD030 clearing a 5000 A es <1 ms; su I²t de 1409 A²s es
  mayor que la que soporta Q1 en ese intervalo, por eso **el OCP electrónico es la protección
  primaria** y el fusible es el respaldo del cableado y del banco. No se declara al fusible como
  protección del MOSFET.

### 4.2 Polaridad inversa

Tres capas, en orden de actuación:

1. **Conectores MC4 con clave mecánica:** no se pueden cruzar sin forzar; es la primera barrera.
2. **Q1 back-to-back apagado:** con Q1 abierto, los diodos de cuerpo enfrentados bloquean la
   polaridad inversa en ambos sentidos. El estado de reposo es Q1 abierto por pull-down y UVLO.
3. **Detección electrónica + inhibición:** optoacoplador U13 (LTV-817S-TA1-C) con LED en
   antiparalelo con 1N4148W y resistencia serie de 22 kΩ/2 W. Con polaridad correcta el LED está
   apagado y `REV_FLAG` queda alto por el pull-up de 10 kΩ; con polaridad inversa el LED conduce,
   el fototransistor satura y `REV_FLAG` baja. `REV_FLAG` es una entrada del AND de habilitación
   de Q1: si está bajo, Q1 no cierra aunque el firmware lo ordene.
4. **Clamp del banco:** D_REV = 2× MBR30200CT (dual common-cathode 200 V; 15 A por mitad, 30 A
   por empaque; con las cuatro mitades en paralelo = 60 A) de PGND a BANCO+. La simulación de
   inversa (panel −100 V con Rs 3,3 Ω, Q1 cerrado 20 µs) muestra
   que el banco absorbe la corriente (se carga a −0,09 V), el D_REV solo lo clampa (38 µA) y el Q1
   lleva los 30 A durante ~20 µs hasta que el opto lo abre; el D_REV no se estresa. Si el opto
   falla, el Q1 sostiene 5,3 W (Tj ~65 °C) y el banco queda a −0,09 V; el manual exige desconectar
   ante `REV_FLAG` bajo. No hay fusible que despeje la inversa (30 A < fusible).

**Limitación declarada:** si el optoacoplador falla abierto, `REV_FLAG` queda alto (no inhibe);
la firmware sigue verificando Vpanel ≈ 0 antes de cerrar y Q1 apagado bloquea. La protección
primaria no depende del opto.

### 4.3 TVS de entrada y de banco

- **D1 (entrada) y D2 (banco):** SMCJ110A, 110 V standoff, 122 V ruptura mínima, 177 V clamp a
  8,5 A, 1,5 kW/10×1000 µs, SMC (C2990111, stock 2855; alternativa C4154636, stock 375).
- **Qué protege:** transitorios rápidos (ESD, inducción de cable, apertura de Q1). No es un dump:
  no puede absorber los 33 J del banco. Si el banco se sobretensiona lentamente, la TVS conduce
  y se destruye antes de vaciar el banco; por eso la protección primaria de sobretensión es el
  **comparador de 100 V** que abre Q1, y la TVS es la última barrera para transitorios de baja
  energía. No puede clampar la corriente de falla: a 800 A su tensión sería ~5,6 kV; a 30 A de
  apertura, ~317 V. El Q1 es el clamp por avalancha; de ahí la recomendación de Q1 de 200 V.
- **Coordinación con las tapas:** las tapas son de 100 V; la TVS rompe a 122 V y abarca 177 V.
  El derating de tensión es 1,0× en el peor caso de diseño, no 1,6× como en PVTrace. D-023 fija
  el ensayo práctico a **85 V máximo** (1,18× de margen) y descarta la tapa de 160 V. Queda como
  riesgo residual de P3 verificar en ensayo la tensión de surge del C134576 (el datasheet Lelon
  RGA no publica una línea de surge; se asume 115 %/1 min típico de electrolíticos de 105 °C) y
  no permitir que el OV llegue a 122 V en operación normal.

### 4.4 Detección de panel y rango

- **Vpanel:** el divisor 55:1 y el AMC1311B están en el bloque S (cadena de medida). La hoja de
  potencia recibe `Vpanel` por J_S y el firmware verifica `5 V ≤ Vpanel ≤ 100 V` antes de cerrar
  Q1. El AMC1311B satura a 2 V de entrada (111,7 V); con el atenuador 0,5 de S el ADC no satura
  y el firmware detecta el fuera de rango por el divisor.
- **Vbanco:** canal propio en la hoja de potencia (§10), no el divisor del panel.
- **Polaridad:** `REV_FLAG` del opto; el firmware exige `REV_FLAG = alto` y `Vpanel > 5 V`.
- **Secuencia:** no se cierra Q1 con panel ausente, invertido o fuera de 0–100 V.

### 4.5 OCP hardware

- **U18:** INA132 (diferencial, ganancia 1) sobre la salida del AMC3301 (`I_OUTP/I_OUTN`, 492 mV
  a 30 A; 574 mV a 35 A).
- **U17:** **TLV3201** (comparador de 40 ns) con umbral de 33,8 A (0,554 V), referencia de 1,242 V del TLV3012 de U9 dividida con 12,4 kΩ/10 kΩ 0,1 %. Salida `OCP_OK` alta si I < 33,8 A; entra al AND de Q1.
- **Tiempo de respuesta:** AMC3301 ~3 µs + INA132 ~5 µs + TLV3201 0,04 µs + driver 1 µs ≈ 8 µs.
  A 100 A/µs de falla, la corriente llega a ~846 A y la energía en Q1 es ~0,38 J, dentro de la SOA
  de 10 µs del IRFP4568 (~1000 A); **debe verificarse en ensayo de cortocircuito**. Con el TLV3012
  anterior (15 µs) la corriente llegaba a ~1490 A y salía de la SOA: por eso se cambió. El fusible
  despeja después; sin OCP, Q1 no sobrevive al tiempo del fusible.

### 4.6 Tabla de coordinación de protecciones

| Elemento | Rating | Estrés | Margen | Función |
|---|---|---|---:|---|
| F1 KLKD030 | 30 A, 600 VDC, I²t 1409 A²s | 30 A continuo; 5000 A de falla | 1,00× en corriente; 50 kA de ruptura | Respaldo de cableado/banco |
| D1/D2 SMCJ110A | 110 VWM, 177 V clamp, 1,5 kW | 122 V ruptura; transitorios | 1,10× en tensión | Clamp transitorio |
| D_REV 2× MBR30200CT | 200 V, 15 A por mitad; 30 A por empaque; 60 A con 4 mitades | Clamp del banco; el Q1 lleva 30 A/20 µs | 2,0× en tensión | Clamp de polaridad |
| Q1 IRFP4568 | 150 V, 171 A, 5,9 mΩ | 100 V, 30 A | 1,5× V; 5,7× I | Corte |
| Q2 IRFP250N | 200 V, 30 A, 75 mΩ | 100 V, 3 A | 2,0× V; 10× I | Descarga |
| RS HoSRX3920 | 5 W, ±0,5 %, 25 ppm | 1,8 W a 30 A | 2,8× | Sensado |
| RD RXLG-200W-33R | 200 W, 33 Ω | 50,5 W medios, 303 W pico, 33 J | 4,0× en media | Descarga |
| Banco C134576 | 100 V, 2200 µF | 100 V nominal; 122 V ruptura TVS | 1,0× nominal | Almacenamiento |
| OCP U17/U18 | 33,8 A, 8 µs | 30 A Isc; ~846 A falla | 1,13× en umbral | Protección primaria de falla |

---

## 5. P2 · Corte bidireccional

### 5.1 Selección y estado apagado

- **Q1A/Q1B:** 2× IRFP4568PBF, 150 V, 171 A, 5,9 mΩ máx a Vgs = 10 V, TO-247 (C2920, stock
  12583, 2,32 USD).
- **Back-to-back con surtidores comunes.** Apagados, el par bloquea la diferencia completa en ambos sentidos; **un solo FET soporta toda la tensión** (el otro queda puenteado por su diodo de cuerpo). En operación normal la diferencia es ≤100 V; con panel invertido y banco cargado puede llegar a **199,4 V en un FET** (errata 3, D-009). Encendidos, la caída es
  `I·(2·Rds_on)`.
- **Por qué no un solo MOSFET:** su diodo de cuerpo conduce en un sentido; no corta la carga o no
  bloquea la polaridad inversa. El par cuesta 5,9 mΩ extra (0,18 V a 30 A).
- **Por qué no un relé:** el HF105F declara 28 VDC/20 A; el HF49FD a 100 VDC solo 0,3 A. El MOSFET
  no tiene arco DC y conmuta en cientos de ns.

### 5.2 Driver y red de compuerta

- **U6A:** CA-IS3211VBJ, 5,7 kVrms, 5 A source/6 A sink, UVLO 8 V, VCC 10–30 V (C7422552, stock
  15039, 0,46 USD). Alimentado por PS1A B1212S-1WR3 (12 V/12 V, 1 W, 1,5 kV; C474031, stock 1311).
- **Entrada:** GPIO 3,3 V → 220 Ω → LED del driver (≈9,5 mA), cátodo a GND. El LED está en serie
  con la salida del AND de habilitación (`EN_Q1`).
- **Salida:** `VOUT → (R_G_ON 10 Ω + D_G BAT54WS en serie)` en paralelo con `R_G_OFF 2×220 Ω = 110 Ω`. **Errata 3:** el BAT54 debe ir en serie con la 10 Ω; el esquemático actual lo tiene en paralelo y anula la limitación.
  - Encendido: el diodo conduce, 10 Ω, giro rápido; el banco está a 0 V, la pérdida de encendido
    es baja.
  - Apagado: el diodo bloquea, 110 Ω, giro lento (~1,15 µs con Ciss 10,47 nF del datasheet; el modelo tenía 5,7 nF). Es deliberado: abrir
    30 A con 10 Ω produce un pico inductivo que llega a 150 V; con 110 Ω baja a 123 V.
- **Pull-down:** 10 kΩ de compuerta a `SRC_COM`; si el driver no está alimentado, Q1 queda abierto.
- **UVLO:** si el B1212S pierde el rail de 12 V, el CA-IS3211 apaga por UVLO (8 V). Si el control
  se resetea, el GPIO queda en alta impedancia, el LED se apaga y el pull-down mantiene Q1
  abierto. El estado seguro es por hardware, no por firmware.

### 5.3 Apertura con corriente

La simulación de apertura a 30 A con un cable de 1 µH y snubber 10 Ω + 10 nF **en Q1A (PANEL+↔SRC_COM)** da:

| Rg de apagado | L cable | Vds máx de Q1A | Vpanel máx | Resultado |
|---:|---:|---:|---:|---|
| 10 Ω | 1 µH | 150,3 V | 156,1 V | Roza el límite de 150 V |
| 100 Ω | 1 µH | **123,0 V** | 128,7 V | Dentro de 150 V |
| 100 Ω | 5 µH | 150,3 V | 156,1 V | El Q1 entra en avalancha a 150 V; la TVS no alcanza (317 V a 30 A); energía 2,25 mJ |
| 100 Ω + 22 nF | 5 µH | 150,3 V | 156,1 V | El Q1 sigue en avalancha; el snubber no baja el pico |

Conclusión: **R_G_OFF = 110 Ω y snubber 10 Ω + 10 nF** son la elección; el cable del panel debe
ser par trenzado y corto (≤2 m, ≤1 µH). Con 5 µH el FET entra en avalancha a 150 V; la TVS no
lo protege a 30 A (317 V), la energía es 2,25 mJ y el datasheet no publica una curva de avalancha
explícita. Se acepta como caso extremo con el Q1 de 150 V y se verifica en ensayo; para producción
se recomienda Q1 de 200 V (IRFP4668 o IXTH220N20X4). La apertura normal ocurre con I ≈ 0 (fin de carga), no
con 30 A.

> **Errata 3 (2026-12-10):** con el snubber en **Q1A (PANEL+↔SRC_COM)** y R_G_OFF 110 Ω, el pico a
> 1 µH baja a **108,0 V**; sin snubber o con el snubber de SRC a PGND queda en **124,6 V**; con
> 5 µH sin snubber, **153,8 V**. El par no reparte Vds: un FET soporta toda la diferencia
> (199,4 V en polaridad inversa).

### 5.4 Estado de P2

Cerrado técnicamente y **aprobado por el solicitante el 2026-12-10** (D-009). Queda pendiente la
**errata 3**: snubber en Q1A, D_G1 en serie con R_G_ON, enclavamiento duro Vbanco<5 V, Ciss
10,47 nF y redacción de P2. No se congela el BOM de fabricación hasta implementar la errata 3 y
triar el ERC.

---

## 6. P3 · Banco capacitivo y techo de tensión

- **C1–C3:** 3× RGA222M2ABK-2245, 2200 µF/100 V, 105 °C, snap-in 22×45 mm (C134576, stock 1383,
  2,47 USD). Total 6,6 mF; energía `½CV² = 33,0 J` a 100 V.
- **Derating:** 100 V nominal / 100 V nominal = 1,0× en el peor caso de diseño; en el ensayo
  práctico a **85 V** es 1,18×. No hay 2200 µF/160 V en LCSC (D-010) y la tapa de 160 V se
  descartó (D-023); la TVS de 110 V y el OV de 100 V son la protección.
- **TVS:** SMCJ110A (D2) de BANCO+ a PGND; 110 V standoff, 122 V ruptura, 177 V clamp. No es un
  dump; ver §4.3 y §1.2 H-04.
- **Techo real:** el OV hardware abre Q1 a **100,0 V** (umbral 1,791 V sobre el divisor **55,835:1**,
  referencia de 3,3 V ±1 %, R superior 8,45 kΩ 0,1 %). La TVS solo actúa si el OV falla. El firmware
  también verifica Vbanco < 100 V y abre Q1; el OV hardware es la última barrera antes de la TVS.
  El divisor real es (998 k + 18,2 k)/18,2 k = 55,835, no 54,835; con el divisor anterior el OV
  disparaba a 107,4 V, por encima de las tapas de 100 V. Se corrigió a 100,0 V; la tapa de 160 V
  se descartó (D-023) y se usan 100 V en prototipo y V7-B, con ensayo práctico a 85 V.
- **Energía y descarga:** 33 J; la RD de 33 Ω/200 W los disipa en 653 ms hasta 5 V (§7). La
  corriente de descarga inicial es 3,0 A; el banco no se descarga por la TVS.
- **Estado de P3:** cerrado con pendiente de ensayo de surge del C134576 y de verificación de que
  el OV nunca deja llegar a 122 V en operación normal.

---

## 7. P4 · Descarga segura y bleed

### 7.1 Selección de RD

La descarga es `V(t) = V0·e^(−t/τ)`, con `τ = (RD + Rds_on,Q2)·C`. El tiempo a 5 V es
`t5 = τ·ln(V0/5)`, no 5τ. Para el peor caso V0 = 100 V:

| RD (Ω) | τ (ms) | t5 (ms) | P pico (W) | P media en t5 (W) | Pnom mínima al 60 % (W) | Veredicto |
|---:|---:|---:|---:|---:|---:|---|
| 10 | 66,3 | 198,6 | 996 | 166,2 | 277 | 100 W no sirve (166 %) |
| 15 | 99,3 | 297,4 | 665 | 110,9 | 185 | 150 W no sirve |
| 22 | 145,5 | 435,9 | 454 | 75,7 | 126 | 150 W al 50 %, aceptable |
| **33** | **218,1** | **653,3** | **303** | **50,5** | **84** | **200 W al 25,3 %, elegido** |
| 47 | 310,5 | 930,1 | 213 | 35,5 | 59 | t5 casi 1 s, poco margen |

**Decisión:** RD = **RXLG-200W-33R-J**, 33 Ω, 200 W, ±5 %, montaje en chasis (C47278851, stock 37,
6,34 USD). Potencia media 50,5 W = 25,3 % de 200 W (margen 74,7 % sobre la nominal); pico 303 W
durante 0,65 s (1,5× la nominal, dentro del régimen de sobrecarga de un bobinado de aluminio);
energía 33 J. La RD va fuera de la placa, en el chasis, conectada por J_RD (bornera de 30 A); el
calor no entra al PCB.

### 7.2 Interruptor de descarga

- **Q2:** IRFP250NPBF, 200 V, 30 A, 75 mΩ, TO-247 (C2580, stock 20877, 1,00 USD). Reemplaza al
  IRF540N de 100 V, que no tenía margen contra el banco de 100 V y la TVS de 110 V.
- **Corriente:** 3,0 A a 100 V; `P = I²·Rds_on = 0,68 W` a 25 °C y ~1,0 W a 125 °C. Sin disipador,
  `RthJA ≈ 40 K/W` → ΔT ≈ 40 °C, Tj ≈ 90 °C a 50 °C ambiente; con un disipador pequeño de 10 K/W
  baja a ~60 °C. Cumple el 80 % de 175 °C (140 °C).
- **Diodo de cuerpo:** con Q2 apagado, el diodo está reverse-biasado por el banco; no conduce.
- **Compuerta:** R_G2 10 Ω, pull-down 10 kΩ a PGND; driver U6B CA-IS3211VBJ con B1212S propio,
  referenciado a PGND.
- **Interlock:** la rama de descarga no puede cerrarse durante el barrido. Hardware: el LED de
  U6B tiene en su cátodo un PNP (Q3 MMBT3906) cuya base se gobierna por `CMD_Q1`; con `CMD_Q1`
  alto, el PNP se apaga y el LED de Q2 no puede encenderse aunque `CMD_Q2` esté alto. Firmware:
  la FSM no emite `CMD_Q2` en SWEEP. Las dos barreras son independientes.

### 7.3 Bleed permanente

- 4× 100 kΩ 1206 1 % (C17900) en paralelo = 25 kΩ; a 100 V drena 4 mA y disipa 0,4 W total
  (0,1 W por resistencia, 40 % de 0,25 W).
- Carga al panel durante el barrido: 4 mA a 100 V = 0,013 % de 30 A y 0,08 % de 5 A; despreciable.
- Descarga desde 100 V a 5 V solo por bleed: `25 kΩ·6,6 mF·ln(20) = 495 s` (8,25 min). Es un
  respaldo, no la descarga de seguridad; la descarga activa por RD es la que cumple <1 s. El
  testigo de banco cargado cubre el caso de falla de Q2.

### 7.4 Secuencia de descarga

1. Abrir Q1 cuando I ≈ 0 (fin de carga).
2. Esperar 2 ms (Q1 apagado, panel aislado).
3. Cerrar Q2; vigilar Vbanco.
4. Cuando Vbanco < 5 V durante 10 ms, abrir Q2; el bleed termina.
5. Verificar `SAFE5` alto antes de declarar fin; si no, error y bloqueo.
6. Timeout de 1,0 s: si Vbanco no baja de 5 V, abrir Q2, marcar error y bloquear otro barrido.

La simulación de la secuencia completa en los 8 casos deja Vbanco < 5 V entre 330 y 654 ms,
siempre < 1 s; el error máximo contra la exponencial en la zona útil es 0,0002 %.

---

## 8. P5 · Accionamiento y alimentación aislada

| Elemento | MPN / LCSC | Función | Verificación |
|---|---|---|---|
| U6A/U6B | CA-IS3211VBJ, C7422552 | Driver aislado 5,7 kVrms, 5/6 A, UVLO 8 V | VCC 12 V dentro de 10–30 V; UVLO 8 V deja margen |
| PS1A/PS1B | B1212S-1WR3, C474031 | 12 V/12 V 1 W 1,5 kV, uno por referencia | Salida 12 V ±10 % > UVLO 8 V |
| R_LED | 220 Ω 0402 | 9,5 mA en el LED del driver | Dentro del GPIO y del LED |
| R_G_ON | 10 Ω 0603 | Encendido rápido | Pico 1,2 A, dentro de 5 A del driver |
| R_G_OFF | 2×220 Ω = 110 Ω | Apagado lento, sin sobretensión | Vds 123 V a 30 A/1 µH |
| R_GS | 10 kΩ 0402 | Pull-down de compuerta | Apagado si falta alimentación |
| D_G | BAT54WS | Conduce en encendido, bloquea en apagado | 30 V/200 mA |
| C_VCC | 100 nF + 10 µF | Desacople del driver | Cerámico cerca del pin VCC |

**Comportamiento ante fallo:**

- **Sin 12 V:** el B1212S no entrega; el CA-IS3211 entra en UVLO (8 V) y la salida queda baja; el
  pull-down de 10 kΩ mantiene Q1 apagado.
- **Reset del control:** el GPIO queda en alta impedancia; el LED del driver se apaga; el
  pull-down mantiene Q1 apagado. El AND de habilitación también tiene pull-down en sus entradas
  (100 kΩ en las salidas de los comparadores; 10 kΩ en `CMD_Q1`).
- **Pérdida del B1212S:** misma condición que sin 12 V.
- **Barrera:** 5,7 kVrms del driver, 1,5 kV del B1212S; la efectiva es 1,5 kV. Para 100 V
  funcionales es suficiente; para V8 se necesitará un DC-DC de 3 kV y driver reforzado.

**Pendiente:** segunda fuente del B1212S. C474031 (1311 en stock) es el primario; C55111136
(ReSine, 112 en stock) es la alternativa LCSC; Mornsun B1212S-1WR3 en DigiKey/Mouser es la
segunda fuente de producción.

---

## 9. P6 · Camino de corriente, disipación y térmica

### 9.1 Caída del lazo a 30 A

| Elemento | R a 25 °C | Caída a 30 A | R a 125 °C | Caída a 30 A |
|---|---:|---:|---:|---:|
| Q1A + Q1B (2×5,9 mΩ; ×1,5 a 125 °C) | 11,8 mΩ | 0,354 V | 17,7 mΩ | 0,531 V |
| Shunt 2 mΩ | 2,0 mΩ | 0,060 V | 2,0 mΩ | 0,060 V |
| Cable/bornes (estimado) | 5,0 mΩ | 0,150 V | 5,0 mΩ | 0,150 V |
| **Total** | **18,8 mΩ** | **0,564 V** | **24,7 mΩ** | **0,741 V** |

El criterio ≤0,6 V se cumple a 25 °C (0,564 V) y **no** a 125 °C (0,741 V). Aceptado en B5:
0,6 V objetivo, ≤0,75 V aceptado. Impacto
metrológico: el primer punto de la curva (Isc) se lee a 0,74 V en vez de 0 V; en un panel de
100 V es 0,74 % de Voc y la curva es plana en esa zona, por lo que Isc no se ve afectado. El MPP
está a ~80 % Voc y no depende de esa caída. **Opción abierta:** cambiar Q1 por un FET de **200 V**. El IRFP4668PBF (200 V, 9,7 mΩ, C2921)
sube la caída a ~0,79 V en caliente pero elimina la avalancha; el IXTH220N20X4 (200 V, 4,5 mΩ,
19–24 USD) mantiene ~0,60 V y resuelve ambas cosas. Requiere verificar SOA, RthJC y precio
(regla de segunda fuente de la skill `trazador-iv-playbook`). Dueño: diseño; bloqueo: decisión de
costo/rendimiento.

### 9.2 Térmica

| Semiconductor | P (W) | RthJC (K/W) | RthCS (K/W) | Rth disipador (K/W) | Tj a 50 °C ambiente | Límite 80 % |
|---|---:|---:|---:|---:|---:|---:|
| Q1A (IRFP4568) | 7,97 | 0,35 | 0,5 | 2 (compartido) | 88,6 °C | 140 °C |
| Q1B (IRFP4568) | 7,97 | 0,35 | 0,5 | 2 (compartido) | 88,6 °C | 140 °C |
| Q2 (IRFP250N) | 1,0 | 0,9 | 0,5 | 10 (pequeño) | 61,5 °C | 140 °C |
| Shunt HoSRX3920 | 1,8 | — | — | 25 (cobre 2 oz) | ~95 °C | 125 °C (105 °C + margen) |
| RD RXLG-200W | 50,5 medios | — | — | chasis | ~75 °C caso | 200 W a 25 °C; derating por temperatura |

Cálculo de Q1 con disipador compartido de 2 K/W:
`Tdis = 50 + 15,94·2 = 81,9 °C`; `Tcase = 81,9 + 7,97·0,5 = 85,9 °C`;
`Tj = 85,9 + 7,97·0,35 = 88,7 °C`. Con un disipador de 5 K/W: `Tj ≈ 136 °C`, justo por debajo de
140 °C; el disipador debe ser ≤2 K/W para tener margen. El régimen real es de baja frecuencia de
barrido (5–200 ms cada varios segundos), por lo que la temperatura media es mucho menor; el
cálculo continuo a 30 A es el peor caso conservador (falla con Q1 atascado).

### 9.3 Reglas de layout (numeradas)

1. **Kelvin del shunt:** las dos trazas de sensado salen de los pads interiores del HoSRX3920, no
   de las zonas de potencia; van en par, sin cruzar el camino de 30 A.
2. **Punto único de unión de tierras:** `PGND`, `GND1_HV` (PANEL−) y `GND` se unen en un solo
   punto en estrella, junto al shunt; no hay bucles de tierra entre potencia y medida.
3. **Separación potencia/medida:** la zona de potencia (Q1, banco, RD, Q2) ocupa un lado; el
   AMC3301/AMC1311B/ADS y los comparadores van al otro, con una franja de 8 mm sin cobre entre
   ambos y ranuras de aislamiento bajo los módulos aislados (B1212S, B0303S).
4. **Retorno de compuerta:** la traza de `SRC_COM` del driver de Q1 va pegada a la de `GATE_Q1`
   (par trenzado en PCB) y no comparte el retorno de potencia; el lazo de compuerta no encierra
   el lazo del banco.
5. **Condensadores del banco:** cada C134576 con su propio par de tornillos/pads; las tres en
   paralelo con trazas cortas y simétricas; el punto de unión de BANCO+ es el mismo para Q1B, la
   TVS, el bleed y la RD.
6. **TVS:** D2 a menos de 10 mm del banco; D1 a menos de 10 mm del conector de panel; las trazas
   de la TVS son cortas y anchas (≥3 mm) para no sumar inductancia.
7. **RD/Q2:** la RD va en el chasis; la traza BANCO+ → J_RD y J_RD → Q2 es de 3 mm como mínimo;
   el lazo de descarga no pasa por la zona de medida.
8. **Shunt:** el HoSRX3920 tiene pads de potencia y de sensado separados; el cobre de potencia
   llega a los pads grandes, el Kelvin a los pequeños; no se pone cobre de potencia bajo el
   Kelvin.
9. **Aislamiento:** 1,5 kV funcional exige ≥0,5 mm de separación en el PCB y ranuras de 1 mm bajo
   los módulos; con 100 V y contaminación grado 2, la separación de 0,5 mm es suficiente, pero se
   usan 2 mm entre el lado panel y el lado control por robustez.
10. **Cobre de potencia:** 2 oz, ≥15 mm de ancho en el camino de 30 A (IPC-2221, 10 °C de
    elevación); en las zonas donde no cabe, zonas rellenas y vías de costura.
11. **Componentes de medida:** AMC3301/AMC1311B/ADS131M04 con sus desacoples a menos de 2 mm del
    pin; el reloj de 8,192 MHz con 33 Ω en serie y alejado de las trazas de potencia.
12. **Prueba:** test points en BANCO+, PGND, GATE_Q1, GATE_Q2, +12V_Q1, +12V_Q2, +3V3_ISO,
    V2_OUTP y V2_OUTN; el banco se puede descargar externamente por J_RD.

### 9.4 Estado de P6

Cerrado (B5): la caída en caliente es 0,741 V y se acepta; el criterio pasa a 0,6 V objetivo / ≤0,75 V aceptado. Se reporta
y se deja la opción del FET de 3,8 mΩ. La térmica cumple con disipador ≤2 K/W. El layout es
posterior y manual; el proyecto KiCad deja las reglas documentadas.

---

## 10. P7 · Estado, enclavamientos y secuencia

### 10.1 Canal de Vbanco

- **U3B:** segundo AMC1311BDWVR (C783598, 2,73 USD), alimentado por U16 B0303S-1WR3 (C7465185,
  1,06 USD) con 3,3 V aislados; entrada desde el divisor 998 kΩ/18,2 kΩ (2×499 kΩ 0,1 % +
  18,2 kΩ 0,1 %, C53109418/C861175), relación **55,835:1**; **atenuador diferencial 0,5** (4×10 kΩ
  0,1 %, C95204) y salida diferencial a `AIN3` del
  ADS131M04 (V2_OUTP/V2_OUTN), con filtro 1 kΩ + 10 nF.
- **Por qué un canal propio:** el divisor del panel mide el panel, no el banco. Al abrir Q1, el
  panel queda a Voc y el banco a su tensión; sin un canal de banco no se puede verificar
  “Vbanco < 5 V” ni enclavar la secuencia.
- **Por qué un segundo AMC1311B y no un divisor directo:** la etapa de potencia y el control
  tienen referencias distintas (barrera funcional). Un divisor directo al ADS rompería la
  barrera; el AMC1311B la mantiene y su entrada de 1 GΩ no carga el divisor.
- **Reparto de canales del ADS131M04:** AIN0 = Vpanel (AMC1311B de S), AIN1 = I (AMC3301 de S),
  AIN2 = G (celda de referencia, diferencial), AIN3 = Vbanco (AMC1311B de P). La temperatura T
  pasa a un **DS18B20 digital en GPIO5 (1-Wire)**, porque es una magnitud lenta y no requiere
  simultaneidad con V/I; el ADC interno del ESP32-S3 no garantiza ±1 °C (B7).
  La simultaneidad V–I–Vbanco se conserva; G se muestrea con el mismo
  reloj y T se muestrea antes/después del barrido. Es una desviación explícita de la lectura
  literal “cuatro canales simultáneos” de la arquitectura, con justificación metrológica: el
  desfase que sobreestima P es el de V e I, no el de T.

**Presupuesto de error de Vbanco a 5 V:**

| Término | Valor | Error a 5 V |
|---|---:|---:|
| Offset del AMC1311B (máx) | ±2,5 mV | ±0,140 V |
| Ganancia del AMC1311B | ±0,2 % | ±0,010 V |
| Divisor 0,1 % (2×499 k + 18,2 k) | ±0,1 % | ±0,005 V |
| ADC (ganancia/offset tras calibrar) | ±0,05 % | ±0,003 V |
| **RSS** (calibrado) | | **±0,140 V** |

A 100 V: offset 0,140 V + ganancia 0,20 V + divisor 0,10 V + atenuador 0,10 V + ADC 0,10 V → RSS ≈ 0,28 V. Cumple
el criterio de ±0,5 V en el umbral de 5 V con margen 3,6×. El aislamiento es funcional: 5 kVrms
del AMC1311B, 1,5 kV del B0303S; la barrera efectiva es 1,5 kV.

### 10.2 Comparadores y lógica de enclavamiento

| Comparador | Umbral | División | Salida | Función |
|---|---:|---|---|---|
| U9 TLV3012B | 5,18 V (92,7 mV) | 1,242 V · 1 k/(12,4 k+1 k) | SAFE5 | Vbanco < 5 V |
| U15 TLV3012B | 100,0 V (1,791 V) | 3,3 V · 10 k/(8,45 k+10 k) | OV_OK | Vbanco < 100 V |
| U17 TLV3201 | 33,8 A (0,554 V) | 1,242 V · 10 k/(12,4 k+10 k) | OCP_OK | I < 33,8 A |

- **Habilitación de Q1:** `EN_Q1 = CMD_Q1 AND SAFE5 AND OV_OK AND OCP_OK`, con tres compuertas
  74LVC1G08 (U10, U11, U12). Si cualquiera baja, el LED de U6A se apaga y Q1 abre.
- **Fallo seguro:** las salidas de los comparadores tienen pull-down de 100 kΩ; si un comparador
  o el 3,3 V falla, el AND recibe un nivel bajo y Q1 queda inhibido. `CMD_Q1` tiene pull-down de
  10 kΩ; en reset, Q1 no cierra.
- **Interlock de Q2:** el LED de U6B tiene en su cátodo un PNP Q3 (MMBT3906) cuya base se gobierna
  por `CMD_Q1`; con `CMD_Q1` alto, Q3 se apaga y el LED de Q2 no puede encenderse. Es
  independiente del firmware. `CMD_Q2` tiene pull-down de 10 kΩ.
- **Testigo de banco cargado:** Q4 (MMBT3906) en alta con LED rojo; se enciende cuando `SAFE5`
  está bajo (Vbanco > 5 V), sin firmware. Es el aviso para el operario.
- **Histéresis:** hay 1 MΩ de la salida al `IN+` de cada comparador, pero como el `IN+` lo
  gobierna la salida de baja impedancia del INA132, la histéresis efectiva es despreciable. Para
  obtener ~0,5 V en el banco hace falta una resistencia serie de 2,7 kΩ entre el INA132 y el
  `IN+` (no poblada en esta revisión). No es crítica para el enclavamiento: la rampa de Vbanco es
  lenta (≤0,5 V/ms) y el comparador conmuta en 6 µs; se verifica en prototipo y, si aparece
  chattering, se añade la serie de 2,7 kΩ. El R_HYS de 1 MΩ se deja como opción de población.
- **Tiempo de respuesta:** U9/U15 (TLV3012) conmutan en 6 µs; el OCP U17 (TLV3201, 40 ns) suma
  AMC3301 (3 µs) e INA132 (5 µs), ~8 µs; suficiente para el peor caso de falla (§4.5).

### 10.3 Tabla de estados

| Estado | Q1 | Q2 | Condición de entrada | Acción | Condición de salida |
|---|---|---|---|---|---|
| INIT | Abierto | Abierto | Encendido/reset | Autodiagnóstico: Vbanco<5 V, rails, ADC, `REV_FLAG` | OK → IDLE; falla → ERROR |
| IDLE | Abierto | Abierto | `SAFE5` alto, panel 5–100 V, `REV_FLAG` alto | Espera comando | Comando → ARMED |
| ARMED | Abierto | Abierto | Vbanco<5 V, Q2 abierto, sin OCP | Verifica y habilita | Comando de barrido → SWEEP |
| SWEEP | Cerrado | Abierto | `EN_Q1` alto | Muestrea 64 kSPS; fin por I≈0, 200 ms o Vpanel>100 V | Fin → SETTLE; falla → ERROR |
| SETTLE | Abierto | Abierto | Q1 abierto | Espera 2 ms; verifica Q1 apagado | → DISCHARGE |
| DISCHARGE | Abierto | Cerrado | Vbanco>5 V | Descarga por RD; vigila Vbanco | Vbanco<5 V por 10 ms → POST; 1 s → ERROR |
| POST | Abierto | Abierto | Vbanco<5 V | Verifica `SAFE5`, calcula, guarda | → IDLE |
| ERROR | Abierto | Cerrado si Q1 abierto | Cualquier falla | Abre Q1, descarga, marca error | Vbanco<5 V y reset → INIT |

### 10.4 Estados prohibidos y su barrera

| Prohibición | Barrera de hardware | Barrera de firmware | Verificación |
|---|---|---|---|
| Cerrar Q1 con Vbanco > 5 V | `SAFE5` en el AND de `EN_Q1` | FSM exige `SAFE5` antes de SWEEP | Criterio 8 |
| Cerrar Q2 durante el barrido | PNP Q3 con `CMD_Q1` | FSM no emite `CMD_Q2` en SWEEP | Criterio 8 |
| Declarar fin sin Vbanco < 5 V | `SAFE5` leído por el MCU | POST exige `SAFE5` y 10 ms estables | Criterio 8 |
| Cerrar Q1 con Vbanco > 100 V | `OV_OK` en el AND | FSM verifica Vbanco | Criterio 8 |
| Cerrar Q1 con I > 33,8 A | `OCP_OK` en el AND | FSM verifica I | Criterio 8 |
| Cerrar Q1 con panel invertido | `REV_FLAG` en el AND | FSM exige Vpanel>5 V y `REV_FLAG` | Criterio 8 |
| Q1 cerrado sin comando, sin 12 V o en reset | UVLO 8 V + pull-down 10 kΩ + pull-down en el AND | — | Criterio 9 |

### 10.5 Fin de carga por I ≈ 0

- `Isc_meas`: promedio de las primeras 16 muestras después de cerrar Q1 (0,25 ms a 64 kSPS).
- `I_end = max(0,005·Isc_meas, 0,05 A)`.
- Fin de carga cuando 32 muestras consecutivas (0,50 ms) cumplen `|I| < I_end`, o cuando
  `t > 200 ms`, o cuando `Vpanel > 100 V`.
- La ventana útil es 0–95 % Voc; el último 5 % se adquiere solo para confirmar el fin. A 64 kSPS
  hay 535 puntos en el peor caso nominal (40 V/30 A) y **428 con C −20 %**, por encima de 200.
- Timeout de 200 ms: el caso más lento (5 A/100 V con C +20 %) tarda 181,8 ms a 99,9 % Voc;
  200 ms deja margen y evita un barrido infinito si el panel no llega a Voc.

### 10.6 Estado de P7

Cerrado. El canal de Vbanco, los tres comparadores, el AND de habilitación, el interlock de Q2,
el testigo y la tabla de estados están implementados en la hoja de potencia y en el BOM. La
asignación de T al DS18B20 es una decisión documentada (D-016 enmendada, B7); si el usuario prefiere los
cuatro canales del ADS para V, I, G y T, la alternativa es multiplexar G/T en AIN2 y dejar AIN3
para Vbanco, con el costo de perder la simultaneidad de G/T (no crítica).

---

## 11. BOM de potencia y costo

El BOM completo está en `07_Diseno_V7/BOM_POTENCIA_V7.csv` (49 líneas) y la copia verificada en
`BOM_POTENCIA_V7_verificado.csv`:

```
filas: 49
problemas: 0
total componentes 5 placas: 235,36 USD (47,07 USD/placa a q1)
setup Extended (31 partes únicas): 95,17 USD
total con setup: 330,53 USD (66,11 USD/placa)
```

**Lectura:** el BOM del bloque de potencia es **47,07 USD/placa de componentes a q1**. Con PCB,
esténcil y envío la placa sigue por debajo de 100 USD con ensamble manual (D-021). La estimación
histórica de placa completa (~82 USD, medida + control + potencia) no es la cifra vigente; el BOM
único P+S+C+X se cierra en P1/P2.

### 11.1 Líneas críticas y segunda fuente

| Pieza | LCSC | Stock | Precio q1 | Alternativa | Riesgo |
|---|---|---|---:|---|---|
| F1 KLKD030.T | C142957 | 5 | 6,27 | 0SPF030.HXR (0 stock); DigiKey KLKD030 | Stock exacto para 5 placas; producción 35 A clase J |
| RD RXLG-200W-33R-J | C47278851 | 37 | 6,34 | RX24-200W-33R (Hongda) | No alcanza para 100 placas |
| Q1 IRFP4568PBF | C2920 | 12583 | 2,32 | IRFP4668PBF C2921 (200 V, 9,7 mΩ) | 200 V elimina la avalancha; sube la caída a 0,79 V |
| Q2 IRFP250NPBF | C2580 | 20877 | 1,00 | IRF640N (200 V, 180 mΩ) | OK |
| U6 CA-IS3211VBJ | C7422552 | 15039 | 0,46 | SiLM5350MBDCM (verificar) | OK |
| PS1 B1212S-1WR3 | C474031 | 1311 | 1,10 | C55111136 (112) / Mornsun | Segunda fuente de producción pendiente |
| C1–C3 C134576 | C134576 | 1383 | 2,47 | Nichicon UBY2A222MHL (Mouser) | Sin segunda fuente LCSC |
| U3B AMC1311B | C783598 | 11347 | 2,73 | AMC1311BQDWVR (verificar) | OK |
| U16 B0303S | C7465185 | 7623 | 1,07 | B0303S-1WR3 | OK |
| U9/U15 TLV3012B + U17 TLV3201 | C20345924 / C105188 | 837 / 44 733 | 2,04 / 0,98 | TLV3012AIDBVR (stock 2) | OK |
| R_DIV 499k 0,1 % | C53109418 | 650 | 0,02 | 2×249 k 0,1 % en serie | OK |
| R_TH5/OCP 12,4 k 0,1 % | C4264927 | 266 | 0,55 | 12,4 k 1 % C855341 (0 stock) | Precio alto; stock 266 |
| R_ATT 10 k 0,1 % | C95204 | 469 460 | 0,03 | RT0603BRD0710KL | 4 unidades, atenuador Vbanco |
| R_THOV 8,45 k 0,1 % | C861590 | 31 380 | 0,04 | RT0603BRD078K45L | OVP 100 V |
| U17 TLV3201 | C105188 | 44 733 | 0,98 | TLV3201AIDCKR (SC-70-5) | OCP 8 µs |
| Tapa 160 V (descartada) | LGU2C222MELC | TME 16 / viczone 400 | 7,19 | Nichicon LGU2C222MELC, Ø35×45 | Descartada por D-023; se usan 100 V en prototipo y V7-B |
| Q1 200 V V7-B (D-025) | C2921 | 7 072 | 2,14 | IRFP4668PBF, 9,7 mΩ | Sustituye al IRFP4568 solo en V7-B; Rds sube la caída a ≈0,79 V; EAS 760 mJ |
| Fusible 35 A (descartado) | L50QS035.T / A70QS35-4 | 85 / 3 | 62 / 39 | Littelfuse / Mersen clase J | Descartado por B4; se usa KLKD030 30 A/600 V en prototipo y V7-B |
| RD alternativa | C47278851 | 67 | 6,43 | RXLG-200W-33R-J | Stock 67; segunda fuente pendiente |

La regla de la skill `trazador-iv-playbook` se cumple para las piezas críticas con alternativa
declarada; las que no tienen segunda fuente LCSC (fusible, banco, RD, Q1) quedan marcadas y no se
congela el BOM de fabricación hasta que el solicitante apruebe la variante B y el plan de compras.

---

## 12. Trazabilidad requisito → evidencia

| Requisito / criterio | Evidencia | Estado |
|---|---|---|
| REQ-EL-01 Voc 0–100 V | Divisor 55:1 + AMC1311B + atenuador 0,5 (S) + OV 100 V | Cubierto por S con atenuador; P aporta el techo |
| REQ-EL-02 Isc 0–30 A | Shunt 2 mΩ + AMC3301 (S) + OCP 33,8 A | Cubierto |
| REQ-EL-05 ≥200 puntos, 5–200 ms | `envelope.csv`; 428–9636 puntos a 64 kSPS; enmienda D-015 corregida | Cumple con enmienda |
| REQ-SEG-02 descarga + bleed + testigo | RD 33 Ω/200 W; t5 330–654 ms; bleed 4×100 k; Q4/LED | Cumple |
| REQ-SEG-03 fusible, polaridad, TVS | KLKD030 600 VDC; opto + Q1 back-to-back + D_REV; SMCJ110A | Cumple con pendiente de fusible 35 A |
| REQ-SEG-05 energía y C | 33,0 J; 6,6 mF; RD 200 W | Cumple |
| REQ-HW-01 banco 6,6 mF + TVS 110 V | 3×C134576 + SMCJ110A | Cumple; derating 1,0× |
| REQ-MET-03 descarga verificada | Canal Vbanco + SAFE5 + FSM | Cumple |
| REQ-SEG-01 aislamiento funcional | AMC3301/AMC1311B 5 kVrms; B0303S/B1212S 1,5 kV | Cumple para 100 V |
| Criterio 1: Vbanco <5 V en <1 s, 8 casos | `verificacion_secuencia.csv`: 330–654 ms | Cumple |
| Criterio 2: descarga vs exponencial <1 %, t5 ±1 ms | Error 0,0002 %; t5 ±0,6 ms | Cumple |
| Criterio 3: carga vs integral <2 %, 8 casos | ngspice vs integral: t95 <0,05 % | Cumple |
| Criterio 4: 20–45 ms y ≥200 puntos | Enmienda 5–200 ms; 428–9636 puntos a 64 kSPS | Cumple con enmienda |
| Criterio 5: Tj <80 % y RD <60 % | Q1 88,6 °C; Q2 61,5 °C; RD 25,3 % | Cumple |
| Criterio 6: caída ≤0,75 V a 30 A | 0,564 V a 25 °C; 0,741 V a 125 °C | Cumple (B5) |
| Criterio 7: Vbanco ±0,5 V y aislamiento | RSS ±0,140 V a 5 V; AMC1311B 5 kVrms/B0303S 1,5 kV | Cumple |
| Criterio 8: secuencia prohibida no alcanzable | AND SAFE5/OV/OCP/REV + PNP Q3 + FSM | Cumple |
| Criterio 9: sin comando/alimentación/reset, Q1 abierto | UVLO 8 V + 10 k pull-down + pull-down en AND | Cumple |
| Criterio 10: BOM 100 % LCSC/stock, segunda fuente | 49/49 OK y verificador 0 errores; 4 piezas críticas sin segunda fuente LCSC (banco, RD, Q1, fusible), calificadas para V7-B (D-028) | **Parcial**: el prototipo usa stock LCSC; la segunda fuente es requisito de V7-B |
| Criterio 11: ERC 0 errores | `ERC_POTENCIA.rpt`: 0 errores, 8 advertencias | Cumple |
| Criterio 12: P1–P7 con estado final | Tabla 1.1 | Cumple |
| Criterio 13 (auditoría): la TVS no puede clampar la falla ni la apertura de 30 A | `ocp_resumen.txt`; `reversa.log`; D-009 | **Aprobado:** Q1 V7-B IRFP4668 200 V con enclavamiento Vbanco<5 V; riesgo residual 199,4 V documentado |

---

## 13. Decisiones y pendientes

### 13.1 Decisiones que se actualizan
- **D-018 (2026-12-09, otra sesión):** el V7 se fabrica como **una sola PCB P+S+C+X**; el
  bloque de potencia y esta hoja son **insumos**, no baseline. Ver `00_Gestion/DECISIONES.md`.

- **D-009 (conmutación):** se mantiene la decisión de 3 MOSFET + 2 CA-IS3211 + 2 B1212S, pero
  - la topología vigente es la **variante B** (Q1 en panel+, Q2/RD en el banco), pendiente de
    aprobación del solicitante;
  - **Q2 cambia de IRF540NPBF (100 V) a IRFP250NPBF (200 V)** por margen de Vds contra el banco
    de 100 V y la TVS de 110 V;
  - la red de compuerta de Q1 cambia de 10 Ω + BAT54 de apagado rápido a **10 Ω de encendido +
    110 Ω de apagado** y snubber 10 Ω + 10 nF, para no superar 150 V al abrir 30 A.
- **D-013 (protección y alimentación):** se cierran el fusible (KLKD030 600 VDC), la TVS
  (SMCJ110A), la polaridad (opto + D_REV), RD (33 Ω/200 W), Q2 (IRFP250N), bleed (4×100 k) y el
  canal de Vbanco (segundo AMC1311B + B0303S). Queda abierto el plan de producción del fusible
  de 35 A y la segunda fuente del B1212S/banco/RD.
- **D-015 (nueva):** enmienda REQ-EL-05 a **5–200 ms**, ≥200 puntos a **64 kSPS**, verificación IEC
  60904-1 al doble de velocidad. Aprobada por el solicitante el 2026-12-07.
- **D-016 (nueva):** asignación de canales del ADS131M04: AIN0 Vpanel, AIN1 I, AIN2 G, AIN3
  Vbanco; T al DS18B20. Aprobación implícita al aceptar este diseño; el solicitante
  puede revertirla con la alternativa de mux G/T.
- **D-017 (nueva):** OCP hardware a 33,8 A con INA132 + **TLV3201** en la hoja de potencia; el
  fusible queda como respaldo de cableado/banco.
- **Propuesta (sin ID):** el ADS131M04 usa **atenuador diferencial 0,5** en Vbanco (P) y exige el mismo
  atenuador en Vpanel (S); la tasa de adquisición es **64 kSPS** y el timeout **200 ms**.
- **Propuesta (sin ID):** el OV hardware se fija en **100,0 V** (8,45 kΩ 0,1 %) para no superar las tapas
  de 100 V; el prototipo y la V7-B usan tapas de **100 V** y el ensayo práctico es a **85 V máximo**
  (D-023). La tapa de 160 V queda descartada.
- **Propuesta (sin ID):** el OCP usa **TLV3201** (40 ns) en lugar del TLV3012 (6 µs); el umbral de 33,8 A
  se toma de la referencia de 1,242 V del TLV3012 de U9.
- **Propuesta (sin ID):** alternativas de producción: Q1 **IRFP4668PBF** (200 V, 9,7 mΩ, C2921) o
  **IXTH220N20X4** (200 V, 4,5 mΩ, 19–24 USD); fusible **L50QS035.T** (35 A, 500 V) o **A70QS35-4**;
  RD **RXLG-200W-33R-J** (stock 67); D_REV no requiere disipador (el Q1 sostiene la inversa).
- **Propuesta (sin ID):** huellas corregidas: TLV3012 SOT-23-6, TLV3201 SOT-23-5, bornes 7,62 mm,
  F1/RD off-board con header de 2 pines. El layout sigue siendo manual y posterior.

> **Nota de numeración (2026-12-09):** D-018 queda asignada a la arquitectura física (una sola
> placa P+S+C+X) y D-019 al alcance de la fase (hardware + bring-up + plan de ensayo). Las
> propuestas de esta lista no llevan ID hasta que se aprueben y se registren en `DECISIONES.md`;
> D-017 ya existe y se enmienda, no se duplica.

### 13.2 Pendientes con dueño y bloqueo

| Pendiente | Dueño | Bloquea | Condición de cierre |
|---|---|---|---|
| Aprobar la variante B de D-009 | Solicitante | Congelar BOM y layout | Firma/confirmación explícita |
| Aprobar Q2 IRFP250N y RD 33 Ω/200 W | Solicitante | BOM de fabricación | Confirmación tras revisar §7 |
| Fusible KLKD030 30 A/600 V (C142957) | Compras | Compra de 5 unidades | Stock 5 verificado; pedir con el lote |
| Segunda fuente de B1212S, banco, RD y Q1 | Compras | Producción >5 placas | PN alterno verificado |
| Ensayo de surge del C134576 a 122 V | Ensayo | Cierre de P3 | Medición en prototipo |
| Caída en caliente 0,741 V aceptada (B5) | Diseño | Cierre de P6 | Criterio 0,6 V objetivo / ≤0,75 V aceptado |
| Verificación IEC 60904-1 al doble de velocidad | Ensayo | Validación metrológica | Ensayo en prototipo |
| Ensayo de surge del banco a 85 V/100 V | Ensayo | Cierre de P3 | Medición en prototipo |
| Q1 de 200 V o IXTH | Diseño | Caída en caliente y avalancha | Decisión tras revisar §9.1 |
| Segunda fuente del fusible KLKD030 | Compras | Producción >5 placas | PN alterno 30 A/600 V verificado |
| D_REV: no requiere disipador; el Q1 sostiene la inversa | Diseño | Ensayo de inversa | Ensayo con panel invertido |
| Atenuador 0,5 en Vpanel (S) | Diseño S | Medida 0–100 V | Esquemático S actualizado |
| Firmware a 64 kSPS y 200 ms | Firmware | Criterio 4 | Registro del ADS y prueba |
| Layout manual y DRC | Diseño | Fabricación | DRC 0 errores y revisión de reglas §9.3 |

---

## 14. Referencias

[1] IEC 60904-1:2020, *Photovoltaic devices – Part 1: Measurement of photovoltaic current-voltage
characteristics*.

[2] IEC 61829:2015, *Photovoltaic (PV) array – On-site measurement of current-voltage
characteristics*.

[3] IEC 61010-1:2010+AMD1:2016, *Safety requirements for electrical equipment for measurement,
control, and laboratory use – Part 1: General requirements*.

[4] Infineon Technologies, *IRFP4568PbF: 150 V, 171 A, 5.9 mΩ N-channel MOSFET*, datasheet,
2024.

[5] Infineon Technologies, *IRFP250NPbF: 200 V, 30 A, 75 mΩ N-channel MOSFET*, datasheet, 2024.

[6] Littelfuse, *KLKD Series: 600 VAC/VDC midget fast-acting fuses*, datasheet, 2023.

[7] Texas Instruments, *AMC1311B: 0–2 V, 1 GΩ, isolated amplifier*, datasheet SBASAB2, 2021.

[8] Texas Instruments, *AMC3301: ±250 mV isolated amplifier with integrated DC/DC*, datasheet
SBASA6, 2021.

[9] Texas Instruments, *ADS131M04: 4-channel, simultaneously sampling, 24-bit ADC*, datasheet
SBASBN2, 2022.

[10] Texas Instruments, *INA132: low-power, single-supply difference amplifier*, datasheet
SBOS054, 2023.

[11] Texas Instruments, *TLV3011/TLV3012: comparator with integrated reference*, datasheet
SBOS300C, 2023.

[12] Lelon Electronics, *RGA series aluminum electrolytic capacitors, 105 °C*, datasheet D-0015,
2023.

[13] Mornsun, *B1212S-1WR3 / B0303S-1WR3: 1 W isolated DC-DC converters*, datasheets D-0017 y
D-0021, 2023.

[14] Chipanalog, *CA-IS3211: 5.7 kVrms isolated gate driver*, datasheet, 2023.

[15] Milliohm, *HoSRX3920-5W-2mR-0.5 %: 2 mΩ, 5 W, 0.5 %, 25 ppm shunt*, datasheet D-0020, 2024.

[16] Hongda, *RXLG-200W-33R-J: aluminum housed resistor, 200 W, 33 Ω, ±5 %*, datasheet, 2024.
[17] Texas Instruments, *TLV3201: 40-ns, micro-power comparator*, datasheet SBOS703, 2021.
[18] Nichicon, *LGU series: 160 V snap-in aluminum electrolytic capacitors*, datasheet, 2024.
[19] Littelfuse, *L50QS series: 500 VAC/VDC semiconductor fuses*, datasheet, 2023.
[20] Infineon Technologies, *IRFP4668PbF: 200 V, 130 A, 9.7 mΩ N-channel MOSFET*, datasheet, 2024.
[21] IXYS, *IXTH220N20X4: 200 V, 220 A, 4.5 mΩ X4-class MOSFET*, datasheet, 2024.
[22] Diodes Incorporated, *MBR30200CT: 200 V, 30 A Schottky barrier rectifier*, datasheet, 2023.

Los documentos del proyecto se citan por ruta; las afirmaciones técnicas externas se citan con
IEEE. Los cálculos, CSV y figuras de este documento están en `04_Simulacion/potencia_v7/` y se
reproducen con los comandos de `POTENCIA_VERIFICACION.md`.
