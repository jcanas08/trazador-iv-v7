# Hardware V7-A

Carpeta del proyecto KiCad V7. **Vacía a propósito**: no se crea el proyecto hasta cerrar las
decisiones D-003 (sensor) y D-004 (MCU) en `00_Gestion/DECISIONES.md`.

Cuando se abra:
- `kicad/` — proyecto KiCad (`.kicad_pro`, `.kicad_sch`, `.kicad_pcb`, `.kicad_dru`).
- `esquematicos/` — PDFs exportados por hoja.
- `fabricacion/` — gerbers, CPL, BOM JLCPCB, iBOM.
- `datasheets/` — solo los del diseño; el resto vive en `05_Biblioteca/datasheets/`.

Reglas de diseño que ya están decididas: ver `07_Diseno_V7/NOTA_AISLAMIENTO.md` y
`NOTA_SENSOR.md`. El checklist DFM de JLCPCB se genera en
`06_Investigacion/2026-11_Actualizacion_SoA/jlcpcb/CHECKLIST_DFM_TRAZADOR.md`.
