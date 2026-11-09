# Estimación de costo de la placa V7-A (sin carcasa ni conectores)

**Decisión del solicitante (2026-11-09):** el techo de **100 USD es por placa** y **no incluye
conectores ni carcaza**. Se mantienen 100 V / 30 A. El resto se decide según el desarrollo.

**Regla de lectura:** `v` = precio verificado en LCSC/TI (2026-11-09); `e` = estimación a partir de
rango de distribuidor; `—` = falta cotizar. No se suman precios sin marcar su origen.

## 1. Bloques de la placa

| Bloque | Componente | Cant. | Unit. USD | Subtotal | Origen |
|---|---|---|---|---|---|
| Medida | AMC3301DWER | 2 | 2,75 | 5,50 | e |
| Medida | ADS131M04IPWR | 1 | 7,72 | 7,72 | e |
| Medida | Shunt 2 mΩ 3 W 2512 | 1 | 0,50 | 0,50 | e |
| Medida | Divisor 1 MΩ/39 kΩ (0,1 %) | 1 | 0,60 | 0,60 | e |
| Aislamiento | ISO7741DWR | 1 | 1,45 | 1,45 | e |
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

Margen de compras (precios qty 1, no qty 100): +15 % → **≈ 70 USD**.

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

## 3. Qué falta cotizar

1. **2200 µF/160 V**: **no existe en LCSC**. El catálogo llega a 100 V (C134576, 2,04 USD). Para
   160 V hay que ir a Mouser/TME (rompe proveedor único) o aceptar 100 V con TVS. Decisión pendiente.
2. **ADS131M04IPWR**: confirmar precio qty 1 y qty 100 en LCSC/TI.
3. **AMC3301DWER**: confirmar precio qty 1 (la nota de sensado usó 13,22 USD para el conjunto).
4. **TLP5702**: confirmar que el PN de LCSC es el correcto (hay variantes de 5 V).
5. **Carcaza y conectores**: fuera del techo, pero hay que cotizarlos aparte para el costo total
   del instrumento.

## 4. Regla de oro

Ningún precio de esta tabla entra al BOM congelado sin pasar por
`~/.hermes/skills/jlcpcb/scripts/verificar_bom_jlc.py` y sin que el LCSC tenga stock. Los `e` son
para planear, no para comprar.
