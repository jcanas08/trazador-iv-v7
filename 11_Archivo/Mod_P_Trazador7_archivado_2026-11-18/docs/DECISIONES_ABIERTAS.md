# Decisiones abiertas y piezas sin PN — Mod_P_Trazador7

## 1. Piezas sin LCSC en el BOM (25 líneas)

| Ref | Qué es | Por qué falta | Qué hacer |
|---|---|---|---|
| TP01–TP22 | Test points 1,5 mm | No se compran: son cobre desnudo de la propia PCB | nada; excluidos del CPL de ensamble |
| `R1` | 1 MΩ 0,1 % 25 ppm 2512 | El candidato (C127705) resultó ser **20 Ω**, no 1 MΩ | Buscar PN de 1 MΩ 0,1 % 2512; alternativa: 3× 1 MΩ 1206 en serie (como dice NOTA_MEDIDA) |
| `R2` | 18,2 kΩ 0,1 % 25 ppm 0603 | El candidato (C23032) resultó ser **3,65 kΩ** | Buscar PN de 18 kΩ 0,1 % 0603 (C2907001 es 18 kΩ 1 %, sirve si se acepta 1 %) |
| `F1` | Fusible 30 A 32 VDC + portafusible | Depende de D-013 | Cerrar D-013; el footprint actual es un Phoenix 3,81 mm como marcador |
| `J_PANEL`, `J_RD`, `J_PWR` | Borneras Phoenix MC 3,81 mm | Los PN probados (C83797/C83798) son **fusibles**, no borneras | Buscar PN de Phoenix MCV 1,5/2-G-3,81 y /3-G-3,81 |
| `J_SD` | Zócalo microSD Hirose DM3AT | C91145 = TF-01A, compatible mecánicamente pero no es el mismo MPN | Confirmar si se acepta el equivalente o se busca el Hirose |
| `J_DBG` | Header 1×06 2,54 mm | C37208 sirve (2.54-1x6P) | Asignar C37208 |
| `D2` | TVS SMCJ110A | C2938971 sin stock | Buscar TVS 110 V SMC con stock, o bajar a SMBJ |

**Regla aplicada:** un PN solo entra al BOM si el MPN que devuelve el catálogo **coincide con el
valor** del esquemático. Los candidatos que no coincidían se descartaron (C127705 = 20 Ω,
C23032 = 3,65 kΩ, C25765 = 20 kΩ, C1546 ≠ 100 nF, etc.).

## 2. Verificación de stock (2026-11-09, qty 5)

`Manufacturing/BOM_VERIFICADO_2026-11-09.csv` — 33 líneas verificadas:

- **32 con `OK`** (stock > 0 y precio).
- **1 con `SIN_STOCK`:** `DISP1` (HS24S010B, el TFT): 0 en LCSC retail, **12 en la línea de
  ensamble de JLCPCB**. Es el componente más crítico del lote: alcanza para una corrida de 5.
- Componentes puros: **196,37 USD para 5 placas** = **39,27 USD/placa** (sin ensamble ni PCB).
- Con setup de Extended (20 partes × 3,07): **257,77 USD / 5 = 51,55 USD por placa**.

## 3. Decisiones que afectan esta placa

| ID | Estado | Efecto sobre Mod_P |
|---|---|---|
| **D-013** Protección y alimentación de control | **ABIERTA** | Fusible, TVS, RD, bleed y buck de 3,3 V están como marcadores. La placa funciona con fuente de laboratorio (J_PWR) pero no es autónoma. |
| **D-009** Topología de conmutación | Cerrada con errata | La errata (Q1 en panel+, Q2/RD en banco) **está aplicada** en el esquemático y el mapa de nets. |
| **D-012** Techo 100 USD | Cerrada | Esta placa no lo cumple por diseño: es de prueba, con ensamble tercerizado ≈ 52 USD/placa solo en partes. |
| **Paquete del CA-IS3211** | Abierta | Hoy usa SOIC-8 genérico. El datasheet de Chipanalog da SOW-6/SOIC-8 según variante; hay que confirmarlo antes de fabricar. |
| **ESP32-S3 desnudo vs módulo** | Cerrada (chip) | El chip exige red π y antena; el layout debe reservar el keep-out. |

## 4. Riesgos técnicos identificados

1. **`DISP1` sin stock en LCSC.** Si no se ensambla en JLCPCB, no hay TFT hoy.
2. **`B1212S-1WR3` (C55111136) tiene 115 unidades.** Para 5 placas son 10; hay margen, pero
   es un stock bajo. Alternativa: C474031 (0 stock, no sirve).
3. **`ADS131M04IPWR` (C2862562) con 736 unidades.** Suficiente para el lote, no para producción.
4. **El QFN-56 del ESP32-S3 es el paso mínimo de 0,4 mm de Economic PCBA.** Cualquier
   variante con paso menor obliga a Standard.
5. **Las vías térmicas del QFN** usan taladro de 0,15 mm, el mínimo de JLCPCB. Si el fabricante
   cambia esa capacidad, hay que subir a 0,2 mm y rehacer el fanout.
6. **`GND1_HV` y `PGND` son islas.** Si se unen a `GND` en más de un punto, se crea un lazo de
   tierra que arruina la medida del shunt.
