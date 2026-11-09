#!/usr/bin/env python3
"""Renombra los PDFs de la biblioteca al esquema ID_ApellidoAnio_titulo.pdf
y actualiza fichas y symlinks de compatibilidad."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biblioteca as B  # noqa: E402

ORIGEN = Path("/home/jc/Projects/Trazador/06_Investigacion/2026-09_EstadoDelArte_V7/papers")


def main():
    cambios = []
    for ficha in B.recolectar():
        arch = ficha.get("archivo")
        if not arch:
            continue
        viejo = B.BASE / arch
        if not viejo.exists():
            print(f"[aviso] no existe {viejo}")
            continue
        nuevo = B.destino_pdf(ficha["tipo"], ficha["id"], ficha.get("autores", ""),
                              ficha.get("anio", ""), ficha["titulo"])
        if nuevo != viejo:
            viejo.rename(nuevo)
            cambios.append((viejo, nuevo))
        ficha["archivo"] = str(nuevo.relative_to(B.BASE))
        ficha["clave"] = B.clave_bib(ficha)
        B.escribir_ficha(ficha)

    # reapuntar symlinks antiguos
    for link in ORIGEN.glob("*.pdf"):
        if not link.is_symlink():
            continue
        target = Path(link.resolve())
        for viejo, nuevo in cambios:
            if target == viejo:
                link.unlink()
                link.symlink_to(nuevo)
                break

    B.reindexar()
    print(f"Renombrados: {len(cambios)}")
    for v, n in cambios:
        print(f"  {v.name} -> {n.name}")


if __name__ == "__main__":
    main()
