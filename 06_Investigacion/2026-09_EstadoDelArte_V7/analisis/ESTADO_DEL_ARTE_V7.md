# Estado del arte — Trazador I-V V7 (síntesis de literatura)

**Fecha:** 2026-09-12 · **Hub:** `10_Investigacion_Literatura/` · **Método:** 3 agentes A2A en paralelo + verificación local.
**Objetivo V7:** auditoría/correcciones de V6 + evolución (capacitivo 6800 µF, XIAO ESP32-C3 + INA228, ≤800 W, error <3 %, <50 USD/placa).

## 1. Inventario verificado

| Recurso | Cantidad | Detalle |
|---|---|---|
| PDFs válidos (`%PDF`) | 22 | 9 M_* (métodos), 6 P_* (parámetros), 5 R_* (proyectos), 2 datasheets TI (INA219/INA228) |
| Documentos únicos | 20 | Duplicados idénticos (md5): `P_lowcost-…` = `R_micromachines2024_…` (De Riso 2024); `M_07_…` = `R_energies2025_…` (Xiao 2025). Se conservan ambas copias para no romper las tablas de los informes. |
| Informes de síntesis | 3 | `metodos/METODOS_MEDICION_IV.md` (12 refs + BibTeX) · `analisis/PARAMETROS_PV_PT.md` (11 refs + BibTeX) · `proyectos/PROYECTOS_SIMILARES.md` (10 refs + BibTeX) |
| Datos crudos | 2 | `analisis/web_raw.json` (1.ª oleada web) + `analisis/arxiv_raw.json` (arXiv, pobre para este tema aplicado) |
| Eliminados | 5 | Restos bot-wall/HTML sin contenido (`T_haliec/jphys/multistring/semrev/sensors`) |
| No descargables (citados, no PDF) | 3 | Spertino 2015 (paywall; preprint iris.polito bloqueado por bot), HardwareX 2022 (anti-bots; datos vía XML Europe PMC), fichas comerciales (solo web) |

## 2. Conclusiones transversales (lo que la literatura dice a V7)

1. **Mantener carga capacitiva.** Es la topología de menor costo y mayor velocidad, dominante en campo; error <3 % demostrado en diseños equivalentes. Regla de dimensionamiento: t ≈ C·Voc/Isc ≥ 20 ms; con 6800 µF el V7 cubre p. ej. 74 Voc/13 Isc en ~39 ms. Reservar MOSFET-lineal/DC-DC para V8 en línea (a 800 W el MOSFET disipa toda la potencia; el buck-boost ~0.92 p.u. en el inductor).
2. **Corrección STC obligatoria (IEC 60891 Proc. 1, IEC 60904 STC).** Sin registrar G y T por curva no hay comparabilidad entre días ni contra datasheet. Forma simplificada (Rs=0, κ=0) si no hay Rs caracterizada; flash indoor solo como validación de laboratorio.
3. **Cadena de medida V7 validada.** INA228 (20 bit, ±1 µV offset, ±0.05 % ganancia, CMRR 154 dB, bus −0.3…+85 V) + shunt ~5 mΩ/5–10 W con Kelvin 4 hilos + promedio 4–16 muestras ⇒ budget total <3 % alcanzable. Calibrar a 2 puntos contra patrón.
4. **Extracción robusta:** Isc/Voc por extrapolación lineal (no punto único), MPP con parábola en (k−1,k,k+1), Rs/Rsh por pendientes con regresión (no derivada punto a punto), remuestreo a V uniforme. A bordo (C3): Isc, Voc, MPP, FF + flags de validez. En PC: filtrado, IEC 60891, ajuste un diodo/Lambert-W, PCA de sombreado.
5. **Diagnóstico exige STC primero:** sombreado = escalones + multipico P-V; bypass en corto = −1/3 Voc; Rsh colapsada = PID (FF −13.7 % típico); Rs alta = pendiente en Voc. Nunca diagnosticar sobre curva cruda.
6. **Posición competitiva:** UAM gana en costo (<50 USD vs 355 €–1152 € académicos, 2400–24000 USD comerciales), potencia (800 W) e INA228+WiFi. Brechas: medición on-line (solo De Riso 2024), STC+piranómetro, dashboard IoT (MQTT/Grafana), protocolo de validación publicable (MAPE/RMSE vs un diodo, N curvas ≥3 irradiancias).

## 3. Requisitos V7 derivados (priorizados)

- **[P1]** Piranómetro/celda de referencia + NTC backsheet; IEC 60891 Proc. 1 en PC; timestamp+G+T por curva.
- **[P1]** Protocolo de validación publicable: calibración contra patrón, MAPE/RMSE, ≥3 irradiancias (estilo ApplSci 2025).
- **[P1]** Corregir bug `temp_C` = 0.000 del CSV V6; verificación de descarga completa previa (Isc sensible a carga residual).
- **[P2]** Muestreo por ΔV/ΔI adaptativo; interpolación parabólica del MPP; flags de barrido válido.
- **[P2]** Protecciones (polaridad, TVS, bleed+relé) y telemetría MQTT ligera sobre el C3.
- **[P3]** Empaque IP67 + MC4, guía de usuario estilo IV Swinger; estudiar desconexión on-line solo para V8.

## 4. Referencias maestras

33 citas IEEE + BibTeX repartidas en los 3 informes (§7/§9/§4 de cada uno). Núcleo mínimo V7: Cox-Warner 1982 (NREL/OSTI) · Spertino 2015 · Zhu-Xiao 2020 · Durán/Morales 2021 (Electronics) · Cáceres 2020 · De Riso 2024 · Xiao 2025 · Piliougine 2024 (IEC 60891) · Casado/HardwareX 2022 · Machado/ApplSci 2025 · González/Sensors 2021 · Li 2023 (Lambert-W) · Fadhel 2019 (PCA sombreado) · Hasan 2022 (PID) · TI INA228/INA219.
