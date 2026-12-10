# Arquitectura funcional por bloques — Trazador I-V V7

**Versión:** 1.2 (2026-12-09) · **Estado:** arquitectura física cerrada (D-018, una sola PCB P+S+C+X); bloques S/C/X en revisión; P1–P7 con estado final del bloque de potencia
**Base:** `REQUISITOS_V7.md` v1.2/v1.3, `00_Gestion/DECISIONES.md` (D-003, D-006, D-009, D-010), `01_Documentacion/02-DESARROLLO-TEORIA-FIRMWARE.md`

## 1. Propósito

Fijar una taxonomía de cuatro bloques funcionales para auditar el instrumento completo sin
entrar en el detalle de componentes. Cada bloque se define por lo que **debe garantizar** y por
lo que **debe impedir**, no por los chips que lo implementan.

Alcance del V7: panel individual, 0–100 V / 0–30 A, barrido capacitivo de 6,6 mF. Fuera de
alcance: string de 1500 V (V8), medida en línea sin desconexión, monitoreo continuo y
certificación formal de laboratorio.

## 1.1 Arquitectura física vigente (D-018)

El instrumento se fabrica como **una sola PCB** que integra los cuatro bloques P+S+C+X. "Placa
completa" significa ese PCB único, no un conjunto de dos placas. `Mod_MED_V7` y la hoja de
potencia `03_Hardware/V7/kicad/Trazador_V7.kicad_sch` se conservan como **intentos/insumos** de
diseño: aportan topología, cálculos y piezas confirmadas, pero no son el baseline ni se rutean
como placas definitivas. La ubicación física del shunt, la protección de entrada y los puntos de
unión de tierras se resuelven en el rediseño único. El techo de 100 USD de D-012 aplica a este
PCB.

## 2. Criterio de división

| Bloque | Pregunta que responde | Naturaleza |
|---|---|---|
| **P — Potencia** | ¿Cómo se ejecuta el barrido y cómo se contiene la energía? | Energía |
| **S — Instrumentación y sensórica** | ¿Cómo se convierte la magnitud física en un dato válido? | Señal |
| **C — Control** | ¿Quién decide, en qué orden y con qué verificación? | Lógica |
| **X — Periféricos** | ¿Cómo se opera, se guarda, se comunica y se alimenta el instrumento? | Soporte |

La mecánica, el aislamiento físico y la seguridad normativa no forman un quinto bloque: son una
**envolvente transversal** que impone restricciones a los cuatro.

## 3. Bloques

### P — Potencia

**Función:** conectar el panel al banco de forma controlada, ejecutar la carga que barre la
curva y vaciar la energía almacenada en toda condición de operación, aborto o apagado.

**Contiene (funcionalmente):** entrada y protección del panel, corte bidireccional, banco
capacitivo, rama de descarga con interruptor propio, TVS de techo, drivers de compuerta y su
alimentación aislada de 12 V.

**Comportamiento esperado:**

- En reposo: corte abierto, banco descargado, bleed permanente activo, testigo de banco cargado
  apagado.
- En barrido: cierra el corte y deja que el banco cargue desde 0 V; la tensión del panel sube
  hasta Voc en 8–125 ms según el panel (16 ms para 22,7 V/8,8 A; 125 ms para 5 A/100 V; hasta
  151 ms con C +20 %).
- Al cerrar: abre el corte con corriente, sin arco y sin dejar el banco flotando; luego cierra
  la rama de descarga.
- Descarga: vacía el banco a menos de 5 V y lo verifica; no se declara fin de ciclo sin esa
  verificación.
- Ante fallo de alimentación, reset o pérdida de comando: el corte queda **abierto por
  hardware** (pull-down en compuerta y UVLO en el driver), no por acción del firmware.
- La TVS es la última barrera, no la primera: el diseño debe impedir llegar a 110 V antes de
  que actúe.

**Qué debe impedir:** cerrar con el banco cargado; dejar el banco energizado al terminar;
conmutar sin verificación previa; conducir en un solo sentido por el diodo intrínseco del
interruptor; que la rama de descarga cargue al panel durante el barrido.

**Requisitos asociados:** REQ-EL-05 (tiempo de barrido), REQ-SEG-02, REQ-SEG-03, REQ-SEG-04
(parte eléctrica), REQ-SEG-05, REQ-HW-01.

#### Sub-bloques de P

| Sub-bloque | Función | Comportamiento esperado | Estado |
|---|---|---|---|
| **P1 · Entrada, protección y detección** | Recibir el panel, proteger contra polaridad inversa, sobrecorriente y sobretensión, y detectar presencia y rango antes de armar | Con panel ausente, invertido o fuera de 0–100 V no se arma. Fusible serie, protección de polaridad y TVS de entrada. La detección es previa a cualquier cierre | **Cerrado con pendientes (D-013 parcial)**: fusible KLKD030 30 A/600 VDC en prototipo y V7-B (B4), TVS SMCJ110A, opto + D_REV + OCP 33,8 A. Pendiente: segunda fuente del B1212S |
| **P2 · Corte bidireccional** | Conectar y desconectar panel y banco en cualquier instante, con corriente en ambos sentidos | Dos interruptores en serie con diodos de cuerpo enfrentados: apagados no conducen en ningún sentido. Sin comando o sin alimentación quedan abiertos. Conducen con caída baja y repetible | **Cerrado (aprobado 2026-12-10, D-009)**: variante B + errata 3 (snubber en Q1A, D_G1 en serie, Vds de un solo FET); prototipo 2× IRFP4568PBF 150 V; V7-B 2× IRFP4668PBF 200 V con enclavamiento Vbanco<5 V y ensayo de polaridad inversa |
| **P3 · Banco capacitivo y techo** | Ser el elemento que barre la curva y fijar el techo de tensión | 6,6 mF, 100 V nominales, 33 J a 100 V (23,8 J a 85 V, ensayo D-023); TVS a 110 V como última barrera. Carga de 0 V a Voc en 8–125 ms según panel (REQ-EL-05) | **Cerrado con pendiente de verificación (D-010/D-023)**: 3×2200 µF/100 V + TVS 110 V; derating 1,0× en diseño y 1,18× a 85 V; ensayo de surge a 85 V/100 V pendiente; tapa de 160 V descartada |
| **P4 · Descarga segura y bleed** | Vaciar el banco tras cada barrido, aborto o apagado | Resistencia de descarga con interruptor propio; bleed permanente; verificación de banco < 5 V antes de declarar fin. La rama de descarga no debe cargar al panel durante el barrido | **Cerrado (D-013 parcial)**: RD 33 Ω/200 W, Q2 IRFP250N, bleed 4×100 kΩ; t5 = 330–654 ms en los 8 casos |
| **P5 · Accionamiento y alimentación aislada** | Gobernar los interruptores desde el control sin romper la barrera | Un driver por referencia flotante; UVLO y pull-down que garantizan apagado si falta alimentación; 12 V aislados por canal | **Cerrado con pendiente (D-009/D-013)**: 2× CA-IS3211VBJ + 2× B1212S; R_G_OFF 110 Ω; segunda fuente del B1212S pendiente |
| **P6 · Camino de corriente, disipación y térmica** | Sostener 30 A con caída y temperatura acotadas, y rutear potencia separada de la medida | Caída total del lazo ≈ 0,56 V a 30 A (interruptores, shunt y cable); shunt de 1,8 W a Isc; uniones térmicas y cobre dimensionados; trazas de potencia fuera del lazo de medida | **Cerrado (B5)**: 0,564 V a 25 °C y 0,741 V a 125 °C aceptados; Tj Q1 88,6 °C con disipador 2 K/W; reglas de layout en POTENCIA_V7.md §9.3. La avalancha de Q1 en V7-B se decide en B5b |
| **P7 · Estado, enclavamientos y secuencia** | Saber en todo momento si el banco está cargado y bloquear cualquier cierre inseguro | Testigo de banco cargado independiente; verificación de Vbanco y de estado de la rama de descarga; bloqueo de un nuevo barrido hasta Vbanco < 5 V; fin de carga por I≈0, no por tiempo fijo | **Cerrado (D-013/D-016/D-017)**: canal Vbanco (2.º AMC1311B), comparadores 5 V/105 V/33,8 A, AND de habilitación, interlock Q2, testigo y FSM |

**Secuencia de potencia:**

1. Verificar banco < 5 V y rama de descarga abierta.
2. Cerrar el corte y adquirir los puntos del barrido.
3. Abrir el corte cuando I≈0 (Voc alcanzado).
4. Cerrar la rama de descarga y vigilar la tensión del banco.
5. Abrir la rama de descarga cuando el banco esté por debajo de 5 V; el bleed termina la descarga lenta.
6. Ante fallo: abrir el corte, cerrar la descarga, marcar error y bloquear otro barrido hasta verificar banco < 5 V.

**Errata de topología (variante B, hipótesis de trabajo sujeta a aprobación):** con el corte en el
retorno, al abrirlo el banco− queda flotante y la rama de descarga queda en paralelo con el panel,
no con el banco: la simulación deja el banco en 64,2 V a 500 ms y el chequeo de descarga nunca
pasa. La corrección mueve el corte al panel+ y deja la descarga en el banco; el banco baja a
0,21 V en 690 ms. Los componentes de Q1, drivers y B1212S no cambian; cambian el layout y la
referencia del driver del corte. **Estado 2026-12-07:** la variante B está simulada y documentada
en `POTENCIA_V7.md` §3 y `POTENCIA_VERIFICACION.md` §5, pero **no está aprobada por el
solicitante**; D-009 queda como “cerrada con pendiente de aprobación”. Además, Q2 pasa a
IRFP250N (200 V), la red de compuerta de Q1 a 10 Ω de encendido + 110 Ω de apagado + snubber, y
se añade el canal de Vbanco con un segundo AMC1311B.

### S — Instrumentación y sensórica

**Función:** medir tensión, corriente, irradiancia y temperatura con la exactitud, el
sincronismo y la trazabilidad que exige el dictamen, y entregar esos datos al control.

**Contiene (funcionalmente):** sensado de tensión en bornes del panel, sensado de corriente en
**PANEL+ (lado alto, D-036)**, sensado de irradiancia y temperatura, acondicionamiento y filtrado,
aislamiento de señal, adquisición multicanal simultánea, reloj de conversión y referencias.

**Comportamiento esperado:**

- Tensión: se mide en los **bornes del panel**, a cuatro hilos; la caída en interruptor, shunt
  y cable no entra en la curva.
- Corriente: derivación Kelvin en **PANEL+ (lado alto, D-036)**, con potencia y coeficiente
  térmico dimensionados para Isc sostenida; la descarga del banco no pasa por el shunt.
- Las cuatro señales se muestrean **en el mismo instante**. Un desfase entre V e I sobreestima
  P: en V6 el muestreo secuencial introducía ~2,3 % a 30 V, del orden del presupuesto de 3 %.
- Resolución y tasa suficientes para ≥200 puntos útiles por barrido a la tasa de trabajo de
  64 kSPS.
- Cada canal declara saturación, ruido y validez; el dato que se entrega al control lleva flags,
  no solo el valor.
- La calibración de dos puntos y el error residual forman parte del bloque, no del software de
  PC.

**Qué debe impedir:** medir la tensión del banco en vez de la del panel; compartir el retorno de
potencia con la referencia de medida; introducir desfase entre canales; entregar una curva sin
G o T; exceder el rango de entrada sin declararlo.

**Requisitos asociados:** REQ-EL-01 a REQ-EL-04, REQ-EL-06, REQ-MET-01, REQ-MET-04,
REQ-SEG-01, REQ-HW-02.

### C — Control

**Función:** orquestar el ensayo, verificar cada transición, calcular los parámetros básicos,
declarar la validez de la curva y llevar el instrumento a estado seguro ante cualquier anomalía.

**Contiene (funcionalmente):** unidad de cómputo, firmware, máquina de estados, watchdog,
supervisión de sensores y de banco, temporización del barrido, cálculo de Isc/Voc/MPP/FF por
interpolación, gestión de la secuencia de conmutación y registro de eventos.

**Comportamiento esperado:**

- FSM con estados mínimos: arranque y autodiagnóstico, reposo, armado/espera de panel,
  verificación de banco descargado, barrido, cierre, descarga, proceso, resultado, error y
  mantenimiento.
- Entre estados hay **verificaciones**, no solo temporizadores: banco descargado antes de
  armar, Voc dentro de rango antes de cerrar, descarga verificada antes de declarar fin.
- A bordo solo Isc, Voc, MPP por interpolación y FF, con flags de validez (monotonía de V,
  saturación, número de puntos, G/T presentes). El ajuste de un diodo y la corrección IEC 60891
  van al PC (D-006).
- Watchdog activo y `safetyStop()` como única salida ante condición peligrosa.
- Si el control se resetea, el hardware de potencia queda en corte; el firmware no es la única
  barrera de seguridad.

**Qué debe impedir:** conmutar sin verificar estado; calcular a bordo lo que requiere el PC;
declarar válida una curva sin metadatos o sin descarga verificada; continuar tras una
saturación o una lectura imposible.

**Requisitos asociados:** REQ-FW-01 a REQ-FW-04, REQ-EL-04 (interpolación), REQ-MET-03,
REQ-HW-03 (parte de cómputo).

### X — Periféricos

**Función:** permitir que el instrumento se opere, se registre, se comunique y se alimente sin
intervenir el núcleo de medida.

**Contiene (funcionalmente):** interfaz local (pantalla, botones, avisos), almacenamiento
local, comunicación con PC y OTA, reloj de tiempo real, gestión de energía (batería, carga,
conversión a 3,3 V y rails aislados, secuencia de encendido y apagado).

**Comportamiento esperado:**

- La pantalla muestra estado, aviso de banco cargado, resultado y veredicto preliminar; el
  operario no necesita un PC para saber si el instrumento está armado o descargando.
- El almacenamiento conserva el CSV crudo por muestra, con fase, timestamp, V, I, P, G, T y
  flags, más un resumen por curva; no se corrige ni se resume antes de guardar.
- La comunicación con el PC transfiere el crudo y los metadatos; el OTA es un modo de
  mantenimiento, no una vía de operación normal.
- El RTC solo sella el tiempo; su exactitud es metadato, no magnitud de medida.
- La energía sostiene el instrumento al menos 50 barridos (P2) y la secuencia de encendido y
  apagado no deja el banco cargado ni energiza el lado de alta antes de tiempo.
- Ningún periférico puede bloquear la FSM: una tarjeta lenta o ausente se reporta, no detiene el
  barrido en curso.

**Qué debe impedir:** perder el dato crudo por una falla de almacenamiento; arrancar el
instrumento con un rail fuera de rango; apagar sin descargar; que un periférico introduzca
ruido o corrientes de retorno en la medida.

**Requisitos asociados:** REQ-HW-04, REQ-HW-05, REQ-HW-06, REQ-FW-04, REQ-MET-01 (registro),
REQ-SW-01 y REQ-SW-02 (interfaz con el PC).

### Envolvente transversal — mecánica, aislamiento y seguridad

No es un bloque funcional, pero condiciona a los cuatro: conectores MC4, envolvente IP65/67,
distancias y ranuras de aislamiento, ausencia de partes activas accesibles, procedimiento de
trabajo con tensión (Res. 5018/2019), trabajo en alturas (Res. 4272/2021) y EPP dieléctrico.
Requisitos: REQ-SEG-04, REQ-SEG-06, REQ-SEG-07, REQ-COST-01.

## 4. Interfaces entre bloques

| Frontera | Qué cruza | Requisito de la interfaz |
|---|---|---|
| P → S | Tensión en bornes del panel; corriente en **PANEL+ (lado alto, D-036)**; referencia de alta | Cuatro hilos, sin caída de potencia en la medida, referencia correcta |
| C → P | Comandos de corte y de descarga, aislados | Sin comando = abierto; UVLO y pull-down; estado seguro por hardware |
| P → C | Testigo de banco cargado; estado de la rama de descarga | Legible sin ambigüedad y verificable por el firmware |
| S → C | Datos de adquisición, reloj, señal de dato listo | Simultaneidad V/I, sin pérdida de muestras, flags por canal |
| X ↔ C | Pantalla, botones, almacenamiento, USB, RTC | No bloqueante; errores reportados, no propagados como fallo de medida |
| X → todos | Rails de 12 V, 3,3 V y aislados | Secuencia de encendido/apagado y dominios de referencia definidos |

## 5. Secuencia de medida y responsabilidad por bloque

| Fase | P — Potencia | S — Instrumentación | C — Control | X — Periféricos |
|---|---|---|---|---|
| Reposo | Corte abierto, banco descargado | Vigila tensión de panel | Espera | Muestra estado |
| Autodiagnóstico | Verifica descarga | Verifica sensores y referencias | Corre la FSM | Comprueba SD, RTC y pantalla |
| Armado | Corte abierto | Mide Voc, G y T | Decide si arma | Muestra "listo" o causa de aborto |
| Barrido | Cierra el corte | Muestrea V e I simultáneas | Temporiza y valida | Guarda el buffer |
| Cierre | Abre el corte | Deja de muestrear | Ordena la secuencia | — |
| Descarga | Cierra la rama de descarga | Vigila tensión de banco | Verifica < 5 V | Avisa "descargando" |
| Proceso | — | — | Calcula Isc, Voc, MPP y FF; flags | — |
| Salida | — | — | Prepara el registro | Pantalla, SD y transferencia |

## 6. Mapa con los sub-bloques de la revisión anterior

| Sub-bloque previo | Bloque nuevo |
|---|---|
| B1 Entrada y protección | P |
| B2 Corte bidireccional | P |
| B3 Banco capacitivo | P |
| B4 Descarga segura | P |
| B5 Sensado de tensión | S |
| B6 Sensado de corriente | S |
| B7 Sensado ambiental | S |
| B8 Aislamiento y adquisición | S |
| B9 Control y FSM | C |
| B10 Interfaz local | X |
| B11 Registro y comunicación | X |
| B12 Alimentación | X |
| B13 Mecánica y seguridad | Envolvente |

## 7. Orden de revisión propuesto

1. **P** — energía, secuencia y estado seguro.
2. **S** — exactitud, simultaneidad y trazabilidad.
3. **C** — verificación de transiciones y validez del dato.
4. **X** — operación, registro y autonomía.
5. **Envolvente** — seguridad, mecánica y costo.

La revisión de un bloque no se cierra con que "exista", sino con que su comportamiento
esperado sea verificable y su interfaz con los otros tres esté definida.
