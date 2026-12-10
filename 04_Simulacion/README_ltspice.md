# LTspice en jcmachine — instalación y uso

**Estado: INSTALADO Y VERIFICADO** (2026-09-16) — LTspice 26.0.2.1 vía Wine 11.17.

## Qué quedó instalado

| Componente | Detalle |
|---|---|
| `ltspice` 26.0.2.1-1 | AUR (PKGBUILD en `~/Projects/AUR/ltspice/`, paquete cacheado) |
| `wine` 11.17-1 | extra (dependencia) |
| `wine-mono` 11.3.0 / `wine-gecko` 2.47.4 | preinstalados para evitar descargas en primer arranque |
| Prefijo Wine | `~/.local/share/wineprefixes/ltspice` (win64) |
| Config | `~/.config/ltspice/LTspice.ini` (CaptureAnalytics=false, ya aplicado) |
| Binarios | `/usr/share/ltspice/`, lanzador `/usr/bin/ltspice` |
| Desktop entry | `LTSpice` en el menú de aplicaciones |

## Cómo se usa

```bash
ltspice                     # GUI (abre en el workspace actual)
ltspice archivo.asc         # abrir esquemático
ltspice -b -Run netlist.cir # simulación batch headless (genera .raw y .log)
ltspice-help                # abre la ayuda HTML
```

## Pitfalls verificados (aprendidos en la instalación)

1. **Batch: un solo análisis por corrida.** Dos directivas de análisis (`.ac` + `.tran`)
   → `"More than one analysis specified."` y no genera `.raw`. Separar en netlists.
2. **Paso de integración en `.tran`.** Con `.tran 5m` (default maxstep = t/50 = 100 µs)
   una constante de tiempo τ = 100 µs se integra mal (τ_medida ≈ 57 µs, error 90%+).
   Acotar: `.tran 0 5m 0 1u` → τ = 100.0 µs exacto. **Regla: maxstep ≤ τ/10.**
3. Los directivos deben ir **antes** de `.end` (si se escribe `.end`, todo lo que sigue se ignora).
4. Para batch headless conviene `env -u WAYLAND_DISPLAY WINEDEBUG=-all` (menos ruido `fixme:`).
5. Escalada root en jcmachine: `pkexec` funciona sin prompt (usuario en `wheel`, polkitd
   autoriza). `pkexec` sanea cwd y env → usar rutas absolutas siempre.

## Formato binario de los `.raw` (para parseo con Python)

- Header ASCII en **UTF-16LE** hasta `Binary:\n`.
- AC sweep: 12 doubles/punto (96 B): `[freq, V(in)re,im, V(out)re,im, I(C1)…, I(R1)…, I(V1)…, flag]`
- Tran: 28 B/punto: `time` (double) + 5×`float32` (mismas variables, sin flag).
- Las magnitudes se obtienen con `hypot(re, im)`; la fase con `atan2(im, re)`.

## Casos de prueba (en este directorio)

- `rc_ac.cir` — filtro RC pasabajos, barrido AC 10 Hz–100 kHz.
  Verificado: fc = 1591.5 Hz (teórica 1591.5, error 0.00%), fase −44.9° @ fc, −20 dB/dec.
- `rc_tran2.cir` — carga del condensador con paso acotado.
  Verificado: τ = 0.100 ms (teórica 0.100 ms, error 0.00%).

```bash
cd 09_Simulacion_LTSpice
export WINEPREFIX="$HOME/.local/share/wineprefixes/ltspice"
env -u WAYLAND_DISPLAY WINEDEBUG=-all ltspice -b rc_ac.cir      # → rc_ac.raw + rc_ac.log
env -u WAYLAND_DISPLAY WINEDEBUG=-all ltspice -b rc_tran2.cir   # → rc_tran2.raw
```

## Esquemáticos `.asc`: convención y QA (2026-12-10)

Los siete esquemáticos del repositorio se redibujaron sobre rejilla de 16 mil y
se verificaron contra su netlist de referencia y su simulación. El procedimiento
obligatorio, con fases, comandos y catálogo de errores, está en
[`ltspice/PIPELINE_SIMULACION.md`](ltspice/PIPELINE_SIMULACION.md); las reglas
para agentes están en [`AGENTS.md`](../AGENTS.md). Antes de crear o editar un
`.asc`: guardar la referencia, comparar con `qa_asc.py`, simular y renderizar.
La skill de Atenea `ltspice-schematic-layout` contiene el mismo procedimiento y
los scripts; `ltspice/tools/check_all_asc.py` verifica los siete de una vez.

## Evidencia

- `evidencia_gui.png` — GUI renderizada en Hyprland (workspace 2, ventana 621×670).
