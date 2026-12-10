# Reporte de fase P1d — simulaciones, DFMEA y presupuesto de error

**Fecha:** 2026-12-10 · **Rama:** `p1d-simulaciones` (desde `v7-p1c`) · **Tag:** `v7-p1d`
**Gate G2c:** simulaciones reproducibles; banderas rojas explicadas; DFMEA completo; QA visual de
figuras.

## Artefactos

| Artefacto | Ruta |
|---|---|
| Simulación errata 3 | `04_Simulacion/potencia_v7/sim_errata3.py` → `resultados/errata3_resumen.json` |
| Surge/inrush | `04_Simulacion/potencia_v7/sim_surge_inrush.py` → `resultados/surge_resumen.json` |
| Térmica | `04_Simulacion/potencia_v7/calculo_termico.py` → `resultados/termica_resumen.json` |
| Cadena de medida/OCP | `04_Simulacion/potencia_v7/cadena_medida.py` → `resultados/cadena_resumen.json` |
| GUM | `04_Simulacion/potencia_v7/gum_p1d.json` + `resultados/gum_resultado.json` |
| Figuras | `04_Simulacion/potencia_v7/figuras_p1d.py` → `figuras/p1d_*.png` |
| DFMEA | `07_Diseno_V7/DFMEA_V7.md` |
| QA visual | `00_Gestion/qa_visual/p1d/` |

## Resultados de simulación

### Errata 3 (apertura 30 A, Rg=100 Ω)

| Caso | Vds max Q1A | Vpanel max | I antes |
|---|---:|---:|---:|
| Snubber Q1A, L=1 µH | 89,5 V | 95,0 V | 29,989 A |
| Snubber Q1A, L=5 µH | 150,3 V | 155,8 V | 29,819 A |
| Snubber SRC-GND, L=1 µH | 92,2 V | 97,6 V | 29,989 A |
| Snubber SRC-GND, L=5 µH | 150,3 V | 155,8 V | 29,818 A |

**Bandera roja:** a 5 µH el IRFP4568 (150 V) queda en 150,3 V, sin margen. El snubber no elimina
el pico; solo lo reduce a 1 µH. Mitigación: V7-B con IRFP4668 (200 V), cable ≤2 m/1 µH, Vbanco<5 V
antes de conectar el panel y ensayo de apertura. **No se declara operación continua a 100 V/30 A
con 5 µH hasta el ensayo.**

### Polaridad inversa (apagado)

| Caso | Vds Q1A | Vds Q1B |
|---|---:|---:|
| R1: banco 100 V | 0 V | 99 V |
| R2: inversa + banco | 0 V | 199 V |
| R3: panel 100 V | 99 V | 0 V |

El FET de 150 V no soporta los 199 V de R2; el V7-B de 200 V sí, con margen mínimo. El D_REV
solo clampa 38 µA; no es el punto débil.

### Surge/inrush (banco 6,6 mF)

| Caso | I pico | dV/dt | E banco |
|---|---:|---:|---:|
| 40 V / 30 A | 30,0 A | 4,684 kV/s | 5,28 J |
| 100 V / 5 A | 5,0 A | 0,780 kV/s | 33,0 J |
| 100 V / 15 A | 15,0 A | 2,347 kV/s | 33,0 J |

El pico lo limita el panel (Isc), no el banco. El dump de 5 µH/30 A en la TVS es 2,25 mJ; la
SMCJ110A (1500 W) tiene margen.

### Térmica

| FET | P por FET | Tj (Tamb 50 °C, HS 2 K/W) | Criterio 140 °C |
|---|---:|---:|---|
| Q1 canónico IRFP4568 | 7,97 W | 88,7 °C | cumple |
| Prototipo 0,741 V | 11,12 W | 104,5 °C | cumple |
| V7-B IRFP4668 0,80 V | 11,85 W | 106,8 °C | cumple |

Q2 (descarga): 3,023 A pico, 0,686 W, 0,0748 J por descarga, ΔT 7,82 °C; no requiere disipador
grande. La RD de 33 Ω/200 W trabaja a 50,5 W medios (25,3 %) y 303 W pico; requiere disipador.

### Cadena de medida y OCP

- Divisor Vpanel 55,945:1; Vbanco 55,835:1; RSS de resistencias 0,173 %.
- A 100 V el ADC ve 0,894 V (margen 25,5 % sobre FSR 1,2 V); el AMC satura a 111,9 V y el ADC a
  134,3 V: el AMC satura primero, por encima del OV de 100 V.
- OCP: 33,8 A (67,6 mV en el shunt, 0,554 V de umbral), banda 33,61–33,99 A, 12,7 % sobre Isc.
- Tiempo de respuesta: AMC3301 3 µs + INA132 5 µs + TLV3201 0,04 µs + driver 1 µs = 8,04 µs.

## Presupuesto de error (GUM)

| Fuente | Valor | Distribución | u (%) |
|---|---:|---|---:|
| Repetibilidad | 0,15 % | tipo A | 0,150 |
| Shunt 2 mΩ 0,5 % + 25 ppm | 0,55 % | uniforme | 0,318 |
| Ganancia AMC3301 | 0,30 % | uniforme | 0,173 |
| Offset AMC3301/shunt | 0,10 % | uniforme | 0,058 |
| Cuantización ADS131M04 | 0,001 % | uniforme | 0,001 |
| Divisor 3×0,1 % | 0,173 % | uniforme | 0,100 |
| Ganancia AMC1311B | 0,20 % | uniforme | 0,116 |
| DS18B20 ±0,5 °C | 0,175 % | uniforme | 0,101 |
| **UT381PV ±5 % + 5 dgts** | **5,05 %** | uniforme | **2,916** |
| Traslado a STC | 1,50 % | tipo B | 1,500 |
| Interpolación MPP | 0,30 % | uniforme | 0,173 |

- **u combinada = 3,31 %; U(k=2) = 6,62 %.**
- Sin la referencia UT381PV ni el traslado STC, la cadena sola da **U(k=2) = 0,94 %**.
- **Veredicto:** con el UT381PV no se cumple U(k=2) ≤3 %. Se declara **caracterización**, no
  exactitud (D-026). Para exactitud se necesita un patrón calibrado con U_G ≤1 % (k=2) y un
  traslado STC con referencia; mientras tanto, el número de 6,62 % es el que se reporta.

## DFMEA

`07_Diseno_V7/DFMEA_V7.md`: 14 modos (polaridad inversa, OVP, OCP, ringing, saturación del ADC,
aislamiento, firmware colgado, SD corrupta, térmica, shunt/Kelvin, buck, conector, driver, banco).
RPN ≥80: F-04 ringing (96), F-09 térmica (96), F-07 firmware (84), F-02 OVP (81). Todos con
mitigación y ensayo. Banderas rojas: Vds 150,3 V vs 150 V; RD 50,5 W; LM5169 0,65 A; UT381PV
6,62 %.

## QA visual de figuras

| Figura | Revisión | Corrección |
|---|---|---|
| `p1d_snubber.png` | barras 150,3 V recortadas, etiqueta sobre leyenda | ylim 168, etiqueta +2,5, leyenda arriba-izquierda |
| `p1d_reversa.png` | leyenda sobre línea 200 V | leyenda fuera del eje |
| `p1d_termica.png` | leyenda sobre línea 140 °C | leyenda abajo-izquierda, ylim 152 |
| `p1d_cadena.png` | etiqueta 111,9 V tocaba el borde | ylim 125, etiqueta +3 |
| `p1d_surge.png` | faltaba la energía del banco | nota 5,3 J / 33 J / TVS |
| `p1d_gum.png` | script desincronizado con el JSON | lee `gum_resultado.json` y calcula aportes |

Las seis figuras fueron regeneradas y revisadas con visión después de las correcciones; no quedan
recortes ni solapes.

## Reproducibilidad

```bash
cd 04_Simulacion/potencia_v7
python3 sim_errata3.py
python3 sim_surge_inrush.py
python3 calculo_termico.py
python3 cadena_medida.py
/usr/bin/python3 figuras_p1d.py
```

ngspice y matplotlib disponibles en jcmachine. Los CSV de las simulaciones pesan ~10 MB cada uno;
se conservan en `resultados/` y no se versionan si el repo lo ignora.

## Pendientes para P1e/P2

- P1e: plan de ensayo de 22 puntos, calibración de dos puntos, IEC 60904-1 a doble velocidad y
  handoff P2.
- P2a: la huella WSON-8 del LM5169 y la térmica del shunt; el DFMEA F-11 se cierra midiendo el
  pico de WiFi.
- P2c: cotización real del PCB y del ensamble.
