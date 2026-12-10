# AGENTS.md — Trazador I-V V7

Reglas para cualquier agente o persona que modifique este repositorio.

## LTspice: obligatorio antes de tocar un `.asc`

Todo esquemático LTspice se rige por
[`04_Simulacion/ltspice/PIPELINE_SIMULACION.md`](04_Simulacion/ltspice/PIPELINE_SIMULACION.md).
No es una recomendación: un `.asc` no se entrega ni se commitea sin cumplir:

1. **Referencia previa.** Guardar el netlist del circuito que se quiere
   implementar en `04_Simulacion/ltspice/reference_net/` (o usar el existente).
2. **Redibujo en rejilla de 16 mil** con `04_Simulacion/ltspice/tools/asc_lib.py`
   o a mano respetando las reglas.
3. **Equivalencia de netlist**:
   `python3 04_Simulacion/ltspice/tools/qa_asc.py <asc> --reference <net>`.
4. **Simulación comparable**: mismas corrientes de elementos o mismos `.meas`.
5. **Render limpio**: `tools/render_asc.py`, revisado a ojo. Sin texto sobre
   símbolos/cables, sin cuerpos superpuestos, sin cables que atraviesen cuerpos.
6. **Regresión completa**: `tools/check_all_asc.py` debe dar `7/7` (o el total
   vigente) antes del commit. Un `.asc` nuevo se añade a `CASES` con su
   referencia; si no, la regresión falla.

El hook `tools/install_git_hooks.sh` ejecuta esa regresión si se commitea un
`.asc`. No desactivarlo.

## Reglas técnicas que no se negocian

- Los `.asc` se guardan en **cp1252**, no UTF-8. Un `µ` UTF-8 se convierte en
  `1Âµ` y LTspice interpreta mal el componente.
- Conservar el **orden de elementos** del netlist de referencia. En circuitos
  rígidos cambia la convergencia y el tiempo de simulación.
- Conservar los **nombres de nodo** usados por fuentes `B`, `.ic`, `.meas` y
  `.tran` (`pvin`, `pneg`, `pv`, `bp`, `src`, etc.) mediante `FLAG`.
- Un `FLAG` por red y en un extremo/stub horizontal; dos nombres distintos en el
  mismo cable hacen que LTspice descarte uno.
- Exportar el netlist con el ejecutable directo y prefijo `Z:`:
  `wine /usr/share/ltspice/LTspice.exe -netlist "Z:$PWD/archivo.asc"`.
  El wrapper `/usr/sbin/ltspice` usa `start.exe` y se desprende.
- Mantener `.asy`, `.lib` y `.sub` propios junto al `.asc` que los usa.
- No commitear `.raw`, `.db`, `.log` ni `.net` generados salvo que sean un
  entregable deliberado.
- Las referencias de `reference_net/` no se editan a mano: se regeneran desde el
  `.asc` solo cuando el cambio sea deliberado y la simulación esté verificada.

## Herramientas y documento canónico

- Pipeline: `04_Simulacion/ltspice/PIPELINE_SIMULACION.md`
- Referencias: `04_Simulacion/ltspice/reference_net/`
- Scripts: `04_Simulacion/ltspice/tools/`
- Plantilla: `04_Simulacion/ltspice/tools/templates/layout_base.py`
- Skill de Atenea: `ltspice-schematic-layout`

Si una herramienta falla, corregir la herramienta y dejar constancia; no
sortearla con un `.asc` sin verificar.
