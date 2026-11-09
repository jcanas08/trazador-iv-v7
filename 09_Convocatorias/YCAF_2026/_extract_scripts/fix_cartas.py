# -*- coding: utf-8 -*-
"""Segunda pasada: limpia tokens restantes en C y E, verifica B y D."""
from docx import Document
import re

def fill_para(p, txt):
    if p.runs:
        p.runs[0].text = txt
        for r in p.runs[1:]:
            r.text = ''
    else:
        p.add_run(txt)

def sweep(doc, mapping, default=None):
    """Reemplaza tokens [..] segun mapping; default(None) = dejar intacto."""
    changed = 0
    for p in doc.paragraphs:
        full = ''.join(r.text for r in p.runs)
        tokens = re.findall(r'\[[^\]\n]{1,80}\]', full)
        if not tokens:
            continue
        new = full
        for tok in tokens:
            rep = mapping.get(tok.strip(), default)
            if rep is not None:
                new = new.replace(tok, rep)
                changed += 1
        if new != full:
            fill_para(p, new)
    return changed

GENERIC = {
 '[Año]': '2026',
 '[Nombre completo]': '________',
 '[Número de Cédula]': '________',
 '[C.C. Número]': 'C.C. ________',
 '[Rector / Presidente / Director Executivo / Representante Legal]': 'Representante Legal',
 '[Nombre de la organización]': 'Universidad Autónoma de Manizales (UAM)',
 '[Número de celular]': '________',
 '[Número de contacto]': '________',
 '[Correo electrónico]': '________',
 '[Correo activo]': '________',
 '[Correo electrónico de la Organización]': '________',
}

# ---------- ANEXO C ----------
d = Document('ANEXO-C.-CARTA-AVAL-DE-LA-ORGANIZACION.docx')
toks = set()
for p in d.paragraphs:
    toks.update(re.findall(r'\[[^\]\n]{1,80}\]', p.text))
print('C tokens antes:', sorted(toks))
adult = {
 '[Nombre y apellidos completos]': '(No aplica: se designará solo si hay menores de edad)',
 '[Número de Cédula de Ciudadanía]': '—',
 '[Docente / Gestor Ambiental / Profesional / Líder Comunitario]': '(Por designar, si aplica)',
 '[Perfil profesional o experiencia relacionada]': '(Por designar, si aplica)',
 '[Día]': '4', '[Mes]': 'septiembre',
}
n = sweep(d, {**GENERIC, **adult})
print('C reemplazos:', n)
resto = set()
for p in d.paragraphs:
    resto.update(re.findall(r'\[[^\]\n]{1,80}\]', p.text))
print('C tokens despues:', sorted(resto))
d.save('ANEXO-C.-CARTA-AVAL-DE-LA-ORGANIZACION.docx')

# ---------- ANEXO E ----------
d = Document('ANEXO-E.-CARTA-DE-OMPROMISO-DE-LA-ORGANIZACION.docx')
toks = set()
for p in d.paragraphs:
    toks.update(re.findall(r'\[[^\]\n]{1,80}\]', p.text))
print('E tokens antes:', sorted(toks))
n = sweep(d, {**GENERIC, '[Día]': '4', '[Mes]': 'septiembre'})
print('E reemplazos:', n)
resto = set()
for p in d.paragraphs:
    resto.update(re.findall(r'\[[^\]\n]{1,80}\]', p.text))
print('E tokens despues:', sorted(resto))
d.save('ANEXO-E.-CARTA-DE-OMPROMISO-DE-LA-ORGANIZACION.docx')

# ---------- ANEXO B: verificación de marcas ----------
d = Document('ANEXO-B.-CRONOGRAMA-DE-ACTIVIDADES.docx')
t = d.tables[0]
total = 0
for ri in range(3, 8):
    row = t.rows[ri]
    cols = [ci for ci in range(1, 25) if row.cells[ci].text.strip() == 'X']
    total += len(cols)
    nombre = row.cells[0].text[:45]
    print(f"B fila {ri} ({nombre}...): semanas {cols}")
print('B total marcas:', total)
# headers de mes para confirmar mapeo
hdr = [t.rows[0].cells[c].text.strip() for c in range(1, 25)]
wk  = [t.rows[2].cells[c].text.strip() for c in range(1, 25)]
print('B meses (col1..24):', hdr[:6], '...', hdr[12:16])

# ---------- ANEXO D: solo confirmar tokens personales intactos ----------
d = Document('ANEXO-D.-AUTORIZACION-DE-MENORES.docx')
toks = set()
for p in d.paragraphs:
    toks.update(re.findall(r'\[[^\]\n]{1,80}\]', p.text))
print('D tokens (intencionales, datos personales):', len(toks))
