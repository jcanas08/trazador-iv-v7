# -*- coding: utf-8 -*-
"""Verificacion sustantiva de los 6 anexos: integridad zip + referencias rId + apertura python-docx."""
import zipfile, re, os
from docx import Document

os.chdir(r'C:\Users\JC\Documents\Proyecto_JPCC\Diligenciados')
todo_ok = True
for f in sorted(fn for fn in os.listdir('.') if fn.startswith('ANEXO')):
    z = zipfile.ZipFile(f)
    bad = z.testzip()  # CRC de todas las entradas
    doc = z.read('word/document.xml').decode('utf-8')
    rels = z.read('word/_rels/document.xml.rels').decode('utf-8')
    used = set(re.findall(r'r:(?:id|embed|link)="(rId\d+)"', doc))
    defined = set(re.findall(r'Id="(rId\d+)"', rels))
    unresolved = used - defined
    d = Document(f)  # round-trip completo
    np, nt = len(d.paragraphs), len(d.tables)
    ok = (bad is None) and (not unresolved) and np > 0
    if not ok: todo_ok = False
    print(f"{f}: zip={'OK' if bad is None else 'CRC-FAIL'} | rId sin definir: {sorted(unresolved) if unresolved else 'ninguno'} | parrafos={np} tablas={nt}")
print('\nRESULTADO:', 'LOS 6 ARCHIVOS SON VALIDOS Y CONSISTENTES' if todo_ok else 'REVISAR')
