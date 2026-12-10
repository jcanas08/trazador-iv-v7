# Piezas confirmadas Mouser JPCC — v1

**Actualizado:** 2026-11-18 · **Regla:** esta lista es lo confirmado para compra en Mouser, fuera del PCBA. En la PCBA solo se deja el espacio: footprint SMC para el TVS y bornera J_RD para la RD externa. Precios USD qty1 Mouser Colombia, sin impuestos ni envío. Verificado en vivo 2026-11-18 por API Mouser Search v1.

## A. Confirmadas Mouser

| # | Designador | MPN | Mouser PN | Sistema | Precio | Stock | Estado |
|---|---|---|---|---|---:|---:|---|
| M1 | D2 | SMCJ110A Littelfuse — TVS 1500W 110V unidireccional SMC | 576-SMCJ110A | Protección / techo banco | 0,97 | 290 | confirmado 2026-11-18 |
| M2 | RD | HSA5010RJ TE Connectivity — 10 Ω 50W 5% chasis aluminio | 279-HSA5010RJ | Descarga / 33J externa | 9,25 | 322 | confirmado 2026-11-18 |

**Subtotal Mouser:** 0,97 + 9,25 = **10,22 USD** (qty1, sin envío).

### Notas

- **D2 TVS:** unidireccional, cátodo a banco+, ánodo a PGND. SMC 1500W, Vr 110V, Vc ~179V, Ipp 8,4A. Alterno misma función: Bourns SMCJ110A (9653 stock, 1,06 USD) o Taiwan Semi SMCJ110A (2495 stock, 1,02 USD). El Littelfuse gana por precio con stock suficiente para 5 placas. Footprint SMC ya reservado en Mod_P; no se ensambla en JLCPCB.
- **RD:** 10 Ω 50W chasis (51×30mm, lugs). E=33J, pico 1000W/10A, τ=66ms, 5τ=330ms. Promedio 3,3W cada 10s / 6,6W cada 5s / 16,5W cada 2s. Con disipador + ventilador ΔT ~13°C a 6,6W, ~33°C a 16,5W sobre 30°C ambiente: perfil térmico sobrado. Mínimo 50W por masa térmica del pulso; 25W queda marginal en talleres. Alternos: Bourns UAL50-10RJ1 (73 stock, 10,18 USD), Ohmite 850F10RE (216 stock, 12,27 USD). El TE gana por precio con 322 en stock. Se conecta en J_RD fuera de la placa, atornillada al gabinete.
- Estas dos piezas llegan individuales y se instalan después; la PCBA viaja sin ellas pero con su espacio.

## B. Pendiente Mouser

| Bloque | Pieza | Estado |
|---|---|---|
| Protección | Fusible 30A DC + portafusible, bleed 2×47kΩ | pendiente D-013, se cotiza aparte |
| Reserva RTC | Batería/supercap RTC | pendiente D-013 |
