# Requisitos normativos y auditoría metrológica — Trazador I-V V7-A

**Veredicto.** Diseño viable; la teoría tiene tres errores y un presupuesto de incertidumbre que no cumple: (i) el Proc. 1 de IEC 60891:2021 se declara válido a ±30 % cuando la norma fija ±40 %; (ii) `t≈C·Voc/Isc` subestima el barrido ~1,8×; (iii) el §3.5 de `PARAMETROS_PV_PT.md` describe mal los Proc. 2 y 3 y omite el 4; (iv) el presupuesto declarado da U(k=2)=3,9 %, sobre el objetivo <3 %. Son correctas las fórmulas de diodo, FF, Proc. 1, el umbral de 700 W/m² y el ±1 % de 61829.

## 1. Requisitos

| Norma | Exigencia | Cláusula | Estado |
|---|---|---|---|
| 60904-1:2020 | V/I con incertidumbre ≤0,2 % de Voc e Isc; 4 hilos; G 800–1 200 W/m² si se informa a STC; G estable ±1 %; T ≤1 °C; transitorios capacitivos en la incertidumbre (Anexo B) | 4.2 a/d, 4.4, 5 c/d, 6.1 | Verificado (vista previa) |
| 61829:2015 | Trazador autónomo para V, I y P del array; barrido rápido frente a G y lento frente al establecimiento; ±1 % de Voc e Isc con cables independientes (2 hilos solo si el error se incluye); G ≥700 W/m² para STC; T de backsheet ±1 °C (±0,5 °C repetibilidad); registrar G y T; evaluar incertidumbre | 4.1–4.3, 5.3–5.6 | 4.3 y 5.3 verificados |
| 60891:2021 | Cuatro procedimientos: (1) algebraico con Rs, κ, α, β, válido a ±40 % de G2; (2) algebraico con B1/B2 para >±40 %; (3) interpolación entre 2–4 curvas; (4) modelo de un diodo. Estimar la precisión del traslado | 4.1–4.5, 8 | Verificado |
| 62446-1:2016+A1:2018 | Curva I-V de string = ensayo Categoría 2 (Voc, Isc, array, defectos); Anexo D interpreta curvas. Sin exactitud ni nº de puntos | 7.2, Anexo D | Índice verificado |
| 61724-1:2021 | No es norma de trazadores; por analogía: Clase A con irradiancia calibrada (≤2 %, k=2; POA ≤3 %) y T de módulo ±1 °C, resolución ≤0,1 °C | 4, 8, 9.1 | Secundario |
| 61010-1:2010+A1:2016 | No hay CAT específica para FV: la declara el fabricante junto con el PD. A 100 V r.m.s./140 V DC y PD2: 0,13 mm (red ≤150 V) o 0,61 mm (150–300 V). Equipos PV comerciales: CAT III 1000 V DC, PD2 | 6.7, Tabla 6 | Tabla 6 verificada (COR1) |

Ninguna fija mínimo de puntos ni tiempo máximo: la práctica publicada pide ≥50 puntos en 20–100 ms (Cáceres 2020); los 200 del V7 son requisito de diseño.

## 2. Auditoría fórmula por fórmula

| # | Fórmula | Veredicto | Corrección / observación |
|---|---|---|---|
| 1 | Diodo, `Vt=kT/q` | Correcta en célula; incompleta en módulo | En módulo: `exp((V+IRs)/(n·Ns·Vt))`; sin Ns, el ajuste absorbe Ns en n |
| 2 | `FF=Vmpp·Impp/(Voc·Isc)` | Correcta | Usar Voc e Isc de la misma curva |
| 3 | `Rs≈−dV/dI` en Voc; `Rsh≈−dV/dI` en Isc | Rsh correcta; Rs sesgada | `Rs = −dV/dI` en Voc `− Ns·n·Vt/Isc` (n=1,2; 25 °C): 210 mΩ en módulo de 60 células (8,82 A), 185 mΩ en string de 180 (30 A). Usar 60891 Anexo A |
| 4 | Proc. 1 | Ecuación correcta; rango erróneo | Signos, `α=αSTC·G2/GSTC` y `κ·I2·(T2−T1)` correctos. Cambiar ±30 % por **±40 %** (4.1). Si α es relativa: `α=αrel·Isc,STC` |
| 5 | `t≈C·Voc/Isc`; 6 900 µF/100 V/30 A | Subestima | 23 ms supone I constante; con `C≈0,55·t·Isc/Voc`: **42 ms**. `E=½CV²=34,5 J`. 200 puntos exigen 8,7 kS/s a 23 ms (4,8 kS/s a 42 ms); el objetivo de 6 ms exigiría 33 kS/s, fuera del alcance práctico de INA228 por I2C |
| 6 | Doble barrido 0,5 % al doble de velocidad | No verificado | 4.4 exige equivalencia a régimen permanente y considerar transitorios. El 0,5 % es límite de histéresis en fuentes secundarias; «doble velocidad» no confirmado. **[NO VERIFICADO]** |
| 7 | 700 W/m² para STC | Correcta y normativa | 61829 5.3: «at least 700 W/m²» para extrapolar a STC. En laboratorio, 60904-1 4.2 a) exige 800–1 200 |
| 8 | 61829 ±1 %, 4 hilos | Correcta con matiz | Aplica a módulos, strings y arrays; la norma dice «independent leads»; con 2 hilos el error va a la incertidumbre. 60904-1 5 d) exige 0,2 % en laboratorio |
| 9 | Presupuesto GUM | Estructura correcta; no cumple | uc=1,94 %, **U=3,88 %**. Dominan traslado (1,50 %) e irradiancia (1,155 %); shunt 0,30 %. Con G ±1 % y traslado 1,0 %: U=2,44 % |

## 3. Incertidumbre

Tipo A: repetibilidad 0,15 %. Tipo B: shunt 0,5 %→0,289 %; ganancia INA228 0,05 %→0,029 %; offset 1 µV→0,004 %; cuantización 20 bits→0,001 %; divisor 0,1 %→0,058 %; NTC ±1 °C→0,20 % (γ=0,35 %/°C); G ±2 %→1,155 %; traslado 1,5 %; MPP 0,3 %→0,17 %. Cuadratura: uc=1,94 %, U=3,88 %. No se cumple <3 %: hay que calibrar G (≤1 %) y acotar el traslado (≤1 %), no el shunt. Script: `presupuesto_incertidumbre.py` → `incertidumbre.txt`.

## 4. Limitaciones

Normas de pago: solo vistas previas oficiales y fuentes secundarias; lo no visto va como **[NO VERIFICADO]**. Los valores de 61724-1 y el 0,5 % vienen de notas de fabricante y una guía regulatoria india. Sin copias piratas.
