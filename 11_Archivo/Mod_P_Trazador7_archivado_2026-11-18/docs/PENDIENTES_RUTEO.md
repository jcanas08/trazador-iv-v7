# Pendientes de ruteo — Mod_P_Trazador7

La placa está **colocada pero sin rutear**. El DRC reporta 201 `unconnected_items`: es lo
esperado y desaparecen al rutear. Estos son el orden y las restricciones.

## 1. Orden recomendado

### Fase 1 — potencia y alta tensión (primero, marca el espacio)

1. `PANEL+` → F1 → `BANCO+`: pista de **3 mm** mínimo, o mejor un **pour** en las dos capas
   externas. A 30 A, 3 mm de 1 oz da ~1,3 °C de aumento (IPC-2152); 2 mm ya da ~3 °C.
2. `BANCO+` y `BANCO-` entre C1/C2/C3, la TVS, Q1 y Q2: **pour**, no pista.
3. El shunt `RS`: **conexión Kelvin obligatoria**. Las trazas de sentido (`SHUNT_HI`,
   `SHUNT_LO`) salen del centro del pad de potencia, no del borde, y van por dentro del
   área del shunt hasta los 10 Ω del AMC3301. Si se toma la tensión del pad completo, se
   suma la resistencia de la soldadura y el error es del orden del 20 % de la señal.
4. `PGND` y `GND1_HV` como islas locales; unirlas a `GND` en **un solo punto** cada una.

### Fase 2 — cadena de medida (el corazón de la placa)

5. `AMC_INP` / `AMC_INN`: par diferencial de 0,3 mm, misma longitud, sin vías, con guard
   ring conectado a `HGND_I`. Longitud máxima 15 mm.
6. `V_OUTP` / `V_OUTN` e `I_OUTP` / `I_OUTN`: par diferencial de 0,3 mm hacia el ADC,
   simétrico, sin cruzar el plano de `GND`.
7. `AINxP` / `AINxN`: los filtros 1 kΩ + 10 nF deben quedar **a menos de 5 mm** del pin del
   ADS131M04.
8. `CLK_8192`: 33 Ω en serie pegado al oscilador; traza corta (< 20 mm), alejada de las
   conmutaciones.
9. `CAP_ADC`: el 220 nF a menos de 3 mm del pin 18, con vía directa a `GND`.

### Fase 3 — conmutación

10. `GATE_Q1` y `GATE_Q2`: 0,5 mm, longitud < 25 mm, sin cruzar bajo el MOSFET. El lazo
    driver→compuerta→surtidor debe ser el mínimo posible.
11. `+12V_Q1` / `SRC_COM` y `+12V_Q2` / `PGND`: pares de alimentación del driver, 0,5 mm,
    con 100 nF cerámico junto al pin VCC.
12. `MCU_GQ1` / `MCU_GQ2`: señal, 0,25 mm; no hace falta impedancia.

### Fase 4 — digital

13. SPI del ADC (`ADC_SCLK_F`, `ADC_DIN_F`, `ADC_DOUT_F`, `ADC_CS`, `ADC_DRDY`): 0,25 mm,
    en el mismo lado del plano de `GND`, sin vías si se puede.
14. SPI del TFT y microSD: 0,25 mm; el reloj del SD alejado del de la medida.
15. `XTAL_P` / `XTAL_N`: par corto (< 10 mm), guard ring a `GND`, sin cruzar.
16. `I2C_SDA` / `I2C_SCL`: 0,25 mm con pull-ups ya colocados.
17. `RF_IO`: traza de 50 Ω **coplanar** con vías de blindaje a `GND` cada 3 mm; keep-out de
    cobre debajo de la antena. Los valores de la red π se ajustan con VNA en la placa real.

### Fase 5 — planos y acabado

18. Rellenar `GND` en `In1.Cu` y `B.Cu` (ya hay zonas dibujadas; hay que rellenarlas).
19. Revisar que no queden islas de cobre sueltas.
20. Pasar DRC con `--severity-all --refill-zones` hasta 0 violaciones.

## 2. Restricciones que no se pueden violar

| Restricción | Valor | Por qué |
|---|---|---|
| `PANEL+`, `BANCO±` a cualquier otra net | ≥ 1,0 mm | 100 V DC (regla `.kicad_dru` "HV clearance") |
| `GND1_HV`, `+3V3_ISO` a `GND` | ≥ 0,8 mm | barrera funcional |
| Pista de `BANCO±` | ≥ 3,0 mm | 30 A de pulso |
| Vía en la ruta de potencia | ≥ 1,2 mm de diámetro, varias | 30 A no pasan por una vía de 0,6 |
| Cobre a borde | ≥ 0,2 mm | fabricación JLC |
| Serigrafía | texto ≥ 1,0 mm | legibilidad JLC |

## 3. Lo que falta decidir antes de rutear

- **D-013 abierta:** fusible, TVS, RD, bleed y buck de 3,3 V. En esta placa el fusible F1 y
  la TVS D2 están como marcadores (Phoenix 3,81 mm y SMC genérico): hay que sustituirlos por
  la pieza real cuando se cierre D-013.
- **RD externa:** `J_RD` es un conector de 2 pines para conectar la resistencia de descarga
  de 10 Ω/100 W **fuera** de la placa (disipa 33 J). No se puede poner en la PCB sin un
  componente de potencia grande.
- **Banco de condensadores:** van en snap-in de 22 mm de diámetro y 10 mm de paso; la altura
  (≈30 mm) condiciona cualquier carcasa.
- **ESP32-S3:** es el chip desnudo. Antes de rutear hay que decidir si se mantiene así (con
  red π y antena impresa) o se pasa a un módulo WROOM (más simple, pero cambia el esquemático).
