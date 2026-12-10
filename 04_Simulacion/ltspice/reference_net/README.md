# Netlists de referencia

Estos `.net` son la **referencia canónica verificada** de cada esquemático:
se generaron con LTspice a partir del `.asc` ya redibujado y comprobado. No son
salidas de simulación ni los netlists originales previos al redibujo; los
originales viven en `../_backup_asc_2026-12-10/`.

Las rutas de librería (`C:\users\...`) corresponden a la máquina que generó la
referencia y solo sirven para el comparador; no se usan para simular. No editar
estos archivos a mano: se regeneran desde el `.asc` cuando el cambio sea
deliberado y verificado.

| Referencia | Esquemático |
|---|---|
| `V7_conmutacion_B.net` | `V7_conmutacion/V7_conmutacion_B.asc` |
| `Solar_Panel_Simulation.net` | `Simulation_Solar_Panels/Solar_Panel_Simulation.asc` |
| `Simulation1.net` | `Simulaciones_LTSpice/Simulation_High_side/Simulation1.asc` |
| `Simulation_Complet_Avanced.net` | `Simulaciones_LTSpice/Simulation_Power_Circuit_Mosfet_Complete/Simulation_Complet_Avanced.asc` |
| `Relay_Simulation_Simple_Complete.net` | `Simulation_Power_Circuit_Relay_Complete/Relay_Simulation_Simple_Complete.asc` |
| `Relay_Simulation_Complete_root.net` | `Simulation_Power_Circuit_Relay_Complete/Relay_Simulation_Complete.asc` |
| `Relay_Simulation_Complete_simulaciones.net` | `Simulaciones_LTSpice/Simulation_Power_Circuit_Relay_Complete/Relay_Simulation_Complete.asc` |

## Cómo se usan

`tools/check_all_asc.py` exporta cada `.asc` y lo compara con su referencia.
`tools/qa_asc.py --reference <archivo>` hace lo mismo para un solo esquemático.

Si se cambia un circuito de forma deliberada (nuevo valor, nuevo elemento), hay
que actualizar su referencia **después** de verificar la simulación y dejar
constancia en el commit. Una referencia vieja que ya no coincide es una alarma,
no un estorbo.
