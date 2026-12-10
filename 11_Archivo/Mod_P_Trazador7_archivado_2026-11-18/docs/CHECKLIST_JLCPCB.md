# Checklist JLCPCB — Mod_P_Trazador7

**Consultado:** 2026-11-09 · **Fuente:** `jlcpcb.com/capabilities` + cotizador oficial
(detalle en `~/.hermes/skills/jlcpcb/references/capacidades-2026.md`).

## 1. Fabricación (bare PCB)

| Requisito | Valor de este diseño | Capacidad JLCPCB | Estado |
|---|---|---|---|
| Capas | 4 | 1–32 | ✅ |
| Dimensiones | **106,8 × 192,0 mm** | 4 capas hasta 663 × 593 mm | ✅ |
| Espesor | 1,6 mm | 0,4–4,5 mm | ✅ |
| Cobre exterior | 1 oz | Multicapa: solo 1 o 2 oz | ✅ (1 oz) |
| Pista/espacio mín. | 0,09 mm | 0,09 mm (4L, 1 oz) | ✅ |
| Anillo PTH mín. | 0,20 mm | 0,15 absoluto / 0,20 recomendado | ✅ |
| Vía mín. | 0,25 / 0,15 mm | 0,25 / 0,15 mm | ✅ |
| Taladro mín. | 0,15 mm (vías del QFN) | 0,15 mm | ✅ justo en el límite |
| Cobre a borde | 0,2 mm | ≥ 0,2 mm | ✅ |
| Serigrafía | texto 1,0 mm / línea 0,15 mm | ≥ 1,0 / ≥ 0,15 mm | ✅ |
| Acabado | HASL sin plomo o ENIG | ambos disponibles en 1,6 mm verde | ✅ |
| Máscara | verde (recomendado para Economic) | verde/negro/azul/rojo/blanco/púrpura | ✅ |

**Nota de tamaño:** 106,8 × 192,0 mm entra en la tarifa estándar de 4 capas; no hay recargo
por tamaño (>650 cm² sí lo tiene, y aquí son 205 cm²).

## 2. Ensamble (Economic PCBA)

| Requisito | Este diseño | Límite Economic | Estado |
|---|---|---|---|
| Caras | 1 (top) | Top only | ✅ |
| Capas | 4 | 2, 4, 6 | ✅ |
| Espesor | 1,6 mm | 0,8–1,6 mm | ✅ |
| Cantidad | 5 | 2–50 | ✅ |
| Tamaño de placa | 106,8 × 192,0 | 10 × 10 a 470 × 500 | ✅ |
| Paquete mín. | 0402 | 0402 | ✅ |
| Paso de IC mín. | 0,4 mm (ESP32 QFN-56) | 0,4 mm | ✅ justo en el límite |
| BGA | no hay | 0,5 mm mín. | ✅ |
| Gold fingers / castellated | no hay | no soportado en Economic | ✅ |

**Combinación placa+acabado:** 4 capas / 1,6 mm / verde / HASL o ENIG → admitida (2–50 pcs).

## 3. Partes

| Concepto | Valor | Nota |
|---|---|---|
| Líneas de BOM | 54 | 91 componentes totales |
| Líneas con LCSC | **29** | verificadas contra el catálogo en vivo |
| Líneas **sin** LCSC | 25 | 22 son test points (no se compran) + 3 conectores/pasivos |
| Partes **Basic** | 18 líneas | sin feeder fee |
| Partes **Extended** | ~11 líneas | **USD 3,07 × 11 ≈ 33,8** de feeder fee |
| ICs críticos | todos Extended | AMC3301, AMC1311B, ADS131M04, ESP32-S3, drivers |

**Costo de ensamble estimado (5 placas, una cara):**

```
Setup Economic                        8,18
Stencil interno                       1,53
Confirmación de colocación            0,45
SMT (≈320 uniones × 0,0016)           0,51
Pre-reflow (≈320 × 0,016)             5,12
Feeder loading (11 Extended × 3,07)  33,77
Mano de obra de soldadura             3,58
                                     ──────
Subtotal ensamble                  ≈ 53,1 USD  (+ componentes LCSC ≈ 60 USD a qty 5)
```

La placa 4L 100×150 equivalente cotizó **34,30 USD qty 5**; a 106,8×192 sube por área
(≈205 cm² frente a 150 cm²). **Cotización real requiere subir gerbers + BOM + CPL.**

## 4. Archivos listos

| Archivo | Para qué | Estado |
|---|---|---|
| `Manufacturing/Gerbers/*.gbr`, `.drl`, `.gbrjob` | Fabricación | ✅ generados |
| `Manufacturing/BOM_JLCPCB.csv` | BOM de ensamble | ✅ 54 líneas |
| `Manufacturing/CPL_JLCPCB.csv` | Posiciones (todo) | ✅ 91 componentes |
| `Manufacturing/CPL_ENSAMBLE_JLCPCB.csv` | Solo SMD con LCSC | ✅ 9 componentes |

**Columnas del BOM:** `Comment, Designator, Footprint, LCSC Part #, MPN, Quantity`.
**Columnas del CPL:** `Designator, Mid X, Mid Y, Rotation, Layer`, coordenadas en **mm**
desde el origen de la placa (esquina superior izquierda), tal como espera JLCPCB.

## 5. Rotaciones a revisar en el visor de JLCPCB

| Familia | Offset típico | Aquí aplica a |
|---|---|---|
| SOT-23 | +180° | (no hay en esta revisión) |
| SOIC-8 / SOIC-16 | ±90°/270° | U3, U8, U6A/B (si se cambia el paquete) |
| QFN | +90° | U7 (ESP32-S3) |
| SMC | +180° | D2 |
| Cristal 3225 | +90° | Y1 |

> **Regla:** el primer pedido se revisa **siempre** en el visor interactivo de JLCPCB antes de
> pagar; las rotaciones del CPL son la causa número uno de placas mal ensambladas.

## 6. Antes de ordenar

- [ ] Rutear y volver a pasar DRC sin violaciones (`--severity-all`).
- [ ] Rellenar zonas (`kicad-cli pcb drc --refill-zones`) y reexportar gerbers.
- [ ] Completar los LCSC de las 3 líneas que faltan (R1, R2, Y_RTC si no se usa C32346, F1).
- [ ] Revisar la rotación de D2 y U7 en el visor de JLCPCB.
- [ ] Confirmar el paquete real del CA-IS3211 con el datasheet (hoy SOIC-8 genérico).
- [ ] Decidir si el ensamble se terceriza (≈53 USD de ensamble + partes) o se hace a mano
      (el techo de 100 USD de D-012 solo se sostiene a mano).
