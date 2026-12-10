# IRFP4568PBF — modelo SPICE

| Campo | Valor |
|---|---|
| Familia | mosfet |
| Fabricante | Infineon |
| LCSC | C2920 |
| Datasheet | https://www.infineon.com/dgdl/irfp4568pbf.pdf |
| Confianza | B |
| Generado | 2026-12-07 |

## Specs usadas

```json
{
  "Vds": 150,
  "Id": 171,
  "Rds_on": 0.0059,
  "Vgs_th": 3.0,
  "Qg": 1.5e-07,
  "Ciss": 5.7e-09,
  "Coss": 9e-10,
  "Crss": 1e-10
}
```

## Supuestos y límites

Specs del datasheet Infineon (Vds 150 V, Id 171 A, Rds_on max 5.9 mOhm a Vgs 10 V, Ciss/Coss/Crss tipicos, Qg 150 nC). Modelo de conmutacion de primer orden: no modela avalancha ni la curva de salida; el diodo de cuerpo se agrega externo en el netlist.

## Archivos

- `IRFP4568PBF.lib` — subckt.
- `test_IRFP4568PBF.cir` — testbench de validación.
- `specs.json` — fuente de verdad de los parámetros.

## Cómo validar

```bash
python3 04_Simulacion/modelos/modelo_spice.py validate --mpn IRFP4568PBF
```
