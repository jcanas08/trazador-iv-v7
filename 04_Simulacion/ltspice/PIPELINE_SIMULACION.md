# Pipeline de simulación LTspice

Documento operativo para cualquier circuito que se vaya a simular en este
repositorio. No es una guía de estilo: es el procedimiento que garantiza que un
esquemático redibujado siga siendo **el mismo circuito** y que se vea legible.

La skill de Atenea `ltspice-schematic-layout` contiene el mismo procedimiento y
los scripts. Este documento vive en el repositorio para que cualquier persona o
agente que trabaje aquí lo aplique sin depender de la memoria de una sesión.

## Regla de oro

Un `.asc` no está terminado hasta que se cumplen las cuatro condiciones:

1. Su netlist exportado es equivalente al de referencia.
2. La simulación produce las mismas corrientes en los elementos.
3. El render se ve limpio: sin texto sobre símbolos ni cables, sin cuerpos
   superpuestos, sin cables que atraviesen componentes.
4. El original está respaldado y el cambio está documentado.

Si falla cualquiera, no se hace commit.

## Fase 0 — Inventario

```bash
find 04_Simulacion/ltspice -name '*.asc' -not -path '*_backup_*'
```

Para cada `.asc` identificar:

- símbolos personalizados (`.asy`) y librerías (`.lib`, `.sub`) que necesite;
- si el netlist usa nombres de nodo explícitos en fuentes `B`, `.ic`, `.meas`
  o `.tran`;
- si el circuito es rígido (switches ideales, capacidades pequeñas, lazos de
  conmutación). En esos casos el orden de elementos es crítico.

## Fase 1 — Capturar la referencia

Antes de tocar nada:

```bash
cp ruta/esquematico.asc ruta/esquematico.asc.bak
python3 04_Simulacion/ltspice/tools/qa_asc.py ruta/esquematico.asc --keep
mv ruta/esquematico.net 04_Simulacion/ltspice/reference_net/<nombre>.net
```

Para los circuitos ya existentes las referencias están en
`04_Simulacion/ltspice/reference_net/`. Para un circuito nuevo, la referencia
es el netlist del circuito que se quiere implementar (puede venir de un `.cir`,
de un simulador anterior o de un cálculo a mano). **Primero se define el
netlist; después se dibuja.**

## Fase 2 — Leer el netlist

Listar elementos, nodos, valores y directivas:

```bash
python3 - <<'PY'
from pathlib import Path
for line in Path('referencia.net').read_text().splitlines():
    if line and not line.startswith(('*', '.')):
        print(line)
PY
```

Buscar especialmente:

- `B...` con `V(nodo1,nodo2)`;
- `.ic V(...)`, `.meas ... V(...)`, `.tran ...`;
- fuentes `PULSE`, `SINE`, `PWL`;
- subcircuitos `X...` y sus pines;
- modelos `.model` y `.lib`.

Todo nombre de nodo usado en esas líneas debe existir como `FLAG` en el nuevo
esquemático. Los nombres automáticos `N001`, `N002` no sirven.

## Fase 3 — Diseñar el layout

Reglas que funcionaron en los siete esquemáticos del proyecto:

- Rejilla de 16 mil; todas las coordenadas múltiplos de 16.
- Una fila de potencia cerca de arriba y una de retorno cerca de abajo.
- Bloques funcionales separados: etapa de potencia, driver 1, driver 2.
- Flujo de señal izquierda→derecha o arriba→abajo.
- Para cruzar bloques, etiquetas de red (`g1`, `src`, `vreg`, `k1a`) en vez de
  cables largos.
- Directivas en una columna a la derecha o al pie; notas al pie.
- `.model` al final, lejos de los cables.
- Dejar 40–64 mil entre cuerpo y texto; usar `WINDOW` explícito.

## Fase 4 — Construir con `asc_lib.py`

`04_Simulacion/ltspice/tools/asc_lib.py` es un constructor mínimo:

```python
from asc_lib import Sch
s = Sch(extra_sym_dirs=[Path('ruta/con/simbolos')])
R = s.part('res', 'R1', 400, 200, value='10k',
           ref_at=(-40, 8, 'Right'), val_at=(-40, 36, 'Right'))
s.wire(R.pin(0), (400, 160))
s.flag((400, 160), 'vcc')
s.text(64, 40, 'Título')
s.text(64, 72, '.tran 0 5 0', directive=True)
print(s.lint())
s.emit(Path('salida.asc'))
```

Puntos que hay que respetar:

- `part.pins` devuelve las coordenadas absolutas de los pines; usarlas para
  cablear, no suponerlas.
- `res`, `cap`, `ind`, `diode` y `voltage` tienen los pines desplazados 16 mil
  respecto al origen del símbolo.
- `R90`, `R180`, `R270` y `M0`/`M180` transforman los pines; la tabla está en
  la skill.
- `WINDOW` se pasa en coordenadas absolutas deseadas; el emisor aplica la
  rotación inversa.
- `s.lint()` detecta cuerpos superpuestos, cables que entran en cuerpos, extremos
  sueltos y colisiones de texto (cajas aproximadas).

## Fase 5 — Exportar el netlist

No usar el wrapper `/usr/sbin/ltspice`: usa `start.exe` y se desprende.

```bash
WINEPREFIX="$HOME/.local/share/wineprefixes/ltspice" WINEARCH=win64 \
  wine /usr/share/ltspice/LTspice.exe -netlist "Z:$PWD/esquematico.asc"
```

El prefijo `Z:` es obligatorio para rutas absolutas. Si el `.net` no aparece,
repetir la orden y comprobar que no haya un proceso de LTspice colgado. No
confiar en un `.net` viejo: borrarlo antes o usar `qa_asc.py`, que lo respalda.

## Fase 6 — Verificar equivalencia

```bash
python3 04_Simulacion/ltspice/tools/qa_asc.py ruta/esquematico.asc \
  --reference 04_Simulacion/ltspice/reference_net/<nombre>.net
```

Debe imprimir `EQUIVALENT`. El comparador:

- ignora comentarios, `.lib`, `.backanno` y `.end`;
- compara nombres de elementos, valores y orden de pines;
- trata R, C y L como simétricos (una resistencia invertida es la misma);
- informa diferencias de nodos en fuentes (`V1`, `V2`) que a veces son solo
  nombres automáticos.

Si el comparador reporta únicamente una diferencia de nodos en una fuente,
**no redibujar a ciegas**: simular y comparar corrientes de elementos. Si las
corrientes coinciden, la topología es correcta y la diferencia es cosmética.

## Fase 7 — Simular y comparar

`ltspice -b` no corre bien sobre `.asc`. Exportar a `.net`, copiar a `.cir` y
ejecutar el `.exe` directamente:

```bash
cd carpeta
cp esquematico.net esquematico.cir
WINEPREFIX="$HOME/.local/share/wineprefixes/ltspice" WINEARCH=win64 \
  wine /usr/share/ltspice/LTspice.exe -b -Run "Z:$PWD/esquematico.cir"
```

Comparar el `.raw` original y el nuevo con `spicelib.RawRead`:

```python
from spicelib import RawRead
import numpy as np
a = RawRead('original.raw'); b = RawRead('nuevo.raw')
ta = np.array(a.get_trace('time').get_wave(0))
tb = np.array(b.get_trace('time').get_wave(0))
t = np.linspace(max(ta[0], tb[0]), min(ta[-1], tb[-1]), 20000)
for n in ['I(R1)', 'I(L1)', 'Id(M3)', 'I(V1)', 'I(C1)']:
    wa = np.interp(t, ta, a.get_trace(n).get_wave(0))
    wb = np.interp(t, tb, b.get_trace(n).get_wave(0))
    print(n, float(np.max(np.abs(np.abs(wa) - np.abs(wb)))))
```

Las corrientes de elementos son inmunes al renombrado de nodos. Diferencias de
signo por orientación de una R son aceptables; diferencias de magnitud no.
Para V7, además, comparar los `.meas` del `.log`.

## Fase 8 — Render y revisión visual

```bash
tools/render_asc.py ruta/esquematico.asc --out /tmp/esquematico.png
```

Revisar a 1.5×–2× y hacer zoom por regiones. Buscar:

- texto sobre un cuerpo, sobre un cable o sobre otro texto;
- etiquetas verticales sobre cables verticales;
- cables que entran en un cuerpo;
- cuerpos superpuestos;
- extremos de cable sueltos;
- etiquetas de red que no están en un extremo o stub;
- dos `FLAG` distintos en el mismo cable.

El checker del MCP no evalúa `WINDOW`; el render es la prueba real.

## Fase 9 — Commit

- Respaldar el original en `04_Simulacion/ltspice/_backup_asc_<fecha>/`.
- Incluir `.asc`, herramientas y una nota de verificación.
- No incluir `.raw`, `.db`, `.log` ni `.net` generados salvo que sean
  deliberadamente parte del entregable.
- Ejecutar `tools/check_all_asc.py` antes del commit.

## Implementación en el repositorio

| Pieza | Ruta | Función |
|---|---|---|
| Reglas para agentes | `AGENTS.md` | obliga a seguir este pipeline antes de tocar un `.asc` |
| Referencias | `04_Simulacion/ltspice/reference_net/` | netlist verificado de cada esquemático |
| Regresión | `tools/check_all_asc.py` | exporta y compara los siete; falla si hay diferencias o mojibake |
| Hook | `tools/install_git_hooks.sh` | instala el `pre-commit` que ejecuta la regresión |
| Plantilla | `tools/templates/layout_base.py` | punto de partida para un circuito nuevo |
| Skill | `ltspice-schematic-layout` | procedimiento y scripts para Atenea |

## Circuito nuevo: receta

1. Escribir el netlist objetivo (`.cir` o `.net`) y guardarlo como referencia.
2. Identificar bloques y etiquetas de red.
3. Copiar `tools/templates/layout_base.py` a `tools/layout_<circuito>.py`.
4. Dibujar por bloques; ejecutar `lint()` con frecuencia.
5. Exportar, comparar, simular, renderizar.
6. Añadir el caso a `reference_net/` y a `check_all_asc.py`.
7. Recién entonces commit.

## Catálogo de errores vistos

| Síntoma | Causa | Corrección |
|---|---|---|
| `No such node` en LTspice | una fuente `B` o un `.meas` referencia `pvin`, `pv`, `bp`… y el nodo quedó con nombre automático | poner `FLAG` con ese nombre exacto en el nodo |
| capacitor de 1 µF se comporta como corto | `.asc` guardado en UTF-8; `µ` son dos bytes y LTspice lee `1Âµ` | guardar en `cp1252` |
| simulación tarda minutos o no converge | orden de elementos distinto al original en un circuito rígido | ordenar las instancias al orden del netlist de referencia |
| etiqueta vertical sobre un cable | `FLAG` sobre un tramo vertical | moverla a un stub horizontal |
| etiqueta no aparece o el netlist usa otro nombre | dos `FLAG` distintos en el mismo cable, o flag en el punto medio | un solo nombre por red; flag en extremo o stub |
| optoacoplador no excita la compuerta | falta el `FLAG` de alimentación del lado del colector | conectar y etiquetar `+24`/`vreg`/`vpanel` |
| símbolo no resuelto en el render | `lib.zip` no extraído o `symbol_paths` vacío | extraer `lib/sym` y configurar `~/ltspice-mcp.toml` |
| export `verify_circuit(export)` falla | `spicelib.create_netlist` pasa ruta POSIX sin `Z:` | usar `qa_asc.py` |
| batch no genera `.raw` | `ltspice -b` sobre `.asc` o wrapper con `start.exe` | exportar a `.net`, copiar a `.cir`, ejecutar el `.exe` directo |
| render sin PNG | falta `cairosvg` en el venv del MCP | `uv pip install --python ~/.local/share/uv/tools/ltspice-mcp/bin/python cairosvg` |

## Evidencia de la revisión 2026-12-10

Los siete `.asc` del repositorio se redibujaron y verificaron:

- V7: netlist equivalente y los cinco `.meas` idénticos.
- Solar, Sim1, Advanced, Relay Simple, Relay Complete (raíz) y Relay Complete
  (Simulaciones_LTSpice): corrientes de elementos idénticas.
- Los originales están en `_backup_asc_2026-12-10/`.
