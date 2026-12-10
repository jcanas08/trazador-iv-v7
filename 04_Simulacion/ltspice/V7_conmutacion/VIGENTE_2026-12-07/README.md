# Corrida vigente de potencia V7 (2026-12-07)

Netlists ngspice-47 y resultados de la verificación del bloque de potencia. La fuente completa
(scripts, 8 netlists, figuras y CSV) está en `../../potencia_v7/`; aquí se copian los artefactos
principales para la ruta de entrega.

- `carga_base.cir`: carga representativa 10 A/100 V (switch de 5,9 mΩ, shunt 2 mΩ, cable 5 mΩ).
- `seq_10A_100V.cir`: secuencia completa (carga, apertura, descarga por RD 33 Ω).
- `apertura_Rg100_C1e-08.cir`: apertura de Q1 con 30 A, Rg = 100 Ω, cable 1 µH, snubber 10 nF.
- `envelope.csv`: t95/t99/t99.9, puntos y energía de los 8 casos.
- `verificacion_secuencia.csv`: t5 y error contra la exponencial de los 8 casos.
- `apertura_resumen.csv`: Vds máximo vs Rg, snubber e inductancia de cable.
- `carga_envelope.png`, `secuencia_envelope.png`, `apertura_Q1.png`.

Reproducir: `cd ../../potencia_v7 && /usr/bin/python3 calculo_envelope.py &&
/usr/bin/python3 run_secuencia.py && /usr/bin/python3 run_apertura.py && /usr/bin/python3 figuras.py`.
Detalle y límites en `07_Diseno_V7/POTENCIA_VERIFICACION.md`.
