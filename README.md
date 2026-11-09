# Trazador de Curvas I-V ⚖️

Instrumento portátil de bajo costo para medir la curva I-V de paneles fotovoltaicos mediante
**carga capacitiva**, con MCU ESP32, sensor de precisión y corrección a STC.

**Autores:** Juan Esteban Cañas Gómez, Iván Alberto Arias Galvis, Juan Camilo Velásquez Micolta
(Universidad Autónoma de Manizales, Semillero de Energías Renovables).

## Estado en una línea

V6 construido y ensayado con un panel de 150 W (evidencia débil: sin CSV crudo). **V7-A en
diseño**: 0–100 V / 0–30 A, banco conmutado 2200/4700 µF, objetivo <3 % en Pmax corregido a STC y
<100 USD/placa. Sensor y MCU aún sin cerrar.

## Mapa

| Carpeta | Qué hay |
|---|---|
| `00_Gestion/` | Decisiones (ADR), roadmap, estructura y estado del proyecto |
| `01_Documentacion/` | Teoría: proyecto, hardware, firmware, software, referencias |
| `02_Firmware/` | Código embebido (V6 histórico; V7 en `v7/`) |
| `03_Hardware/` | V5, V6 (esquemáticos, fabricación, KiCad vivo), V7, librerías |
| `04_Simulacion/` | LTspice (V5/V6), ngspice (barrido capacitivo V7), modelos, resultados |
| `05_Biblioteca/` | 37 papers, 12 datasheets, 8 normas IEC (57 documentos), fichas, BibTeX |
| `06_Investigacion/` | Estado del arte sep-2026 (histórico) y actualización nov-2026 |
| `07_Diseno_V7/` | Requisitos v1.2, factibilidad, notas de arquitectura, BOM |
| `08_Informes/` | Ensayo 150 W (jul-2026) e informe V6→V7 (nov-2026) |
| `09_Convocatorias/` | RREDSI 2026 y YCAF 2026 |
| `10_Medios/` | Fotos de campo, renders, canvas |
| `11_Archivo/` | Respaldo original |
| `tools/` | Utilidades propias (`ivx`, scripts) |

## Documentos para empezar

1. `00_Gestion/DECISIONES.md` — qué está decidido y qué falta.
2. `07_Diseno_V7/REQUISITOS_V7.md` — el pliego congelado (v1.2 + enmienda v1.3).
3. `01_Documentacion/02-DESARROLLO-TEORIA-FIRMWARE.md` — por qué funciona el método y cómo se
   orquesta el barrido.
4. `05_Biblioteca/INDICE.md` — todo lo que se puede citar, con su ficha.
5. `06_Investigacion/2026-11_Actualizacion_SoA/` — estado del arte actualizado, sensado,
   normativa y capacidades de JLCPCB.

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

# Simular el barrido capacitivo del V7
python3 ~/.hermes/skills/spice/scripts/pv_sweep.py --isc 10 --voc 100 --c 2200u 4700u 6900u

# Presupuesto de incertidumbre
python3 ~/.hermes/skills/error-budget/scripts/gum_budget.py --caso trazador

# Validar el BOM contra LCSC/JLCPCB
python3 ~/.hermes/skills/jlcpcb/scripts/verificar_bom_jlc.py 07_Diseno_V7/BOM_B_V7A_valorizado.csv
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
