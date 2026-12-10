# Verificación del BOM unificado V7-A — P1c

**Fecha:** 2026-12-10 · **Fuente:** netlist `netlist_p1b.net` (275 componentes, 163 redes)
**BOM:** `07_Diseno_V7/BOM_V7_UNIFICADO.csv` (136 líneas)
**Verificador:** `~/.hermes/skills/jlcpcb/scripts/verificar_bom_jlc.py` (LCSC/JLCPCB en vivo)

## Resultado

| Estado | Líneas |
|---|---:|
| OK (LCSC + stock + precio) | 88 |
| COBRE (TP/NT, sin PN) | 30 |
| EXCEPCIÓN documentada | 15 |
| SIN_STOCK con alternativa | 3 |
| **Total** | **136** |

- Componentes: **80,09 USD/placa** a precio q1 (5 placas).
- Manual (componentes + PCB 150×230 estimado 15,78 + stencil 0,31): **96,18 USD/placa**, cabe
  en el techo de 100.
- PCBA parcial (fee Economic cota superior 26,20): 122,38 USD/placa, no cabe.

## Excepciones

| Designador | Parte | Razón | Propuesta |
|---|---|---|---|
| R1 | 1 MΩ 0,1 % 25 ppm 2512 | sin LCSC en Mod_MED | seleccionar en P1d |
| R26 | 49,9 kΩ 0402 | sin LCSC en Mod_MED | seleccionar en P1d |
| C42, C43 | 1,2 / 1,8 pF 0402 | sin LCSC en Mod_MED | seleccionar en P1d |
| C31, C32, C61, C62 | 4,7 µF 100 V 1210 | sin LCSC en Mod_MED | seleccionar en P1d |
| L1 | 150 µH 6,3×6,3 | sin LCSC en Mod_MED | seleccionar en P1d |
| L3 | 100 µH 1 A 6,3×6,3 | sin LCSC | seleccionar en P1d |
| SW1, SW2 | B3S-1000 | pulsador mecánico | PN en P2c |
| J3, J5-J9 | headers/SMA | conector mecánico | PN en P2c |
| C2 | 10 nF 0603 C0G | C53084448 stock 0 | 10 nF 0603 X7R o C277500 0402 |
| C33, C63 | 100 nF 100 V 0805 | C3151888 stock 0 | C597289 (stock 15) |
| R29 | 39,2 kΩ 0,1 % 0402 | C723512 stock 0 | 39 kΩ 1 % C25783 |

## Stock crítico

- LM5169FNGUR C43351170: 19 unidades; se necesitan 10. Pedir al aprobar el pedido.
- KLKD030.T C142957: 5 unidades; exacto para 5 placas. Segunda fuente DigiKey.
- C723512: 0; usar 39 kΩ 1 % o buscar equivalente 0,1 %.
- C3151888: 0; usar C597289 (stock 15) o equivalente 100 V.

## Actualización 2026-12-10 08:51 (LCSC en vivo)

Segunda consulta del BOM contra LCSC/JLCPCB antes de cerrar el paquete de P2c:

- **87 OK**, 45 `NO_ENCONTRADO` (30 son cobre TP/NT y 15 son las excepciones mecánicas
  heredadas, no fallos) y **4 SIN_STOCK**: C2, C31/C32/C61/C62, C33/C63 y U5/U22.
- **U5/U22 LM5169FNGUR:** LCSC C43351170 quedó en **0** (a las 02:47 había 19). No se cambia el
  diseño: DigiKey tiene **296-LM5169FNGURCT-ND, 128 unidades a 2,85 USD** (consulta 2026-12-10).
  Alternativa de diseño: LM5017 C34355 (stock 11.629) pierde PGOOD y exige supervisor.
- Costo de componentes: 400,47 USD por 5 placas = **80,09 USD/placa** a precio LCSC. Si U5/U22 se
  compran en DigiKey a 2,85 USD, el manual baja de 96,18 a **≈91,82 USD/placa**.
- C2, C33/C63 y R29 siguen con alternativa (C277500, C597289 y C25783); C31/C32/C61/C62 y el
  resto de excepciones requieren selección final antes de comprar.

No se ordenó ni se pagó nada.

## Nota

El BOM no inventa PNs: toda línea sin LCSC tiene una razón (herencia de Mod_MED, pieza
mecánica o stock 0) y una alternativa propuesta. La aprobación de la lista de excepciones es
del usuario antes de ordenar.
