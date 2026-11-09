# Estructura del proyecto Trazador I-V

**Última actualización:** 2026-11-09 (reorganización completa del hub).

## Mapa

```
~/Projects/Trazador/
├── README.md                  Índice maestro y regla de trabajo
├── 00_Gestion/                Gobernanza: decisiones, roadmap, estructura, estado
├── 01_Documentacion/          Teoría y documentación técnica (vault Obsidian)
├── 02_Firmware/               Código embebido (v6 histórico + v7 en desarrollo)
├── 03_Hardware/
│   ├── V5/                    Placa modular INA228 (superada)
│   ├── V6/                    Placa integrada ESP32-C3 + INA228 (construida)
│   │   ├── esquematicos/      PDFs del esquemático (8 hojas)
│   │   ├── fabricacion/       Layout, gerbers, CPL
│   │   └── kicad_link ->      Proyecto KiCad vivo (no duplicar)
│   ├── V7/                    Diseño nuevo (vacío hasta cerrar sensor/MCU)
│   └── librerias/             Símbolos y footprints (easyeda2kicad)
├── 04_Simulacion/
│   ├── ltspice/               Fuentes .asc/.lib/.net (V5 y V6)
│   ├── ngspice/               Testbenches propios (barrido capacitivo V7)
│   ├── modelos/               Modelos de panel, relé, SCR, amplificadores
│   └── resultados/            Salidas de simulación (analisis_v6)
├── 05_Biblioteca/             Papers, datasheets, normas, fichas, BibTeX
├── 06_Investigacion/
│   ├── 2026-09_EstadoDelArte_V7/   Investigación de septiembre (histórica)
│   └── 2026-11_Actualizacion_SoA/  Actualización de noviembre (esta sesión)
├── 07_Diseno_V7/              Requisitos, factibilidad, notas, BOM, lista confirmada
├── 08_Informes/
│   ├── 2026-07_Ensayo_150W/        Reporte y datasheet del panel
│   └── 2026-11_Informe_V6_V7/      Informe LaTeX (PDF + fuentes + anexos)
├── 09_Convocatorias/
│   ├── RREDSI_2026/                Ponencia y paper
│   └── YCAF_2026/                  Anexos A–F (espejo; canónico en ~/Documents/Trabajo/JPCC)
├── 10_Medios/                 Fotos de campo, renders, canvas
├── 11_Archivo/                Respaldo original (Trazador.rar)
└── tools/                     Herramientas propias (ivx, scripts)
```

## Reglas

1. **Una sola fuente de verdad por cosa.** El hardware vive en KiCad (`03_Hardware/*/kicad_link`);
   el hub guarda PDFs y enlaces, no copias del proyecto. La bibliografía vive en `05_Biblioteca`;
   los informes la citan, no la duplican.
2. **Lo nuevo va a la carpeta que le corresponde**, no a la raíz. Si no existe, se crea y se
   documenta aquí.
3. **Los históricos no se reescriben.** `06_Investigacion/2026-09_...`, `08_Informes/2026-07_...`
   y `09_Convocatorias/` quedan como evidencia. Las correcciones se anotan en
   `06_Investigacion/2026-11_Actualizacion_SoA/auditoria_interna/`.
4. **Nombres de archivo:** `AAAAMMDD_tema_version.ext` para artefactos; `P-000x_AutorAnio_titulo.pdf`
   para bibliografía. Sin espacios ni acentos en nombres de script.
5. **Nada se borra sin respaldo.** El árbol previo a la reorganización está en
   `~/.hermes/cache/scratch/trazador_backup/Trazador_pre_reorg_20261109_0421.tar.gz`.

## Mapa de migración (2026-11-09)

| Antes | Ahora |
|---|---|
| `01_Documentacion/` | `01_Documentacion/` (sin cambios) |
| `02_Firmware/` | `02_Firmware/` (sin cambios) |
| `03_Hardware/Curve_Tracer_V05_link` | `03_Hardware/V5/kicad_link` |
| `03_Hardware/Curve_Tracer_VI_V6_link` | `03_Hardware/V6/kicad_link` |
| `03_Hardware/Curve_Tracer_VI-schematic*.pdf` | `03_Hardware/V6/esquematicos/` |
| `03_Hardware/Layout_fabricacion/` | `03_Hardware/V6/fabricacion/` |
| `03_Hardware/Librerias_easyeda2kicad/` | `03_Hardware/librerias/easyeda2kicad/` |
| `04_Simulaciones_LTSpice/` + `09_Simulacion_LTSpice/` | `04_Simulacion/ltspice/` + `04_Simulacion/resultados/` |
| `05_Imagenes_Canvas/` | `10_Medios/` |
| `06_Panel_Probado/` | `08_Informes/2026-07_Ensayo_150W/` |
| `07_RREDSI_Ponencia/` | `09_Convocatorias/RREDSI_2026/` |
| `08_Convocatoria_YCAF_JPCC/` | `09_Convocatorias/YCAF_2026/` |
| `09_Archivo/Trazador.rar` | `11_Archivo/Trazador.rar` |
| `10_Investigacion_Literatura/` | `06_Investigacion/2026-09_EstadoDelArte_V7/` |
| `11_Disenio_V7/` | `07_Diseno_V7/` |
| `12_Informe_V6_V7/` | `08_Informes/2026-11_Informe_V6_V7/` |

Los PDFs de `2026-09_EstadoDelArte_V7/papers/` ahora son symlinks a `05_Biblioteca/papers/`; los
nombres originales se conservan para no romper las tablas de los informes de septiembre.
