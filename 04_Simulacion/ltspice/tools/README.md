# Esquemáticos LTspice — convención y control de calidad

Esta carpeta guarda las herramientas para que todo `.asc` del proyecto se pueda
abrir, simular y leer sin sorpresas. La regla es simple: **un esquemático no está
terminado hasta que su netlist exportado sea equivalente al original, la
simulación dé las mismas corrientes y el render se vea limpio.**

El procedimiento completo, con fases y catálogo de errores, está en
[`../PIPELINE_SIMULACION.md`](../PIPELINE_SIMULACION.md).

## Herramientas

| Archivo | Qué hace |
|---|---|
| `asc_lib.py` | Constructor de `.asc` sobre rejilla de 16 mil: símbolos, pines, cables ortogonales, flags, textos y lint geométrico. |
| `compare_net.py` | Compara dos netlists de LTspice salvo renombrado de nodos; R/C/L se aceptan en cualquier orientación. |
| `qa_asc.py` | Exporta el `.asc` a `.net` con Wine y, si se le da una referencia, verifica equivalencia. |
| `render_asc.py` | Renderiza el `.asc` con `ltspice-mcp` a PNG/SVG y lista hallazgos de layout/quality. |
| `check_all_asc.py` | Regresión de los siete esquemáticos contra `../reference_net/`; falla si uno no es equivalente o tiene mojibake. |
| `templates/layout_base.py` | Plantilla ejecutable para un circuito nuevo. |
| `install_git_hooks.sh` | Instala el `pre-commit` que ejecuta la regresión si se commitea un `.asc`. |

## Flujo obligatorio

1. **Guardar el netlist de referencia** antes de tocar el esquemático:
   ```bash
   python3 tools/qa_asc.py ruta/al/esquematico.asc --keep
   mv ruta/al/esquematico.net ../reference_net/<nombre>.net
   ```
   Para los circuitos existentes ya hay referencia en `../reference_net/`.
2. **Redibujar** con `asc_lib.py` (o editar a mano respetando la rejilla).
3. **Verificar equivalencia**:
   ```bash
   python3 tools/qa_asc.py ruta/al/esquematico.asc \
     --reference ../reference_net/<nombre>.net
   ```
   Debe decir `EQUIVALENT` (o solo diferencias de nombres de nodos en fuentes;
   en ese caso comparar corrientes de elementos tras simular).
4. **Simular** original y nuevo y comparar `I(R*)`, `I(L*)`, `Id(M*)`,
   `I(V*)`. Las corrientes de elementos son inmunes al renombrado de nodos.
5. **Renderizar y mirar**:
   ```bash
   tools/render_asc.py ruta/al/esquematico.asc --out /tmp/esquematico.png
   ```
   Revisar a ojo: texto fuera de símbolos y cables, etiquetas horizontales,
   cables ortogonales, bloques alineados. El checker del MCP no evalúa los
   `WINDOW`, así que el render es la prueba real.
6. Solo entonces hacer commit.

## Regresión y hook

```bash
# todos los esquemáticos contra su referencia
python3 tools/check_all_asc.py

# instalar el pre-commit (una vez por clon)
tools/install_git_hooks.sh
```

El hook solo actúa si hay un `.asc` en el índice; ejecuta `check_all_asc.py` y
bloquea el commit si un netlist dejó de ser equivalente o si aparece el mojibake
`1Âµ`. Para un circuito nuevo, añadirlo a la tabla `CASES` de
`check_all_asc.py` y guardar su referencia.

## Reglas de dibujo

- Rejilla de 16 mil; coordenadas múltiplos de 16. Los pines de `res`, `cap`,
  `ind`, `diode` y `voltage` están desplazados 16 mil respecto al origen.
- Dejar 40–64 mil entre cuerpo y texto; usar `WINDOW 0/3` explícitos.
- Etiquetas de red (`FLAG`) sobre un tramo **horizontal** corto; si van sobre un
  cable vertical LTspice las dibuja verticales.
- No poner dos `FLAG` con nombres distintos en el mismo cable: LTspice elige
  uno y el otro se pierde.
- Un `FLAG` en el punto medio de un cable puede no tomar la red; ponerlo en un
  extremo o en un stub con su propio cable.
- Conservar el **orden de elementos** del netlist original. En circuitos
  rígidos (switches ideales, capacidades pequeñas) el orden cambia la
  convergencia y hasta el tiempo de simulación.
- Conservar los **nombres de nodo** que aparecen en expresiones `B...`, `.ic`,
  `.meas` o `.tran`: p. ej. `pvin`, `pneg`, `pv`, `bp`, `src`. Se logran con
  `FLAG` en el nodo correspondiente.

## Pitfalls verificados

- **Codificación:** los `.asc` van en `cp1252`, no UTF-8. Un `µ` UTF-8 se lee
  como `Âµ` y LTspice interpreta mal el valor (un capacitor de 1 µF puede
  comportarse como un corto).
- **WINDOW rotado:** los desplazamientos de `WINDOW` son locales al símbolo y
  giran con él. Para una posición absoluta deseada hay que aplicar la rotación
  inversa al emitir (lo hace `asc_lib.py`).
- **Exportar netlist:** usar el ejecutable directo, no el wrapper:
  ```bash
  WINEPREFIX=$HOME/.local/share/wineprefixes/ltspice WINEARCH=win64 \
    wine /usr/share/ltspice/LTspice.exe -netlist "Z:$PWD/esquematico.asc"
  ```
  El wrapper `/usr/sbin/ltspice` usa `start.exe` y se desprende; el prefijo
  `Z:` es obligatorio para rutas absolutas.
- **Simular en batch:** `ltspice -b` no corre bien sobre `.asc`; exportar a
  `.net`, copiarlo a `.cir` y correr:
  ```bash
  wine /usr/share/ltspice/LTspice.exe -b -Run "Z:$PWD/esquematico.cir"
  ```
- **Símbolos:** `lib.zip` de LTspice no está extraído. Para que el render y el
  checker resuelvan símbolos:
  ```bash
  mkdir -p ~/.local/share/ltspice/lib
  unzip -o -q /usr/share/ltspice/lib.zip 'lib/sym/*' -d ~/.local/share/ltspice/lib
  ```
  y en `~/ltspice-mcp.toml`: `symbol_paths = ["/home/jc/.local/share/ltspice/lib/sym"]`.
- **Símbolos propios:** `PanelSolar.asy`, `Buck_LMR.asy`, `PC817.sub` se
  resuelven relativos al `.asc`; mantenerlos en la misma carpeta.
- **Render PNG:** el MCP necesita `cairosvg` en su venv:
  ```bash
  uv pip install --python ~/.local/share/uv/tools/ltspice-mcp/bin/python cairosvg
  ```

## Verificación rápida de las simulaciones actuales

```bash
cd 04_Simulacion/ltspice
python3 tools/check_all_asc.py
python3 tools/qa_asc.py V7_conmutacion/V7_conmutacion_B.asc \
  --reference reference_net/V7_conmutacion_B.net
tools/render_asc.py V7_conmutacion/V7_conmutacion_B.asc --out /tmp/v7.png
```

Repetir el render para `Simulation_Solar_Panels`, `Simulation_High_side`,
`Simulation_Power_Circuit_Mosfet_Complete`,
`Simulation_Power_Circuit_Relay_Complete` y
`Simulaciones_LTSpice/Simulation_Power_Circuit_Relay_Complete`.

## Estado (2026-12-10)

Los siete `.asc` del repositorio fueron redibujados y verificados:

| Esquemático | Netlist | Simulación |
|---|---|---|
| `V7_conmutacion_B.asc` | equivalente | `.meas` idénticos |
| `Solar_Panel_Simulation.asc` | equivalente | corrientes idénticas |
| `Simulation1.asc` | equivalente | corrientes idénticas |
| `Simulation_Complet_Avanced.asc` | equivalente | corrientes idénticas |
| `Relay_Simulation_Simple_Complete.asc` | equivalente | corrientes idénticas |
| `Relay_Simulation_Complete.asc` (raíz) | equivalente | corrientes idénticas |
| `Relay_Simulation_Complete.asc` (Simulaciones_LTSpice) | equivalente | corrientes idénticas |

Los originales están en `_backup_asc_2026-12-10/`.
