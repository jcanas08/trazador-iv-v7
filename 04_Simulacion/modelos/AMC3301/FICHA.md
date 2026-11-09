# AMC3301 — modelo SPICE

| Campo | Valor |
|---|---|
| Familia | amplificador |
| Fabricante | Texas Instruments |
| LCSC | C2869778 |
| Datasheet | 05_Biblioteca/datasheets/D-0004_instruments2021_amc3301-reinforced-isolated-amplifier-with-in.pdf |
| Confianza | B |
| Generado | 2026-11-09 |

## Specs usadas

```json
{
  "Ganancia": 8.2,
  "BW_Hz": 334000,
  "Rout": 100,
  "Vin_max": 0.25,
  "Aislamiento_kVrms": 4.25
}
```

## Supuestos y límites

Modelo diferencial de primer orden: ganancia 8.2, BW 334 kHz. No modela el DC/DC integrado ni el aislamiento (eso es layout, no SPICE). La entrada se limita a ±250 mV; fuera de ese rango el modelo sigue lineal, así que no usar para saturación.

## Archivos

- `AMC3301.lib` — subckt.
- `test_AMC3301.cir` — testbench de validación.
- `specs.json` — fuente de verdad de los parámetros.

## Cómo validar

```bash
python3 04_Simulacion/modelos/modelo_spice.py validate --mpn AMC3301
```
