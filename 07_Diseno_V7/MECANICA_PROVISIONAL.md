# Mecánica provisional — placa única V7-A

> **PROVISIONAL.** Este documento fija supuestos de mecánica para poder colocar y rutear la placa.
> No es una envolvente de producción. Se revisa con el solicitante antes de fabricar (D-037) y se
> actualiza si P2a demuestra que el área o las alturas no cierran.

**Versión:** 1.0 (2026-12-10) · **Fase:** P1a · **Base:** D-037, `ARQUITECTURA_P1.md`,
`area_budget_p1a.csv`.

## 1. Contorno y material

| Parámetro | Valor provisional | Nota |
|---|---|---|
| Contorno | **150 × 230 mm** | Origen en la esquina inferior izquierda; X a la derecha, Y hacia arriba |
| Esquinas | Radio 3 mm | Evita punta en la envolvente |
| Material | FR4, 1,6 mm, 4 capas | Tg ≥150 °C |
| Cobre | Exterior 2 oz (70 µm), interior 0,5 oz | 30 A y térmica del shunt |
| Acabado | ENIG | Planitud para QFN/TQFN |
| Agujeros de montaje | 4× Ø3,2 mm, pad Ø6 mm | Centros en (7,5; 7,5), (142,5; 7,5), (7,5; 222,5), (142,5; 222,5) |
| Borde | Keep-out 3 mm sin cobre ni componentes | Excepción: pads de conectores de borde |
| Altura máxima | **50 mm** en zona HV; **12 mm** en zona de control | Banco y disipadores dominan |
| Peso estimado | ≈220 g con banco y disipadores | Sin carcasa ni cables |

## 2. Zonas funcionales

| Zona | Rango X (mm) | Rango Y (mm) | Contenido |
|---|---|---|---|
| HV — entrada | 0–85 | 190–230 | J_PANEL, F1 (externo), D1, opto, D_REV |
| HV — conmutación | 0–85 | 145–195 | Q1A/Q1B, disipador, snubber, R_G |
| HV — banco | 0–85 | 100–145 | 3×2200 µF, D2, bleed, Vbanco |
| HV — descarga/drivers | 0–85 | 50–100 | Q2, RD header, 2× CA-IS3211, 2× B1212S |
| HV — buck | 45–85 | 0–50 | LM5164 3,3 V y 12 V, inductores |
| Banda de separación | 85–91 | 0–230 | Sin cobre; cruces solo por AMC3301/B0303S |
| Control — medida | 91–150 | 145–195 | Vpanel, ADC, reloj, filtros |
| Control — MCU/RF | 91–150 | 95–145 | ESP32-S3, cristal, red π |
| Control — periféricos | 91–150 | 45–95 | USB-C, LDO, microSD, TFT, RTC |
| Control — servicio | 91–150 | 0–45 | UART/JTAG, DS18B20, test points |
| Antena | 115–140 | 198–224 | SMA y keep-out; sin cobre en ninguna capa |

## 3. Conectores

| Ref | Conector | Ubicación (mm) | Orientación | Altura | Nota |
|---|---|---|---|---|---|
| J_PANEL | Bornera 2P, 7,62 mm, 30 A | X 3–18, Y 204–209 | Entrada por el borde izquierdo | 15 mm | PANEL+ / PGND; par de apriete 0,5 N·m |
| J_RD | Bornera 2P, 7,62 mm | X 3–18, Y 58–63 | Borde izquierdo | 15 mm | RD externa 33 Ω/200 W |
| J_USB | USB-C 16P | X 141–148, Y 47–52 | Borde derecho | 4 mm | Programación y bring-up |
| J_SMA | SMA hembra, borde | X 124–130, Y 227–230 | Borde superior | 12 mm | Antena 2,4 GHz |
| J_TFT | Header 1×8, 2,54 mm | X 112–132, Y 176–178 | Horizontal | 10 mm | Módulo TFT; DNP en placa |
| J_SD | microSD socket | X 125–141, Y 148–150 | Horizontal | 3 mm | Alternativa: header 1×6 |
| J_RTC | Header 1×4, 2,54 mm | X 120–132, Y 126–128 | Horizontal | 10 mm | Módulo DS3231 |
| J_UART | Header 1×6, 2,54 mm | X 94–108, Y 4–6 | Borde inferior | 10 mm | UART/JTAG; DNP |
| J_DS18B20 | Header 1×3, 2,54 mm | X 110–120, Y 4–6 | Borde inferior | 10 mm | 1-Wire |
| SW1/SW2 | Pulsadores 3×4 mm | X 140–147, Y 90–100 | Borde derecho | 2 mm | Reset / boot |

**Regla de borde:** ningún componente sobresale del contorno; los conectores de borde se anclan al
borde con su cara de acceso hacia afuera. J_PANEL y J_RD llevan huella de 7,62 mm y taladros de
1,3 mm; se verifican contra el datasheet en P1b.

## 4. Alturas por zona

| Zona | Altura máx. | Componente dominante |
|---|---|---|
| HV — banco | 50 mm | C134576 Ø22 × 45 mm |
| HV — Q1/Q2 | 45 mm | TO-247 + disipador 2 K/W vertical |
| HV — entrada/descarga | 18 mm | Borneras y TVS |
| HV — drivers | 12 mm | SIP-4 B1212S + SOIC-8 |
| Control — MCU/RF | 4 mm | QFN-56 + cristal + red π |
| Control — USB/SD | 5 mm | USB-C y socket microSD |
| Control — headers | 10 mm | Headers 2,54 mm |
| Antena | 12 mm | SMA |

La envolvente provisional debe dejar **≥5 mm** sobre la altura máxima de cada zona y **≥3 mm** de
separación a las paredes. Envolvente propuesta: **154 × 234 × 55 mm** exteriores, pared de 2 mm,
tapa atornillada; no se fabrica en V7-A (D-019/D-020).

## 5. Keep-outs

| Keep-out | Región | Regla |
|---|---|---|
| Antena | X 115–140, Y 198–224 | Sin cobre en ninguna capa; sin componentes; SMA en 124–130 × 227–230 |
| Agujeros de montaje | Ø6 mm alrededor de cada centro | Sin cobre ni componentes; permitido cobre de tierra a ≥2 mm |
| Borde | 3 mm desde el contorno | Sin cobre ni componentes, salvo pads de conector |
| Ranura HGND_I | Perímetro de la isla del shunt/AMC3301 | Ranura de 2 mm + 3 mm sin cobre a cada lado → línea de fuga ≥8 mm |
| Ranura SRC_COM | Perímetro de la isla de Q1 | Igual que HGND_I; el CA-IS3211 y el B1212S son los únicos cruces |
| Banda HV/control | X 85–91, todo Y | Sin cobre; cruces solo por AMC3301, AMC1311B, B0303S, CA-IS3211 |
| Zona de reloj | Alrededor de CLK_8192 | Sin conmutación de potencia; guard ring de GND |
| Zona de cristal | Alrededor de XTAL_P/N | Guard ring; ≤10 mm; sin cruces |

## 6. Aislamiento, creepage y clearance

Diseño para **100 V funcionales** (ensayo práctico 85 V, D-023), pollution degree 2, material group
IIIa. Se adoptan valores de diseño superiores al mínimo normativo y se verifican con DRC en P2a:

| Frontera | Clearance | Creepage | Implementación |
|---|---:|---:|---|
| HV ↔ control (no aislado) | 2,0 mm | 4,0 mm | Banda de 6 mm; ranura donde haga falta |
| HGND_I ↔ GND/PGND | 2,0 mm | 8,0 mm | Isla + ranura de 2 mm + 3 mm sin cobre a cada lado |
| SRC_COM ↔ GND/PGND | 2,0 mm | 8,0 mm | Isla + ranura; cruce por CA-IS3211/B1212S |
| GND1_HV ↔ GND | 2,0 mm | 4,0 mm | B0303S y AMC1311B como únicos cruces |
| PANEL+/BANCO+ ↔ GND | 2,0 mm | 4,0 mm | Banda y ranura; sin planos de GND bajo HV |

**Regla de oro:** ninguna ranura se cruza con cobre; el único puente es el componente aislante. El
AMC3301 y el AMC1311B se colocan a caballo de la frontera, con el cuerpo sobre la ranura y sin cobre
debajo que una los dos lados.

## 7. Plano de planta (top view)

```
Y=230 ┌──────────────────────────────────────────────────────────────┐
      │ J_PANEL   D1/opto        │ banda │        ANTENA (keep-out)   │
      │  entrada/protección      │ 6 mm  │        SMA                 │
Y=190 │──────────────────────────│       │────────────────────────────│
      │ Q1A/Q1B + disipador      │       │  Vpanel + AMC1311B + ADC   │
Y=145 │──────────────────────────│       │────────────────────────────│
      │ BANCO 3×2200 µF          │       │  MCU ESP32-S3 + RF         │
Y=100 │──────────────────────────│       │────────────────────────────│
      │ Q2 + RD + drivers        │       │  USB-C / SD / TFT / RTC    │
Y=50  │──────────────────────────│       │────────────────────────────│
      │ Bucks 3V3/12V            │       │  UART / DS18B20 / TPs      │
Y=0   └──────────────────────────────────────────────────────────────┘
       X=0        X=45   X=85  X=91                            X=150
```

*Figura 2. Plano de planta provisional; la figura dimensionada está en `figuras/mecanica_p1.pdf`.*

## 8. Interfaz con la envolvente

- Cuatro torres M3 de 6 mm de altura útil; tornillo M3 × 8 mm; arandela de nylon.
- La tapa no apoya sobre el banco ni sobre los disipadores; el espacio libre superior es ≥5 mm.
- El cable de panel entra por el lado izquierdo; el USB y la antena por el lado derecho.
- Sin partes activas accesibles: las borneras quedan dentro de la envolvente; la tapa cubre la HV.
- La RD externa (200 W) se monta en la base o en el exterior de la envolvente, no sobre la PCB;
  su cableado va por J_RD con aislamiento de 100 V.

## 9. Revisión obligatoria antes de fabricar

- [ ] ¿El contorno de 150×230 mm entra en la envolvente y en el espacio de trabajo del usuario?
- [ ] ¿La altura de 50 mm es aceptable para el banco y los disipadores?
- [ ] ¿J_PANEL y J_RD quedan accesibles con la tapa puesta?
- [ ] ¿La antena tiene 20×35 mm libres y el SMA no choca con la tapa?
- [ ] ¿La RD externa tiene ubicación y ventilación?
- [ ] ¿Se acepta la envolvente provisional 154×234×55 mm como referencia de P2a?

Cualquier respuesta negativa se registra como cambio de D-037 antes de P2a; no se fabrica con este
documento sin la revisión del solicitante.
