#!/usr/bin/env python3
"""Ingesta en lote de los PDFs descargados por la investigación 2026-11.

- Detecta el DOI en el texto del PDF.
- Si el DOI ya está catalogado, no duplica: deja un symlink al PDF canónico.
- Si no, crea la ficha con metadatos de Crossref, copia el PDF y reemplaza el
  original por un symlink.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biblioteca as B  # noqa: E402

ORIGEN = Path("/home/jc/Projects/Trazador/06_Investigacion/2026-11_Actualizacion_SoA/papers")


def main():
    existentes = B.recolectar()
    por_doi = {f["doi"].lower(): f for f in existentes if f.get("doi") and f.get("archivo")}
    nuevos, duplicados, sin_doi = 0, 0, 0

    for pdf in sorted(ORIGEN.glob("*.pdf")):
        if pdf.is_symlink():
            continue
        texto = B.pdf_texto(pdf, paginas=3)
        doi = B.buscar_doi(texto)
        if doi and doi.lower() in por_doi:
            canon = por_doi[doi.lower()]
            destino = B.BASE / canon["archivo"]
            pdf.unlink()
            pdf.symlink_to(destino)
            print(f"= {pdf.name} -> {canon['id']} (ya catalogado)")
            duplicados += 1
            continue
        meta = {}
        if doi:
            try:
                meta = B.de_crossref(B.crossref(doi))
            except Exception as e:
                print(f"[aviso] Crossref {doi}: {e}", file=sys.stderr)
        if not meta.get("titulo"):
            titulo = texto.strip().splitlines()[0][:140] if texto.strip() else pdf.stem
            meta = {"titulo": titulo, "autores": "", "anio": "", "venue": ""}
        fid = B.siguiente_id("paper")
        ficha = {
            "id": fid, "tipo": "paper", "titulo": meta["titulo"], "autores": meta.get("autores", ""),
            "anio": str(meta.get("anio", "")), "venue": meta.get("venue", ""),
            "volumen": meta.get("volumen", ""), "numero": meta.get("numero", ""),
            "paginas": meta.get("paginas", ""), "doi": doi or "",
            "url": meta.get("url", ""), "sha256": B.sha256(pdf),
            "paginas_pdf": B.pdf_paginas(pdf) or "", "estado": "verificado" if doi else "sin-doi",
            "agregado": "2026-11-09", "uso": "Investigación 2026-11; clasificar al citar",
        }
        destino = B.destino_pdf("paper", fid, ficha["autores"], ficha["anio"], ficha["titulo"])
        if not destino.exists():
            shutil.copy2(pdf, destino)
        ficha["archivo"] = str(destino.relative_to(B.BASE))
        ficha["clave"] = B.clave_bib(ficha)
        B.escribir_ficha(ficha)
        if doi:
            por_doi[doi.lower()] = ficha
        pdf.unlink()
        pdf.symlink_to(destino)
        print(f"+ {fid}  {pdf.name} -> {destino.name}")
        nuevos += 1
        if not doi:
            sin_doi += 1

    B.reindexar()
    print(f"\nNuevos: {nuevos} · duplicados: {duplicados} · sin DOI: {sin_doi}")


if __name__ == "__main__":
    main()
