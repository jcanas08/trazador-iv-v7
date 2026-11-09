# Biblioteca del Trazador I-V

Base única de documentos del proyecto: papers, datasheets y normas. Todo lo que se cite en
un informe, una ponencia o una decisión de diseño debe existir aquí con su ficha y su hash.

## Estructura

| Carpeta / archivo | Contenido |
|---|---|
| `papers/` | Artículos y preprints (PDF) con nombre `P-0001_ApellidoAnio_titulo.pdf` |
| `datasheets/` | Hojas de datos de componentes (`D-000x_...pdf`) |
| `normas/` | PDFs de normas, solo si son de acceso abierto |
| `fichas/` | Una ficha Markdown por documento: metadatos, hash, uso en el proyecto |
| `CATALOGO.csv` | Catálogo maestro generado desde las fichas (no editar a mano) |
| `BIBLIOGRAFIA.bib` | BibTeX unificado generado desde las fichas |
| `INDICE.md` | Índice legible generado desde las fichas |
| `scripts/biblioteca.py` | Alta, reindexado y verificación |

## Reglas

1. **Un documento, una ficha.** Si llega un PDF repetido, el script lo detecta por SHA-256 y no
   crea una ficha nueva. Las versiones distintas de la misma obra se anotan en `otras_versiones`.
2. **Nada se cita sin ficha.** Si un paper se menciona en un informe, su ID (`P-000x`) va en la
   ficha y el BibTeX sale de `BIBLIOGRAFIA.bib`.
3. **El nombre del archivo no se inventa:** lo genera el script a partir de autor, año y título.
4. **Las normas son paywall:** se catalogan con `estado: solo-referencia` y se citan por su
   edición exacta (p. ej. `IEC 60904-1:2020`), nunca por una versión genérica.
5. **No se usa Sci-Hub.** Si un paper no es accesible, se cita con `[NO VERIFICADO]` y no se
   descarga.

## Cómo añadir un documento

```bash
cd 05_Biblioteca/scripts

# Paper con PDF (intenta DOI por Crossref y extrae metadatos)
python3 biblioteca.py add --pdf /ruta/paper.pdf --tipo paper --uso "para qué se usa"

# Solo metadatos (paper paywall, norma, etc.)
python3 biblioteca.py add-doi 10.3390/en13174320 --tipo paper --uso "..."

# Reconstruir catálogo, BibTeX e índice
python3 biblioteca.py reindex

# Verificar que todos los PDFs existen y que su hash coincide
python3 biblioteca.py check

# Listar
python3 biblioteca.py list --tipo paper
```

## Estado actual

- 19 papers (1982–2025), 10 datasheets, 8 normas IEC.
- Duplicados históricos resueltos: `P_lowcost` y `R_micromachines2024` son la versión corta de
  De Riso 2024 (`P-0004b`), y `R_energies2025` es idéntico a `M_07` (`P-0007`). Los nombres
  originales quedan como symlinks en `06_Investigacion/2026-09_EstadoDelArte_V7/papers/` para no
  romper los informes de septiembre.

## Convención de citas

- IEEE en los informes y ponencias: `[1]`, `[2]`, numeradas por orden de aparición.
- APA 7 solo si el documento lo pide expresamente.
- En el texto, la primera cita de un documento incluye su ID de biblioteca entre paréntesis
  cuando ayuda a la trazabilidad interna, p. ej. `[3] (P-0006)`.
