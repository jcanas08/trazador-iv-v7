# Handoff P1b — esquemático único de la placa V7-A

**Fecha:** 2026-12-10 · **Origen:** sesión P1a (arquitectura, mapa de nets, mecánica provisional) ·
**Estado:** P1a **cerrado**; P1b **no iniciado**. Este documento es el punto de partida de la
siguiente sesión.

## 1. Estado de entrada

- Rama `p1a-arquitectura` publicada en `origin`; tag **`v7-p1a`** en `0868c81` (push verificado).
  `master` sigue en `1de9d67`; no se tocó.
- Tag base `v7-p0-decisiones-final` en `1de9d67`; `v7-p0-decisiones` en `70b64e2`.
- `Mod_MED_V7` congelado en la rama `dev`, commit **`9f58650`** ("input P1: estado de Mod_MED_V7"),
  árbol limpio. Es un repo local independiente, ignorado por el repo raíz.
- Documentos nuevos: `07_Diseno_V7/ARQUITECTURA_P1.md`, `MAPA_NETS_P1.md`,
  `MECANICA_PROVISIONAL.md`, `area_budget_p1a.csv`, `figuras/arquitectura_p1.*`,
  `figuras/mecanica_p1.*`, `00_Gestion/qa_visual/p1a/`, `00_Gestion/EXPERIMENTOS.md`.
- Decisiones nuevas: **D-036** (shunt 2 mΩ en PANEL+, un AMC3301, OCP sobre su salida), **D-037**
  (contorno provisional 150×230 mm), **D-038** (PCBA parcial), **D-039** (autonomía y visión).
  D-003/D-017 enmendadas; D-021 corregida a 49 líneas; D-026 con la verificación del equipo de G.
- **Hallazgo D-026:** el equipo comprado en el proyecto Pérgola UAM es un **UNI-T UT381PV**
  (±5,0 % rdg + 5 dgts, 0–1400 W/m²), no un piranómetro/patrón calibrado; no se encontró
  certificado en Drive. Aplica el fallback: **caracterización, no exactitud**, salvo que el
  laboratorio aporte un patrón con U_G ≤1 % (k=2). Evidencia: factura 62507 UAM / orden 9959
  (SUCONEL, 2026-07-28), en Drive; datasheet UNI-T.

## 2. Objetivo de P1b y gate

**Objetivo:** capturar el esquemático de la placa única P+S+C+X en un proyecto KiCad 10, por
bloques, con ERC 0 errores, warnings triados y QA visual de todas las hojas.

**Gate G2a:** ERC 0 errores; warnings triados; sin pines flotantes; B11 y errata 3 implementados;
QA visual pasado en todas las hojas.

**Rama:** `p1b-esquematico` desde `v7-p1a`. **Tag al cerrar:** `v7-p1b`. Push de rama y tag
autorizado; `master` no.

## 3. Insumos y rutas

| Insumo | Ruta | Estado |
|---|---|---|
| Proyecto de medida/control | `Mod_MED_V7/` (7 hojas, 133 componentes, 109 redes) | ERC 0 errores / 0 avisos; sin ruteo; commit 9f58650 |
| Hoja de potencia | `03_Hardware/V7/kicad/Trazador_V7.kicad_sch` | 103 componentes, 60 redes; ERC 0 errores / 8 warnings |
| Generador de la hoja de potencia | `03_Hardware/V7/tools/gen_power.py` | Reproducible; 581 líneas |
| Arquitectura | `07_Diseno_V7/ARQUITECTURA_P1.md` | Cerrada para captura |
| Mapa de nets | `07_Diseno_V7/MAPA_NETS_P1.md` | Autoridad de nombres |
| Mecánica | `07_Diseno_V7/MECANICA_PROVISIONAL.md` | Contorno 150×230 |
| Netlists de trabajo | `.scratch_p1a/power.net`, `.scratch_p1a/med.net` | No versionados; se regeneran |

**Regenerar netlists:**
```bash
cd ~/Projects/Trazador
kicad-cli sch export netlist --format kicadsexpr -o .scratch_p1a/power.net 03_Hardware/V7/kicad/Trazador_V7.kicad_sch
kicad-cli sch export netlist --format kicadsexpr -o .scratch_p1a/med.net Mod_MED_V7/Mod_MED_V7.kicad_sch
```

## 4. Estrategia de integración (la que menos riesgo tiene)

`Mod_MED_V7` ya implementa **B11**: su hoja `02_Sense_I.kicad_sch` tiene el shunt de 2 mΩ en
PANEL+ con Kelvin y el AMC3301. No se reconstruye la cadena de medida: se copia el proyecto y se
le injerta la hoja de potencia, eliminando el shunt duplicado de retorno.

### Paso a paso

1. **Copiar** `Mod_MED_V7/` a `03_Hardware/V7/placa_unica/`, excluyendo `.history/`,
   `Manufacturing/`, `docs/` y `tools/`. Renombrar el proyecto a
   `Trazador_V7A_Unica.kicad_pro` / `.kicad_sch` (y sus `.kicad_prl`).
2. **Copiar** `03_Hardware/V7/kicad/Trazador_V7.kicad_sch` a
   `placa_unica/07_Power.kicad_sch`.
3. **Convertir etiquetas** de `07_Power` de `(label "X" ...)` a `(global_label "X" ...)`; así
   conectan con las hojas de `Mod_MED`, que ya usan `global_label` para las interfaces.
4. **Renombrar** en `07_Power`: `PANEL-` → `PGND` (mismo cobre en la variante B).
5. **Eliminar** de `07_Power`:
   - `RS` (shunt de retorno) y las etiquetas `SHUNT_HI`/`SHUNT_LO`; el shunt vigente es el de
     `02_Sense_I` en PANEL+.
   - `J_S`, `J_C`, `J_PWR` (conectores entre placas; la placa es única).
   - `J_PANEL_IN` se conserva y se renombra `J_PANEL` (bornera 2P 7,62 mm).
   - `J_RD` se conserva (RD externa).
6. **Conectar** por nombre global:
   - `I_OUTP`/`I_OUTN` de `02_Sense_I` → `U18` INA132 y filtro del ADC (ya existen en `07_Power`).
   - `V2_OUTP`/`V2_OUTN` de `U3B` (AMC1311B de Vbanco) → `AIN3` del ADS131M04; verificar que
     `04_ADC.kicad_sch` usa esos nombres.
   - `PANEL+`, `PGND`, `+3V3`, `+12V_SYS`, `CMD_Q1`, `CMD_Q2`, `SAFE5`, `OV_OK`, `OCP_OK`,
     `REV_FLAG` → globales.
7. **Agregar la hoja** `07_Power` al root con un bloque `(sheet ...)` y
   `(property "Sheetfile" "07_Power.kicad_sch")`. No necesita pines jerárquicos si todo el interfaz
   es por `global_label`.
8. **Re-anotar** las referencias que colisionan (ver §5). Actualizar `(property "Reference" ...)`
   y el `(reference ...)` de `(instances ...)` en `07_Power`.
9. **Correr ERC** y corregir. Empezar por las hojas de `Mod_MED` (deben seguir en 0 errores) y
   aislar los errores nuevos de `07_Power`.
10. **Exportar** PDF por hoja y revisar con visión; guardar en `00_Gestion/qa_visual/p1b/`.

### Comandos útiles

```bash
cd ~/Projects/Trazador/03_Hardware/V7/placa_unica
kicad-cli sch erc Trazador_V7A_Unica.kicad_sch -o ERC_P1B.rpt
kicad-cli sch export pdf -o PDF/Trazador_V7A_Unica.pdf Trazador_V7A_Unica.kicad_sch
kicad-cli sch export netlist --format kicadsexpr -o netlist_p1b.net Trazador_V7A_Unica.kicad_sch
# PDF por página/hoja: revisar `kicad-cli sch export pdf --help` (opción --pages)
pdftoppm -r 200 -png PDF/Trazador_V7A_Unica.pdf hoja
```

## 5. Colisiones de referencia a resolver

`Mod_MED` usa `U1–U7`, `C1–C44`, `R1–R36`, `J1–J9`, `D3`, `L1`, `FB1`, `SW1/2`. La hoja de
potencia usa `U3B`, `U6A/B`, `U9–U18`, `C1–C3`, `D1/D2/D_G1/D_REV1/2`, `F1`, `Q1–Q4`, `PS1A/B`,
`RD`, `RS`, `J_*`. Renombrar en `07_Power`:

| Actual | Nuevo | Motivo |
|---|---|---|
| `C1`, `C2`, `C3` | `C50`, `C51`, `C52` | Colisión con el banco de entrada de Mod_MED |
| `U3B` | `U20B` | Colisión con U3 de Mod_MED |
| `U6A`, `U6B` | `U21A`, `U21B` | Colisión con U6 de Mod_MED |
| `U9–U18` | se conservan | Rango libre |
| `D1`, `D2` | `D20`, `D21` | Colisión con diodos de Mod_MED |
| `D_G1` | `D22` | Evitar choque |
| `D_REV1/2` | `D23A/D23B` si son unidades del mismo dual; si no, `D23`, `D24` | Verificar el símbolo |
| `F1` | `F2` | `F1` DNP de Mod_MED |
| `Q1A/B`, `Q2–Q4` | se conservan | Rango libre |
| `PS1A/B` | se conservan | Rango libre |
| `J_PANEL_IN` | `J_PANEL` | Nombre de la bornera real |
| `J_RD` | se conserva | RD externa |
| `RD`, `RS` | `RD` se conserva; `RS` se elimina | B11 |

**Regla:** después de renombrar, buscar el nombre viejo en todo el proyecto (etiquetas, `instances`,
`footprint`, `value`) y verificar que no queden referencias huérfanas.

## 6. Bloques que faltan y cómo resolverlos

### 6.1 Buck de 12 V (nuevo)

- Copiar el buck LM5164 de `05_Clock_Power.kicad_sch` (U5, L1, divisores FB/EN, PGOOD).
- Ajustar el divisor de FB para **12 V** y el de EN para **UVLO ≈15 V**; inductor ~100 µH;
  salida 0,2 A.
- Entrada desde `PANEL+` (después del fusible/TVS) y retorno `PGND`.
- Salida `+12V_SYS`; `PGOOD_12V` a un GPIO libre.
- Verificar que el LM5164 soporta 100 V de entrada y el ciclo de trabajo a 12 V; el PN/stock se
  verifica en P1c (A-01 de `ARQUITECTURA_P1.md`).

### 6.2 LDO USB y OR ideal (nuevo)

- `VBUS` → ESD USBLC6 → LDO 3,3 V (p. ej. AP2112K-3.3 o equivalente verificado) → `+3V3_OR`.
- OR ideal (`LM66100` o equivalente) entre `+3V3_OR` y `+3V3` para no realimentar el buck.
- `PGOOD`/`EN` según el datasheet; el 12 V no se genera con USB, así que no hay compuerta.
- PN/stock en P1c (A-02).

### 6.3 Conectores y test points

- `Mod_MED` ya tiene headers DNP de TFT/microSD/RTC/UART; verificar que los 22 test points del
  `MAPA_NETS_P1.md` existan y sean accesibles.
- Agregar `J_DS18B20` (1×3) y `SW1/SW2` si no están.
- Verificar el USB-C (CC1/CC2 5,1 kΩ, ESD) contra el datasheet del ESP32-S3.

### 6.4 Errata 3 de D-009

En `07_Power`, verificar/implementar:
- Snubber 10 Ω + 10 nF en **Q1A (PANEL+ ↔ SRC_COM)**.
- `D_G1` BAT54WS **en serie** con `R_G_ON` 10 Ω (el esquemático actual lo tiene en paralelo).
- Pull-down 10 kΩ de `GATE_Q1` a `SRC_COM`.
- Nota de Ciss 10,47 nF.
- Enclavamiento duro `Vbanco<5 V` antes de conectar el panel (SAFE5 en el AND).
- `R_G_OFF` 110 Ω (2×220 Ω).

### 6.5 D-033

- `GND1` del AMC1311B al **0 V aislado** (`GND1_HV`/`+3V3_ISO`), no a `GND`.
- Corregir huellas `TerminalBlock_bornier-*` y `ModP_Local` para que el ERC batch no las reporte.
- Verificar que `+3V3_ISO` y `GND1_HV` no se puentean a `+3V3`/`GND`.

## 7. Secuencia de captura y QA

1. Copiar e integrar; ERC de la copia sin la hoja nueva (debe seguir 0/0).
2. Agregar `07_Power`; ERC; corregir hasta 0 errores y warnings triados.
3. Capturar `08_Supplies` (12 V + USB); ERC; QA.
4. Revisar hoja por hoja con visión: símbolos solapados, etiquetas, cables-pines, uniones,
   no-connects, power flags, jerarquía, título/revisión.
5. Exportar PDF completo y por hoja; guardar en `00_Gestion/qa_visual/p1b/`.
6. Escribir `REVISION_ESQUEMATICO.md` con el triaje de warnings y las decisiones de captura.
7. Commit `p1b: ...`, tag `v7-p1b`, push de rama y tag.

## 8. Riesgos y trampas conocidas

- **No usar el python del venv de Hermes para pcbnew**; para esquemático no se necesita pcbnew.
- `kicad-cli` en batch no carga la `fp-lib-table` del proyecto: las advertencias de huellas de
  `ModP_Local`/`TerminalBlock` son esperadas; se trian, no se "arreglan" inventando huellas.
- `Mod_MED` tiene 306 `unconnected_items` en DRC porque no está ruteado; el ERC es 0/0. No
  confundir ERC con DRC.
- El diff de `Mod_MED` ya está congelado; no volver a abrir `.history`.
- Archivos sueltos de LTspice en `04_Simulacion/ltspice/` y `V7_conmutacion_B.net` modificado:
  son de sesiones anteriores; **no commitearlos** en P1b.
- El plano de planta es provisional; las huellas reales de conectores se confirman al capturar.

## 9. Criterio de terminado de P1b

- [ ] Proyecto `03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_pro` abre y exporta netlist.
- [ ] ERC 0 errores; warnings triados en `REVISION_ESQUEMATICO.md`.
- [ ] B11: un solo shunt en PANEL+, un AMC3301, OCP sobre su salida; sin shunt de retorno.
- [ ] Errata 3 y D-033 implementadas.
- [ ] 12 V y USB OR capturados.
- [ ] PDF por hoja revisado con visión; sin defectos bloqueantes.
- [ ] Commit, tag `v7-p1b` y push de rama/tag.

## 10. Próximo paso exacto

```bash
cd ~/Projects/Trazador
git switch -c p1b-esquematico v7-p1a
mkdir -p 03_Hardware/V7/placa_unica
rsync -a --exclude='.history' --exclude='Manufacturing' --exclude='docs' --exclude='tools' \
  Mod_MED_V7/ 03_Hardware/V7/placa_unica/
cp 03_Hardware/V7/kicad/Trazador_V7.kicad_sch 03_Hardware/V7/placa_unica/07_Power.kicad_sch
```

Después: renombrar el proyecto, convertir etiquetas, eliminar el shunt de retorno y los conectores
entre placas, agregar la hoja al root, re-anotar y correr ERC. No se declara P1b cerrado sin el
PDF por hoja revisado con visión.
