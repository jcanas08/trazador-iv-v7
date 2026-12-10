# Triaje ERC final P1e — insumos de potencia y medida

**Fecha:** 2026-12-10 · **Rama:** `p1e-cierre` · **Alcance:** no existe esquemático único
P+S+C+X (P1b no ejecutado); este triaje cubre los dos insumos congelados.

## 1. Hoja de potencia `03_Hardware/V7/kicad/Trazador_V7.kicad_sch`

- `kicad-cli sch erc`: **0 errores, 8 advertencias** (`00_Gestion/qa_visual/p1e/ERC_P1E.rpt`).
- Analizador `analyze_schematic.py`: 103 componentes, 60 redes, 0 errores, 8 advertencias.
- PDF: `00_Gestion/qa_visual/p1e/Trazador_V7_POTENCIA.pdf`; renders `hoja-1.png` (150 dpi),
  `hi-1.png` (300 dpi).

| # | Advertencia | Veredicto |
|---|---|---|
| 1–3 | `footprint_link_issues` TerminalBlock_bornier-2/3_P7.62mm y `ModP_Local` ausente en batch (J_PANEL_IN, J_RD, J_PWR, PS1A, RS, PS1B, U16) | Esperado: `kicad-cli` en batch no carga `fp-lib-table` del proyecto; la GUI sí resuelve las huellas estándar. Se corrige en P1b capturando con las huellas reales (D-033). No es defecto eléctrico. |
| 4 | `ground_pin_not_ground`: pin GND1 de U3B (AMC1311B) no está en red de tierra | Esperado y **ya decidido**: GND1 es la tierra aislada del lado alto y debe ir al 0 V aislado (B0303S/HGND), no a GND. Corrección asignada a P1b (D-033). |
| 5 | `DS-002`: sin directorio `datasheets/` (103/103 partes con MPN) | Gap de verificación declarado: sin fichas locales no hay afirmación "según datasheet" más allá de las ya citadas en D-009/D-025. Sincronizar en P1b o P2. |
| 6–8 | `RS-001`: redes `U3B_VIN`, `V2_ATTN` (+1 similar) sin fuente declarada | Falsos positivos del estilo de captura por etiquetas locales (283 `label`, 0 `wire`): son nodos de sensado/atenuador alimentados por la red, no rieles sin fuente. En P1b se colocan `PWR_FLAG` donde corresponda. |

**Conclusión:** 0 errores; 8 advertencias triadas, 1 con acción en P1b (D-033), resto esperados
o falsos positivos documentados. El esquemático de potencia queda **congelado como insumo**;
no es el esquemático final de la placa única.

## 2. Proyeto de medida `Mod_MED_V7/Mod_MED_V7.kicad_sch`

- `kicad-cli sch erc`: **0 errores, 0 advertencias** (`ERC_MED_P1E.rpt`).
- Hojas con cableado real (`wire` 12–174 por hoja según `grep`); netlist jerárquico exporta
  158 partes sin errores fatales.
- Congelado en rama `dev`, commit `9f58650`; no se toca.

## 3. QA visual (visión, 2026-12-10)

- Render 150 dpi: texto ilegible; se re-exportó a 300 dpi (`hi-1.png`).
- Render 300 dpi: la herramienta reporta "sin cables visibles" y solapamientos de texto.
- Verificación contra fuente: la hoja usa **conectividad por etiquetas locales** (283 `label`,
  0 `wire`, 0 `junction`), estilo válido en KiCad; el analizador resuelve 60 redes y el ERC
  0 errores. El reporte de "sin cables" describe el estilo de captura, no un defecto.
- Acción P1b: al capturar la placa única, preferir `global_label` para interfaces entre hojas
  y `wire` + `junction` dentro de cada hoja, y colocar `PWR_FLAG` en rieles externos.
  Requisitos de legibilidad (refs/valores sin solape) entran al gate G2a de P1b.

## 4. Advertencia de anotación en exportación netlist

`kicad-cli sch export netlist` sobre la hoja de potencia emite "errores de anotación" pero las
107 instancias colocadas están anotadas (sin `?`, sin duplicados; los `Reference` simples son
definiciones de `lib_symbols`, no instancias). El exportador jerárquico de hoja suelta no
resuelve las 60 redes; causa raíz probable: hoja plana con solo `label` locales fuera de un
proyecto con raíz jerárquica. Se resuelve en P1b al integrar como `07_Power` bajo raíz con
`global_label`. No bloquea P1e.
