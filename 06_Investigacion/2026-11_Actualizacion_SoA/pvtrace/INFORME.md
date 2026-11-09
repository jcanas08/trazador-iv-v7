# PVTrace 2026 — auditoría técnica y veredicto para el Trazador V7

**Fecha:** 2026-11-09 · **Objeto:** `github.com/BoujeeEnjinia1701/pvtrace`, commit `9c3c64a` · **Clon:** `pvtrace_repo/`.

## 1. Qué es y qué no es

Creado el 2026-09-26, 20 commits, un autor (Amish Chadha, Design Molecule), 0 estrellas/forks/issues, 2 releases, DOI `10.5281/zenodo.23048582` [1][7]. Declara TRL 3, "proof of concept on paper" [1], y su requisito R15 se verifica "by design review (no firmware at TRL 3)" [3].

**No hay esquemático, ni PCB, ni firmware.** `electronics/` y `firmware/` solo contienen un `.gitkeep` de 0 bytes (`git ls-tree -r HEAD`); el único código es Python de CAD y cálculo. El README promete "KiCad schematics and PCB layouts" y "Microcontroller code" que no existen [1], y admite que el prototipo es "a plan only" (trabajo de TRL 4). **No es replicable: no hay nada que fabricar ni compilar.**

## 2. Arquitectura reconstruida (desde la prosa)

Fuente única: el plan de construcción §3.4.1 [5].

- **Conmutación:** 2 MOSFET N de 150 V en el retorno; banco **fijo** (3 × 2200 µF/160 V = 6,6 mF).
- **Corriente:** shunt 4 mΩ en PV+ + INA240A2 (ganancia 50); 20,48 A FS, 5,00 mA/cuenta.
- **Tensión:** divisor 1 MΩ/39 kΩ; 109,1 V FS, 26,6 mV/cuenta.
- **ADC:** MCP3202 de 12 bits y 100 kS/s, dos canales multiplexados: V e I se convierten uno tras otro, 20 µs aparte [6][13].
- **Aislamiento:** ISO7741 de 5 kVrms [9] + DC-DC de 1 W 5→5 V, cuya tensión de trabajo el propio autor deja sin confirmar [4].
- **MCU:** módulo ESP32-2432S028 (TFT 2,8" + microSD) + ADS1115.
- **Protecciones:** fusible gPV 20 A/1000 V, seccionador 2 polos, descarga activa (22 Ω) y pasiva (10 kΩ), regla "abrir por debajo de 0,5 A" [5]. Sin TVS ni protección hardware de polaridad.

## 3. Contradicciones

El README afirma que el equipo "writes every sweep to an open CSV file" y lista KiCad y firmware, pero ambos directorios están vacíos [1][3]. Cita "USD 178" y "USD 192" en párrafos distintos [1], y la web anuncia "Build envelope $165" [14] cuando el autor llama a los 165 "a hypothetical control target" [3]. Documentación por delante del diseño: invalida el repositorio como fuente verificable.

## 4. Costo

18 líneas, **192,00 USD** exactos (reproducido con script y por su `sizing.py` [6]). Son precios "indicative single-unit... estimates, not quotes" de septiembre de 2026 [2], **sin PCB** (usa perfboard), envío, impuestos, ensamble ni calibración.

Reparto: **electrónica 99 USD (52 %), mecánica e interfaz 93 USD (48 %), cadena de medida 16 USD (8,3 %)**.

Recalculado con LCSC verificado hoy: **160,93 USD** (−16 %); con PCB 4L (6,86) y envío prorrateado (3,35), **≈171 USD/unidad** [11]. Para 30 A, +10–15 USD. Detalle en `ANALISIS_BOM_PVTRACE.csv`.

## 5. Evaluación de ingeniería

**Seguridad a 100 V.** Cumple lo básico y el autor es honesto con los 33 J. Falla en IP54 (no IP65/67), en la ausencia de TVS y de protección hardware de polaridad, y en llamar "extra-low-voltage" a 100 V DC, que supera el límite ES1 de 60 V DC de IEC 61010-1.

**¿Aislamiento real?** Declarado. El ISO7741 da 5 kVrms, pero el DC-DC equivalente en LCSC (B0505S-3WR2) declara **1,5 kV** [10]: la barrera vale lo que su eslabón débil. Sin creepage calculado, dibujo de barrera ni hipot. Es el defecto que ya teníamos en el V6.

**¿4 mΩ y 12 bits dan <3 %?** Su presupuesto (±0,17 %/±0,21 % de lectura) omite dos sistemáticos: la **medida a 2 hilos**, porque el divisor está aguas abajo de 21,6 mΩ (cables, MC4, fusible, seccionador y shunt), lo que a 20 A son **432 mV, 1,0–1,4 % de Vmp** —IEC 60904-1 exige 4 hilos [15]—, y el **autocalentamiento del shunt** (1,6 W en un 2512 de 3 W, además de los 50 ppm/°C).

**¿6,6 mF alcanzan?** Sí: 20,5 a 67,5 ms (410 W y 2 × 250 W en serie), 501–1687 pares a 25 kS/s [6]. El banco grande además reduce el error de muestreo secuencial a 0,13 % (frente al 2,3 % calculado para 2200 µF/30 A) y el error C_mod/C_load.

## 6. Comparación con el V7-A

| Criterio | V7-A | PVTrace 2026 |
|---|---|---|
| Rango | 0–100 V / 0–30 A | 0–100 V / 0–20 A |
| Sensor | 2× AMC3301 + ADS131M04 (24 bit, 4 canales simultáneos) | shunt 4 mΩ + INA240A2 (**80 V CM**) + MCP3202 12 bit secuencial |
| Banco | 2200/4700 µF conmutado (6,9 mF), 100 V | 6,6 mF fijo, 3 × 2200 µF **160 V** |
| Aislamiento | AMC3301 4,25 kVrms + barrera | ISO7741 5 kVrms + DC-DC **1,5 kV**, sin verificar |
| MCU | XIAO ESP32-S3 | ESP32-2432S028 + ADS1115 |
| Exactitud declarada | <3 % en Pmax a STC (presupuesto propio: 3,88 %) | ±0,17/±0,21 % de lectura; **±3,7–5,4 % a STC** |
| Costo | objetivo <100 USD | 192 USD partes; 160,93 recalculado; ≈171 con PCB y envío |
| Madurez | V6 construido y ensayado (145 W); V7 en diseño | TRL 3, sin prototipo ni electrónica |
| Licencia | por definir | CERN-OHL-S-2.0 + MIT |
| Replicabilidad | BOM LCSC/JLCPCB verificable | nula hoy: sin electrónica y ADC fuera de catálogo LCSC |

## 7. Veredicto

**Adoptar.**

1. **Banco fijo, sin conmutar.** Con 30 A y 40 V, 2200 µF darían 3,4 ms (**84 puntos a 25 kS/s**) y 4700 µF 7,2 ms (**180**): ninguno llega a 200. No hay caso donde menos capacitancia ayude, y el banco grande reduce el error de desfase y el de capacidad del módulo. Un banco fijo de 6,6 mF cubre 10–67 ms en 22–100 V.
2. **Derating a 160 V.** Nuestro requisito dice "a 100 V" (margen 1,0×); PVTrace usa 1,6×.
3. **Selección de condensadores medida en el ensamble** (comprar 4, montar los 3 mejores).
4. **No abrir un circuito DC en carga; abrir solo por debajo de 0,5 A**, con el MOSFET cerrado unos milisegundos tras Voc.
5. **Disciplina documental:** un script que imprime todas las cifras y un registro de decisiones fechado.

**No adoptar.**

1. **MCP3202 de 12 bits:** secuencial y **fuera del catálogo LCSC** (solo MCP3002 de 10 bits, 1 unidad; el MCP3204 de 14 pines cuesta 5,87 USD). Choca con la restricción JLCPCB/LCSC.
2. **INA240A2 a 100 V:** modo común −4 a 80 V [8][12] con shunt en PV+. Sustituto: INA241A2 (−5 a 110 V).
3. **Perfboard y cableado manual:** no es replicable ni auditable.
4. **IP54, sin TVS, sin protección hardware de polaridad.**
5. **Los 192 USD como prueba de asequibilidad.**

**Requisitos.** *Rango:* no cambiar; PVTrace confirma 100 V como techo práctico y el derating 160/150 V, sin justificar 72 V. *Banco:* eliminar el ajuste de 2200 µF y fijar 4,7–6,6 mF a 160 V. *Sensor:* matizar la justificación: con banco grande el desfase cae a 0,13–0,3 %, así que la simultaneidad deja de ser decisiva; al ADS131M04 lo sostienen el aislamiento de 4,25 kVrms, los 24 bits y el rango. A 72 V el INA228 sirve y ahorra 4,5 USD. *MCU:* evaluar un módulo ESP32 con TFT y SD integrados (21 USD) frente a XIAO + OLED + SD.

**Techo de 100 USD.** PVTrace **no** demuestra que 100 V/20 A baje de 100 USD: demuestra 192 con partes minoristas y 161 con LCSC, para un instrumento **menos** capaz. Con el 8,3 % del costo en la cadena de medida y el 48 % en mecánica e interfaz, el techo no se rompe cambiando de sensor sino de producto. Opciones: (a) techo a 180 USD con IP65/67, MC4, display, batería y aislamiento; (b) ~110 USD sin batería, sin seccionador DC y en caja IP20. No es defendible mantener a la vez 100 USD, 30 A e IP65/67.

## Referencias

[1] A. Chadha, "PVTrace," GitHub, 2026. https://github.com/BoujeeEnjinia1701/pvtrace
[2] PVTrace, `bom/bom.csv` y `bom/bom-notes.md`, commit `9c3c64a`, 2026.
[3] PVTrace, `docs/03-requirements.md` (PVT-REQ-001 v0.8), 2026.
[4] PVTrace, `docs/06-design-decisions.md` (PVT-DEC-001 v0.4), 2026.
[5] PVTrace, `docs/05-build-plan.md` (PVT-BLD-001 v0.4), §3.4.1, 2026.
[6] PVTrace, `docs/04-calcs/01-sizing.md` (PVT-CAL-001 v0.6) y `sizing.py`, 2026.
[7] A. Chadha, "PVTrace (v0.3.2)," Zenodo, 2026, doi: 10.5281/zenodo.23048582.
[8] LCSC, "INA240A2DR," C2060768, 2026-11-09.
[9] LCSC, "ISO7741FDWR," C485810, 2026-11-09.
[10] LCSC, "B0505S-3WR2," C5369498, 2026-11-09.
[11] LCSC, "RGA222M2ABK-2245G 2200 µF 100 V," C134576, 2026-11-09.
[12] Texas Instruments, "INA240 80-V bidirectional current sense amplifier," 2024.
[13] Microchip, "MCP3202 dual-channel 12-bit A/D converter," DS21034C, 2011.
[14] Design Molecule, "Labs — PVTrace," designmolecule.com/labs, 2026-11-09.
[15] IEC 60904-1:2020, *Measurement of photovoltaic current-voltage characteristics*, IEC, 2020.
