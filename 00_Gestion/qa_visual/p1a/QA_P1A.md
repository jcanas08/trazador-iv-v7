# QA visual P1a — arquitectura y mecánica provisional

**Fecha:** 2026-12-10 · **Artefactos:** `arquitectura_p1.pdf/.png`, `mecanica_p1.pdf/.png` ·
**Herramienta:** servicio `vision` (Atenea) sobre PNG a 300 dpi.

## 1. Diagrama de bloques (`arquitectura_p1`)

### Pasada 1 — hallazgos
- Solape de la caja `RD 33 Ω + Q2` con `Divisor Vbanco`.
- Etiqueta `GATE_Q1/Q2` encima de la caja `SMA`, no sobre la flecha.
- Flecha discontinua de compuerta sin destino claro; cruces sin punto de unión.
- Etiqueta lateral de la isla aislada poco legible.

### Corrección aplicada
- Rejilla fija de 4 columnas × 6 filas, sin cajas flotantes.
- Flechas ortogonales cortas; `GATE_Q1/Q2` por el borde derecho.
- Etiquetas `Vpanel`, `I`, `60 mV`, `Vbanco`, `SPI`, `+3V3`, `+12V_SYS` sobre la flecha.
- Leyenda de colores y trazo discontinuo al pie.

### Pasada 2 — hallazgos
- Sin solapes ni flechas rotas; ambigüedad en la etiqueta `V` y en el origen de `60 mV`.
- `PGND` sin aclarar que es `PANEL−`/`BANCO−`.

### Corrección aplicada
- `V` → `Vpanel`; `I` explícita en la salida del AMC3301.
- `PGND = PANEL− = BANCO−` en la caja.
- Retorno de potencia implícito documentado en el texto; la figura es de bloques, no un esquemático.

### Veredicto final
> «No hay defectos bloqueantes. No se observan solapamientos entre bloques ni flechas cruzando
> cajas. Todas las etiquetas son legibles. Las tres cadenas se distinguen claramente.»

## 2. Plano de planta (`mecanica_p1`)

### Pasada 1 — hallazgos
- Etiqueta `J_SMA` solapada con `ANTENA keep-out`.
- `J_SD`, `J_RTC`, `J_USB`, `J_PANEL`, `J_RD` flotantes sin símbolo de posición.
- Cota `6 mm` huérfana y título solapado.
- H4 dentro del keep-out de antena.
- Texto `B1212S` desbordado; `J_UART` y `J_DS18B20` solapados.

### Corrección aplicada
- Símbolos de conector (rectángulos negros) en la posición real de cada uno.
- Keep-out de antena reducido a 115–140 × 198–224; SMA en el borde, fuera del rayado; H4 fuera.
- Etiquetas H1–H4 dentro del contorno.
- Zona de bucks ampliada a 0–85 mm; `B1212S` con ancho de texto 28 mm.
- Cota de 150/230 mm y nota de agujeros; se eliminó la cota huérfana de 6 mm.

### Pasada 2 — hallazgos
- J_SMA aún dentro del rayado; H4 cortado por el borde; J_USB tocando el canto; J_DS18B20 cerca de H2.

### Corrección aplicada
- Rayado 115–140 × 198–224; SMA en 124–130 × 227–230.
- J_USB 141–148; J_UART 94–108; J_DS18B20 110–120; J_SD 125–141.
- H4 con etiqueta a 138/218, dentro del contorno.

### Veredicto final
> «Los 9 conectores están presentes y con posición clara, ninguno cortado. Los 4 agujeros H1–H4
> están marcados, en esquinas, sin solaparse. No hay etiquetas cortadas ni solapamientos. El
> keep-out de antena no incluye el conector J_SMA. No hay defectos bloqueantes.»

## 3. Hallazgos que pasan a P1b/P2a

| ID | Hallazgo | Acción | Dueño |
|---|---|---|---|
| QA-01 | El plano es provisional; las coordenadas de conectores son supuestos | Confirmar contra huellas reales en P1b | P1b |
| QA-02 | La banda HV/CTRL de 6 mm no tiene cota de ranura en la figura | Añadir cota de ranura y creepage en el DRC de P2a | P2a |
| QA-03 | El bloque de bucks está en la zona HV pero su salida cruza a control | Verificar el punto de cruce y el net tie en P2a | P2a |
| QA-04 | El SMA y el keep-out de antena deben reflejar la huella real | Confirmar huella SMA y keep-out en P1b | P1b |

## 4. Evidencia

- `arquitectura_p1.png` (300 dpi) y `.pdf` vectorial.
- `mecanica_p1.png` (300 dpi) y `.pdf` vectorial.
- Logs de compilación sin `Overfull` en ambas figuras.
