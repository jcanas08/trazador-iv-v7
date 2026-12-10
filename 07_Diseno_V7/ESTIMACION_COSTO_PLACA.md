# Estimación de costo de la placa V7-A (sin carcasa ni conectores)

> **P1c 2026-12-10 (pendiente decisión del solicitante):** BOM unificado P+S+C+X
> `BOM_V7_UNIFICADO.csv` (109 líneas; `BOM_VERIFICACION_V7.md`): componentes verificados
> **68,48 USD/placa** (qty 5) + PCB+sténcil ref 7,17 + fee PCBA 26,20 →
> **manual 75,65 (cabe)** / **PCBA parcial 101,84 (no cabe en 100)**,
> antes de 11 excepciones sin precio, re-cotizado del PCB 150×230 y envío.
> Veredicto y STOP en `BOM_VERIFICACION_V7.md` §4; REQ-COST-01 sin cambios hasta la decisión.

> **Cifra vigente (D-029, 2026-12-09):** BOM del bloque de potencia `BOM_POTENCIA_V7.csv`,
> **49 líneas, 0 problemas**; **47,07 USD/placa de componentes a q1** (235,36 USD para 5 placas).
> Con setup Extended (95,17 USD) el total es **330,53 USD** para 5 (66,11 USD/placa) antes del
> ensamble. PCB 4L 100×150 qty 5: 34,30 USD de referencia; esténcil y envío por cotizar. Las cifras
> 41,21, 42,96, 45,91, 63,33 y 82 de este documento son **históricas**. La placa completa P+S+C+X
> se cotiza al unificar el BOM de medida/control en P1/P2; este documento no debe citarse como
> costo de placa completa.

> **Actualización 2026-12-09 (D-018):** la arquitectura vigente es **una sola PCB P+S+C+X**. Las
> cifras de este documento (63,33 / 82 / 42,96 USD) describen el reparto anterior de dos placas y
> quedan como referencia histórica hasta regenerar el BOM único. No usar como costo vigente.
>
> **Escenario de ensamble (D-021):** prototipo V7-A = ensamble manual con esténcil y reflujo,
> techo 100 USD; V7-B de campo = PCBA JLCPCB, techo 140–160 USD.

> **Actualización 2026-12-07 (bloque de potencia):** el BOM del bloque de potencia
> (`BOM_POTENCIA_V7.csv`) suma **42,96 USD/placa** comprando qty 5 (46,96 USD a q1), con 46 líneas
> verificadas y 0 problemas de stock. Incluye el canal de Vbanco (segundo AMC1311B + B0303S), el
> OCP (INA132 + TLV3012), el fusible KLKD030 de 600 VDC, la RD de 33 Ω/200 W, Q2 IRFP250N, los
> terminales de 30 A y el snubber, que la estimación de 63,33 USD no tenía con precio real.
> Estimación de placa completa con ensamble manual: **≈82 USD** (63,33 − 24,35 de las líneas de
> potencia viejas + 42,96). Sigue bajo el techo de 100 USD **solo con ensamble manual**; con PCBA
> el setup de 29 partes Extended (89,03 USD) lleva solo el bloque de potencia a ~64,45 USD/placa y
> el techo no se sostiene.

> **Actualización 2026-11-09 (tercera pasada):** el BOM `BOM_B_V7A_D010.csv` suma **63,33 USD**
> con la arquitectura corregida: ISO7741 fuera, ESP32-S3FH4R2 en vez de XIAO, AMC3301 (corriente)
> + AMC1311BDWVR (tensión) + B0303S, shunt **HoSRX3920-5W-2mR-0.5 %** en LCSC, 2× IRFP4568
> back-to-back, Q2 IRF540N, 2× CA-IS3211VBJ + 2× B1212S, oscilador de 8,192 MHz y cristal/RF.
> Detalle y fuentes en `PRECIOS_VERIFICADOS_2026-11-09.md`. La tabla de abajo es la estimación
> histórica del 2026-09-12; no se recalcula línea por línea para no perder la trazabilidad.

**Decisión del solicitante (2026-11-09):** el techo de **100 USD es por placa** y **no incluye
conectores ni carcaza**. Se mantienen 100 V / 30 A. El resto se decide según el desarrollo.

**Regla de lectura:** `v` = precio verificado en LCSC/TI (2026-11-09); `e` = estimación a partir de
rango de distribuidor; `—` = falta cotizar. No se suman precios sin marcar su origen.

## 1. Bloques de la placa

| Bloque | Componente | Cant. | Unit. USD | Subtotal | Origen |
|---|---|---|---|---|---|
| Medida | AMC3301DWER (C2869778) | 2 | 3,20 | 6,39 | **v** (stock 2208) |
| Medida | ADS131M04IPWR (C2862562) | 1 | 4,69 | 4,69 | **v** (stock 738) |
| Medida | Shunt 2 mΩ 5 W 2512 (Bourns CSS2H-2512K-2L00F) | 1 | 1,48 | 1,48 | v DigiKey (21.565) |
| Medida | Divisor 1 MΩ/39 kΩ (0,1 %) | 1 | 0,60 | 0,60 | e |
| Aislamiento | ISO7741FDWR (C485810) | 1 | 1,77 | 1,77 | **v** (stock 711) |
| Aislamiento | B1212S-1WR3 | 1 | 1,07 | 1,07 | e |
| Conmutación | IRFP4568PBF (C2920) | 1 | 2,30 | 2,30 | **v** |
| Conmutación | TLP5702H (C6553544) | 1 | 0,52 | 0,52 | **v** |
| Banco | 2200 µF/100 V snap-in (C134576) | 3 | 2,04 | 6,12 | **v** |
| Banco | Bleed 2×47 kΩ 1206 | 2 | 0,10 | 0,20 | e |
| Protección | Fusible 30 A + portafusible | 1 | 1,50 | 1,50 | e |
| Protección | TVS SMC 150 V | 2 | 0,80 | 1,60 | e |
| Protección | Descarga 10 Ω/100 W | 1 | 5,50 | 5,50 | e |
| Control | XIAO ESP32-S3 | 1 | 10,00 | 10,00 | e |
| Control | TFT HS24S010B | 1 | 5,00 | 5,00 | v (C5329587) |
| Control | RTC DS3231 | 1 | 1,00 | 1,00 | e |
| Control | MicroSD + reguladores + pasivos | 1 | 6,00 | 6,00 | e |
| PCB | 4 capas 100×150, qty 5 | 1/5 | 6,86 | 6,86 | v (JLC) |
| PCB | Envío prorrateado | 1/5 | 3,35 | 3,35 | v (JLC) |
| **Total placa** | | | | **≈ 75,75** | |

Total del BOM reconstruido (`BOM_B_V7A_D010.csv`, 28 líneas, sin duplicados): **63,69 USD**.
Con margen de compras del 15 % → **≈ 73 USD**.

**Cabe en 100 USD con margen** con el banco a 100 V (C134576, decisión del solicitante) y ensamble manual o parcial. No incluye conectores (MC4, borneras,
USB) ni carcaza, por decisión del solicitante.

## 2. Escenarios de ensamble

| Escenario | Costo extra | Total placa | ¿Cabe en 100? |
|---|---|---|---|
| Manual (THT + SMD 0805) | 0 | ≈ 87 | **Sí** |
| PCBA Economic, una cara | setup 25,56 + feeders 3,07 × ~15 partes ≈ 71 | ≈ 158 | No |
| PCBA Economic + THT a mano | setup 25,56 + feeders de SMD ≈ 50 | ≈ 137 | No |
| PCBA solo para el ADS131M04 (TQFN) y el resto a mano | ≈ 30 | ≈ 117 | No |

**Conclusión:** el techo de 100 USD **solo se sostiene con ensamble manual** (o con un servicio de
ensamble mucho más barato que el de JLCPCB). El ADS131M04 es TQFN de 0,5 mm: soldarlo a mano es
posible con esténcil y horno de reflujo, pero no con cautín. Si se terceriza el ensamble, el techo
sube a ~140-160 USD.

## 3. Precios verificados por PN directo (2026-11-09)

| Pieza | PN LCSC | Stock | Precio qty1 |
|---|---|---|---|
| AMC3301DWER | C2869778 | 2.208 | 3,1955 USD |
| ADS131M04IPWR | C2862562 | 738 | 4,6888 USD |
| ISO7741FDWR | C485810 | 711 | 1,767 USD |
| IRFP4568PBF | C2920 | 6.966 | 2,3026 USD |
| TLP5702H | C6553544 | 2.888 | 0,519 USD |
| 2200 µF/100 V | C134576 | 370 | 2,0385 USD |
| Shunt 2 mΩ 5 W | Bourns CSS2H-2512K-2L00F | 21.565 (DigiKey) | 1,48 USD |

**Nota:** la búsqueda por texto de LCSC está bloqueada (Akamai) y su API devuelve 404 para
`/search/global`; la verificación por **PN directo** sí funciona. Para encontrar piezas nuevas hay
que obtener el código C por web o por el catálogo del fabricante.

## 4. Qué falta cotizar

1. **Shunt 2 mΩ**: el Bourns CSS2H-2512K-2L00F está en DigiKey a 1,48 USD qty1 (21.565 en
   stock); LCSC no lo indexa por texto. Alternativa LCSC: C4175647 (misma familia, **1 mΩ**, 5 W,
   0,56 USD, stock 2567), que baja la señal de 60 a 30 mV a 30 A y empeora el offset relativo del
   AMC3301 (0,5 % vs 0,25 %). Preferir el de 2 mΩ aunque venga de DigiKey.
2. **2200 µF/160 V**: descartada por D-023. El catálogo de LCSC llega a 100 V (C134576); se usan
   100 V en prototipo y V7-B, con ensayo práctico a **85 V máximo** (1,18× de margen) y TVS/OV
   como protección.
2. **ADS131M04IPWR**: confirmar precio qty 1 y qty 100 en LCSC/TI.
3. **AMC3301DWER**: confirmar precio qty 1 (la nota de sensado usó 13,22 USD para el conjunto).
4. **TLP5702**: confirmar que el PN de LCSC es el correcto (hay variantes de 5 V).
5. **Carcaza y conectores**: fuera del techo, pero hay que cotizarlos aparte para el costo total
   del instrumento.

## 5. Regla de oro

Ningún precio de esta tabla entra al BOM congelado sin pasar por
`~/.hermes/skills/jlcpcb/scripts/verificar_bom_jlc.py` y sin que el LCSC tenga stock. Los `e` son
para planear, no para comprar.

## Actualización P1c (2026-12-10)

Con el BOM unificado verificado (136 líneas) y la sustitución D-041 (LM5169 en U5/U22):

| Escenario | Componentes | PCB 150×230 | Stencil | Ensamble | Total | Techo |
|---|---:|---:|---:|---:|---:|---:|
| Manual, LM5169 | 80,09 | 15,78 | 0,31 | 0,00 | **96,18** | 100 |
| PCBA parcial, LM5169 | 80,09 | 15,78 | 0,31 | 26,20 | 122,38 | 100 |
| Manual, LM5017 (alternativa) | 73,54 | 15,78 | 0,31 | 0,00 | 89,63 | 100 |
| PCBA parcial, LM5017 | 73,54 | 15,78 | 0,31 | 26,20 | 115,83 | 100 |

El PCB se estima escalando por área el dato de 100×150 (6,86 → 15,78 USD); la cotización real
es de P2c. El fee de ensamble es la cota superior Economic; una cotización real puede bajarlo,
pero el escenario PCBA no cabe en 100 con la geometría actual. El escenario manual con LM5169
es el autorizado (D-041).

**Actualización 2026-12-10:** LCSC dejó el LM5169FNGUR en **0**; DigiKey
296-LM5169FNGURCT-ND tiene **128 a 2,85 USD**. Si U5/U22 se compran allí, el manual baja a
**≈91,82 USD/placa**. No se cambia el diseño; la alternativa LM5017 sigue disponible pero
pierde PGOOD. No se ordenó ni se pagó.
