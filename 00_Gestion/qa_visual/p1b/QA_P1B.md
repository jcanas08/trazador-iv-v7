# QA visual P1b — esquemático de la placa única

**Fecha:** 2026-12-10 · **Artefacto:** `PDF/Trazador_V7A_Unica.pdf` (10 páginas A1)
**Método:** render 150 dpi con `pdftoppm`, revisión con `vision_analyze` y `vision ask`
(servicio local), recortes a resolución nativa de las zonas densas.

## Cobertura

| Página | Hoja | Revisión |
|---|---|---|
| 1 | Root (diagrama de bloques) | Título, jerarquía y 9 hojas |
| 2 | 01 Divisor de tensión | R1/R2/C1, etiquetas PANEL+/VDIV_MID/GND1_HV |
| 3 | 02 Canal de corriente | Shunt, AMC3301, Kelvin, LDO_OUT, NT5 |
| 4 | 03 Canal de tensión | AMC1311B, divisor, +3V3_ISO_V |
| 5 | 04 ADC | AIN0/1/2/3, V2_ATTP/N, J3 |
| 6 | 05 Reloj y alimentación | Buck 3,3 V, oscilador, PGOOD_3V3 |
| 7 | 06 MCU | GPIO5/35/36/37/38/46, JTAG repurpuesto, USB-C |
| 8 | 07 Potencia | Q5/Q6, banco, descarga, drivers, comparadores, AND |
| 9 | 08 Alimentación | LM5164 12 V, AP2112K, LM66100 |
| 10 | 09 Test points | 16 TP + DS18B20 |

## Checklist

- [x] Símbolos y textos sin solaparse en las zonas revisadas (Q1, banco, buck, LDO/OR, AIN3, GPIO).
- [x] Etiquetas legibles al 100 % en los recortes a resolución nativa; sin texto sobre texto.
- [x] Cables que llegan a pines; uniones y etiquetas en el extremo del cable.
- [x] Sin etiquetas huérfanas: las de una sola aparición son nets de test point o de header DNP,
      triadas en `REVISION_ESQUEMATICO.md`.
- [x] Sin pines flotantes por olvido: los `unconnected-*` del netlist son NC de CI, pines
      SPI de flash interna no usados y XTAL32K (RTC externo por I2C).
- [x] Jerarquía clara: root A1, 9 hojas, páginas 1-10.
- [x] Título, revisión y notas legibles.
- [x] Conectores con orientación y numeración correctas (J10/J11 2P, J12 3P, J4 USB-C, J6-J9).

## Observaciones menores (triadas)

1. Hoja 08: los valores de R39-R46 quedan cerca de las etiquetas verticales; legibles, pero
   densos. Se separan en P2a si el layout lo permite.
2. Hoja 04: las etiquetas V2_ATTP/V2_ATTN tocan el cuerpo de R14/R15; el texto se lee.
3. Hoja 07: la columna de lógica (U10-U12) es densa; las etiquetas no se superponen entre sí.

Ninguna observación afecta la conectividad ni el ERC. No hay defectos bloqueantes.
