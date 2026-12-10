# Investigación D-009 — corte bidireccional y descarga del banco del Trazador I-V V7

**Fecha:** 2026-12-10 · **Estado:** investigación independiente, **no modifica** PCB, Gerbers,
esquemático ni los documentos oficiales (D-009, POTENCIA_V7, REQUISITOS_V7). Todo lo que sigue
es propuesta y evidencia para que el solicitante apruebe o rechace D-009.

**Pregunta:** ¿cuál es la configuración correcta e ideal del corte bidireccional panel–banco y de
la descarga del banco, con 0–100 V de diseño (ensayo a ≤85 V) y 0–30 A?

**Respuesta corta:** la **variante B** (Q1a/Q1b back-to-back con surtidores comunes en `PANEL+`,
`BANCO−` atado a `PGND`, Q2/RD en derivación sobre el banco) es la única de las siete topologías
evaluadas que cumple **todos** los requisitos a la vez, y es la ideal dentro de las restricciones
(3 MOSFET, 2 drivers, 2 B1212S, 8,9 USD). No se encontró una topología mejor con menos partes.
La variante B **no debe aprobarse tal cual**: tiene cinco defectos concretos (snubber mal
referenciado y ausente del esquemático, diodo de compuerta que anula la R_G_ON, Vds de un solo FET
en polaridad inversa, Ciss del modelo equivocada y la redacción de P2) que se detallan en §8.

---

## 1. Requisitos que restringen la topología

| # | Requisito | Fuente | Consecuencia topológica |
|---|---|---|---|
| R1 | Conectar/desconectar panel y banco en cualquier instante y en ambos sentidos; apagado sin conducción en ningún sentido | P2 (ARQUITECTURA_BLOQUES_V7 §P2) | Hace falta un corte **bipolar** (2 FET con diodos de cuerpo enfrentados) con Vds para el peor caso |
| R2 | `BANCO−` no puede quedar flotante | enunciado de la investigación; P7 | El banco debe tener su negativo **fijo a `PGND`**, no conmutado |
| R3 | Descarga del banco a <5 V en <1 s, con el panel aislado durante la descarga | REQ-MET-03, P4 | El lazo de descarga debe cerrarse **por el banco**, no por el panel |
| R4 | La rama de descarga no debe cargar al panel durante el barrido | P4 (ARQUITECTURA_BLOQUES_V7) | RD no puede quedar en paralelo con el banco durante el barrido |
| R5 | Gate drive seguro sin alimentación (UVLO + pull-down) | P5, D-013 | Driver aislado con UVLO y pull-down por canal |
| R6 | Sin sobretensión de Vds ni avalancha | P2/D-024/D-025 | Snubber + TVS + Vds con margen; el pico se mide, no se supone |
| R7 | `Vbanco` medible en AIN3 (AMC1311B) para enclavar la secuencia | D-016, P7 | La referencia del divisor de Vbanco es `PANEL−`; el banco debe compartir esa referencia |
| R8 | Costo bajo, ensamble manual | D-012/D-021 | ≤3 FET de potencia, ≤2 drivers, ≤2 módulos aislados |

**R2+R7 son los que deciden.** El canal de Vbanco (U3B, AMC1311B) tiene su common en `PANEL−`
(`03_Hardware/V7/tools/gen_power.py`, U3B pines 3-4 = `PANEL-`; divisor `R_DIV3A/B` 2×499 k desde
`BANCO+` y `R_DIV4` 18,2 k a `PANEL-`). Ese canal **sólo mide el banco si `BANCO−` y `PANEL−` están
al mismo potencial**, es decir, si `BANCO− = PGND` y el shunt (2 mΩ) está entre `PANEL−` y `PGND`.
Cualquier topología que deje `BANCO−` flotante invalida la única medida con la que el firmware
puede verificar "banco descargado".

---

## 2. Teoría: tres condiciones necesarias y un teorema incómodo

### 2.1 Las tres condiciones

Para cumplir R1–R4 a la vez, la topología debe satisfacer:

1. **Referencia del banco:** `BANCO−` conectado permanentemente a `PGND` (R2, R7).
2. **Aislamiento del panel por el lado alto:** el corte bipolar va en `PANEL+`, entre el panel y
   `BANCO+`. Cortar el retorno deja `PANEL+` atado a `BANCO+`, con lo que el banco queda detrás del
   conector del panel y la energía del banco (33 J) puede alimentar un corto o una polaridad
   inversa en los bornes (R1, R3).
3. **Lazo de descarga cerrado por el banco:** RD y su interruptor deben conectar `BANCO+` con
   `BANCO−` (R3, R4). Si RD va de `BANCO+` a `PGND` y el retorno del banco está conmutado, el lazo
   se cierra por el panel o no se cierra.

### 2.2 El par back-to-back no reparte la tensión: la pone entera en un FET

Es el resultado menos intuitivo y el que más afecta la selección de Q1. En un par con surtidores
comunes, el diodo de cuerpo del FET que está del lado de **menor** potencial queda polarizado en
directo y **fija el nodo común de surtidores** a ese lado; el otro FET bloquea **toda** la
diferencia. Verificado en las tres configuraciones (netlists `reversa_R1/R2/R3.cir`, fuga
equivalente de IDSS 1 MΩ por FET para fijar el nodo flotante):

| Caso | `PANEL+` | `BANCO+` | Vds Q1A | Vds Q1B | Total | Corriente |
|---|---:|---:|---:|---:|---:|---:|
| R1 banco cargado, panel a 0 V | 0 V | +100 V | 0,57 V | **99,4 V** | 100 V | ≤50 µA |
| R2 panel invertido, banco cargado | −100 V | +100 V | 0,59 V | **199,4 V** | 200 V | ≤50 µA |
| R3 panel a Voc, banco a 0 V | +100 V | 0 V | **99,4 V** | 0,57 V | 100 V | ≤50 µA |

Consecuencias:

- El par **sí bloquea en ambos sentidos** (R1: el banco no alimenta el panel; R3: el panel no carga
  el banco), pero **cada FET debe soportar la diferencia completa**, no la mitad.
- En operación normal la diferencia es ≤100 V (diseño) / ≤85 V (ensayo): el IRFP4568 de 150 V queda
  a 1,5× y el IRFP4668 de 200 V a 2×.
- Con **panel invertido y banco cargado** la diferencia es **200 V sobre un solo FET**: el
  IRFP4568 (150 V) entra en avalancha y el IRFP4668 (200 V) queda con **0 % de margen**. La
  secuencia ya exige "verificar Vbanco < 5 V antes de conectar" (`ARQUITECTURA_BLOQUES_V7`, secuencia
  de potencia paso 1); si eso se convierte en enclavamiento duro, el caso R2 no ocurre con banco
  cargado. Si se quiere soportar "conectar en cualquier instante" sin depender del enclavamiento,
  Q1 debe ser de **250–300 V**.
- El texto actual de P2 ("Q1A bloquea PANEL+ → SRC_COM y Q1B bloquea BANCO+ → SRC_COM") sugiere un
  reparto que la simulación no muestra. Hay que corregir esa frase en POTENCIA_V7 §5.1.

### 2.3 Por qué no un relé, un P-channel o un back-to-back con drenadores comunes

- **Relé/contactor:** el HF105F declara 28 VDC/20 A y el HF49FD a 100 VDC sólo 0,3 A
  (`NOTA_CONMUTACION_MOSFET §5`; HF105F = D-0009). Un relé de 100 VDC/30 A con corte en DC
  (arco) existe, pero cuesta más que los 3 MOSFET juntos, no limita corriente, rebota y no puede
  abrir dentro de los 8 µs del OCP. No compite.
- **P-channel high-side:** un P-channel de 200 V en TO-247 (IRFP9240: −11 A, 0,50 Ω máx a −7,2 A,
  Vgs ±20 V; Vishay, p.1) **no llega a 30 A** y la caída a 11 A sería 5,5 V. Además necesita
  desplazador de nivel y su diodo de cuerpo tampoco corta en ambos sentidos: harían falta dos.
  Descartado por física, no por precio.
- **Back-to-back con drenadores comunes:** obliga a dos drivers aislados con dos referencias
  distintas (cada compuerta va a su propio surtidor), es decir +1 CA-IS3211 +1 B1212S, y no mejora
  nada eléctrico. Los surtidores comunes permiten **un** driver y **una** referencia flotante.

---

## 3. Topologías evaluadas

Siete configuraciones, todas con el mismo panel (10 A/100 V), banco 6,6 mF + ESR 10 mΩ, shunt 2 mΩ
en el retorno y 33 Ω de descarga. La numeración T1–T7 es de este informe.

| # | Topología | Camino de descarga | ¿Panel aislado? | Vds Q1 / Q2 | Referencia de gate | Drivers / B1212S | Partes y costo | Veredicto |
|---|---|---|---|---|---|---|---|---|
| T1 | **Original:** Q1 en retorno del banco (`BANCO−`→Q1→`PGND`), Q2/RD de `BANCO+` a `PGND` | No existe: al abrir Q1 el banco queda en serie con el panel y RD descarga el panel | **No** | Q1: 0,62 V (¡no bloquea!) / Q2: 100 V | Q1 flota en el retorno; Q2 en `PGND` | 2 / 2 | 3 FET + 2 drv + 2 mód. = 8,9 USD | **RECHAZADA** |
| T2 | **Variante B:** Q1a/Q1b en `PANEL+`, `BANCO−`=`PGND`, Q2/RD en derivación sobre el banco | `BANCO+`→RD→Q2→`PGND` (lazo local) | **Sí** | Q1: 99,0 V / Q2: 100 V | Q1 flota en `SRC_COM`; Q2 en `PGND` | 2 / 2 | 8,9 USD | **ELEGIDA** |
| T3 | Q1 en `PANEL+`, Q2 low-side en el retorno del banco, RD fija de `BANCO+` a `PGND` | Sólo si Q2 está cerrado; RD queda siempre en paralelo con el banco | Sí | Q1: 99 V / Q2: 100 V | Q1 flota; Q2 en `PGND` (o flota si se abre) | 2 / 2 | 8,9 USD | **RECHAZADA** |
| T4 | Q1 en retorno del banco **+ Q3/RD independiente en bornes del banco** (driver de Q3 flotante en `BANCO−`) | `BANCO+`→RD→Q3→`BANCO−` (lazo local, correcto) | **No** | Q1: 99,3 V (nodo flotante) / Q3: 99,4 V | Q3 flota en `BANCO−` | **3 / 3** | +1 FET +1 drv +1 mód. ≈ 11,2 USD | **RECHAZADA** |
| T5 | Q1 en el retorno del panel (`PANEL−`), `BANCO−`=`PGND`, Q3/RD en el banco | `BANCO+`→RD→Q3→`PGND` | **No** (`PANEL+` atado a `BANCO+`) | Q1: 99,3 V (nodo flotante) / Q3: 100 V | Q1 flota en `PANEL−`; Q3 en `PGND` | 2 / 2 | 8,9 USD | **RECHAZADA** |
| T6 | Relé/contactor de 100 VDC en `PANEL+` + relé de descarga | Contacto + RD | Sí | n/a | bobina 12 V | 0 / 0 | ≫20 USD, volumen | **RECHAZADA** |
| T7 | P-channel high-side (2 en back-to-back) | n/a | Sí | — | desplazador de nivel | 2 / 2 | +6–10 USD | **RECHAZADA** (no hay P-ch 200 V/30 A) |

### 3.1 T1 — la original: el banco queda atrapado y Q1 no bloquea nada

- Al abrir Q1, `BANCO−` queda flotante. El banco sigue conectado entre `PANEL+` y el nodo flotante:
  no hay lazo de descarga, **la carga queda atrapada**.
- Simulación: Vbanco = **99,99 V a 1,2 s** (no baja de 5 V en ningún momento); el panel entrega
  **3,01 A** que se van por RD (RD descarga el panel, no el banco); el par Q1 sólo ve **0,62 V**
  porque el banco "cabalga" sobre el panel.
- La lectura de Vbanco (single-ended contra `PANEL−`) da 99,4 V, que es la tensión del panel, no la
  del banco: el chequeo `<5 V` nunca pasa y el instrumento se bloquea.
- Nota: el valor histórico de 64 V a 500 ms de `NOTA_CONMUTACION_MOSFET §8` **no se reproduce**; con
  el modelo y la secuencia actuales el banco se queda a 99,99 V. La conclusión (no descarga) es la
  misma y queda más reforzada.

### 3.2 T2 — variante B: cumple las tres condiciones

- Descarga: `BANCO+`→RD 33 Ω→Q2→`PGND`→condensadores. Lazo **local**, no pasa por el panel ni por
  el shunt.
- Panel: `PANEL+` abierto por el par; `PANEL−` a `PGND` por el shunt de 2 mΩ. Corriente de panel en
  apagado: **0,1 µA** (resolución numérica; el datasheet garantiza ≤20 µA a 25 °C y ≤250 µA a
  125 °C por FET). El panel se queda en su Voc (100 V) **sin entregar corriente**.
- Vds: un FET bloquea 99,0 V (normal) y el otro 0,38 V; Q2 bloquea la tensión del banco (100 V).
- Vbanco medido contra `PANEL−` es **válido** porque `BANCO−`=`PGND` y el shunt sólo añade 60 mV a
  30 A.

### 3.3 T3 — Q1 en `PANEL+` con Q2 en el retorno y RD fija

Parece una forma de "descarga independiente" con las mismas 3 partes, pero RD queda **siempre**
conectada de `BANCO+` a `PGND`:

- Con Q2 cerrado (única forma de que el barrido cierre el lazo del banco), RD roba corriente durante
  todo el barrido: el banco llega sólo a **93,7 V** (Voc truncado 6,3 %), tarda **+15 %** en llegar a
  80 V (60,6 ms vs 52,8 ms) y, al abrir Q1, el banco sigue descargándose por RD (75,6 V a 120 ms en
  vez de quedarse en Voc). **Rompe R4.**
- Con Q2 abierto (el estado normal de medida), el banco no tiene retorno: **no se carga** (0 V),
  `BANCO−` flota a **+99,3 V**, Q2 ve **99,3 V** y el panel alimenta RD directamente (3,01 A). El
  firmware leería **99,3 V** con el banco vacío. **Rompe R2, R3 y R7.**

### 3.4 T4 — Q1 en el retorno + Q3/RD independiente en el banco

La descarga **sí funciona** (lazo local `BANCO+`→RD→Q3→`BANCO−`, t5 = 653 ms) y demuestra que el
problema de T1 no es "falta un interruptor de descarga" sino **dónde está el negativo del banco**.
Pero:

- `BANCO−` termina en **+99,3 V** respecto a `PGND` (el banco se vacía y su negativo sube hasta el
  positivo del panel, que está atado a `BANCO+`). Es un borne a 99 V, peligroso y sin referencia, y
  obliga a que Q1 siga bloqueando **99,3 V** en apagado (medido), no 0,6 V.
- La lectura de Vbanco se queda en **100 V** con el banco a 0,72 V: el enclavamiento nunca libera.
- El bleed de 25 kΩ (`BANCO+`→`PGND`) tampoco queda en paralelo con el banco.
- Cuesta +1 FET, +1 driver y +1 B1212S (≈11,2 USD) para violar R2 y R7.

### 3.5 T5 — Q1 en el retorno del panel

La descarga funciona (t5 = 652 ms), pero `PANEL+` está **atado
permanentemente** a `BANCO+`: el panel nunca queda aislado del banco. Al abrir Q1, el retorno del
panel queda flotando y termina en **−99,3 V** respecto a `PGND` (el panel es una fuente de
corriente; su terminal de retorno se va a −Voc). El conector del panel queda con 99 V entre sus dos
bornes y el banco, el OCP no puede separar la energía del banco del conector y **la lectura de
Vbanco (referida a `PANEL−`) se queda en 100 V con el banco a 0,72 V**. Q1 debe bloquear 99,3 V en
apagado. **Rompe R1, R3 y R7.**

---

## 4. Montaje de simulación

Todo en `04_Simulacion/potencia_v7/d009_investigacion/` (ngspice-47):

| Archivo | Qué hace |
|---|---|
| `gen_netlists.py` | Genera T1–T5 (6 netlists) con panel de un diodo, banco 6,6 mF + ESR 10 mΩ, shunt 2 mΩ, Q1/Q2 con Cgs/Cgd/Cds del datasheet y red de compuerta asimétrica |
| `run_sims.py` | Corre ngspice, extrae Vbanco/Ipanel/Vds/tiempos → `resultados/resumen_topologias.json` |
| `analiza_curvas.py` | Compara la curva y los tiempos de carga → `resultados/resumen_curvas.json` |
| `gen_apertura.py`, `run_apertura.py` | Apertura de Q1 con 30 A: 7 variantes de snubber/inductancia |
| `gen_reversa.py` | Bloqueo en apagado en los tres sentidos (R1/R2/R3) |
| `resume_tablas.py` | Consolida `TABLA_TOPOLOGIAS.csv`, `TABLA_APERTURA.csv`, `TABLA_CURVA.csv` |

**Modelo de MOSFET (nivel B/C):** switch con `Ron` (5,9 mΩ Q1, 75 mΩ Q2), `Roff` 1 GΩ, diodo de
cuerpo `Is=1e-12, N=1,2, Rs=1 mΩ`, y Cgs/Cgd/Cds derivadas del datasheet
(Ciss 10,47 nF → Cgs 10,07 nF, Cgd 203 pF, Cds 774 pF para el IRFP4568). **No modela avalancha ni
la curva de salida**; por eso los picos de Vds se leen como comparación entre configuraciones, no
como vida del FET. La red de compuerta es la real: 10 Ω de encendido con BAT54, 110 Ω de apagado,
pull-down 10 kΩ, 12 V.

**Verificaciones del modelo:** la descarga reproduce `V0·e^(−t/τ)` con τ = 218,3 ms dentro de
**0,2 %** (`t5` simulado 652,1 ms vs 654,0 ms analítico a 100 V; 616,7 vs 618,5 ms a 85 V). La carga
coincide con la integral del diodo (40 V a 26,4 ms y 80 V a 52,8 ms en T2).

**Límites:** sin ESR dependiente de la frecuencia, sin inductancia del resistor de descarga, sin
TVS en los casos largos (sí en los de apertura), sin modelo del CA-IS3211/B1212S (se modela la
compuerta como fuente 0/12 V referenciada al surtidor). El panel es de un diodo: no hay
irradiancia/temperatura ni bypass.

---

## 5. Resultados de simulación

### 5.1 Descarga, aislamiento y tensión de bloqueo (100 V, 10 A)

| Topología | ¿Descarga? | t_desc (ms) | Vbanco final | Ipanel final | ¿Panel aislado? | Vds Q1 (par) | Vds Q2 en off | Vbanco leído |
|---|---|---:|---:|---:|---|---:|---:|---:|
| T1 original | **No** | — | **99,99 V** | 3,01 A | No | 0,62 V | 100 V | 99,4 V (falso) |
| **T2 variante B** | **Sí** | **652,1** | **0,72 V** | **0,1 µA** | **Sí** | **99,0 V** | 100 V | **válido** |
| T3 Q2 cerrado | Parcial | 636,6 (RD tras abrir Q1) | 93,7 V (máx) | 0 | Sí | 99,1 V | 100 V | válido pero truncado |
| T3 Q2 abierto | No | — | **0 V** (no carga) | 3,01 A | Sí | 100 V | 99,3 V | 99,3 V (falso) |
| T4 Q1 retorno + Q3 | Sí | 653,0 | 0,72 V | 4 mA | No | 99,3 V (flotante) | 99,4 V (Q3) | 100 V (falso) |
| T5 Q1 retorno panel | Sí | 652,1 | 0,72 V | 0,1 µA | **No** | 99,3 V (flotante) | 100 V (Q3) | 100 V (falso) |

`Vbanco leído` = tensión que ve el canal de Vbanco (AMC1311B referenciado a `PANEL−`). En T1,
T3-abierto, T4 y T5 el firmware leería banco cargado con el banco vacío (o una tensión que no es la
del banco), que es exactamente el fallo que D-016 quería evitar.

### 5.2 Efecto sobre la curva I-V (Q1 cerrado)

| Topología | t a 40 V | t a 80 V | Vbanco máx | Ipanel medio (0–60 ms) |
|---|---:|---:|---:|---:|
| T1 / T2 / T4 / T5 | 26,4 ms | 52,8 ms | 99,99 V | 10,00 A |
| T3 Q2 cerrado | 28,2 ms (+6,8 %) | 60,6 ms (+14,8 %) | **93,74 V** | 10,00 A |
| T3 Q2 abierto | — | — | **0 V** | 3,01 A |

En T3 con Q2 cerrado la curva I–V conserva su forma (el panel sigue siendo la fuente), pero **no
llega a Voc**: se pierde el codo y `Voc` se leería ≈94 V en vez de 100 V (6 % de error en Voc, FF y
Pmax). Es la violación directa de R4.

### 5.3 Descarga: teoría vs simulación

`τ = (RD + Rds_on,Q2)·C = (33 + 0,075)·6,6 mF = 218,3 ms`; `t5 = τ·ln(V0/5)`.

| V0 | t5 analítico | t5 simulado (T2) | Error | Energía ½C(V0²−5²) | P pico | P media |
|---:|---:|---:|---:|---:|---:|---:|
| 100 V | 654,0 ms | 652,1 ms | −0,3 % | 32,9 J | 302 W | 50,3 W |
| **85 V (ensayo)** | **618,5 ms** | **616,7 ms** | −0,3 % | **23,8 J** | 218 W | 38,4 W |
| 60 V | 542,4 ms | — | — | 11,8 J | 109 W | 21,7 W |

**Peor caso de tolerancias** (C +20 % = 7,92 mF, RD +5 %): τ = 275,0 ms → **824 ms a 100 V** y
**779 ms a 85 V**. Sigue por debajo de 1 s. Con C −20 %: 523 ms. El bleed de 25 kΩ (4×100 k) tiene
τ = 165 s y lleva de 100 a 5 V en **494 s**; no sustituye a la descarga activa, sólo la respalda.

RD: 33 J en 650 ms, 50,3 W medios (25 % de 200 W) y 302 W pico (1,5× de 200 W). La familia RXLG
declara sobrecarga de **10× la potencia nominal durante 5 s** (2 kW·5 s = 10 kJ), muy por encima de
los 33 J del evento; el proveedor exacto de C47278851 está por confirmar (§11).

### 5.4 Apertura de Q1 con 30 A (peor caso de aborto)

Panel 30 A/40 V, banco a 4,5 V (se estaba cargando), R_G_OFF 110 Ω, Ciss 10,47 nF (datasheet). Se
mide el pico de Vds de Q1A y de `PANEL+`, con TVS SMCJ110A en la entrada salvo O7.

| Caso | Snubber | L cable | I antes | **Vds Q1A máx** | Vpanel máx | E inductiva |
|---|---|---|---:|---:|---:|---:|
| O1 | ninguno | 1 µH | 31,1 A | **124,6 V** | 130,4 V | 0,48 mJ |
| **O2** | **10 Ω+10 nF en Q1A (PANEL+↔SRC)** | 1 µH | 31,1 A | **108,0 V** | 113,9 V | 0,48 mJ |
| O3 | 10 Ω+10 nF de SRC a PGND (posición de la simulación histórica; allí 1 µF) | 1 µH | 31,1 A | **124,6 V** | 130,4 V | 0,48 mJ |
| O4 | 10 Ω+10 nF en el par (PANEL+↔BANCO+) | 1 µH | 31,1 A | 107,9 V | 113,7 V | 0,48 mJ |
| O5 | 10 Ω+10 nF en Q1A | 5 µH | 31,6 A | 135,2 V | 141,0 V | 2,50 mJ |
| O6 | ninguno | 5 µH | 31,6 A | **153,8 V** | 159,5 V | 2,50 mJ |
| O7 | 10 Ω+10 nF en Q1A, **sin TVS** | 1 µH | 31,8 A | **154,9 V** | 160,8 V | 0,51 mJ |

Lectura:

1. **El snubber de la simulación histórica (SRC→PGND) no sirve:** da el mismo pico que no tener
   snubber (124,6 V). Debe ir **en paralelo con el interruptor**: O2 (PANEL+↔SRC, 108,0 V) u O4
   (PANEL+↔BANCO+, 107,9 V), −13 %.
2. **La TVS es la que clampa.** Sin TVS, aun con snubber, el pico llega a 155 V (O7). La TVS de
   entrada es obligatoria y su energía (0,5–2,5 mJ) está muy por debajo de su capacidad (SMCJ110A,
   1500 W pico).
3. Con cable de 5 µH y sin snubber el IRFP4568 de 150 V **entra en avalancha** (153,8 V). Con
   snubber baja a 135,2 V y queda dentro. El IRFP4668 de 200 V cubre los dos casos.
4. La energía inductiva (0,48 mJ a 1 µH, 2,5 mJ a 5 µH) es <0,4 % de la EAS del IRFP4568
   (763 mJ, p.1) y del IRFP4668 (760 mJ): el riesgo es de **tensión**, no de energía.
5. dV/dt del nodo `SRC_COM` (referencia del driver de Q1): **50–62 kV/µs** medidos. El CA-IS3211
   declara CMTI ≥150 kV/µs (v1.09 §1): 2,4× de margen. El B1212S sólo ve tensión continua
   (≤100 V) más el transitorio, dentro de sus 1500 VDC.

### 5.5 Bloqueo en apagado y polaridad inversa

Ver §2.2 (tabla R1/R2/R3): el par bloquea en ambos sentidos (≤50 µA con la fuga equivalente de
IDSS), pero **un solo FET soporta la diferencia completa**. En R2 (panel −100 V + banco +100 V) ese
FET ve **199,4 V**.

---

## 6. Contraste con datasheets

| Dato | Valor | Fuente (sección/página) | Uso en esta investigación |
|---|---|---|---|
| IRFP4568 VDSS / ID / VGS | 150 V / 171 A / ±30 V | Infineon Rev. 2.1 (2024-11-25), p.1 Absolute Maximum Ratings | Margen 1,5× a 100 V; **199,4 V en R2 = 1,33× el rating** |
| IRFP4568 Rds_on | 4,8 mΩ tip / **5,9 mΩ máx** @ VGS 10 V, ID 103 A | Rev. 2.1, p.2 Static | Caída 0,354 V del par a 30 A |
| IRFP4568 IDSS | **20 µA máx @150 V, 25 °C; 250 µA @125 °C** | Rev. 2.1, p.2 Static | Fuga en apagado; τ de autodescarga >1300 s |
| IRFP4568 Ciss / Coss / Crss | **10,47 nF** / 977 pF / 203 pF @50 V | Rev. 2.1, p.2 Dynamic | τ_off = 110 Ω·10,47 nF = **1,15 µs** |
| IRFP4568 EAS / RthJC | 763 mJ / 0,29 °C/W | Rev. 2.1, p.1-2 | 2,5 mJ de avalancha = 0,3 % de EAS |
| IRFP4668 VDSS / Rds_on / EAS | 200 V / **9,7 mΩ máx** / 760 mJ | Infineon Rev. 2.2 (2024-10-30), p.1-2 | V7-B: 2× de margen normal, 199,4 V en R2 (0 % de margen) |
| IRFP4668 Ciss | 10,72 nF | Rev. 2.2, p.2 Dynamic | τ_off = 1,18 µs; R_G_OFF a revisar |
| IRFP250N VDSS / ID / VGS | 200 V / 30 A / **±20 V** | Infineon Rev. 2.1 (2024-10-08), p.1 | Q2 bloquea 100 V → 2×; Vgs máx 20 V |
| IRFP250N Rds_on / IDSS | **0,075 Ω máx** @18 A / 25 µA @200 V | Rev. 2.1, p.2 | 0,68 W a 3 A; τ de descarga |
| IRFP250N EAS / RthJC | 315 mJ / 0,7 °C/W | Rev. 2.1, p.1-2 | SOA de Q2 en el peor caso |
| CA-IS3211 VCC / UVLO | 10–30 V (versión 8 V); UVLO subida 7,3/8,1/8,9 V, bajada 6,7/7,4/8,2 V | Chipanalog v1.09, tabla UVLO | 12 V queda 3,9 V sobre el UVLO típico |
| CA-IS3211 salida / CMTI / aislamiento | 5 A source / 6 A sink; ≥150 kV/µs; 5,7 kVrms | v1.09 §1 Features | 62 kV/µs medidos = 2,4× de margen |
| CA-IS3211 entrada LED | IF(ON) 7–16 mA | v1.09, tabla eléctrica | 3,3 V/220 Ω = 8,6 mA (centrado) |
| CA-IS3211 UVLO → salida baja | salida baja por defecto con VCC en UVLO | v1.09 §9.7 | Apagado seguro sin alimentación |
| B1212S-1WR3 | 1 W, 12 V/83 mA, **1500 VDC**, protección de corto | DEXU B_S-1WR3, p.1 | Carga muy por debajo de 83 mA (driver + Qg a baja frecuencia) |
| IRFP9240 (P-ch 200 V) | −11 A, **0,50 Ω máx** @−7,2 A, VGS ±20 V | Vishay, p.1 | No sirve para 30 A (T7) |
| HF105F / HF49FD | 28 VDC/20 A / 100 VDC sólo 0,3 A | D-0009; NOTA_CONMUTACION §5 | No sirven para 100 VDC (T6) |

**Discrepancia detectada:** `04_Simulacion/modelos/IRFP4568PBF/specs.json` declara **Ciss 5,7 nF**;
el datasheet (p.2) da **10,47 nF**. El modelo subestima el tiempo de apagado en 1,8× (0,62 µs vs
1,15 µs) y por eso POTENCIA_VERIFICACION §12.2 dice "Ciss 5,6 nF → τ ≈ 616 ns". Con el valor real,
la apertura es más lenta (bien para el pico, mal para la disipación) y el pico medido con snubber
propio baja de 123 V (documentado) a 108 V (este informe). Hay que corregir `specs.json` y la nota.

---

## 7. Veredicto

**La configuración correcta es la variante B**, con esta definición exacta:

1. **Q1a/Q1b** = 2× IRFP4568PBF (prototipo, 150 V) o 2× IRFP4668PBF (V7-B, 200 V), **back-to-back
   con surtidores comunes**, drenadores a `PANEL+` y `BANCO+`, en serie entre el panel y el banco.
2. **`BANCO−` atado permanentemente a `PGND`** (punto de estrella en el lado bajo del shunt de 2 mΩ).
3. **Q2** = IRFP250NPBF con **RD 33 Ω/200 W en derivación directa sobre el banco** (`BANCO+`→RD→Q2→
   `PGND`).
4. **2× CA-IS3211VBJ** (uno referenciado a `SRC_COM` para Q1, uno a `PGND` para Q2) y **2×
   B1212S-1WR3**.
5. **R_G_ON 10 Ω, R_G_OFF 110 Ω, pull-down 10 kΩ, UVLO 8 V**; snubber **10 Ω + 10 nF en paralelo con
   Q1A** (`PANEL+`↔`SRC_COM`); TVS SMCJ110A en la entrada y en el banco.

**Por qué es la ideal y no sólo la menos mala:**

- Es la única que cumple R1–R7 simultáneamente (§5.1): descarga 0,72 V en 652 ms, panel aislado con
  0,1 µA, `BANCO−` nunca flota, Vbanco medible, y la rama de descarga no toca el panel ni el shunt.
- No cuesta más que la original: **3 FET + 2 drivers + 2 B1212S = 8,9 USD**, el mismo conjunto que
  D-009 ya aprobó en costo.
- Las alternativas que "arreglan" la descarga (T4, T5) necesitan más partes o violan R2/R7; las que
  no (T1, T3) fallan la descarga o la curva; el relé y el P-channel están descartados por física y
  precio.
- El único punto donde la variante B no es "ideal" es el **reparto de Vds**: no existe (un FET toma
  todo). Eso no se arregla con topología sino con la tensión del FET y con el enclavamiento de
  secuencia (§2.2).

---

## 8. Qué cambia respecto de lo que hoy dice D-009

D-009 ya describe la variante B, así que **la topología no cambia**. Cambian cinco cosas de detalle:

| # | Hallazgo | Acción propuesta |
|---|---|---|
| C1 | El snubber **no está en el esquemático**: `gen_power.py` no instancia R_SN/C_SN, aunque el BOM sí los tiene (líneas 24-25) y la simulación histórica los pone de `SRC` a `PGND` | Añadir R_SN 10 Ω + C_SN 10 nF **entre `PANEL+` y `SRC_COM`** (en paralelo con Q1A). Sin snubber el pico sube 16 V; con el snubber en `SRC`→`PGND` no mejora nada |
| C2 | `D_G1` (BAT54WS) está **en paralelo** con `R_G_ON1` 10 Ω (ambos de `U6A_VOUT` a `GATE_Q1`), así que enciende por el diodo y la R de 10 Ω no limita nada | Poner el BAT54 **en serie** con la 10 Ω (ánodo en `U6A_VOUT`), o eliminar la 10 Ω y declarar el encendido rápido. No es peligroso, pero el documento dice algo que el circuito no hace |
| C3 | Un solo FET bloquea toda la diferencia; con panel invertido + banco cargado son **200 V en un FET** | (a) Enclavamiento duro "Vbanco < 5 V para conectar panel" (ya está en la secuencia, falta hacerlo hardware/FSM), **o** (b) Q1 de 250–300 V para la V7-B. Con 200 V el margen en R2 es 0 % |
| C4 | `specs.json` del IRFP4568 declara Ciss 5,7 nF; el datasheet da 10,47 nF | Corregir el modelo y la nota: τ_off = 1,15 µs, no 616 ns. Recalcular la disipación de apagado (E ≈ ½·V·I·t ≈ 1,7 mJ por evento a 100 V/30 A) |
| C5 | P2 dice que Q1A y Q1B "bloquean" cada uno su lado | Corregir la redacción: el par bloquea la diferencia completa y **un** FET la soporta; el otro queda puenteado por su diodo de cuerpo |

---

## 9. Cambios propuestos en esquemático y BOM (no aplicados)

1. **Snubber:** añadir `R_SN` (10 Ω 2 W 2512) y `C_SN` (10 nF 630 V film) de `PANEL+` a `SRC_COM`
   (o de `PANEL+` a `BANCO+`; ambas dan 108 V). Ya están en el BOM; falta el símbolo y la red.
   Costo 0.
2. **Red de compuerta de Q1:** mover `D_G1` a serie con `R_G_ON1`, o quitar `R_G_ON1`. Costo 0.
3. **Q1 de la V7-B:** evaluar un FET de **250 V** clase TO-247 (p. ej. IXTH/IRFP de 250 V) si se
   quiere soportar panel invertido con banco cargado sin depender del enclavamiento. +1–3 USD.
   Si se mantiene el IRFP4668, el enclavamiento es obligatorio y hay que declararlo en REQUISITOS.
4. **Zener de compuerta:** 18 V/500 mW de gate a source en Q1 y Q2 (protección si el driver falla).
   +0,05 USD. Opcional.
5. **Documentación:** D-009 (errata 3), POTENCIA_V7 §5.1/§5.3, POTENCIA_VERIFICACION §12.2,
   `specs.json` del IRFP4568. Sin cambios en el PCB salvo el snubber y el diodo de compuerta.

No se toca el PCB, los Gerbers, el esquemático ni los documentos oficiales en este trabajo.

---

## 10. Riesgos

| Riesgo | Magnitud | Mitigación |
|---|---|---|
| Panel invertido con banco cargado | 199,4 V en un FET (R2) | Enclavamiento Vbanco<5 V, o Q1 ≥250 V |
| Snubber ausente/mal puesto | +16 V de Vds (124,6 vs 108,0 V); 153,8 V con 5 µH | Snubber en Q1A + TVS de entrada |
| TVS ausente o subdimensionada | 154,9 V con snubber y sin TVS | Mantener SMCJ110A en entrada y banco |
| `BANCO−` flotante por error de layout | Vbanco inválido, 99 V en un borne | Revisar el netlist: `BANCO−` al punto de estrella del shunt |
| Ciss del modelo equivocada | τ_off 1,8× menor | Corregir `specs.json`; re-simular la apertura |
| RD en el lazo equivocado (T3) | Voc truncado 6,3 %, carga +15 % | La topología B ya lo evita; no "optimizar" RD a `PGND` |
| Disipación de Q1 en apagado lento | E ≈ 1,7 mJ/evento, Tj acotada | 1 evento por barrido; verificar en ensayo |
| Fuga del par en caliente | ≤250 µA/FET a 125 °C (IDSS) | Autodescarga τ >1300 s; no afecta el <1 s |
| RD 33 Ω/200 W: proveedor sin confirmar | 302 W pico, 33 J | Confirmar curva de sobrecarga del C47278851 |

---

## 11. Qué falta validar en ensayo

1. **Apertura real de Q1 a 30 A** con el snubber en `PANEL+`↔`SRC_COM`: Vds pico y ringing
   (osciloscopio diferencial, 100×). Criterio: Vds < 135 V en prototipo (150 V) y < 170 V en V7-B.
2. **Panel invertido + banco cargado** (R2): verificar que el enclavamiento impide el caso, o medir
   la avalancha si se decide no enclavar.
3. **Descarga a 85 V y 100 V** con C +20 %: confirmar 780–830 ms y que Q2 no supera 120 °C.
4. **Temperatura de RD** en el peor caso (3 descargas seguidas): 50 W medios, 33 J por evento.
5. **Vbanco leído vs real** en los tres estados (banco lleno, descargando, vacío): calibrar el
   divisor 998 k/18,2 k contra un patrón.
6. **dV/dt real del nodo `SRC_COM`** y comportamiento del CA-IS3211/B1212S con el common-mode
   (medir la fuente de 12 V aislada durante la apertura).
7. **Fuga del par en caliente** (IDSS a 125 °C): medir la autodescarga del banco a 100 V durante
   10 min.
8. **Sobrecarga del RXLG-200W-33R-J**: confirmar la curva 10×/5 s del proveedor real de C47278851.

---

## 12. Evidencia

- Netlists: `04_Simulacion/potencia_v7/d009_investigacion/netlists/` (T1–T5, apertura O1–O7,
  reversa R1–R3).
- Resultados crudos: `.../resultados/topo_*.csv`, `apertura_*.csv`, `reversa_*.csv`.
- Resúmenes: `resumen_topologias.json`, `resumen_curvas.json`, `resumen_apertura.json`,
  `TABLA_TOPOLOGIAS.csv`, `TABLA_APERTURA.csv`, `TABLA_CURVA.csv`.
- Reproducir: `python3 gen_netlists.py && python3 run_sims.py && python3 analiza_curvas.py &&
  python3 gen_apertura.py && python3 run_apertura.py && python3 gen_reversa.py` (ngspice-47).
- Referencias del proyecto: `00_Gestion/DECISIONES.md` D-009/D-013/D-016/D-024/D-025;
  `07_Diseno_V7/NOTA_CONMUTACION_MOSFET.md`; `POTENCIA_V7.md` §5; `POTENCIA_VERIFICACION.md` §4-6,
  §12.2; `ARQUITECTURA_BLOQUES_V7.md` P2/P4/P5; `03_Hardware/V7/tools/gen_power.py`;
  `04_Simulacion/modelos/IRFP4568PBF/specs.json`.
- Datasheets: Infineon IRFP4568 Rev. 2.1, IRFP4668 Rev. 2.2, IRFP250N Rev. 2.1; Chipanalog
  CA-IS3211 v1.09; DEXU B1212S-1WR3 (D-0021); Vishay IRFP9240.
