# Registro de experimentos — Trazador V7

Formato: un renglón por experimento cerrado. Una rama = una hipótesis; no se cambian dos variables
a la vez. Si el experimento no mejora el criterio, se descarta y se archiva con tag
`exp/<tema>-<variante>-descartado`; no se borra.

| Fecha | Tema | Rama | Hipótesis | Criterio de éxito | Resultado | Decisión | Evidencia |
|---|---|---|---|---|---|---|---|
| — | — | — | Sin experimentos abiertos al cierre de P1a | — | — | — | — |

## Notas

- Los experimentos de P1a son de arquitectura y se resuelven en el documento, no en rama: el
  contorno 150×230 se justifica con el presupuesto de área (`area_budget_p1a.csv`) y el fallback
  140×220 queda documentado en D-037.
- Los experimentos de ruteo (stackup, colocación, grosor de cobre) se abrirán en P2a/P2b como
  `exp/stackup-*`, `exp/colocacion-*`, etc.
- Cada experimento debe compararse contra el mismo gate: ERC/DRC/DFM/visión y el criterio que
  declara la hipótesis.
