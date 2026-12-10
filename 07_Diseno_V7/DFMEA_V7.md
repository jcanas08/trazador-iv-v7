# DFMEA V7-A — placa única 100 V / 30 A

**Fecha:** 2026-12-10 · **Alcance:** P+S+C+X, prototipo V7-A (IRFP4568, 150 V) y nota V7-B
(IRFP4668, 200 V). **Método:** AIAG-VDA simplificado; S/O/D de 1 a 10; RPN = S×O×D.
**Regla:** un RPN ≥ 80 o S ≥ 9 exige mitigación y ensayo explícito; no se declara "sin riesgo".

| ID | Función / modo de fallo | Efecto | S | Causa | O | Detección | D | RPN | Mitigación | Ensayo |
|---|---|---|---:|---|---:|---|---:|---:|---|---|
| F-01 | Polaridad inversa del panel | Q1/D_REV/banco sufren; riesgo de incendio | 9 | Panel conectado al revés | 4 | REV_FLAG (opto) + D_REV + body diode | 2 | 72 | D_REV MBR30200CT, Q1 body diode, firmware bloquea; V7-B 200 V | Conectar −100 V, 30 A, 20 µs; verificar REV_FLAG y Tj |
| F-02 | Sobretensión del panel >100 V | Q1 en avalancha, banco sobre 100 V | 9 | Panel 2× en serie o transitorio | 3 | OV_OK (TLV3012), SAFE5, TVS SMCJ110A | 3 | 81 | OV a 100,0 V, TVS 1500 W, enclavamiento; tapas 100 V | Barrido 90→110 V; verificar disparo y clamp |
| F-03 | Sobrecorriente >33,8 A | Q1/SHUNT se sobrecalientan | 8 | Corto o MPP mal trackeado | 3 | AMC3301→INA132→TLV3201→AND | 2 | 48 | OCP 33,8 A (12,7 % sobre Isc), AND de compuerta, fusible KLKD030 | Inyectar 35 A, medir t<10 µs y bloqueo |
| F-04 | Ringing/avalancha al abrir Q1 | Vds >150 V, destrucción del FET | 8 | L de cable 1–5 µH, 30 A | 4 | Simulación y TP6 (GATE_Q1) | 3 | 96 | Snubber R53/C73, R_G_OFF 110 Ω, D22, layout corto; V7-B 200 V | Ensayo de apertura 30 A/5 µH; osciloscopio 500 MHz |
| F-05 | Saturación del ADC | Pérdida de la curva I-V | 5 | Vpanel >111,9 V o ganancia alta | 2 | AMC satura antes que ADC; margen 25 % | 2 | 20 | Divisor 55,95:1, AMC3301/1311B, OV a 100 V | Barrido 0–110 V; verificar 0,89 V a 100 V |
| F-06 | Falla de aislamiento | Descarga al operador/PC | 10 | Ruptura de barrera, creepage insuficiente | 2 | ERC/DRC + ensayo de hipot | 3 | 60 | AMC3301/1311B 5 kVrms, GND1_HV separado, ranuras | Hipot 3 kVrms 60 s; inspección de creepage |
| F-07 | Firmware colgado | Q1 queda cerrado, banco se descarga | 7 | Watchdog, tarea bloqueada | 4 | WDT + CMD pull-down + dead-man | 3 | 84 | WDT, CMD_Q1/Q2 con pull-down, SAFE5, reset por hardware | Inyectar bloqueo; verificar Q1 abre <1 s |
| F-08 | microSD corrupta | Pérdida de datos, no de control | 3 | Apagado durante escritura | 5 | CRC/FS, reintento | 4 | 60 | Escritura atómica, buffer, módulo DNP en V7-A | Ciclos de corte; verificar recuperación |
| F-09 | Térmica de Q1/Q2/RD | Tj >140 °C, deriva o fallo | 8 | 11,9 W en Q1, 50,5 W en RD | 3 | NTC/DS18B20 + cálculo | 4 | 96 | Disipador 2 K/W, RD 200 W, ventilación; Tj 88,7–106,8 °C | Termografía a 30 A, 30 min; verificar <140 °C |
| F-10 | Shunt/Kelvin abierto o derivado | Corriente mal medida, OCP ciego | 7 | Soldadura, guard ring, humedad | 3 | TP13/TP14, verificación de cero | 3 | 63 | Shunt 4 terminales, guard ring a HGND_I, NT5, calibración | Inyectar 0/10/30 A, comparar con referencia |
| F-11 | Buck LM5169 0,65 A insuficiente | 3,3 V cae con WiFi, MCU resetea | 6 | Pico de TX >650 mA | 3 | PGOOD_3V3, monitor de rail | 2 | 36 | 22 µF+10 µF, LM5164 como fallback, medir pico | WiFi TX continuo; osciloscopio en +3V3 |
| F-12 | Conector de panel flojo | Arco, resistencia de contacto | 7 | Bornera mal apretada | 3 | Inspección, caída de tensión | 2 | 42 | Bornera 7,62 mm 30 A, par de apriete, strain relief | 30 A, 10 min; medir caída y temperatura |
| F-13 | Driver de compuerta falla | Q1 no abre/cierra | 8 | CA-IS3211, UVLO, 12 V | 2 | PGOOD_12V, TP5/TP6 | 3 | 48 | Driver aislado, UVLO, R_G_OFF, AND | Inyectar fallo de 12 V; verificar Q1 abre |
| F-14 | Banco sobrecargado | Electrolíticos se degradan | 8 | 33 J, ripple, 100 V | 2 | NTC, OV, descarga | 2 | 32 | 3×2200 µF/100 V, bleed 100 kΩ, SMCJ110A | Ciclos de carga/descarga; medir ESR y T |

## Banderas rojas abiertas

1. **F-04 (Vds 150,3 V a 5 µH):** el prototipo IRFP4568 es de 150 V; la simulación muestra
   150,3 V en el peor caso. No hay margen. Mitigación: V7-B con IRFP4668 (200 V), snubber,
   Vbanco<5 V antes de conectar el panel, y ensayo de apertura. **No se declara seguro para
   operación continua a 100 V/30 A con cable de 5 µH hasta el ensayo.**
2. **F-09 (RD 50,5 W medios, 303 W pico):** la RD de 200 W trabaja al 25,3 % medio; el pico de
   303 W dura <1 ms. Requiere disipador y ensayo térmico.
3. **F-11 (LM5169 0,65 A):** el pico de WiFi se estima en 470 mA; margen 28 %. Se mide en P1d
   con el ESP32 transmitiendo; si supera 0,6 A, se vuelve al LM5164 (1 A).
4. **F-01 (polaridad inversa):** el D_REV y el body diode clamps, pero el FET de 150 V ve 199 V
   en la variante B con banco cargado. El V7-B de 200 V es obligatorio para campo.

## Ensayos que cierran el DFMEA

- Apertura 30 A/1 µH y 5 µH con osciloscopio diferencial (F-04).
- Polaridad inversa −100 V/30 A/20 µs (F-01).
- OVP 90→110 V y OCP 30→35 A (F-02/F-03).
- Hipot 3 kVrms 60 s (F-06).
- Térmica 30 A/30 min con termografía (F-09).
- WiFi TX continuo y monitor de +3V3 (F-11).
- Inyección de firmware colgado (F-07).
