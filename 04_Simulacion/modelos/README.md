# Modelos de simulación

Modelos reutilizables y validados para ngspice/LTspice. Cada modelo tiene su fuente de verdad y
su prueba; nada se usa en un informe sin haber pasado la validación.

## Panel fotovoltaico

| Archivo | Qué hace |
|---|---|
| `panel_fv.lib` | Subckt `PanelSolar`: un diodo con G, T, Rs, Rsh, Csh y Eg. También `PanelSolarBlock` (diodo de bloqueo) y `PanelSolarBypass` (3 substrings con bypass). |
| `panel_params.py` | Calibra Rs, Rsh, n y Eg desde Voc/Isc/Vmp/Imp del datasheet y valida contra ngspice. |
| `validar_panel_gt.py` | Barre G×T y comprueba las tendencias físicas (Isc ∝ G, β, γ). |

```bash
# Calibrar y validar un panel
python3 panel_params.py --voc 45 --isc 8.8 --vmp 37 --imp 8.38 --ns 72 --validar

# Matriz de irradiancia y temperatura
python3 validar_panel_gt.py --voc 45 --isc 8.8 --vmp 37 --imp 8.38 --ns 72
```

Resultados verificados (2026-11-09):

| Panel | Modelo STC | Error Vmp | Error Imp | β(Voc) | γ(Pmax) |
|---|---|---|---|---|---|
| 45 V / 8,8 A / 72 celdas | 307,0 W | −0,76 % | −0,23 % | −0,31 %/°C | −0,41 %/°C |
| RESUN 150 W (22,68 V / 8,82 A / 36) | 148,7 W | −0,80 % | −0,08 % | — | — |

**Límite:** válido para `0 ≤ V ≤ Voc`. Por encima de Voc el diodo de SPICE no modela la ruptura
inversa y la corriente no es física. El trazador nunca opera ahí.

**Por qué no se usa el `.model` con `{T}`:** ngspice y LTspice evalúan los parámetros del subckt
en el `.model` de forma distinta. La versión con fuente `B` es portable y pasa la validación G/T.

## Modelos de chips

`modelo_spice.py` construye un modelo behavioral desde el datasheet de una pieza confirmada:

```bash
python3 modelo_spice.py new --specs _specs/AMC3301.json
python3 modelo_spice.py validate --mpn AMC3301
python3 modelo_spice.py list
```

| MPN | Familia | Confianza | Validación |
|---|---|---|---|
| AMC3301 | amplificador aislado | B | Ganancia 8,2 → PASS +0,0 % |
| IRF630N | MOSFET 200 V | B | Rds_on 0,30 Ω → PASS +1,0 % |

Familias soportadas: `mosfet`, `amplificador`, `regulador`, `sensor_corriente`, `diodo`.
Los relés quedan fuera a propósito: el arco DC no está en SPICE y un modelo resistivo engaña.

## Reglas

1. **La fuente de verdad es `specs.json`**, no el `.lib`. Si cambia una spec, se regenera.
2. **Cada modelo tiene su FICHA.md** con supuestos, límites y nivel de confianza (A/B/C).
3. **Un modelo C no se usa para afirmar exactitud** en un informe.
4. **El 3D no da eléctrico.** Del STEP salen dimensiones y pines; del datasheet salen ganancia,
   Rds_on, capacitancias y demás.
5. **Nada se valida "a ojo":** el validador imprime PASS/FAIL con el error numérico.

## Pendientes

- Modelo de la cadena AMC3301 + ADS131M04 completa (amplificador + cuantizador 24 bits).
- Modelo del banco conmutado con relé/MOSFET y snubber (para el transitorio de conmutación).
- Modelo del DC-DC aislado B1212S con rizado.
