# Handoff P2 — del cierre P1e al layout de la placa única

**Fecha:** 2026-12-10 · **Rama:** `p1e-cierre` (desde `p1a-arquitectura`; no existían rama
`p1e-cierre` ni tag `v7-p1d`: P1b/P1c/P1d no se ejecutaron) · **Tag:** `v7-p1-cerrado` ·
**Estado:** P1 cerrado de forma acotada; P2 no iniciado.

## 1. Qué entrega P1e (rutas y estado)

| Entregable | Ruta | Estado |
|---|---|---|
| ERC potencia final | `00_Gestion/qa_visual/p1e/ERC_P1E.rpt` (0 errores, 8 advertencias) | Triado |
| ERC medida final | `00_Gestion/qa_visual/p1e/ERC_MED_P1E.rpt` (0/0) | Limpio |
| Triaje + QA visual | `00_Gestion/qa_visual/p1e/REVISION_P1E.md` | Cerrado |
| PDF esquemático potencia | `00_Gestion/qa_visual/p1e/Trazador_V7_POTENCIA.pdf` + renders | Revisado con visión |
| Plan de ensayo 22 puntos | `07_Diseno_V7/PLAN_ENSAYO_V7.md` | Cerrado (plan; ejecución en P2) |
| Matriz de evidencia | `00_Gestion/ESTADO_V7.md` (§0b, REQ-MET-04, REQ-SEG-01, riesgos) | Actualizada |
| GUM cadena V7 | `PLAN_ENSAYO_V7.md` §GUM (6,02 % caracterización / 1,72 % exactitud) | Calculado con `gum_budget.py` |

Insumos congelados: hoja de potencia `03_Hardware/V7/kicad/Trazador_V7.kicad_sch` (103 comps,
60 redes); `Mod_MED_V7/` rama `dev` commit `9f58650`; arquitectura `ARQUITECTURA_P1.md`,
`MAPA_NETS_P1.md`, `MECANICA_PROVISIONAL.md`; BOM potencia 49 líneas, 47,08 USD/placa q1
re-sumado del CSV (D-029 declara 47,07 por redondeo).

## 2. Decisiones que P2 debe respetar

D-009 variante B + errata 3 (snubber en Q1A, D_G1 en serie, enclavamiento Vbanco<5 V);
D-036 shunt 2 mΩ en PANEL+ con Kelvin, un AMC3301, OCP sobre su salida; D-033 GND1 al 0 V
aislado; D-023 tapas 100 V, ensayo práctico 85 V; D-024 caída aceptada; D-025 IRFP4668 en
V7-B; D-026 fallback a caracterización; D-027 pre-compliance; D-034 no fabricar hasta cerrar
completa P1+P2; D-038 PCBA parcial; D-039 autonomía y QA visual.

## 3. Pendiente real (no es P2, es P1b/P1c/P1d sin ejecutar)

1. **P1b — esquemático único** `03_Hardware/V7/placa_unica/`: seguir `HANDOFF_P1B.md` al pie
   (copia de Mod_MED + hoja `07_Power`, `global_label`, renombrados, buck 12 V, LDO USB/OR,
   errata 3, D-033). Gate G2a: ERC 0 errores, warnings triados, PDF por hoja con visión.
2. **P1c — BOM P+S+C+X** unificado con LCSC/stock/costo/CPL (SMT/MANUAL/DNP) contra techo
   100 USD (D-021/D-038).
3. **P1d — simulaciones/DFMEA/error budget** de arquitectura completa (apertura, descarga,
   térmica, EMC de lazos) + GUM firmado.
4. Verificador BOM en vivo (timeout de red en P1e) y `datasheets/` (gap DS-002).
5. Laboratorio UAM: celda calibrada G (D-026), megóhmetro/aislamiento, LISN/antenas (E1/E2),
   multímetro 6,5 dígitos y fuente de corriente para C1/C2.

## 4. Riesgos abiertos para P2

Enclavamiento Vbanco<5 V sin diseñar (199,4 V a 0 % de margen si falla); Q1 150 V del
prototipo en avalancha con 5 µH; sin segundas fuentes calificadas (D-028); JPCC en espera de
desembolso.

## 5. Próximo paso exacto

```bash
cd ~/Projects/Trazador
git switch -c p2a-colocacion v7-p1-cerrado   # solo cuando P1b/P1c/P1d estén cerrados con tag
```

P2a requiere el esquemático único con ERC 0/0: sin P1b no hay colocación. Si el solicitante
autoriza P2 en paralelo, abrir `exp/` y registrarlo en `EXPERIMENTOS.md`; el gate no se
cierra sin P1b/P1c/P1d.
