# -*- coding: utf-8 -*-
"""Diligencia el ANEXO-F (ficha de proyecto) con la propuesta del Trazador I-V."""
from docx import Document
import copy

TITULO = ("Trazador de Curvas I-V Capacitivo: instrumento abierto de bajo costo "
          "para el diagnóstico de instalaciones fotovoltaicas en Manizales")
ORG = "Universidad Autónoma de Manizales (UAM) — Semillero de Energías Renovables"

RESUMEN = ("El proyecto consolida y escala el Trazador de Curvas I-V Capacitivo: un instrumento abierto, portátil y de bajo costo "
 "(menos de USD 50 por placa, frente a los USD 1.000–12.000 de los equipos comerciales) que mide automáticamente la curva "
 "corriente–voltaje de un panel solar fotovoltaico y extrae sus parámetros de salud: Voc, Isc, Vmpp, Impp, Pmax y factor de llenado. "
 "El problema es doble: en Manizales, verificar el desempeño real de las instalaciones solares —que el PIGCC 2050 impulsa como "
 "fuente no convencional de energía— exige equipos de diagnóstico costosos e inaccesibles para comunidades, colegios y pequeños "
 "auto-generadores; y no existe una herramienta didáctica local que forme jóvenes en diagnóstico de energía renovable. La solución, "
 "desarrollada por tres jóvenes del Semillero de Energías Renovables de la UAM y ya validada en campo con un panel de 150 W, usa un "
 "capacitor como carga electrónica: al cargarse recorre naturalmente todos los puntos de la curva I-V en milisegundos, que un sensor "
 "INA228 y un ESP32-C3 muestrean y procesan, con aislamiento galvánico, almacenamiento MicroSD y reportes automáticos desde el software "
 "TrazadorIV Analyzer. Con la subvención (categoría Crece), el equipo fabricará cuatro unidades nuevas, caracterizará en campo al menos "
 "quince instalaciones fotovoltaicas del municipio entregando un reporte I-V por instalación, capacitará a sesenta jóvenes mediante dos "
 "talleres y publicará un kit didáctico abierto (manual, guía de aula y datos anonimizados). El impacto es medible: costo de diagnóstico "
 "reducido entre 20 y 240 veces, instalaciones verificadas que apoyan la medida 12 del PIGCC (eficiencia energética y fuentes no "
 "convencionales) y una generación joven formada en acción climática (medida 18). Beneficiarios directos: los tres jóvenes líderes, los "
 "sesenta capacitados y los propietarios de las instalaciones diagnosticadas; indirectos: la comunidad manizaleña que adopta energía "
 "solar con herramientas locales de verificación.")

JUSTIF = ("Situación identificada: las instalaciones solares crecen en Manizales, pero verificar su desempeño real exige trazadores de "
 "curvas I-V comerciales de USD 1.000 a USD 12.000, inaccesibles para comunidades, instituciones educativas y pequeños auto-generadores; "
 "los paneles degradados solo se detectan cuando la generación ya cayó. Relación con el cambio climático en Manizales: el sector energía "
 "estacionaria aporta el 24 % de las emisiones de GEI del municipio y, según el escenario tendencial del PIGCC 2050, crecería 68 % hacia "
 "2050; la medida 12 (eficiencia energética y fuentes no convencionales) exige nuevas tecnologías que apoyen la generación solar y su "
 "línea base de auto-generadores. Evidencias y antecedentes: el prototipo (hardware v6) fue diseñado y construido por los tres jóvenes "
 "autores en el Semillero de Energías Renovables de la UAM, validado en campo con un panel de 150 W (RESUN PF150P) con resultados "
 "coherentes con las curvas teóricas, y presentado en el XVIII RREDSI Nodo Caldas. Importancia para la comunidad: pone el diagnóstico "
 "fotovoltaico al alcance de todos a <USD 50 por placa, habilita el mantenimiento predictivo de instalaciones y forma jóvenes en "
 "acción climática con una herramienta práctica y abierta.")

OG = ("Consolidar y escalar el trazador de curvas I-V capacitivo —instrumento abierto de bajo costo (<USD 50 por placa) desarrollado por "
 "jóvenes del Semillero de Energías Renovables de la UAM— mediante la fabricación y verificación de nuevas unidades, la caracterización "
 "en campo de instalaciones fotovoltaicas del municipio y la formación de jóvenes en diagnóstico solar, para aportar a la medida 12 "
 "(eficiencia energética y fuentes no convencionales) y a la medida 18 (cultura ambiental territorial) del PIGCC Manizales por la "
 "Acción Climática 2050.")

OES = [
 "1. Fabricar y verificar cuatro unidades del trazador I-V (hardware v6, con aislamiento galvánico), documentando un costo unitario inferior a USD 50.",
 "2. Caracterizar en campo al menos diez instalaciones fotovoltaicas de Manizales (más tres ensayos de laboratorio y dos de contrastación), generando un reporte de curva I-V por instalación con Voc, Isc, Vmpp, Impp, Pmax y factor de llenado.",
 "3. Capacitar al menos sesenta jóvenes en el uso del instrumento y la interpretación de curvas I-V mediante dos talleres y la entrega del kit didáctico.",
 "4. Publicar el manual técnico, la guía de aula y los datos anonimizados en un repositorio abierto para su replicabilidad por otros semilleros y comunidades.",
]

DESCRIPCION = ("Cómo se desarrollará: (1) adquisición y fabricación/ensamble de 4 unidades del trazador (hardware v6: XIAO ESP32-C3, "
 "sensor INA228, aislamiento galvánico, MicroSD, OLED); (2) validación y contrastación en el laboratorio de la UAM con un multímetro de "
 "referencia (meta: error < 3 %, MPP ± 0,3 %); (3) caracterización en campo de instalaciones fotovoltaicas en comunas y veredas de "
 "Manizales, con un reporte I-V por instalación; (4) dos talleres de formación juvenil y publicación del kit didáctico abierto; "
 "(5) informe de avance (15-feb-2027), divulgación e informe final (15-abr-2027). "
 "Metodología: carga capacitiva — al conectar un capacitor descargado al panel, este se carga de 0 V a Voc recorriendo naturalmente "
 "todos los puntos de la curva I-V en milisegundos; el INA228 (ADC de 20 bits) muestrea durante la carga y el ESP32-C3 procesa, almacena "
 "(CSV) y transmite los datos; el software TrazadorIV Analyzer filtra anomalías, suaviza la curva y genera reportes automáticos. "
 "Actividades principales: compras, ensamble, calibración, salidas de campo, talleres, publicación del kit y divulgación (detalle "
 "semanal en el Anexo B). Innovación: instrumento abierto a <USD 50/placa frente a USD 1.000–12.000 comerciales, con aislamiento "
 "galvánico y análisis automático; íntegramente diseñado y construido por jóvenes, replicable por otros semilleros y comunidades.")

BENEF = ("Beneficiarios directos: 3 jóvenes líderes del proyecto (Juan Esteban Cañas Gómez, Iván Alberto Arias Galvis y Juan Camilo "
 "Velásquez Micolta, Semillero de Energías Renovables — UAM); 60 jóvenes capacitados en dos talleres; propietarios/administradores de "
 "las 10+ instalaciones fotovoltaicas caracterizadas en comunas/corregimientos por definir según el mapeo de campo. "
 "Beneficiarios indirectos: la comunidad de las comunas/veredas donde se ejecuten las mediciones; el Semillero de Energías Renovables "
 "y futuros estudiantes de la UAM, que recibirán el kit didáctico abierto; la comunidad manizaleña interesada en energía solar, que "
 "dispondrá de evidencia pública de desempeño de instalaciones FV y de un instrumento replicable de bajo costo.")

RESULTADOS = [
 ("Fabricar, ensamblar y verificar 4 unidades del trazador I-V", "Número de placas operativas y verificadas en laboratorio", "4"),
 ("Caracterizar instalaciones fotovoltaicas de Manizales", "Número de curvas I-V medidas y reportadas (10+ en campo, 3 laboratorio, 2 contrastación)", "15"),
 ("Capacitar jóvenes en diagnóstico solar", "Número de asistentes registrados en 2 talleres", "60"),
 ("Publicar kit didáctico abierto (manual + guía de aula + datos)", "Publicación en repositorio abierto", "1"),
 ("Informes de avance y final con indicadores y evidencias", "Entregas en fecha (15-feb-2027 y 15-abr-2027)", "2"),
]

d = Document('ANEXO-F.-FICHA-PROYECTO.docx')

def fill_para(p, txt):
    if p.runs:
        p.runs[0].text = txt
        for r in p.runs[1:]:
            r.text = ''
    else:
        p.add_run(txt)

def append_cell(cell, txt):
    cell.add_paragraph(txt)

t0, t1 = d.tables[0], d.tables[1]

# --- Tabla 1: organización y participantes ---
fill_para(t0.rows[0].cells[1].paragraphs[0], ORG)
fill_para(t0.rows[1].cells[1].paragraphs[0], "Juan Esteban Cañas Gómez — C.C. 1114151260 — edad: 24 (por confirmar)")
fill_para(t0.rows[2].cells[1].paragraphs[0], "Iván Alberto Arias Galvis — C.C. ________ — edad: ____")
fill_para(t0.rows[3].cells[1].paragraphs[0], "Juan Camilo Velásquez Micolta — C.C. ________ — edad: ____")
fill_para(t0.rows[4].cells[1].paragraphs[0], "(Cupo disponible — el equipo se presenta con 3 integrantes)")
fill_para(t0.rows[5].cells[1].paragraphs[0],
          "(No aplica si todos son mayores de 18; de lo contrario: docente asesor del Semillero de Energías Renovables — por designar por la UAM)")

# --- Tabla 2: contenido ---
fill_para(t1.rows[0].cells[1].paragraphs[0], TITULO)
fill_para(t1.rows[2].cells[2].paragraphs[0], "X")  # Crece
fill_para(t1.rows[4].cells[1].paragraphs[0],
 "Principal: COMPONENTE 12 — EFICIENCIA ENERGÉTICA Y FUENTES NO CONVENCIONALES (mitigación): el trazador habilita el diagnóstico, la "
 "verificación de desempeño y el mantenimiento predictivo de instalaciones fotovoltaicas, apoyando las metas de la medida (línea base de "
 "pequeños generadores, auto-generadores conectados a la red, granja solar). Complementario: COMPONENTE 18 — CULTURA AMBIENTAL "
 "TERRITORIAL EN CAMBIO CLIMÁTICO: talleres, kit didáctico abierto y formación juvenil.")
fill_para(t1.rows[5].cells[1].paragraphs[0],
 "ODS 7 (Energía asequible y no contaminante, meta 7.b); ODS 13 (Acción por el Clima, meta 13.3 — educación y sensibilización); "
 "ODS 4 (Educación de calidad, articulación con semilleros); ODS 12 (meta 12.8, información para el desarrollo sostenible).")
fill_para(t1.rows[8].cells[2].paragraphs[0], "X")  # Mitigación

append_cell(t1.rows[9].cells[1], "RESPUESTA: " + RESUMEN)
append_cell(t1.rows[10].cells[1], "RESPUESTA: " + JUSTIF)
append_cell(t1.rows[11].cells[1], "RESPUESTA: " + OG)
for oe in OES:
    append_cell(t1.rows[12].cells[1], oe)
append_cell(t1.rows[13].cells[1], "RESPUESTA: " + DESCRIPCION)
append_cell(t1.rows[14].cells[1], "RESPUESTA: " + BENEF)

# --- Resultados esperados: reemplazar 2 filas ejemplo + agregar 3 ---
for i, (prod, ind, meta) in enumerate(RESULTADOS):
    if i < 2:
        row = t1.rows[16 + i]
        for ci, v in enumerate((prod, ind, meta)):
            fill_para(row.cells[ci].paragraphs[0], v)
    else:
        new_tr = copy.deepcopy(t1.rows[17]._tr)
        t1._tbl.append(new_tr)
        row = t1.rows[-1]
        for ci, v in enumerate((prod, ind, meta)):
            fill_para(row.cells[ci].paragraphs[0], v)

d.save('ANEXO-F.-FICHA-PROYECTO.docx')
print("F ok | filas tabla2:", len(t1.rows))
