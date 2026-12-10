# NOTA DE ARQUITECTURA DE AISLAMIENTO — Trazador I-V V7-A

> **Nota (2026-11-09): documento histórico de la arquitectura inicial.** La cadena vigente es
> AMC3301 (corriente) + **AMC1311BDWVR** (tensión) + **B0303S** + ADS131M04, **sin ISO7741 y sin
> TLP5702**; ver `NOTA_MEDIDA_AMC3301_ADS131M04.md`, `NOTA_CONMUTACION_MOSFET.md` y D-003/D-009 en
> `00_Gestion/DECISIONES.md`. Las referencias a ISO7741, B0505S y TLP5702 de este documento no
> aplican al diseño final.

Fecha (UTC): 2026-09-12 · Panel máx 100 V / 30 A · Banco capacitivo conmutado · MCU 3,3 V
Alcance: dominios potencia vs control, barreras de señal y de alimentación, gate-drives.

## (a) ¿Aislamiento funcional basta a 100 V o se exige reforzado? (IEC 61010-1)

Contexto: el bus de 100 V DC proviene del panel FV / banco de capacitores, NO de red AC
(CAT I como jeśli se mide en bornes del panel; CAT II solo si el equipo se alimenta de red
en el lado control). Grado de polución 2 (interior, taller/laboratorio), equipo de medida
portátil/alimentado por fuente externa.

Criterio IEC 61010-1 (2.ª/3.ª ed., §§ 6.4–6.7, tablas de distancias):

- 100 V DC supera el límite SELV (≈ 60 V DC / 30 V AC rms): SÍ hay requisito de
  protección contra choque eléctrico. No basta con "sin aislamiento".
- Tensión de trabajo 100 V, polución 2: distancias típicas (material grupo IIIb, tabla 4/5):
  - clearance (aire): básica ≈ 0,5–0,8 mm; reforzada ≈ 1,5–1,6 mm.
  - creepage: básica ≈ 0,8–1,0 mm a 100 V; reforzada ≈ doble (≈ 1,6–2,0 mm).
  - Ensayo dieléctrico de rutina para básica a 100 V: ≈ 500–1000 V AC 1 min
    (los aisladores y DC/DC citados soportan 1,5–5 kV, sobrados).
- ¿Funcional, básica o reforzada? Depende de a quién protege la barrera:
  1. Barrera interna potencia (100 V) ↔ plano de medida/control referenciado a HV:
     si el operador NO puede tocarla (envolvente cerrada, conectores sin partes
     accesibles), basta aislamiento FUNCIONAL + envolvente como protección.
     Pero como el MCU habla por USB/debug accesible al operador, la barrera
     serie/USB ↔ HV debe ser al menos BÁSICA (1 MOP), y la práctica recomendada
     es tratarla como REFORZADA (componentes de 2,5–5 kVrms, que es lo que
     cuestan igual: ISO7741 3 kVrms, ADuM 2,5 kVrms, TLP5702 5 kV).
  2. Conclusión: diseñar TODAS las barreras que cruzan hacia el operador
     (datos + alimentación) con componentes rated ≥ 2,5 kVrms (= reforzado
     de facto a 100 V de trabajo) y creepage ≥ 4 mm en PCB (lo dan los
     encapsulados SOIC-16 WB / SIP). Costo marginal cero frente a funcional.
     Documentar como "aislamiento básico reforzado por componente" aunque la
     norma solo exija funcional+básica en este nivel de tensión.

Reglas de layout: ranura (slot) ≥ 1 mm bajo cada aislador, tierras separadas
(GND_HV / GND_CTL) unidas en un solo punto solo si el esquema lo exige
(en este diseño: NO unir; cada DC/DC aislado define su referencia),
guard-ring en HV, y fusible + TVS en cada entrada de 100 V.

## (b) Camino de datos aislado: I2C aislado vs SPI aislado (para ADC/sensor)

Supuesto V7-A: ADC de alta tensión (divisor 100 V → ADC) + shunt de corriente
del lado HV, MCU del lado control.

| Criterio | Opción 1: I2C aislado (ISO1540 / ADuM1250) | Opción 2: SPI aislado (ISO7741 / ADuM141E) |
|---|---|---|
| Canales | 2 (SDA+SCL bidireccionales) | 4 (SCLK, MOSI, MISO, CS unidireccionales) |
| Bidireccionalidad | Problemática: requiere buffer bidireccional con arbitraje (latch-up posible, no soporta clock-stretching largo en ADuM1250) | Trivial: cada línea unidireccional, sin arbitraje |
| Velocidad útil | ISO1540: hasta 1 MHz; ADuM1250: 1 MHz | ISO7741: 100 Mbps; ADuM141E: 150 Mbps (sobrado para ADC ≥ 100 kS/s) |
| ADC compatibles | Pocos y lentos (ej. ADS1115 860 S/s) — insuficiente para traza I-V rápida del banco conmutado | Amplio catálogo SAR ≥ 100 kS/s–1 MS/s (ej. ADS8326, MCP3201), ideal para barrido capacitivo |
| Robustez EMI (30 A conmutados) | I2C open-drain, flancos lentos, más sensible | SPI push-pull + posibilidad de CRC; mejor integridad |
| Aislamiento rated | ISO1540: 3 kVrms; ADuM1250: 2,5 kVrms | ISO7741: 3 kVrms; ADuM141E: 2,5 kVrms |
| Precio (LCSC, §e) | ISO1540DR ≈ 0,73 USD; ADuM1250 ≈ 3,25 USD | ISO7741DWR ≈ 0,76 USD; ADuM141E ≈ 1,05 USD |
| Veredicto | Solo si el sensor es I2C lento (temperatura, humedad) | **Recomendado para el ADC de medida V/I** |

Recomendación: SPI aislado con ISO7741DWR (o ADuM141E1BRWZ como 2.ª fuente).
Reservar I2C aislado (ISO1540DR, el más barato) solo para auxiliares lentos
del lado HV (sensor de temperatura del disipador) si hace falta.

## (c) Fuentes aisladas 5 V y 12/15 V (gate-drives y lado HV)

Esquema de alimentación: entrada única 5 V (USB/barril) → ramas aisladas.

- Rama medida HV: 5 V_CTL → [B0505S-1WR3, 1,5 kVDC] → 5 V_ISO_HV (alimenta ADC,
  acondicionamiento, ISO7741 lado HV). Consumo típico < 200 mA → 1 W basta.
- Rama gate-drives: 5 V_CTL → [B1212S-1WR3, 1,5 kVDC] → 12 V_ISO_GATE por canal
  (o un 12 V común + diodo/bootstrap según topología). Si el MOSFET necesita
  15 V, cambiar a B1215S (misma familia/pinout). Para N canales flotantes,
  un módulo por canal (evita transformador multibobinado discreto).
- Nota IB0505S: la serie IB es sin regulación / menor aislamiento (1 kV);
  vale para alimentar el lado campo de un aislador digital, pero para V7-A
  se prefiere B0505S-1WR3 (3 kVDC en variantes WR3, regulado, stock masivo).

## (d) Drivers de compuerta (MOSFET/SCR del banco conmutado)

Estado: TLP5702(TP,E ya cotizado (LCSC C163201). ¿Sigue valiendo? SÍ.

- TLP5702: opto-driver 2,5 A pico, Vcc 10–30 V, 5 kVrms, tpd ≈ 100 ns.
  Suficiente para MOSFET de conmutación del banco (f < 100 kHz) y para
  disparo de SCR con pulso (con etapa de pulso/transformador si el SCR
  exige corriente de gate alta). Precio ≈ 0,72–1,59 USD según volumen.
- Cuándo NO bastaría: si se migra a SiC/GaN a > 200 kHz o se exige CMTI
  > 50 kV/µs y UVLO preciso → migrar a UCC23513 / Si8261 (capacitivos).
  Para V7-A con MOSFET Si a 100 V, TLP5702 sigue siendo la opción
  costo-óptima y ya validada en BOM.
- Cada TLP5702 se alimenta del 12 V_ISO de su canal (§c) con bootstrap
  o módulo dedicado; no compartir el 12 V entre high-side y control.

## (e) BOM de aislamiento (USD qty 1, LCSC con stock verificado 2026-09-12)

| # | Función | Part Number | Spec aislamiento | Precio qty1 (USD) | Stock LCSC | Fuente (URL) |
|---|---|---|---|---|---|---|
| 1 | I2C aislado (aux) | TI ISO1540DR (C179739) | 3 kVrms, 1 MHz | ≈ 0,73 | 14 356 | https://www.lcsc.com/product-detail/Digital-Isolators_TI_ISO1540DR_ISO1540DR_C179739.html |
| 2 | I2C aislado (alt.) | ADI ADUM1250ARZ (C579378) | 2,5 kVrms, 1 MHz | ≈ 3,25 | 146 | https://www.lcsc.com/product-detail/C579378.html |
| 3 | SPI aislado (recomendado) | TI ISO7741DWR (C571196) | 3 kVrms, 100 Mbps | ≈ 0,76 | 16 615 | https://www.lcsc.com/product-detail/C571196.html |
| 4 | SPI aislado (2.ª fuente) | ADI ADUM141E1BRWZ (C208193) | 2,5 kVrms, 150 Mbps | ≈ 1,05 | LCSC listado | https://www.lcsc.com/product-detail/C208193.html |
| 5 | DC/DC 5→5 V lado HV | HI-LINK B0505S-1WR3 (C5183119)¹ | 1,5 kVDC, 1 W | ≈ 0,43 | 37 050 | https://www.lcsc.com/product-detail/Isolated-Power-Modules_HI-LINK-B0505S-1WR3_C5183119.html |
| 6 | DC/DC 5→5 V económico | EVISUN B0505S-1WR2 (C7503641) | 1,5 kVDC, 1 W | ≈ 0,38 | 4 938 | https://www.lcsc.com/product-detail/Power-Modules_EVISUN-B0505S-1WR2_C7503641.html |
| 7 | DC/DC 12→12 V gates | YLPTEC B1212S-1WR3 (C3031174)² | 1,5 kVDC, 1 W | ≈ 0,76 | 13 332 | https://www.lcsc.com/product-detail/C3031174.html |
| 8 | DC/DC 12 V 2 W (margen) | EVISUN B1212S-2WR3 (C7465198) | 1,5 kVDC, 2 W | ≈ 0,83 | 5 381 | https://www.lcsc.com/product-detail/Power-Modules_EVISUN-B1212S-2WR3_C7465198.html |
| 9 | Gate driver | Toshiba TLP5702(TP,E (C163201) | 5 kVrms, 2,5 A | ≈ 0,72–1,59 | LCSC listado | https://www.lcsc.com/product-detail/C163201.html |

¹ Second-source directo de MORNSUN B0505S-1WR3 (mismo footprint SIP-4).
² Si se requieren 15 V de gate: sustituir por B1215S de la misma familia.
Precios "from" LCSC a qty 1 el 2026-09-12; stock según ficha LCSC citada.

## Diagrama de bloques (dominios, barreras, tensiones)

```
                 ┌─────────────── DOMINIO CONTROL (5 V / 3,3 V, GND_CTL) ───────────────┐
                 │  MCU 3,3 V ──SPI──▶ ISO7741 lado CTL ──┐  USB/UART a PC (operador)    │
                 │  5 V_CTL ──▶ B0505S ──┐                │                              │
                 │  5 V_CTL ──▶ B1212S ──┐│                │                              │
                 └───────────────────────││────────────────│──────────────────────────────┘
                         BARRE RAS ══════╝╰═══════════════╝  (≥2,5 kVrms, slot ≥1 mm)
                 ┌─────────────── DOMINIO HV / MEDIDA (GND_HV, hasta 100 V) ────────────┐
                 │  ┌─▶ 5 V_ISO_HV → ADC SPI + acondicionamiento (divisor 100 V, shunt) │
                 │  │         └──▶ ISO7741 lado HV ──SPI──▶ ADC                        │
                 │  └─▶ 12 V_ISO_GATE → TLP5702 → MOSFET/SCR banco conmutado (100 V/30A)│
                 │  Panel FV 100 V ──fusible+TVS──▶ divisor/shunt ──▶ ADC               │
                 └──────────────────────────────────────────────────────────────────────┘
```

Barreras: (B1) datos SPI vía ISO7741; (B2) potencia 5 V vía B0505S;
(B3) potencia gates vía B1212S; (B4) accionamiento vía TLP5702.
GND_CTL y GND_HV nunca se unen en PCB (solo acoplamiento capacitivo Y si EMI lo exige).

## Recomendación final

1. SPI aislado con ISO7741DWR como camino principal del ADC; ISO1540DR solo
   para auxiliares I2C lentos.
2. B0505S-1WR3 para el lado HV + B1212S-1WR3 por canal de gate; TLP5702 se
   mantiene como driver.
3. Tratar las 4 barreras como reforzadas de facto (componentes ≥ 2,5 kVrms,
   creepage ≥ 4 mm, slot 1 mm): cumple IEC 61010-1 a 100 V polución 2 con
   margen y costo mínimo (≈ 2,7 USD en aislamiento por canal: 0,76 + 0,43 + 0,76 + 0,72).
