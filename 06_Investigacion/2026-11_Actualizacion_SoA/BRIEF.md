# BRIEF — Actualización del estado del arte y base técnica del Trazador I-V V7

**Proyecto:** Trazador de curvas I-V fotovoltaico, Universidad Autónoma de Manizales (Semillero de Energías Renovables).
**Autores:** Juan Esteban Cañas Gómez, Iván Alberto Arias Galvis, Juan Camilo Velásquez Micolta.
**Fecha de esta investigación:** 2026-11-09.

## Qué es el instrumento (estado real, no el ideal)

- **V6 (construido y ensayado):** carga capacitiva de 6800 µF, XIAO ESP32-C3, INA228 (20 bits, bus 85 V), OLED, microSD, aislamiento por ISO1540 + PC817 + relés G3F. Ensayo con panel RESUN 150 W (Voc 22,68 V, Isc 8,82 A): Pmax ≈ 145 W. El "validado 150 W" es un reporte del analizador, sin CSV crudo: tratarlo como evidencia débil.
- **V7-A (en diseño, requisitos congelados v1.2):** panel individual **0–100 V / 0–30 A**, banco capacitivo conmutado **2200/4700 µF (≈6900 µF) a 100 V**, barrido ≥200 puntos en ≤1 s (objetivo real 6–28 ms), error en Pmax **<3 % corregido a STC**, MPP con error de cuantización <0,5 %, metrología de irradiancia (BPW34 o piranómetro) y temperatura de backsheet (NTC), corrección IEC 60891 Proc. 1, seguridad con descarga automática, fusible, TVS, MC4, IP65/67, **costo <100 USD/placa**.
- **Decisiones aún abiertas:** sensor (INA228 directo con divisor vs AMC3301 + ADS131M04 aislado vs INA239 low-side) y MCU (ESP32-C3 vs ESP32-S3). Proveedor de fabricación y partes: **JLCPCB/LCSC**.
- **V8 (futuro):** strings de hasta 1500 V, medición en línea sin desconexión.

## Qué NO debe asumirse

- No hay proyecto KiCad V7, ni BOM cerrado, ni compras (solo 2 piezas confirmadas: TFT HS24S010B y RTC FRTC1337S).
- El V6 tiene discrepancias documentadas: shunt de 10 mΩ en el BOM vs 1 mΩ en la teoría; capacitor de 63 V en el BOM vs 100 V en la documentación; firmware archivado no es el del ensayo.

## Reglas de entrega (obligatorias para todos los ejes)

1. **Idioma:** español. Citas en estilo IEEE dentro del informe; BibTeX en `refs.bib`.
2. **Carpeta propia:** cada eje escribe SOLO en su subcarpeta de `06_Investigacion/2026-11_Actualizacion_SoA/`. Prohibido escribir en otras carpetas del proyecto.
3. **Archivos fijos:** `INFORME.md` (≤900 palabras, con veredicto y tabla de evidencia), `fuentes.csv` (columnas: id,tipo,titulo,autores,anio,venue,doi_url,acceso,verificado,nota), `refs.bib`, `evidencia.json` (5–8 objetos con id, claim, tipo, fuente, cita_verificada, cita_textual ≤25 palabras, confianza, notas).
4. **No inventar nada:** ni DOI, ni títulos, ni autores, ni cifras. Si no se pudo abrir la fuente, marcar `[NO VERIFICADO]` en el informe y `verificado=false` en el CSV.
5. **Distinguir** paper / preprint / norma / datasheet / blog / página comercial. Los resultados negativos y las limitaciones se reportan igual que los positivos.
6. **Cifras con unidad y condición** (p. ej. "error ±0,5 % de lectura a 25 °C", no "muy preciso").
7. **PDFs:** solo descargar los de acceso abierto; nombrar `AutorAnio_palabra-clave.pdf`. No descargar de Sci-Hub.
