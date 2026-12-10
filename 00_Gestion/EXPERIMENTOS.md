# Registro de experimentos — Trazador V7

Formato: un renglón por experimento cerrado. Una rama = una hipótesis; no se cambian dos variables
a la vez. Si el experimento no mejora el criterio, se descarta y se archiva con tag
`exp/<tema>-<variante>-descartado`; no se borra.

| Fecha | Tema | Rama | Hipótesis | Criterio de éxito | Resultado | Decisión | Evidencia |
|---|---|---|---|---|---|---|---|
| 2026-12-10 | Ruteo P2b | `p2b-ruteo` | Ruteo asistido con Freerouting 2.6 sobre DSN, frente al ruteo manual bloqueado por falta de GUI | DRC 0/0 y revisión de potencia/sensado/Kelvin/RF | En curso: 0 pistas guardadas, 499 `unconnected_items` de DRC | Desviación documentada; no se congela ni se fabrica hasta el gate | `00_Gestion/AUDITORIA_INTEGRAL_P2B.md` |

## Notas

- Los experimentos de P1a son de arquitectura y se resuelven en el documento, no en rama: el
  contorno 150×230 se justifica con el presupuesto de área (`area_budget_p1a.csv`) y el fallback
  140×220 queda documentado en D-037.
- Los experimentos de ruteo (stackup, colocación, grosor de cobre) se abrirán en P2a/P2b como
  `exp/stackup-*`, `exp/colocacion-*`, etc.
- Cada experimento debe compararse contra el mismo gate: ERC/DRC/DFM/visión y el criterio que
  declara la hipótesis.
