# Trazador de Curvas I-V

Instrumento portátil de bajo costo para medir la curva I-V de paneles fotovoltaicos mediante
**carga capacitiva**, con MCU ESP32, sensor de precisión y corrección a STC.

**Autores:** Juan Esteban Cañas Gómez, Iván Alberto Arias Galvis, Juan Camilo Velásquez Micolta
(Universidad Autónoma de Manizales, Semillero de Energías Renovables).

## Estado en una línea

V6 construido y ensayado con un panel de 150 W (evidencia débil: sin CSV crudo). **V7-A en
rediseño**: 0–100 V / 0–30 A, banco **fijo de 6,6 mF/100 V** (D-010), cadena **AMC3301 (I) +
AMC1311B (V) + ADS131M04** (D-003), MCU **ESP32-S3FH4R2** (D-004). **Arquitectura física decidida
(D-018): una sola PCB P+S+C+X**; Mod_MED_V7 y la hoja de potencia son intentos/insumos, no
baseline. **D-009 aprobada con errata 3** (2026-12-10): variante B, Q1 2× IRFP4568 en prototipo /
2× IRFP4668 200 V en V7-B, Q2 IRFP250N, enclavamiento Vbanco<5 V. La primera fabricación es un
prototipo híbrido de banco (D-020); la unidad de campo V7-B se deriva tras las verificaciones.
Objetivo <3 % en Pmax corregido a STC. El prototipo V7-A mantiene el techo de **100 USD** con
ensamble manual; la V7-B de campo va a PCBA con techo de **140–160 USD** (D-021). **No hay PCB
definitiva hasta cerrar arquitectura, BOM completo y simulaciones (D-034).**

**Avance 2026-12-10:** **P1 cerrado** (esquemático único de 275 componentes y 163 redes, ERC 0/0;
BOM de 136 líneas, 96,18 USD/placa en ensamble manual) y **P2a cerrado** (PCB de 150×230 mm
colocado, tag `v7-p2a`). **P2b bloqueado por rediseño**: netclasses, `.kicad_dru`, `pinpad`/
`netdiff` y ruteo parcial de **3763 pistas, 508 vías, 20 objetos no conectados (10 nets) y 14
violaciones DRC**. La auditoría integral detectó que **la potencia está subdimensionada** (3,0
mm/1 oz ≈5,3 A; PGND 1,0 mm ≈2,4 A para 30 A) y que el fanout de U7 (QFN-56 P0,4) y J4 (USB-C
P0,5) no cierra con 4 capas/1 oz; requiere pours de 2 oz y via-in-pad 0,45/0,2 (HDI) o revisar
la colocación. Esquemático: textos encimados en hojas 2–10. 3D: 39 huellas sin modelo. Ver
`00_Gestion/AUDITORIA_INTEGRAL_V7A_2026-12-10.md`. No se creó `v7-p2b`, no se generaron Gerbers,
no se ordenó, no se pagó, no se fabricó.

## Mapa

| Carpeta | Qué hay |
|---|---|
| `00_Gestion/` | Decisiones (ADR), roadmap, estructura, estado, sesión y handoff |
| `01_Documentacion/` | Teoría: proyecto, hardware, firmware, software, referencias |
| `02_Firmware/` | Código embebido (V6 histórico; V7 en `v7/`) |
| `03_Hardware/` | V5, V6 (esquemáticos, fabricación, KiCad vivo), V7, librerías |
| `04_Simulacion/` | LTspice (V5/V6), ngspice (barrido capacitivo V7), modelos, `potencia_v7/d009_investigacion` |
| `05_Biblioteca/` | 37 papers, 12 datasheets, 11 normas IEC/NTC (60 documentos), fichas, BibTeX |
| `06_Investigacion/` | Estado del arte sep-2026 (histórico) y nov-2026: papers, proyectos/PVTrace, sensado, normativa, JLCPCB, toolchain |
| `07_Diseno_V7/` | Requisitos v1.18, factibilidad, notas de arquitectura, BOM canónico |
| `08_Informes/` | Ensayo 150 W (jul-2026), informe V6→V7 (nov-2026) y recuento de hardware |
| `09_Convocatorias/` | RREDSI 2026 y YCAF 2026 |
| `10_Medios/` | Fotos de campo, renders, canvas |
| `11_Archivo/` | Respaldo original y mod_p archivado |
| `Mod_MED_V7/` | Repo local independiente (insumo D-018, sin remoto); cerrado nivel 3 el 2026-12-10 (ERC 0, DRC 0, BOM 110/133 con LCSC + 9 gaps); no versionado en este árbol |
| `tools/` | Utilidades propias (`ivx`, scripts); `ivx` es repo independiente |

## Documentos para empezar

1. `00_Gestion/DECISIONES.md` — qué está decidido y qué falta.
2. `00_Gestion/ESTADO_V7.md` — matriz de evidencia P1 y riesgos residuales.
3. `07_Diseno_V7/REQUISITOS_V7.md` — el pliego vigente (v1.18).
4. `01_Documentacion/02-DESARROLLO-TEORIA-FIRMWARE.md` — por qué funciona el método y cómo se
   orquesta el barrido.
5. `05_Biblioteca/INDICE.md` — todo lo que se puede citar, con su ficha.
6. `06_Investigacion/2026-11_Actualizacion_SoA/` — estado del arte, PVTrace, sensado, normativa
   colombiana, capacidades de JLCPCB y toolchain ESP32.
7. `04_Simulacion/modelos/README.md` — modelos de panel y de chips, con su validación.
8. `00_Gestion/INVESTIGACION_D009_2026-12-10.md` — veredicto de la topología de corte y descarga.
9. `00_Gestion/SESION_DECISIONES_2026-12-09.md` y `00_Gestion/HANDOFF_P1.md` — cierre P0 y
   entradas para la siguiente fase.
10. `00_Gestion/REPORTE_P2A.md`, `00_Gestion/REPORTE_P2B_REGLAS.md` y
    `00_Gestion/AUDITORIA_INTEGRAL_P2B.md` — estado de P2: colocación, reglas y auditoría
    integral; el ruteo sigue siendo el bloqueo. `00_Gestion/ESTADO_V7.md` es la matriz de
    evidencia vigente.

## Hardware vivo (no duplicado, 2,2 GB)

- `03_Hardware/V5/kicad_link` → `~/Projects/KiCad/9.0/projects/Curve_Tracer` (V05, 506 MB)
- `03_Hardware/V6/kicad_link` → `~/Projects/KiCad/9.0/projects/Curve_Tracer_VI_V6` (V6, 1,7 GB)
- `09_Convocatorias/YCAF_2026/_ocr_pages_link` → OCR de la convocatoria (PNGs pesados)

Son symlinks: no borrar los enlaces pensando que son copias.

## Reglas de trabajo

- **El hardware se edita en KiCad**, no en el hub. El hub guarda PDFs y enlaces.
- **Toda cita sale de `05_Biblioteca/BIBLIOGRAFIA.bib`**; si un documento no tiene ficha, no se
  cita. Para añadirlo: `05_Biblioteca/scripts/biblioteca.py add --pdf ...`.
- **Todo BOM pasa por** `~/.hermes/skills/jlcpcb/scripts/verificar_bom_jlc.py` antes de congelar:
  sin stock o sin LCSC no es una pieza comprable.
- **Los históricos no se reescriben**: las correcciones se anotan en
  `06_Investigacion/2026-11_Actualizacion_SoA/auditoria_interna/`.
- **Los entregables pasan el auditor orgánico** (`entregables-organicos`) antes de subirse.

## Accesos rápidos

```bash
# Verificar la biblioteca (PDFs presentes y hashes)
python3 05_Biblioteca/scripts/biblioteca.py check

# Simular el barrido capacitivo del V7 (banco fijo 6,6 mF)
python3 ~/.hermes/skills/spice/scripts/pv_sweep.py --isc 10 --voc 100 --c 6600u

# Validar la librería de panel contra el datasheet
python3 04_Simulacion/modelos/panel_params.py --voc 45 --isc 8.8 --vmp 37 --imp 8.38 --ns 72 --validar

# Generar y validar un modelo de chip desde su datasheet
python3 04_Simulacion/modelos/modelo_spice.py list
python3 04_Simulacion/modelos/modelo_spice.py validate --mpn AMC3301

# Presupuesto de incertidumbre
python3 ~/.hermes/skills/error-budget/scripts/gum_budget.py --caso trazador

# Validar el BOM contra LCSC/JLCPCB
python3 ~/.hermes/skills/jlcpcb/scripts/verificar_bom_jlc.py 07_Diseno_V7/BOM_POTENCIA_V7.csv
```

## Fuentes originales (no se borraron)

- `~/Projects/Trazador_IV/` (52 MB: mds, pdf, rar)
- `~/Documents/Obsidian/MarketDown Vault/Proyecto Trazador IV/` (131 MB: vault canónico)
- `~/Documents/Trabajo/JPCC/` (40 MB: convocatoria YCAF)
- `~/Documents/Universidad/Trazador_IV_RREDSI_2026.docx` (7,5 MB)
- `~/Projects/KiCad/9.0/projects/Curve_Tracer*` (2,2 GB, referenciados por enlace)

## Respaldo

Árbol previo a la reorganización del 2026-11-09:
`~/.hermes/cache/scratch/trazador_backup/Trazador_pre_reorg_20261109_0421.tar.gz`.
