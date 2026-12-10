# Simulación de conmutación V7 — carga y descarga del banco

> **Actualización 2026-12-07 (bloque de potencia):** la simulación vigente está en
> `04_Simulacion/potencia_v7/` (ngspice-47, integral exacta, 8 casos, secuencia completa,
> apertura de Q1, figuras y CSV). Este documento conserva la corrida 2026-11-09 (variante A vs B)
> como evidencia histórica. La **tabla de carga de §5 no está validada** y no se usa; la descarga
> sí coincide con la exponencial. Los artefactos de la corrida vigente se copiaron a
> `VIGENTE_2026-12-07/` para dejar la ruta de entrega completa.

**Fecha:** 2026-11-09 · **Alcance:** solo la parte de potencia y conmutación (panel, banco de
6,6 mF, Q1 back-to-back, Q2 de descarga y RD). No incluye la cadena de medida, ni los drivers
reales, ni el lazo de control.

## 1. Archivos

| Archivo | Qué es | Cómo se usa |
|---|---|---|
| `conmutacion_B_LTspice.cir` | **Variante corregida** (recomendada), netlist para LTspice | Abrir en LTspice → Run; graficar `V(bp)`, `V(pv)`, `V(pneg)`, `I(Vsense)`, `I(Vsense_sh)` |
| `conmutacion_B.cir` | La misma variante B con `.print` y `.meas` | ngspice/LTspice batch |
| `conmutacion_A.cir` | **Variante original** (Q1 en retorno, Q2/RD a PGND) | Sirve para ver el fallo; comparar con B |
| `conmutacion_B_paneles.cir` | Barrido de 6 paneles con `.step` (LTspice) | Abrir en LTspice → Run; las curvas se superponen |
| `conmutacion_B_paneles_base.cir` | Base sin `.step` para el barrido con ngspice/MCP | Se corrieron 6 casos con `Isc=5/10/15 A` y `Voc=60/100 V` |
| `V7_conmutacion_resultados.png` | Figura con A vs B, los 6 paneles y las corrientes | Ver directamente |
| `csv/` | Datos de las 7 corridas (A + 6 paneles) | `time, v(bp), v(pv), v(pneg), v(src), i(vsense), i(vsense_sh)` |

## 2. El panel

Modelo de un diodo, parametrizable:

```
Bpanel pneg pvin I={Isc-Is*(exp(V(pvin,pneg)/(N*Vt))-1)-V(pvin,pneg)/Rp}
.param Isc=10 Voc=100 N=1.3 Rs=0.2 Rp=10k
.param Vt=0.02585
.param Is={Isc/(exp(Voc/(N*Vt))-1)}
```

- `Isc` y `Voc` son los del panel; `N` es el factor de idealidad; `Rs` y `Rp` son las resistencias
  serie y paralelo. Para cambiar de panel, editar esas líneas.
- Para ver varios paneles a la vez en LTspice, usar `conmutacion_B_paneles.cir`, que hace
  `.step param Isc list 5 10 15` y `.step param Voc list 60 100`.

## 3. La conmutación

- **Q1a/Q1b:** dos IRFP4568PBF back-to-back con surtidores comunes. En la variante B van en el
  **panel+**; en la variante A, en el retorno.
- **Q2:** IRF540NPBF en la rama de descarga.
- **RD:** 10 Ω.
- **Drivers:** se modelan como fuentes de compuerta 0/12 V (`Vg1`, `Vg2`). No se modela el
  CA-IS3211 ni el B1212S; para eso hace falta el modelo de cada uno.
- **Secuencia:**
  - Variante A: Q1 de 1 a 70 ms; Q2 de 80 a 480 ms.
  - Variante B: Q1 de 1 a 150 ms; Q2 de 160 a 560 ms.
  - El pulso de 150 ms es suficiente para el panel más lento (5 A / 100 V); el de 69 ms no.

## 4. Resultado principal: la topología A no descarga el banco

Con Q1 en el retorno, al abrir Q1 el **banco− queda flotante**. Q2/RD, que va de banco+ a PGND,
queda en paralelo con el **panel**, no con el banco. El panel alimenta RD y el banco se queda
cargado:

| Magnitud (10 A / 100 V) | Variante A | Variante B |
|---|---:|---:|
| Vbanco a 69/140 ms | ~104 V | 87,3 V |
| Vbanco a 500/690 ms | **64,2 V** | **0,214 V** |
| ¿Baja de 5 V? | **No** | **Sí** |
| Corriente por RD a 100/200 ms | 10,0 A | 4,85 A |
| Panel aislado al final | No | Sí (100 V, I≈0) |

La variante A deja el banco a 64 V; el chequeo `Vbanco < 5 V` del firmware nunca pasa y el
siguiente barrido queda bloqueado. La variante B descarga el banco a 0,21 V en 690 ms y deja el
panel a su Voc, desconectado.

**Corrección propuesta (variante B):**

1. Mover **Q1a/Q1b al panel+** (entre panel+ y banco+), manteniendo el back-to-back con surtidores
   comunes.
2. Dejar **Q2/RD en el banco** (banco+ → RD → Q2 → PGND); el banco− queda en PGND.
3. El driver de Q1 flota con el surtidor común (entre panel+ y banco+); el **CA-IS3211 + B1212S**
   ya soportan ese common-mode (1,5 kV del módulo; 5,7 kVrms del driver).
4. El driver de Q2 sigue referenciado a PGND.

Los 3 MOSFET, los 2 drivers y los 2 B1212S no cambian; cambia el **layout** y la referencia del
driver de Q1. El shunt sigue en el retorno del panel (pneg a PGND).

## 5. Barrido de paneles (variante B)

> **Verificación contra la teoría (2026-11-09):** la **descarga** coincide con
> `V(t) = V0·e^(−t/τ)` con τ = (RD + Rds_on Q2)·C = 66,3 ms: el error de V a 560 ms es **0,1 %** y
> el tiempo a 5 V coincide dentro de 0,1 ms en los 6 paneles. La **carga** simulada **no** coincide
> con la integral del diodo para los paneles de baja corriente y alta tensión: a 140 ms, 5 A/100 V
> da 64,8 V frente a 99,3 V de la teoría; 10 A/100 V da 87,3 V frente a 98,1 V. Los paneles de
> 15 A coinciden dentro del 2 %. La causa es numérica del modelo `Bpanel` (`Is`/`exp`, underflow y
> timestep), no del capacitor. **No usar la tabla de carga como validada hasta corregir el modelo
> del panel; la descarga sí está validada.** Detalle en `verificacion_teoria.csv`.

Carga de 1 a 150 ms; descarga de 160 a 560 ms; RD = 10 Ω. Los valores son al final de cada fase.

| Isc | Voc | Vbanco a 140 ms | Vbanco a 690 ms | Ipanel a 30 ms | IRD a 200 ms |
|---:|---:|---:|---:|---:|---:|
| 5 A | 60 V | 49,4 V | 0,121 V | 3,44 A | 2,76 A |
| 5 A | 100 V | 64,8 V | 0,162 V | 3,99 A | 3,67 A |
| 10 A | 60 V | 58,0 V | 0,140 V | 4,77 A | 3,18 A |
| 10 A | 100 V | 87,3 V | 0,214 V | 6,38 A | 4,85 A |
| 15 A | 60 V | 59,6 V | 0,143 V | 5,02 A | 3,25 A |
| 15 A | 100 V | 95,3 V | 0,231 V | 7,68 A | 5,24 A |

**Lectura:** el panel de 5 A / 100 V no alcanza Voc en 150 ms (64,8 V); necesita ~300 ms. El de
15 A / 100 V llega al 95 % en 150 ms. El tiempo de carga debe adaptarse al panel (medir V y abrir
Q1 cuando `I≈0`), no ser fijo. La descarga por RD sí es independiente del panel: todos bajan de
5 V en 690 ms.

## 6. Limitaciones del modelo

- **MOSFET:** switches ideales con `Rds_on` (5,9 mΩ Q1, 44 mΩ Q2) y diodo de cuerpo; no incluyen
  capacidades de compuerta, `Qg`, ni el transitorio de conmutación. Para eso hay que sustituirlos
  por los modelos SPICE de Infineon (IRFP4568PBF, IRF540NPBF).
- **Panel:** un diodo con `Isc`, `Voc`, `N`, `Rs`, `Rp`; no modela irradiancia, temperatura ni
  el doble diodo. Para el barrido de topología es suficiente.
- **Drivers:** fuentes de 0/12 V; no modelan el CA-IS3211, el B1212S ni el tiempo muerto.
- **Banco:** 6,6 mF ideal; no se modela el ESR (10 mΩ), la tolerancia ±20 % ni la tensión de
  ruptura. La energía a 100 V es 33 J.
- **Sin lazo de control:** la secuencia es fija; el firmware real debe decidir el fin de carga
  por `I≈0` y el fin de descarga por `Vbanco < 5 V`.

## 7. Cómo abrirlo en LTspice

1. Copiar la carpeta a Windows o abrirla desde el Wine de jcmachine.
2. `File → Open` y elegir **`V7_conmutacion_B.asc`** (esquemático verificado 2026-11-09,
   variante B, panel 10 A/100 V por defecto).
3. `Run`; en el plot, agregar `V(bp)`, `V(pv)`, `V(pneg)`, `I(Vsense)`, `I(Vsense_sh)`.
   Nota de signo: en LTspice la corriente por las fuentes de sensado sale **negativa
   durante la carga** (`I(Vsense_sh)≈−Isc`); para verla positiva, graficar
   `-I(Vsense_sh)`. En ngspice sale con el signo opuesto (ver `csv/`).

Verificación en LTspice 26.0.2 por Wine (2026-11-09, panel 10 A/100 V, `.tran 5u 700m`):
`Vbank_140m=100,0 V`, `Vbank_690m=0,2398 V`, `Vpv_690m=100,0 V`,
`Ipanel_30m=−9,995 A`, `Ird_200m=5,446 A`. La descarga coincide con
`V0·e^(−t/τ)` (τ=66,3 ms): `100·e^(−400/66,3)=0,24 V`, retenido hasta 690 ms;
el panel queda aislado a su Voc. La carga llega a Voc por el codo abrupto del
modelo `Bpanel` idealizado (ver §5: la carga no está validada contra la integral).
4. Para el barrido: abrir `conmutacion_B_paneles.cir`; las 6 corridas se superponen.
5. Para cambiar el panel: editar `Isc`/`Voc` en la línea `.param`.

El esquemático **`V7_conmutacion_B.asc`** es la fuente gráfica de verdad (topología verificada
pin por pin contra el netlist; S1b figura como `S1b src bp g1 src` — terminales conmutados,
válido porque el switch es bilateral). Los `.cir` siguen disponibles para batch sin GUI.

> **Redibujo 2026-12-10:** el `.asc` se reorganizó en rejilla de 16 mil (fila de potencia,
> diodos de cuerpo arriba, capacidades abajo, etiquetas g1/src/g2 y panel de directivas a la
> derecha). El netlist exportado es equivalente al original y los cinco `.meas` dan los mismos
> valores (Vbank_140m = 99,99997 V; Vbank_690m = 0,23981 V; Vpv_690m = 99,99997 V;
> Ipanel_30m = −9,99539 A; Ird_200m = 5,44599 A). Original en
> `ltspice/_backup_asc_2026-12-10/`.

## 8. Pendientes que esta simulación destapó

1. **Aprobar la variante B** y actualizar D-009, el layout y la nota de conmutación.
2. **Medir Vbanco de forma independiente:** el divisor de tensión actual mide el panel, no el
   banco. El chequeo `Vbanco < 5 V` necesita un canal o un divisor propio (D-013).
3. **Tiempo de carga adaptativo:** abrir Q1 cuando `I≈0`, no con un tiempo fijo.
4. **Modelos reales de los MOSFET** y del driver para el transitorio de compuerta.
