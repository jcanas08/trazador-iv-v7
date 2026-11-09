# IRF630N — modelo SPICE

| Campo | Valor |
|---|---|
| Familia | mosfet |
| Fabricante | Infineon / International Rectifier |
| LCSC |  |
| Datasheet | 08_Informes/2026-11_Informe_V6_V7/anexos/datasheets/Q1-Q2_IRF630N.pdf |
| Confianza | B |
| Generado | 2026-11-09 |

## Specs usadas

```json
{
  "Vds": 200,
  "Id": 9.3,
  "Rds_on": 0.3,
  "Vgs_th": 3.0,
  "Qg": 3.5e-08,
  "Ciss": 5.75e-10,
  "Coss": 8.9e-11,
  "Crss": 2.5e-11
}
```

## Supuestos y límites

Specs extraídas del datasheet (Vds 200 V, Id 9.3 A, Rds_on 0.30 Ω, Ciss 575 pF, Coss 89 pF, Crss 25 pF, Qg 35 nC, Vgs_th 2-4 V). El modelo es de conmutación de primer orden: no modela la curva de salida ni el avalancha.

## Archivos

- `IRF630N.lib` — subckt.
- `test_IRF630N.cir` — testbench de validación.
- `specs.json` — fuente de verdad de los parámetros.

## Cómo validar

```bash
python3 04_Simulacion/modelos/modelo_spice.py validate --mpn IRF630N
```
