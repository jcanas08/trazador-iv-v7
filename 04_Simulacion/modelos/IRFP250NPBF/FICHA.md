# IRFP250NPBF — modelo SPICE

| Campo | Valor |
|---|---|
| Familia | mosfet |
| Fabricante | Infineon |
| LCSC | C2580 |
| Datasheet | https://www.infineon.com/dgdl/irfp250npbf.pdf |
| Confianza | B |
| Generado | 2026-12-07 |

## Specs usadas

```json
{
  "Vds": 200,
  "Id": 30,
  "Rds_on": 0.075,
  "Vgs_th": 3.0,
  "Qg": 1.23e-07,
  "Ciss": 2.16e-09,
  "Coss": 3.5e-10,
  "Crss": 8.3e-11
}
```

## Supuestos y límites

Specs del datasheet Infineon (Vds 200 V, Id 30 A, Rds_on max 75 mOhm a Vgs 10 V, Qg 123 nC, Ciss 2.16 nF, Coss 350 pF, Crss 83 pF). Modelo de conmutacion de primer orden: no modela avalancha ni la curva de salida; el diodo de cuerpo se agrega externo en el netlist.

## Archivos

- `IRFP250NPBF.lib` — subckt.
- `test_IRFP250NPBF.cir` — testbench de validación.
- `specs.json` — fuente de verdad de los parámetros.

## Cómo validar

```bash
python3 04_Simulacion/modelos/modelo_spice.py validate --mpn IRFP250NPBF
```
