# Datasheets Trazador I-V — V6/V7

Verificación y descarga: 2026-11-04. Directorio: `anexos/datasheets/`.

## Resultado

- **32/32 componentes con datasheet descargado y validado** (`%PDF` + >20 KB).
- **0** solo con página de producto.
- **0** fallidos.
- Tamaño total: ~38,9 MB.

## Fuente de los PDF

| Fuente | Nº |
|---|---|
| CDN de LCSC (`datasheet.lcsc.com`) | 26 |
| TI (`ti.com`, vía LCSC) | 1 |
| Seeed Studio (XIAO ESP32-C3 / ESP32-S3) | 2 |
| Vishay (serie SMBJ) | 1 |
| Farnell (Littelfuse 1206L) | 1 |
| Keystone (catálogo M60.2, p.17) | 1 |

## Incidencias y sustituciones

- **C13879 (NTC 10K)**: código dado de baja en LCSC (sin `pdfUrl`, página inexistente). Se usa **C13564 Murata NCP18XH103F03RB** (10 kΩ 0603, B=3380) como equivalente; datasheet = catálogo Murata R44E.
- **C5249310 (Keystone 1042)**: sin `pdfUrl` y página LCSC no disponible. Datasheet tomado del catálogo Keystone M60.2 p.17 (CAT. NO. 1042).
- **K1/K2 G3F-12MV3**: LCSC lo atribuye a **STEIPU**, no a Omron. El PDF es el correcto para el código de pedido `G3F-12MV3` (12 V, 10 A 250 VAC); conviene confirmar fabricante real antes de comprar.
- **F1**: PTC 1206 genérico sin MPN en el esquemático; se archiva el datasheet de familia **Littelfuse 1206L**.
- **U8/U-DCDC5 (B0505S-1WR3)**: el PDF de LCSC es el datasheet de serie HLK-B_S-1WR3 (imagen, sin individualizar el modelo).
- **TVS1**: datasheet de serie Vishay SMBJ5.0A–SMBJ188A (incluye SMBJ90A).
- **U10 INA228**: TI sirve la versión en chino (ZHCSN47A); es el datasheet oficial.
- **U1 / U-MCU**: se usan los datasheets industriales de Seeed (SKU 113991054 y 113991114), no el datasheet del SoC Espressif.

## Archivos

- `build/componentes_links.csv` — tabla de 32 filas con designador, parte, fabricante, función, LCSC, URL de datasheet, URL de producto, HTTP, archivo local, bytes y notas.
- `anexos/datasheets/<designador>_<parte>.pdf` — 32 PDFs.
