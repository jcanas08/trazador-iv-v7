# Modelos de simulación

Modelos reutilizables para ngspice/LTspice:

| Archivo | Contenido | Estado |
|---|---|---|
| `panel_fv.lib` | Subcircuito de panel de un diodo parametrizable (Isc, Voc, Rs, Rsh) | pendiente |
| `rele_hf105f.lib` | Bobina + contacto con retardo y rebote | pendiente |
| `scr_25tts16.lib` | SCR con dv/dt y latch | pendiente |
| `amc3301.lib` | Amplificador aislado behavioral (G=8,2, BW 334 kHz) | pendiente |
| `dcdc_aislado.lib` | DC-DC aislado con rizado | pendiente |

Mientras no existan, el testbench `../ngspice/v7_banco_capacitivo/barrido_capacitivo.cir` tiene el
modelo de panel embebido, y `spice/scripts/pv_sweep.py` lo genera parametrizado.
