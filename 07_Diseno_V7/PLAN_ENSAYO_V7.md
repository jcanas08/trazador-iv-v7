# Plan de ensayo del prototipo V7-A — 22 puntos

**Versión:** 1.1 · **Fecha:** 2026-12-10 · **Fase:** P1e (plan) / P2 (ejecución) ·
**Base:** P1b/P1c/P1d cerrados (tags `v7-p1b`, `v7-p1c`, `v7-p1d`); placa única
`03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_sch` (275 componentes, 163 redes, ERC 0/0),
BOM unificado de 136 líneas y DFMEA de 14 modos.
**Decisiones madre:** D-032 (plan), D-026 (G con fallback a caracterización), D-023 (ensayo
práctico a 85 V máximo; 100 V solo como límite de diseño), D-027 (pre-compliance, no
certificación), D-018/D-034 (el plan no autoriza fabricar).

**Regla de lectura:** cada punto trae equipo, procedimiento resumido y criterio pasa/falla.
Donde el equipo depende del laboratorio UAM se marca **por confirmar**; no se inventan
recursos ni fechas. Mientras D-026 siga sin patrón con U_G <= 1 % (k=2), todo resultado de
exactitud se declara **caracterización**, no exactitud (fallback D-026 verificado 2026-12-10:
el equipo hallado es UNI-T UT381PV, ±5,0 % rdg + 5 dgts, sin certificado).

**Seguridad (aplica a todos los puntos con banco cargado):** E máx 33 J a 100 V (23,8 J a 85 V);
 Res. 5018/2019 (trabajo con tensión >= 25 V); descarga verificada Vbanco < 5 V antes de tocar;
 EPP dieléctrico. Sin Vbanco < 5 V confirmado no se conecta ni desconecta el panel
 (enclavamiento D-009).

## A. Bring-up y seguridad (A1–A5)

| # | Punto | Equipo | Procedimiento | Pasa / Falla |
|---|---|---|---|---|
| A1 | Inspección y continuidad | Multímetro, lupa | Verificar BOM contra placa, polaridades, cortos entre PANEL+/PGND/GND/+3V3/+12V_SYS sin alimentar | Sin cortos; BOM coincide |
| A2 | Aislamiento control-potencia | Megóhmetro, **por confirmar** laboratorio | 500 VDC entre HGND_I/SRC_COM y GND/PGND, 60 s | Sin ruptura; fuga dentro del criterio del laboratorio; barrera 5 kVrms (AMC3301/AMC1311) y 1,5 kV (DC-DC) intactas |
| A3 | Bleed + testigo + SAFE5 | Fuente DC 0–100 V, multímetro | Cargar banco a 85 V, abrir Q1/Q2, medir caída y testigo | Testigo encendido sobre 5 V; SAFE5 activo con Vbanco < 5 V; descarga por bleed monótona |
| A4 | Secuencia prohibida no alcanzable | Fuente DC, osciloscopio | Forzar combinaciones de CMD_Q1/CMD_Q2/SAFE5/OV/OCP/REV | AND + PNP Q3 impiden Q1∩Q2 y Q1 sin SAFE5/OV/OCP/REV; FSM cae a `safetyStop` |
| A5 | Q1 abierto sin alimentación | Sin fuente | Medir compuerta de Q1A/Q1B sin 12 V y sin comando | UVLO 8 V + pull-down 10 kΩ mantienen Q1 abierto |

## B. Potencia y barrido (B1–B7)

| # | Punto | Equipo | Procedimiento | Pasa / Falla |
|---|---|---|---|---|
| B1 | Carga del banco, 8 casos | Fuente DC programable o panel + carga, osciloscopio + sonda diferencial | t95 en 5 A/60 V, 5 A/100 V, 10 A/60 V, 10 A/100 V, 15 A/60 V, 15 A/100 V, 22,7 V/8,8 A, 40 V/30 A | t95 dentro de 2 % de la integral exacta (8,4–125,5 ms); criterio POTENCIA_VERIFICACION §3 |
| B2 | Descarga del banco | Osciloscopio | Cerrar Q2 con banco a 60 V y 100 V | Vbanco < 5 V en 330–654 ms (< 1 s); exponencial con error <= 1 % en zona V > 5 V |
| B3 | Secuencia completa | Osciloscopio, shunt patrón | 8 casos carga-apertura-descarga | Vbanco < 5 V en < 1 s en los 8 casos; Vpanel final = Voc, Ipanel final = 0 |
| B4 | Puntos por barrido | Prototipo + firmware bring-up | Contar muestras por curva a 64 kSPS en el peor caso (40 V/30 A) | >= 200 puntos (esperado 535; 428 con C −20 %); ventana 5–200 ms, timeout 200 ms |
| B5 | Apertura de Q1 a 30 A | Osciloscopio >= 100 MHz + sonda diferencial, cable <= 2 m/1 µH | Abrir Q1 a 30 A con inductancia nominal y con 5 µH | Vds <= 150 V con 1 µH (esperado 123 V con 110 Ω, 108 V con snubber); con 5 µH se acepta avalancha acotada solo en prototipo |
| B6 | RD y térmica | Termopar, multímetro | 3 ciclos carga/descarga a 100 V; medir Tj carcasa Q1 y RD | RD <= 60 % de 200 W (esperado 50,5 W medios); Tj Q1 < 140 °C (esperado 88,6 °C con disipador 2 K/W) |
| B7 | Caída de Q1 | Fuente DC 30 A, multímetro 4 hilos | Medir Vds Q1A+Q1B a 30 A en frío y en caliente | <= 0,75 V prototipo (aceptado 0,741 V en caliente, D-024); V7-B <= 0,80 V |

## C. Medida y protecciones (C1–C5)

| # | Punto | Equipo | Procedimiento | Pasa / Falla |
|---|---|---|---|---|
| C1 | Calibración de V (dos puntos) | Calibrador o fuente + multímetro 6,5 dígitos, **por confirmar** laboratorio | 0 V y ~85 V en Vpanel y Vbanco; registrar coeficientes | Linealidad dentro de RSS ±0,28 V a 105 V; residuo <= ±0,5 V |
| C2 | Calibración de I (dos puntos) | Fuente de corriente o carga + shunt patrón, **por confirmar** | 0 A y ~30 A por el shunt de 2 mΩ | Residuo dentro del RSS de cadena (≈0,3 % sin calibrar G); Kelvin verificado |
| C3 | OCP a 33,8 A | Fuente DC, osciloscopio | Rampa de corriente hasta disparo | Disparo a 33,8 A ± tolerancia de umbral; Q1 abre en ~8 µs (TLV3201); sin disparo espurio a 30 A sostenidos |
| C4 | OV a 100,0 V | Fuente DC | Rampa de tensión hasta disparo | Disparo a 100,0 V; TVS SMCJ110A intacta (es clamp transitorio, no dump) |
| C5 | Polaridad inversa + banco cargado | Fuente DC, osciloscopio | Panel invertido con banco < 5 V; luego con banco cargado (solo si el enclavamiento existe) | Con banco < 5 V: D_REV clampa, Q1 sostiene ~30 A/20 µs hasta abrir el opto; con banco cargado el enclavamiento impide la conexión (caso 199,4 V, D-009) |

## D. Irradiancia, temperatura e IEC (D1–D3)

| # | Punto | Equipo | Procedimiento | Pasa / Falla |
|---|---|---|---|---|
| D1 | Caracterización con UT381PV | UT381PV del proyecto Pérgola, DS18B20 del prototipo | Curvas de panel real con G y Tc sincronizados por curva | Curvas con metadatos G/T; resultado declarado como caracterización (U(k=2) = 6,62 %, ver §GUM) |
| D2 | Exactitud con patrón (si el laboratorio lo aporta) | Celda de referencia calibrada con certificado vigente + DS18B20, **por confirmar** laboratorio UAM | Calibración de dos puntos de G (oscuridad y ~1000 W/m²); curvas 200–1000 W/m² | U(k=2) <= 3 % en Pmax (con G ±1 % y traslado <= 1,0 % da ≈2,97 %, en el límite; se recalcula con el certificado real); si no hay patrón, este punto no se ejecuta y D-026 se mantiene en fallback |
| D3 | IEC 60904-1 al doble de velocidad | Panel real + patrón de D2 (o UT381PV si D2 no aplica) | Repetir barrido al doble de velocidad de barrido | Diferencia de Pmax por error capacitivo <= 0,5 % |

## E. Pre-compliance EMC (E1–E2, D-027)

| # | Punto | Equipo | Procedimiento | Pasa / Falla |
|---|---|---|---|---|
| E1 | Conducido 150 kHz–30 MHz | LISN + analizador de espectro, **por confirmar** disponibilidad | Barrido conmutando Q1/Q2 a la cadencia de ensayo | Registro de picos contra plantilla CISPR; sin declaración de conformidad; hallazgos van al layout P2 |
| E2 | Radiado 30 MHz–1 GHz | Antenas + analizador, **por confirmar** | Idem E1 | Idem E1 |

22 puntos = 5 + 7 + 5 + 3 + 2. E1/E2 son P2 y solo si hay LISN/antenas; no bloquean el bring-up.

## Presupuesto GUM (resumen)

Cadena V7: shunt 2 mΩ ±0,5 % + AMC3301 (ganancia ±0,2 %, offset) + ADS131M04 (±0,1 %) +
divisor 55:1 0,1 % + DS18B20 (±0,5 °C, γ −0,35 %/°C) + interpolación MPP 0,3 % +
repetibilidad 0,15 % + traslado STC. Resultado final en
`04_Simulacion/potencia_v7/resultados/gum_resultado.json` (script `cadena_medida.py` y GUM P1d).

| Escenario | G | Traslado STC | u_c | U (k=2) | Veredicto |
|---|---|---|---|---|---|
| Caracterización (UT381PV ±5,05 %) | 5,05 % uniforme | 1,5 % | 3,312 % | **6,62 %** | No cumple 3 %; G aporta 77,5 % de la varianza |
| Exactitud (celda calibrada U_G ≤1 %) | 1,0 % uniforme | 1,0 % | 1,49 % | **2,97 %** | En el límite de REQ-MET-04; se recalcula con el certificado real |

Sin celda calibrada con U_G <= 1 % no se declara exactitud. La cadena sola (sin G ni traslado
STC) da U(k=2) = 0,94 %; el shunt aporta < 1 % de la varianza en ambos escenarios: cambiar el
sensor no mueve la aguja mientras G siga en ±5 %.

## Calibración de dos puntos (hoja mínima por canal)

Por canal (Vpanel, Vbanco, I): registrar patrón aplicado, lectura cruda del ADC, fecha, equipo
y certificado usado, operador, coeficientes (offset, ganancia) y residuo máximo. Guardar CSV
crudo + metadatos por curva (V, I, G, T, timestamp). Sin CSV crudo no hay validación (D-007).
