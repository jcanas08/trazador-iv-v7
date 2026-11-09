# Checklist de cumplimiento normativo — Trazador I-V V7 (Colombia)

**Uso:** marcar cada casilla cuando exista evidencia archivada en el repositorio del proyecto. La columna *Evidencia* define qué documento prueba el cierre. **Prioridad:** A = bloquea fabricación/venta; B = requerido antes de operar en campo o emitir dictámenes; C = recomendable.

## 0. Encuadre regulatorio

- [ ] **A.0.1** Emitir una nota técnica interna que declare el V7 como producto **no clasificado** en la Tabla 2.1.2.1.a del Libro 2 del RETIE, citando el num. 2.1.2.3 (Resolución 40284 de 2026). *Evidencia:* nota firmada + captura de la tabla y del artículo.
- [ ] **A.0.2** Sustituir en toda la documentación la referencia a la Resolución 40117 de 2024 por la **Resolución 40284 de 2026**. *Evidencia:* `grep` sin coincidencias de "40117" en documentos vigentes del proyecto.
- [ ] **A.0.3** Definir por escrito el uso previsto: (a) laboratorio/docencia, (b) servicio de medición a terceros, (c) insumo de dictamen RETIE. La respuesta cambia las obligaciones de los bloques 2 y 5. *Evidencia:* alcance de uso aprobado.
- [ ] **C.0.4** Revisar semestralmente la página RETIE del MinMinas y el Gestor Normativo de la CREG para detectar modificaciones. *Evidencia:* registro de revisión con fecha.

## 1. Diseño y seguridad eléctrica

- [ ] **A.1.1** Verificar que el rango del V7 (0–100 V DC / 0–30 A) esté rotulado en el instrumento junto con la categoría de medida declarada y el grado de contaminación. *Evidencia:* artefacto rotulado + foto.
- [ ] **A.1.2** Aplicar IEC 61010-1 como referencia de seguridad (no hay NTC adoptada): separación, descarga automática, fusible y TVS documentados en el análisis de riesgos. *Evidencia:* matriz de riesgos con cláusulas IEC 61010-1.
- [ ] **A.1.3** Verificar que el banco de 6 900 µF a 100 V descargue por debajo de 30 V en menos de 5 s tras el ensayo, con indicador visible. *Evidencia:* ensayo filmado + medición.
- [ ] **B.1.4** Si se venden cables o conectores MC4 como accesorios FV, exigir NTC 6404:2020 (cable) y NTC 5932:2012 (conector) al proveedor. *Evidencia:* fichas y certificados del proveedor.
- [ ] **B.1.5** Documentar la protección IP65/67 con el método de ensayo de IEC 60529 y el informe del fabricante de la envolvente. *Evidencia:* informe o declaración del proveedor.

## 2. Metrología y trazabilidad

- [ ] **A.2.1** Redactar una **declaración de no sujeción** a control metrológico legal, con el sustento: no existe reglamento técnico metrológico de la SIC ni recomendación OIML aplicable a trazadores I-V. *Evidencia:* declaración + búsqueda documentada en fuentes SIC.
- [ ] **A.2.2** Si el V7 se usará para evaluar conformidad de productos o instalaciones, contratar **calibración trazable** en laboratorio acreditado por ONAC (NTC-ISO/IEC 17025) con patrones del INM. *Evidencia:* certificado con U expandida, k=2 y cadena de trazabilidad.
- [ ] **A.2.3** Definir intervalo de calibración (máximo 12 meses) y criterio de aceptación contra las especificaciones del V7. *Evidencia:* procedimiento de calibración interno.
- [ ] **B.2.4** Participar en una comparación interlaboratorio o ensayo de aptitud con otro trazador o multímetro calibrado. *Evidencia:* informe de comparación.
- [ ] **B.2.5** Si se vende al público como instrumento de uso privado, incorporar la **etiqueta indeleble** en castellano (≥30 % del área, fondo blanco, borde negro) que declare que no está sometido a control metrológico (Res. SIC 64190 de 2015, num. 3.2). *Evidencia:* artefacto gráfico aprobado y foto del instrumento.
- [ ] **C.2.6** Publicar el presupuesto de incertidumbre del V7 conforme a GUM, con las componentes del informe IEC ya auditado. *Evidencia:* hoja de cálculo versionada.

## 3. Uso en laboratorio y en campo (SST)

- [ ] **A.3.1** Clasificar la medición en campo como **trabajo con tensión** (Resolución 5018 de 2019, art. 6: ≥25 V) e incluirla en la matriz de peligros del SG-SST. *Evidencia:* matriz actualizada con el peligro "medición I-V en arreglo energizado".
- [ ] **A.3.2** Escribir el procedimiento de trabajo con tensión específico: conexión/desconexión, verificación de Voc, descarga del banco, delimitación y comunicación. *Evidencia:* procedimiento aprobado y firmado.
- [ ] **A.3.3** Exigir personal competente y autorizado; para estudiantes, supervisión permanente de una persona habilitada (Res. 5018, art. 6, parágrafo). *Evidencia:* registro de autorizaciones y hoja de vida.
- [ ] **A.3.4** Dotar y verificar el EPP del art. 3.16.3 del RETIE: casco aislante, guantes aislantes, gafas UV, botas dieléctricas y protección contra arco eléctrico. *Evidencia:* acta de entrega + prueba de porosidad por jornada.
- [ ] **B.3.5** Ensayo dieléctrico de guantes en laboratorio con aseguramiento metrológico, como mínimo cada seis meses. *Evidencia:* certificado del ensayo.
- [ ] **B.3.6** Si se trabaja sobre cubierta a **más de 2,0 m**, implementar el programa de prevención y protección contra caídas de la Resolución 4272 de 2021: permiso de trabajo en alturas, plan de rescate, aptitud médica y capacitación vigente. *Evidencia:* permiso diligenciado por jornada + certificados.
- [ ] **B.3.7** Suspender la medición con lluvia, niebla o tormenta (RETIE, art. 3.16.3, lit. h). *Evidencia:* cláusula en el procedimiento y registro de condiciones.
- [ ] **C.3.8** Verificar que los estudiantes en práctica estén afiliados a ARL y con examen médico ocupacional vigente. *Evidencia:* certificados.

## 4. Comercialización e importación

- [ ] **A.4.1** Obtener de la DIAN o de un experto aduanero la clasificación definitiva: 9030.89.00.00 (0 %), 9030.84.00.00 (0 %) o 9030.33.00.00 (5 %). *Evidencia:* concepto de clasificación.
- [ ] **A.4.2** Liquidar IVA del 19 %; no invocar la exclusión de la Ley 1715 (el instrumento no es equipo de generación). *Evidencia:* liquidación de tributos.
- [ ] **B.4.3** Confirmar en la VUCE si la subpartida elegida figura en el Anexo 1 de la Resolución 480 de 2020 (RPCAEE) y si se supera el umbral anual. **Pendiente: [NO VERIFICADO]**. *Evidencia:* pantallazo del aplicativo o respuesta de la VUCE.
- [ ] **B.4.4** Si aplica el RPCAEE, inscribirse entre el 2 de mayo y el 31 de octubre y afiliarse a un sistema de recolección de RAEE. *Evidencia:* certificado de inscripción.
- [ ] **B.4.5** Incluir en el manual: información en español, garantía, advertencias de seguridad y responsabilidad de producto (Ley 1480 de 2011). *Evidencia:* manual versión final.
- [ ] **C.4.6** Verificar que el RETIQ no aplica (lista cerrada) y dejar la justificación escrita. *Evidencia:* nota de exclusión.

## 5. Documentación técnica y conformidad

- [ ] **A.5.1** Emitir el expediente técnico del V7: análisis de riesgos, esquemático, BOM, presupuesto de incertidumbre, manual y declaración de conformidad con las normas de referencia (IEC 61010-1, NTC 5678:2025, NTC 5513:2010, NTC 5679:2011). *Evidencia:* carpeta `07_Expediente_Tecnico/`.
- [ ] **B.5.2** Corregir en los informes la referencia "IEC 60904-1:2020" cuando se pretenda invocar la NTC: la adopción nacional es **NTC 5513:2010**. *Evidencia:* informe revisado sin la cita errónea.
- [ ] **B.5.3** Confirmar que el procedimiento de corrección a STC implementado es el **Procedimiento 1** de IEC 60891 y que la NTC 5679:2011 no obliga al 4. *Evidencia:* anexo de trazabilidad método-norma.
- [ ] **B.5.4** Para uso como insumo de dictamen RETIE, alinear el informe con IEC 62446-1 (no adoptada como NTC) y con el Anexo D de interpretación de curvas. *Evidencia:* plantilla de informe.
- [ ] **C.5.5** Si se busca venta en la UE, añadir IEC 61326-1 (EMC) y marcado CE; no exigido en Colombia. *Evidencia:* informe EMC.

## 6. Vigilancia y responsables

- [ ] **B.6.1** Asignar un responsable de asuntos regulatorios con revisión trimestral de: RETIE (MinMinas), resoluciones SIC de metrología, CREG y resoluciones RAEE. *Evidencia:* acta de designación y bitácora.
- [ ] **B.6.2** Registrar las normas de referencia y sus fechas de consulta en `fuentes.csv`, actualizando el estado (vigente/anulada). *Evidencia:* CSV versión 2026-11.
- [ ] **C.6.3** Antes de cada campaña de campo, revisar el checklist y firmar el cierre de los ítems A y B. *Evidencia:* checklist firmado por jornada.

## Bloqueos conocidos (no cerrar el proyecto sin resolverlos)

1. **A.0.1** sin nota de exclusión, cualquier comprador puede exigir certificado RETIE que no existe.
2. **A.2.2** sin calibración trazable, las curvas no sirven como evidencia de conformidad ni para peritajes.
3. **A.3.1–A.3.4** sin procedimiento de trabajo con tensión y EPP, la medición en campo es una actividad de alto riesgo no gestionada.
4. **B.4.3** la duda RAEE solo se cierra consultando el Anexo 1 en la VUCE.
