# Mod_P_Trazador7 — placa de prueba de sensores y conmutación (V7)

**Qué es:** PCB de prueba con **94 componentes** para validar, en banco, los chips de la cadena de medida y la
conmutación del Trazador I-V V7 **antes** de comprometer el diseño completo. No es la V7
final: no lleva gabinete, no está ruteada y su BOM no incluye los conectores de campo.

**Estado:** colocación hecha, ERC en 0 errores, DRC sin violaciones eléctricas
(solo quedan `unconnected_items` porque **no está ruteada** — es lo que falta).
BOM y CPL listos en formato JLCPCB.

**Fecha:** 2026-11-09 · **Base de requisitos:** `~/Projects/Trazador/07_Diseno_V7/REQUISITOS_V7.md`,
`LISTA_CONFIRMADA.md`, `PASIVOS_V7.md`, `NOTA_MEDIDA_AMC3301_ADS131M04.md`, `NOTA_CONMUTACION_MOSFET.md`.

---

## 1. Qué valida esta placa

| Bloque | Chip / pieza | Qué se comprueba |
|---|---|---|
| Medida de corriente | **AMC3301DWER** + shunt 2 mΩ (3920, Kelvin) | Linealidad, offset, ancho de banda, exactitud a 30 A |
| Medida de tensión | **AMC1311BDWVR** + divisor 55:1 (1 MΩ / 18,2 kΩ) | Ganancia ±0,2 %, offset, deriva con temperatura |
| Digitalización | **ADS131M04IPWR** + oscilador 8,192 MHz | Simultaneidad de 4 canales, ruido, ENOB, SPI a 32 kSPS |
| Conmutación | 2× **IRFP4568PBF** back-to-back + **IRF540NPBF** | Corte bidireccional, descarga del banco, tiempos |
| Gate drive | 2× **CA-IS3211VBJ** + 2× **B1212S-1WR3** | Aislamiento 5,7 kVrms, UVLO, conmutación a 12 V |
| Alimentación aislada | **B0303S-1WR3** | 3,3 V aislados del lado alto del AMC1311B |
| Banco | 3× **2200 µF/100 V** + TVS SMCJ110A | Energía (33 J a 100 V), descarga, techo de tensión |
| Control | **ESP32-S3FH4R2** (QFN-56) + cristal 40 MHz | Que el chip desnudo arranca y programa |
| HMI | **HS24S010B** (TFT 2,4"), **FRTC1337S** (RTC), microSD | Bus SPI/I²C, guardado de curvas |

## 2. Estructura

```
Mod_P_Trazador7/
├── kicad/
│   ├── Mod_P_Trazador7.kicad_pro          Proyecto (netclasses, reglas ERC)
│   ├── Mod_P_Trazador7.kicad_sch          Esquemático (A2, 1 hoja plana por bloques)
│   ├── Mod_P_Trazador7.kicad_pcb          PCB 4 capas, 115,0 × 197,0 mm
│   ├── Mod_P_Trazador7.kicad_dru          Reglas de diseño JLCPCB + alta tensión
│   ├── sym-lib-table / fp-lib-table       Tablas de librerías locales
│   ├── lib/
│   │   ├── Mod_P_Trazador7.kicad_sym      Símbolos propios (23)
│   │   └── ModP_Local.pretty/             Footprints propios (shunt Kelvin, SIP4, fiducial)
│   ├── components.json                    Netlist plano extraído (94 componentes, 74 nets)
│   └── tools/                             Generadores reproducibles (ver §6)
├── Manufacturing/
│   ├── BOM_JLCPCB.csv                     BOM agrupado, formato JLCPCB
│   ├── CPL_JLCPCB.csv                     Posiciones completo (91)
│   ├── CPL_ENSAMBLE_JLCPCB.csv            Solo SMD para Economic PCBA
│   └── Gerbers/                           Gerbers + drill + job (listos para revisar)
├── docs/
│   ├── MAPA_NETS.md                       Net por pin de cada chip (fuente de verdad)
│   ├── CHECKLIST_JLCPCB.md                Requisitos de fabricación y PCBA
│   ├── PENDIENTES_RUTEO.md                Qué falta y en qué orden
│   └── DECISIONES_ABIERTAS.md             Lo que depende de D-013 y de piezas sin PN
└── datasheets/                            (vacía: enlazar desde 05_Biblioteca)
```

## 3. Cómo abrir

```bash
kicad ~/Projects/Trazador/Mod_P_Trazador7/kicad/Mod_P_Trazador7.kicad_pro
```

El proyecto lleva `fp-lib-table` y `sym-lib-table` propios; al abrirlo desde esa carpeta
las librerías locales resuelven solas. Si KiCad se queja de `ModP_Local`, revisa
*Preferencias → Gestionar librerías de huellas* y comprueba que la ruta sea
`${KIPRJMOD}/lib/ModP_Local.pretty`.

## 4. Reglas JLCPCB ya configuradas (`.kicad_dru`)

| Parámetro | Valor aplicado | Capacidad JLCPCB (2026-11-09) |
|---|---|---|
| Pista/espacio mín. | 0,09 mm | 0,09 mm (4 capas, 1 oz) |
| Anillo PTH mín. | 0,15 mm | 0,15 mm absoluto / 0,20 recomendado |
| Vía mín. | 0,25 mm / taladro 0,15 mm | 0,25 / 0,15 mm |
| Cobre a borde | 0,2 mm | 0,2 mm |
| Agujero a agujero | 0,2 mm | 0,2 mm |
| Serigrafía | texto ≥ 1,0 mm, línea ≥ 0,15 mm | ≥ 1,0 mm / ≥ 0,15 mm |
| **Alta tensión** | **1,0 mm** entre elementos de distinta huella en `PANEL+`, `BANCO±`, `VDIV_MID` | criterio propio (IEC 61010-1 a 100 V) |
| **Dominio aislado** | **0,8 mm** en `GND1_HV`, `+3V3_ISO` | criterio propio (barrera funcional) |
| **Potencia** | pista ≥ **3,0 mm** en `BANCO±`, `SHUNT_*`, `PANEL+` | 30 A de pulso; ampacidad no publicada por JLC → IPC-2152 |

> Las reglas de alta tensión excluyen los pads de una **misma** huella: la separación
> interna de un conector o de un módulo SIP la fija el componente, no el layout.

## 5. Netclasses del proyecto

| Netclass | Uso | Pista | Clearance |
|---|---|---|---|
| `Default` | señales lentas, control | 0,25 mm | 0,2 mm |
| `HV_Panel` | `PANEL+`, entrada | 3,0 mm | 1,0 mm |
| `Banco` | `BANCO+`, `BANCO-`, shunt | 3,0 mm | 1,0 mm |
| `P12V_Gate` | salidas de driver a compuerta | 0,5 mm | 0,5 mm |
| `A3V3` | 3,3 V digital | 0,4 mm | 0,2 mm |
| `Analog_Diff` | AMC → ADC | 0,3 mm | 0,2 mm |
| `SPI` | SPI del ADC y del TFT | 0,25 mm | 0,2 mm |

## 6. Regenerar todo desde cero

Los artefactos son **reproducibles**; los scripts están en la raíz del proyecto:

```bash
cd ~/Projects/Trazador/Mod_P_Trazador7
python3 tools/gen_lib.py          # librería de símbolos (23)
python3 tools/gen_parte2.py       # esquemático + footprints locales
python3 tools/extract_components.py   # components.json (netlist plano)
/usr/bin/python3 tools/gen_pcb.py     # PCB completo (pcbnew)
/usr/bin/python3 tools/gen_bom_cpl.py # BOM + CPL JLCPCB
```

`gen_pcb.py` necesita el Python del sistema (`/usr/bin/python3`), porque `pcbnew` solo
está instalado en `/usr/lib/python3.14/site-packages`.

## 7. Lo que falta (resumen)

1. **Rutear.** No hay ni una pista. Ver `docs/PENDIENTES_RUTEO.md` para el orden y las
   restricciones (HV primero, luego retorno del shunt en Kelvin, luego el resto).
2. **Cerrar D-013** (protección y alimentación de control: fusible, TVS, RD, buck de 3,3 V).
3. **Asignar LCSC a 26 designadores** que hoy no tienen PN (test points, R1, R2, Y_RTC,
   conectores). Ver `docs/DECISIONES_ABIERTAS.md`.
4. **Verificar el footprint del CA-IS3211** contra su datasheet: ahora usa SOIC-8 genérico
   como marcador; el paquete real puede ser SOW-6/SOIC-6.
5. **Modelos 3D propios**: shunt y SIP4 llevan aproximaciones (R_2512 y DIP-4); los
   definitivos se generan con el STEP del fabricante.

## 8. Notas de verificación (2026-11-09)

| Comprobación | Resultado |
|---|---|
| `kicad-cli sch erc` | **0 errores** (avisos: librería local y pines de alimentación de dominios aislados) |
| `kicad-cli pcb drc --severity-all` | **0 errores eléctricos**; 201 `unconnected_items` (sin rutear) + 7 avisos de librería local |
| Footprints colocados | **94 / 94** (0 faltantes) |
| Esquemático exportado | `Manufacturing/ESQUEMATICO.pdf` (A2) |
| Gerbers + drill | `Manufacturing/Gerbers/` (28 archivos, incluye `.drl` y `.gbrjob`) |
| BOM | 57 líneas / 94 componentes; **30 líneas con LCSC**, 67 de 74 componentes funcionales con PN |
| BOM verificado contra catálogo | 33 líneas con PN: **32 OK**, 1 `SIN_STOCK` (DISP1 TFT: 12 uds en JLCPCB) |
| Costo de partes | 39,27 USD/placa a qty 5 · 51,55 USD/placa con setup de Extended |

> El aviso `lib_footprint_issues: ModP_Local no está habilitada` aparece porque `kicad-cli`
> usa la tabla **global** de huellas, no la del proyecto. Al abrir el proyecto en KiCad la
> tabla local `${KIPRJMOD}/lib/ModP_Local.pretty` resuelve sola. No afecta a la fabricación.

**Tamaño final de la placa:** 115,0 × 197,0 mm (4 capas, 1,6 mm). Crece respecto a las primeras
iteraciones porque los 22 test points y los 55 pasivos de desacople/filtro ocupan su propia área.
Si se compacta, la reducción realista es del orden del 20 % bajando la rejilla de test points y
moviendo los pasivos junto a su IC (mejor para el ruteo, además).
