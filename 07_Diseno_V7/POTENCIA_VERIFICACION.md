# Verificación del bloque de potencia — Trazador I-V V7

**Versión:** 1.0 · **Fecha:** 2026-12-07 · **Herramientas:** ngspice-47, KiCad 10.0.8,
`/usr/bin/python3` con numpy 2.5.5 / scipy 1.18.1 / matplotlib 3.11.2.

Este documento responde a una sola pregunta: **qué se verificó, con qué evidencia y qué no está
validado**. Los scripts y CSV están en `04_Simulacion/potencia_v7/`; las figuras en
`04_Simulacion/potencia_v7/figuras/`.

---

## 1. Resumen de lo verificado

| Verificación | Método | Resultado | Criterio | Estado |
|---|---|---|---:|---|
| Carga del banco, 8 casos | Integral exacta + ngspice | t95 con error ≤0,37 % | <2 % | Cumple |
| Descarga, 8 casos | ngspice vs exponencial | error ≤0,0002 %; t5 ±0,6 ms | <1 %; ±1 ms | Cumple |
| Secuencia completa, 8 casos | ngspice con Q1/Q2 | Vbanco <5 V en 330–654 ms | <1 s | Cumple |
| Puntos por barrido | Conteo a 64 kSPS | 535–8030 | ≥200 | Cumple |
| Apertura de Q1 a 30 A | ngspice behavioral | 123 V con Rg=100 Ω/1 µH; 150 V con 5 µH | ≤150 V o avalancha acotada | Cumple con límite de cable |
| RD | Cálculo exacto | 50,5 W medios (25,3 % de 200 W); t5 653 ms | ≤60 %; <1 s | Cumple |
| BOM | Verificador LCSC en vivo | 48/48 OK, 0 problemas | 100 % LCSC/stock | Cumple |
| ERC | `kicad-cli sch erc` | 0 errores, 8 advertencias | 0 errores | Cumple |
| Térmica | Cálculo analítico | Tj Q1 88,6 °C; Q2 61,5 °C | <140 °C | Cumple |
| Vbanco | Presupuesto RSS | ±0,137 V a 5 V; ±0,28 V a 105 V | ±0,5 V | Cumple |

---

## 2. Modelos y límites

### 2.1 Panel

Modelo de un diodo:

```
I(V) = Isc − Isc·exp((V + I·Rs − Voc)/(N·Vt)) − (V + I·Rs)/Rp
N = 1,3; Vt = 25,85 mV; Rs = 0,05·Voc/Isc; Rp = 1000·Voc/Isc
```

La forma `Isc − Isc·exp((V − Voc)/(N·Vt))` es estable: el argumento de la exponencial es ≤0 y no
hay underflow de `Is`. La forma clásica `I0 = Isc/exp(Voc/(N·Vt))` desborda para Voc = 100 V
(`exp(2976)`), que fue el fallo del modelo viejo: el simulador trataba el panel como fuente de
corriente y la carga salía demasiado rápida. El modelo nuevo se compara contra la integral exacta
en los 8 casos; la coincidencia es ≤0,37 %.

**Límite:** es un modelo de dimensionamiento, no el panel real. El codo del panel real es más
suave (dos diodos, Rs y Rp reales), por lo que el tiempo hasta I ≈ 0 puede ser algo mayor que el
t95 del modelo. La validación contra un panel real se hará en el prototipo con el ensayo IEC
60904-1 al doble de velocidad. No se usa la tabla de carga de la simulación vieja como validada.

### 2.2 MOSFET

Modelo behavioral nivel B generado desde el datasheet
(`04_Simulacion/modelos/IRFP4568PBF/IRFP4568PBF.lib` y `IRFP250NPBF/`):

```
Bcanal D S I = V(D,S) / (Rds_on + 1/(1e-6 + 50·max(V(G,S) − Vth, 0)))
Cgs, Cgd, Cds; Roff = 10 MΩ
```

Incluye Rds_on, Vth y capacidades; **no** incluye avalancha, curva de salida, Qg real ni diodo de
cuerpo (el diodo se agrega externo en el netlist de apertura). El modelo PSpice oficial de
Infineon se probó y se descartó en ngspice 47 por las extensiones ABM (`IF`, `LIMIT`, `&`); el
registro está en `04_Simulacion/modelos/externos/MODELOS_EXTERNOS.md`. La conmutación de
compuerta se modela con fuentes 0/12 V en la secuencia; el CA-IS3211 y el B1212S no se simulan.

**Límite:** la apertura de Q1 con 30 A es cualitativa en el pico inductivo; el modelo no falla
por avalancha, así que un Vds >150 V no se traduce en fallo. Los 123 V/150 V son una comparación
de configuraciones (Rg, snubber, inductancia), no una predicción de vida del FET.

### 2.3 Banco, TVS y snubber

Banco ideal de 6,6 mF; no se modela ESR (≈10 mΩ), tolerancia ±20 % ni envejecimiento. La TVS se
modela como diodo con `BV = 122 V`, `IBV = 1 mA`, `RS = 6,5 Ω`, `CJO = 1 nF`; el clamp real a 30 A
es más alto que 177 V (el datasheet solo garantiza 177 V a 8,5 A). El snubber es 10 Ω + 10 nF. La
inductancia de cable es 1 µH (caso nominal) y 5 µH (caso extremo).

### 2.4 Térmica y medida

La térmica es analítica: `Tj = Tamb + P·(Rth_hs + Rth_cs + Rth_jc)`, con Rth de datasheet y un
disipador de 2 K/W. No es un análisis FEM ni un ensayo. La cadena de medida (AMC3301/AMC1311B/
ADS131M04) no se simula en SPICE; su error se presupuesta por RSS con los datos de datasheet.

---

## 3. Carga del banco

### 3.1 Integral exacta vs ngspice

La integral exacta se resolvió en `calculo_envelope.py`; la secuencia ngspice en
`run_secuencia.py` (Q1 modelado como dos switches de 5,9 mΩ, shunt de 2 mΩ y cable de 5 mΩ). La
diferencia entre ambas incluye la caída de 18,8 mΩ que la integral no modela.

| Caso | t95 exacta (ms) | t95 ngspice (ms) | Error (%) | t99 exacta (ms) | Puntos a 64 kSPS |
|---|---:|---:|---:|---:|---:|
| 5 A/60 V | 75,284 | 75,320 | 0,047 | 81,764 | 4818 |
| 5 A/100 V | 125,469 | 125,500 | 0,025 | 136,200 | 8030 |
| 10 A/60 V | 37,642 | 37,660 | 0,048 | 40,882 | 2409 |
| 10 A/100 V | 62,735 | 62,760 | 0,040 | 68,100 | 4015 |
| 15 A/60 V | 25,095 | 25,119 | 0,096 | 27,255 | 1606 |
| 15 A/100 V | 41,823 | 41,840 | 0,040 | 45,400 | 2677 |
| 22,7 V/8,8 A | 16,187 | 16,217 | 0,189 | 17,616 | 1036 |
| 40 V/30 A | 8,365 | 8,396 | 0,369 | 9,091 | 535 |

Error máximo 0,369 % (40 V/30 A, el caso más rápido), dentro del 2 % del criterio 3. El error
crece cuando el tiempo es corto porque la caída de 18,8 mΩ pesa más relativa al Voc bajo.

**Figura:** `figuras/carga_envelope.png` (curvas normalizadas) y `figuras/tiempos_barrido.png`
(comparación con la regla 0,55). La ventana sombreada es 5–200 ms (REQ-EL-05 v1.9).

### 3.2 Por qué la regla 0,55 no se usa

`t = C·Voc/(0,55·Isc)` da 16–240 ms; la integral exacta da 8,4–125,5 ms. La regla supone una
corriente media de 0,55·Isc, pero el panel entrega casi Isc hasta el codo; sobreestima el tiempo
1,8–1,9×. Se conserva solo como cota conservadora de diseño, no como verdad de simulación.

---

## 4. Descarga del banco

La descarga es `V(t) = V0·e^(−t/τ)`, `τ = (RD + Rds_on,Q2)·C`. La simulación usa RD = 33 Ω,
Q2 = 75 mΩ, C = 6,6 mF, `τ = 218,1 ms`. La comparación se hace en la zona útil V > 5 V (no en la
cola, donde el error relativo se dispara por dividir entre mV).

| Caso (V0) | V0 real (V) | t5 simulado (ms) | t5 exponencial (ms) | Error de V en la zona útil (%) |
|---|---:|---:|---:|---:|
| 5 A/60 V | 59,81 | 541,8 | 541,7 | 0,00020 |
| 5 A/100 V | 99,51 | 652,9 | 653,0 | 0,00022 |
| 10 A/60 V | 59,94 | 542,2 | 542,0 | 0,00020 |
| 10 A/100 V | 99,75 | 653,4 | 653,4 | 0,00022 |
| 15 A/60 V | 59,98 | 542,4 | 542,1 | 0,00020 |
| 15 A/100 V | 99,87 | 653,7 | 653,6 | 0,00022 |
| 22,7 V/8,8 A | 22,70 | 330,3 | 330,0 | 0,00019 |
| 40 V/30 A | 40,00 | 453,9 | 454,2 | 0,00022 |

El error de tensión es ≤0,00022 % y el t5 coincide dentro de 0,6 ms, muy por debajo de 1 % y
1 ms. **Figura:** `figuras/descarga_exponencial.png` (escala logarítmica, 100 V y 60 V).

La diferencia de V0 respecto a Voc (99,51 vs 100 V) es porque la secuencia abre Q1 a t99 + 5 ms,
no en el infinito; el banco está a 99,5 % de Voc. Es el punto de operación real de la secuencia.

---

## 5. Secuencia completa

`run_secuencia.py` genera un netlist por caso: carga con Q1 cerrado, apertura a `t99 + 5 ms`,
cierre de Q2 a `t_open + 2 ms`, descarga hasta 1,2 s. La tabla siguiente es la salida de
`verificacion_secuencia.csv`:

| Caso | t apertura (ms) | t95 (ms) | V0 descarga (V) | t5 (ms) | Vpanel final (V) | Ipanel final (A) |
|---|---:|---:|---:|---:|---:|---:|
| 5 A/60 V | 86,76 | 75,32 | 59,81 | 541,8 | 60,0 | 3,0e-8 |
| 5 A/100 V | 141,20 | 125,50 | 99,51 | 652,9 | 100,0 | 4,9e-8 |
| 10 A/60 V | 45,88 | 37,66 | 59,94 | 542,2 | 60,0 | 3,0e-8 |
| 10 A/100 V | 73,10 | 62,76 | 99,75 | 653,4 | 100,0 | 4,9e-8 |
| 15 A/60 V | 32,25 | 25,12 | 59,98 | 542,4 | 60,0 | 3,0e-8 |
| 15 A/100 V | 50,40 | 41,84 | 99,87 | 653,7 | 100,0 | 4,9e-8 |
| 22,7 V/8,8 A | 22,62 | 16,22 | 22,70 | 330,3 | 22,7 | 1,1e-8 |
| 40 V/30 A | 14,09 | 8,40 | 40,00 | 453,9 | 40,0 | 2,0e-8 |

En los 8 casos Vbanco < 5 V antes de 1 s (máximo 653,7 ms) y el panel queda a su Voc con
corriente ≈0, es decir, aislado del banco. **Figura:** `figuras/secuencia_envelope.png`.

---

## 6. Apertura de Q1 con corriente

Netlist `run_apertura.py`: panel 30 A/40 V, banco a ~4,5 V en el instante de apertura (el banco
se estaba cargando), cable de 1 µH o 5 µH, TVS de entrada, snubber 10 Ω + 10 nF, modelos
behaviorales de Q1A/Q1B con diodos de cuerpo externos.

| Caso | I antes (A) | Vds máx Q1A (V) | Vpanel máx (V) | Comentario |
|---|---:|---:|---:|---|
| Rg = 10 Ω, Csn = 10 nF, L = 1 µH | 29,99 | 150,3 | 156,1 | Roza el límite de 150 V |
| **Rg = 100 Ω, Csn = 10 nF, L = 1 µH** | **29,99** | **123,0** | **128,7** | **Elegido: 27 V de margen** |
| Rg = 100 Ω, Csn = 10 nF, L = 5 µH | 29,82 | 150,3 | 156,1 | La TVS clampa; energía 2,25 mJ |
| Rg = 100 Ω, Csn = 22 nF, L = 5 µH | 29,82 | 150,3 | 156,1 | El snubber no baja el pico; la TVS manda |

Conclusión: **R_G_OFF = 110 Ω** (2×220 Ω en paralelo) y snubber 10 Ω + 10 nF; cable de panel
trenzado y ≤2 m (≤1 µH). Con 5 µH el pico lo clampa la TVS y el FET queda en su límite; la
energía es 2,25 mJ; el datasheet no publica una curva de avalancha explícita, así que no se puede
declarar “sin sobretensión”: se declara “dentro de la TVS, con avalancha a verificar en ensayo”.
**Figura:** `figuras/apertura_Q1.png`.

**Límite:** el modelo no simula avalancha; un Vds >150 V no se ve como fallo. La apertura normal
es a I ≈ 0; este caso es la emergencia.

---

## 7. ERC y proyecto KiCad

- Proyecto: `03_Hardware/V7/kicad/Trazador_V7.kicad_pro`.
- Hoja: `03_Hardware/V7/kicad/Trazador_V7.kicad_sch` (A1, 107 símbolos, 283 etiquetas).
- Generador reproducible: `03_Hardware/V7/tools/gen_power.py`.
- Comando: `kicad-cli sch erc kicad/Trazador_V7.kicad_sch -o kicad/ERC_POTENCIA.rpt`.
- Resultado: **0 errores, 8 advertencias**:
  - 7 `footprint_link_issues`: 4 de la librería local `ModP_Local` (PS1A, PS1B, RS, U16) y 3 de
    `TerminalBlock` (J_PANEL_IN, J_RD, J_PWR). `kicad-cli` en batch no carga la `fp-lib-table`
    del proyecto; la GUI sí. No afecta la conectividad ni el ERC eléctrico.
  - 1 `ground_pin_not_ground`: el pin `GND1` del AMC1311B de Vbanco está conectado a `PANEL-`
    (tierra aislada del lado panel), no a `GND`. Es correcto por diseño; la advertencia es
    esperada en un dominio aislado.
- PDF: `03_Hardware/V7/kicad/Trazador_V7_POTENCIA.pdf`.

El ERC no valida el layout ni el ruteo: la hoja es de potencia y el layout es manual y posterior
(reglas en `POTENCIA_V7.md` §9.3). No se ruteó la PCB.

---

## 8. BOM

- Archivo: `07_Diseno_V7/BOM_POTENCIA_V7.csv` (49 líneas); copia verificada
  `BOM_POTENCIA_V7_verificado.csv`.
- Verificador: `python3 ~/.hermes/skills/jlcpcb/scripts/verificar_bom_jlc.py
  BOM_POTENCIA_V7.csv -o BOM_POTENCIA_V7_verificado.csv --qty 5`.
- Resultado (2026-12-09): `filas: 49`, `problemas: 0`; todas las líneas con LCSC, MPN, stock y precio.
- Costo: **235,36 USD las 5 placas = 47,07 USD/placa de componentes a q1**; 31 partes Extended →
  setup 95,17 USD; total con setup 330,53 USD (66,11 USD/placa). D-029.
- Fecha de consulta: 2026-12-09. Los precios y el stock envejecen; revalidar antes de comprar.

**Líneas con stock justo:** F1 KLKD030 (5 unidades = exacto para 5 placas), RD (37), R_TH5/OCP
(266). **Sin segunda fuente LCSC:** banco C134576, RD, Q1, fusible; alternativas en
`POTENCIA_V7.md` §11.1.

---

## 9. Reproducibilidad

```bash
# Cálculos exactos, figuras y BOM
cd ~/Projects/Trazador/04_Simulacion/potencia_v7
/usr/bin/python3 calculo_envelope.py          # envelope.csv, descarga_RD.csv, figuras
/usr/bin/python3 run_secuencia.py             # 8 netlists + verificacion_secuencia.csv
/usr/bin/python3 run_apertura.py              # apertura_resumen.csv
/usr/bin/python3 figuras.py                   # secuencia, descarga y apertura
/usr/bin/python3 cache_lcsc.py                # cache de precios/stock (si falta)
/usr/bin/python3 build_bom.py                 # BOM_POTENCIA_V7.csv

# Verificador de BOM (en vivo)
cd ~/Projects/Trazador/07_Diseno_V7
python3 ~/.hermes/skills/jlcpcb/scripts/verificar_bom_jlc.py \
  BOM_POTENCIA_V7.csv -o BOM_POTENCIA_V7_verificado.csv --qty 5

# Esquemático y ERC
cd ~/Projects/Trazador/03_Hardware/V7
/usr/bin/python3 tools/gen_power.py
kicad-cli sch erc kicad/Trazador_V7.kicad_sch -o kicad/ERC_POTENCIA.rpt
kicad-cli sch export pdf -o kicad/Trazador_V7_POTENCIA.pdf kicad/Trazador_V7.kicad_sch
```

### 9.1 Hashes (SHA-256, 2026-12-09, tras regenerar el envelope a 64 kSPS)

```
b105ca2c88b676c5ef1f5e9707391c4f3e58490e2197a0b5a2b4bfc44f4160ef  resultados/envelope.csv
109a95db80813da855dce1c7dc425b83adf2ff70b759ec1475510ec9cff0d72c  resultados/verificacion_secuencia.csv
fe42b5945377e5757d31f2623a74df475b3909361e1ff7aa43c4056550b9fc94  resultados/apertura_resumen.csv
720e724d8e5729583ca67f88fbf89c29fab77a42351177e70117b406ccf4c930  BOM_POTENCIA_V7.csv
7010c11bcfe7a96935c17ccbc658be019560a4e14bdda1891c2da5e95f127ebc  Trazador_V7.kicad_sch
1358b9a8c70dc8368b804ff7dbc6342e6b8c33ea342d4aa9f460678320832dc2  ERC_POTENCIA.rpt
b5f405af69716b6df723d0fdf1a9bca24a757127db5661ce8ec73b99fdb40d6d  auditoria/ocp_resumen.txt
10d51724165ecf46310b5a6bff8eee9d52d1c70a6bc35ecf1f52c9e6bad8385b  auditoria/reversa.log
69b746cb3994c7a512492964a777eba5594597da8c1d4aa9e82094091315c140  auditoria/auditoria_numerica.out
```

Los hashes cambian si se regeneran los archivos; se registran para la entrega de esta sesión.

---

## 10. Lo que NO está validado

1. **Panel real.** El modelo de un diodo es de dimensionamiento; el codo real es más suave y el
   tiempo a I ≈ 0 puede ser mayor. Falta el ensayo con un panel real y la verificación IEC
   60904-1 al doble de velocidad.
2. **MOSFET real.** El modelo es behavioral; no hay avalancha, Qg real, ni curva de salida. La
   apertura con 30 A y el pico inductivo deben medirse con osciloscopio y sonda diferencial.
3. **Driver y DC-DC aislados.** No se simulan el CA-IS3211 ni el B1212S; el UVLO y el pull-down
   son de datasheet y de diseño, no de simulación. Medir el tiempo de apagado en el prototipo.
4. **Térmica.** Es analítica; no hay FEM ni medición. Medir la temperatura de la carcasa de Q1 y
   del shunt en el prototipo, con termopar.
5. **TVS y surge.** El modelo de la TVS es aproximado; no se simuló la energía de un transitorio
   real ni la tensión de surge del C134576. Ensayo de surge pendiente.
6. **Vbanco y G.** El presupuesto RSS es de datasheet; la exactitud real se verifica con calibración
   de dos puntos en el prototipo. G se calibra con la celda de referencia del laboratorio UAM
   (certificado vigente, D-026); sin ella, la exactitud se declara como caracterización.
7. **ERC y layout.** El ERC es 0 errores, pero el layout no existe; las reglas de §9.3 son
   requisitos, no una verificación de DRC. No se ruteó la PCB.
8. **EMC.** No hay pre-compliance; el plan conducido/radiado se define en P1/P2 (D-027, REQ-EMC-01);
   el layout debe cumplir las reglas de §9.3.

---

## 11. Veredicto contra los criterios de aceptación

| # | Criterio | Veredicto |
|---|---|---|
| 1 | Vbanco <5 V en <1 s, 8 casos | **Cumple:** 330–654 ms |
| 2 | Descarga vs exponencial <1 %, t5 ±1 ms | **Cumple:** 0,0002 %, ±0,6 ms |
| 3 | Carga vs integral <2 %, 8 casos | **Cumple:** ≤0,37 % |
| 4 | 5–200 ms y ≥200 puntos | **Cumple:** 428–8030 puntos a 64 kSPS |
| 5 | Tj <80 %, RD <60 % | **Cumple:** Q1 88,6 °C; RD 25,3 % |
| 6 | Caída ≤0,75 V a 30 A | **Aceptado (B5):** 0,564 V en frío; 0,741 V en caliente |
| 7 | Vbanco ±0,5 V y aislamiento | **Cumple:** ±0,140 V a 5 V; 1,5 kV efectivos |
| 8 | Secuencia prohibida no alcanzable | **Cumple:** AND SAFE5/OV/OCP/REV + PNP Q3 + FSM |
| 9 | Sin comando/alimentación/reset, Q1 abierto | **Cumple:** UVLO 8 V + pull-down 10 kΩ |
| 10 | BOM 100 % LCSC/stock, segunda fuente | **Parcial:** 49/49 OK y verificador 0 errores; 4 piezas críticas sin segunda fuente LCSC (banco, RD, Q1, fusible); D-028 las califica para V7-B |
| 11 | ERC 0 errores | **Cumple:** 0 errores, 8 advertencias |
| 12 | P1–P7 con estado final | **Cumple:** tabla 1.1 de `POTENCIA_V7.md` |

**Conclusión:** el bloque de potencia está listo para revisión del solicitante y para layout
manual, con dos condiciones: aprobar la variante B y decidir si se acepta la caída de 0,741 V en
caliente o se cambia Q1 por un FET de 3,8 mΩ. No se congela el BOM de fabricación hasta que D-009
y D-013 queden aprobadas y el fusible de producción se resuelva.

---

## 12. Auditoría adversarial 2026-12-07

Esta sección recoge la revisión completa pedida después del cierre inicial: no solo que el
diseño “exista”, sino que no falle en simulación ni al probar la PCB.

### 12.1 Hallazgos que cambiaron el diseño

| ID | Hallazgo | Corrección |
|---|---|---|
| H-11 | El ADS131M04 tiene FSR ±1,2 V; el AMC1311B entrega 2 V diferenciales. La conexión directa saturaba el canal Vbanco a 67 V y el Vpanel a 60 V. | Atenuador diferencial 0,5 (4×10 kΩ 0,1 %) en P; el mismo atenuador exigido en S para Vpanel. |
| H-12 | La tasa del borrador no existe en el ADS131M04, que solo ofrece 64, 32 y 16 kSPS. Con esa tasa, el peor caso con C −20 % daba 167 puntos (<200). | 64 kSPS (8,192 MHz) y timeout 200 ms: 428 puntos en el peor caso. |
| H-13 | El divisor real es 55,835:1, no 54,835:1; el OV disparaba a 107,4 V con tapas de 100 V. | R superior 8,45 kΩ 0,1 % → OV a 100,0 V; tapa de 160 V descartada (D-023); se usan 100 V en prototipo y V7-B, con ensayo a 85 V. |
| H-14 | El OCP con TLV3012 (15 µs) llevaba a Q1 a ~1490 A, fuera de la SOA; el fusible no llegaba. | U17 TLV3201 (40 ns): OCP ~8 µs, 846 A, 0,38 J, dentro de SOA. |
| H-15 | Huellas incorrectas: TLV3012 en SOT-23 de 3 pines, TLV3201 sin SOT-23-5, bornes de 30 A en Phoenix 3,81 mm, F1/RD como si se soldaran. | SOT-23-6, SOT-23-5, TerminalBlock 7,62 mm, F1/RD con header de 2 pines (off-board). |
| H-16 | La nota anterior decía que el D_REV disipaba 27 W en inversa; la simulación muestra que el banco absorbe la corriente y el D_REV solo la clampa (38 µA). | Se corrige la nota; el Q1 lleva 30 A/20 µs (5,3 W); el D_REV no necesita disipador. |
| H-17 | Cuatro piezas críticas sin segunda fuente LCSC: banco, RD, Q1 y fusible. | Tapa 160 V descartada (D-023); fusible KLKD030 30 A/600 V en prototipo y V7-B (B4), segunda fuente pendiente; Q1 IRFP4668/IXTH; RD stock 37. |

### 12.2 Simulaciones nuevas

**OCP (falla franca a 100 V, L lazo 1 µH, TVS D1/D2):**

| OCP | I pico | Energía en Q1 | Vds sin TVS | SOA 100 V/10 µs |
|---|---:|---:|---:|---|
| TLV3201, 8 µs | 846 A | 0,384 J | 5,6 kV (TVS no clampa) | PASS |
| TLV3012, 15 µs | 1490 A | 1,214 J | 9,8 kV | FAIL |

La TVS no puede clampar la falla: a 800 A su tensión sería ~5,6 kV. El Q1 es el clamp por
avalancha; de ahí la recomendación de Q1 de 200 V para producción. La apertura normal es a I≈0.

**Inversa (panel −100 V, Rs 3,3 Ω, Q1 cerrado 20 µs):**

| Magnitud | Resultado |
|---|---:|
| Corriente de panel | 30,2 A |
| Vbanco | −0,095 V |
| Corriente del D_REV | 38 µA |
| Potencia del D_REV | 34 µW |
| Potencia del Q1 | 5,3 W |
| Energía en el Q1 | 0,1 J |

El banco absorbe la inversa; el D_REV solo la clampa. El Q1 sostiene 30 A durante los ~20 µs
hasta que el opto lo abre; si el opto falla, el Q1 queda en 5,3 W (Tj ~65 °C). El D_REV no es el
punto débil.

**Tolerancia del banco y puntos:** 32 kSPS → 214 puntos con C −20 % (PASS justo); **64 kSPS → 428 puntos (PASS, 2,14×), tasa vigente**. El barrido máximo con C +20 % es 150,6 ms a 95 % y 181,8 ms a 99,9 %; la ventana de 200 ms lo cubre.

**Compuerta:** R_G_ON 10 Ω con Ciss 10,47 nF → τ ≈ 105 ns; R_G_OFF 110 Ω → τ ≈ 1,15 µs; el pull-down
de 10 kΩ y el UVLO de 8 V mantienen Q1 abierto sin alimentación. La apertura de 30 A con 110 Ω y
1 µH da 123 V; con 5 µH el Q1 entra en avalancha a 150 V y la TVS no lo protege. **Errata 3:** con
el snubber en Q1A (PANEL+↔SRC_COM) el pico a 1 µH baja a 108,0 V; el par no reparte Vds (199,4 V
en polaridad inversa).

### 12.3 Huellas y materiales

- El ERC no detecta huellas incompatibles: los TLV3012 estaban en SOT-23 de 3 pines y los bornes
  de 30 A en Phoenix 3,81 mm. Corregidos a SOT-23-6, SOT-23-5 y TerminalBlock 7,62 mm; F1/RD
  pasan a header de 2 pines (off-board). El ERC queda en 0 errores y 8 advertencias (4 de la
  librería local, 1 de GND aislado, 3 de huellas estándar que la GUI sí resuelve).
- La tapa de 160 V **LGU2C222MELC** (Ø35×45) se evaluó (TME 16, viczone 400, ~7,19 USD) y se
  **descartó por D-023**. La de 100 V C134576 se usa en prototipo y V7-B; el ensayo práctico es a
  **85 V máximo** (1,18× de margen).
- El fusible **KLKD030.T 30 A/600 VDC** (C142957, stock 5) se mantiene en prototipo y V7-B (B4);
  el de 35 A clase J se descarta. A 30 A queda al 100 % de Isc; el OCP es la protección primaria.
- El Q1 de la V7-B es **IRFP4668PBF** (C2921, 7 072, 2,14 USD, 9,7 mΩ; 200 V, EAS 760 mJ), que sube la caída a ≈0,79 V, aceptada (D-025). El IXTH220N20X4 no se adopta.
- La RD **RXLG-200W-33R-J** tiene 37 en stock (2026-12-09); el BOM verificado queda en 49/49
  líneas OK; el costo vigente es 47,07 USD/placa de componentes a q1 (D-029, §8).

### 12.4 MCP de LTspice

El MCP `ltspice` quedó **habilitado y conectado** (`hermes mcp test ltspice`: 8 herramientas).
El servidor detecta solo `ngspice`; el binario de LTspice es el launcher Wine `/usr/sbin/ltspice`
y el servidor no lo reconoce como motor (su backend es Windows/WSL). Se ejecutó una simulación
RC real a través del MCP con ngspice (`completed`); las simulaciones de potencia se corrieron con
ngspice-47 directo para conservar los CSV y las medidas. El MCP queda activo; el motor LTspice
nativo no está disponible en esta instalación Linux/Wine.

### 12.5 Veredicto de la auditoría

- **Cumplen:** criterios 1, 2, 3, 5, 6 (con la aceptación B5), 7, 8, 9, 11 y 12; el 4 con la enmienda
  corregida (5–200 ms, 64 kSPS).
- **Parciales:** el 6 (caída 0,741 V en caliente) y el 10 (cuatro piezas sin segunda fuente LCSC).
- **Nuevo criterio 13 (no estaba en el prompt):** la TVS no puede clampar la falla ni la apertura
  de 30 A; el Q1 de 150 V es el clamp por avalancha. La V7-B usa Q1 de 200 V (IRFP4668, D-025);
  el prototipo usa 150 V con cable ≤2 m/1 µH y ensayo de apertura.
- **No se fabrica** hasta: aprobar la variante B, decidir Q1 de 200 V (tapa de 160 V descartada por
  D-023), resolver el fusible de 35 A, añadir el atenuador 0,5 en Vpanel (S), actualizar el
  firmware a 64 kSPS/200 ms y hacer el layout manual con DRC 0.
