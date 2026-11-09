#!/usr/bin/env python3
"""Biblioteca del Trazador I-V — gestor de fichas, catálogo y BibTeX.

Fuente de verdad: un archivo Markdown con frontmatter YAML por documento en
05_Biblioteca/fichas/. CATALOGO.csv, BIBLIOGRAFIA.bib e INDICE.md se generan
desde las fichas (no se editan a mano).

Uso:
    python3 biblioteca.py add --pdf RUTA [--tipo paper|datasheet|norma|otro]
                              [--titulo ...] [--autores ...] [--anio ...]
                              [--venue ...] [--doi ...] [--url ...] [--uso ...]
    python3 biblioteca.py add-doi DOI [--tipo ...] [--uso ...]
    python3 biblioteca.py reindex
    python3 biblioteca.py check
    python3 biblioteca.py list [--tipo ...]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PAPERS = BASE / "papers"
DATASHEETS = BASE / "datasheets"
NORMAS = BASE / "normas"
FICHAS = BASE / "fichas"
CATALOGO = BASE / "CATALOGO.csv"
BIB = BASE / "BIBLIOGRAFIA.bib"
INDICE = BASE / "INDICE.md"

PREFIJO = {"paper": "P", "datasheet": "D", "norma": "N", "otro": "X"}


# ---------------------------------------------------------------- utilidades
def slug(texto: str, maxlen: int = 60) -> str:
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    texto = re.sub(r"[^a-zA-Z0-9]+", "-", texto).strip("-").lower()
    return texto[:maxlen].rstrip("-")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def pdf_paginas(path: Path) -> int | None:
    try:
        out = subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True, timeout=30).stdout
        m = re.search(r"^Pages:\s+(\d+)", out, re.M)
        return int(m.group(1)) if m else None
    except Exception:
        return None


def pdf_texto(path: Path, paginas: int = 2) -> str:
    try:
        out = subprocess.run(
            ["pdftotext", "-f", "1", "-l", str(paginas), "-layout", str(path), "-"],
            capture_output=True, text=True, timeout=60,
        ).stdout
        return out
    except Exception:
        return ""


def buscar_doi(texto: str) -> str | None:
    m = re.search(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", texto)
    return m.group(0).rstrip(".,;)") if m else None


def crossref(doi: str) -> dict:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="")
    req = urllib.request.Request(url, headers={"User-Agent": "Atenea-Biblioteca/1.0 (mailto:juane.canasg@autonoma.edu.co)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["message"]


def de_crossref(msg: dict) -> dict:
    autores = []
    for a in msg.get("author", []):
        nombre = " ".join(x for x in [a.get("given"), a.get("family")] if x)
        if nombre:
            autores.append(nombre)
    anio = None
    for campo in ("published-print", "published-online", "issued", "created"):
        if msg.get(campo, {}).get("date-parts"):
            anio = msg[campo]["date-parts"][0][0]
            break
    return {
        "titulo": re.sub(r"\s+", " ", (msg.get("title") or [""])[0]).strip(),
        "autores": "; ".join(autores),
        "anio": anio or "",
        "venue": (msg.get("container-title") or [""])[0] or msg.get("publisher", ""),
        "doi": msg.get("DOI", ""),
        "url": msg.get("URL", ""),
        "volumen": msg.get("volume", ""),
        "numero": msg.get("issue", ""),
        "paginas": msg.get("page", ""),
    }


def bibtex_de(ficha: dict) -> str:
    clave = ficha["clave"]
    tipo = "article" if ficha["tipo"] == "paper" else ("manual" if ficha["tipo"] == "datasheet" else "misc")
    campos = []
    if ficha.get("autores"):
        campos.append(("author", ficha["autores"].replace(";", " and")))
    campos.append(("title", "{" + ficha["titulo"].replace("{", "").replace("}", "") + "}"))
    if ficha.get("venue"):
        campos.append(("journal" if tipo == "article" else "organization", ficha["venue"]))
    if ficha.get("anio"):
        campos.append(("year", str(ficha["anio"])))
    if ficha.get("volumen"):
        campos.append(("volume", str(ficha["volumen"])))
    if ficha.get("numero"):
        campos.append(("number", str(ficha["numero"])))
    if ficha.get("paginas"):
        campos.append(("pages", str(ficha["paginas"])))
    if ficha.get("doi"):
        campos.append(("doi", ficha["doi"]))
    if ficha.get("url"):
        campos.append(("url", ficha["url"]))
    if ficha.get("archivo"):
        campos.append(("note", "PDF local: " + ficha["archivo"]))
    cuerpo = ",\n".join(f"  {k:<12} = {{{v}}}" for k, v in campos)
    return f"@{tipo}{{{clave},\n{cuerpo}\n}}\n"


def leer_ficha(path: Path) -> dict:
    texto = path.read_text(encoding="utf-8")
    if not texto.startswith("---"):
        raise ValueError(f"Ficha sin frontmatter: {path}")
    _, fm, cuerpo = texto.split("---", 2)
    datos = {}
    for linea in fm.strip().splitlines():
        if ":" not in linea:
            continue
        k, v = linea.split(":", 1)
        v = v.strip()
        if v.startswith('"') and v.endswith('"'):
            v = v[1:-1]
        datos[k.strip()] = v
    datos["_cuerpo"] = cuerpo.strip()
    datos["_path"] = str(path)
    return datos


def escribir_ficha(ficha: dict) -> Path:
    FICHAS.mkdir(parents=True, exist_ok=True)
    path = FICHAS / f"{ficha['id']}.md"
    orden = ["id", "tipo", "titulo", "autores", "anio", "venue", "volumen", "numero",
             "paginas", "doi", "url", "archivo", "sha256", "paginas_pdf", "estado",
             "agregado", "uso", "clave"]
    lineas = ["---"]
    for k in orden:
        if ficha.get(k) not in (None, ""):
            v = str(ficha[k]).replace('"', "'")
            lineas.append(f'{k}: "{v}"')
    for k, v in ficha.items():
        if k not in orden and not k.startswith("_") and v not in (None, ""):
            lineas.append(f'{k}: "{str(v).replace(chr(34), chr(39))}"')
    lineas.append("---")
    lineas.append("")
    lineas.append(f"# {ficha.get('titulo','(sin título)')}")
    lineas.append("")
    if ficha.get("uso"):
        lineas.append(f"**Uso en el proyecto:** {ficha['uso']}")
        lineas.append("")
    if ficha.get("_cuerpo"):
        lineas.append(ficha["_cuerpo"])
        lineas.append("")
    path.write_text("\n".join(lineas), encoding="utf-8")
    return path


def siguiente_id(tipo: str) -> str:
    pre = PREFIJO.get(tipo, "X")
    existentes = []
    for p in FICHAS.glob(f"{pre}-*.md"):
        m = re.match(rf"{pre}-(\d+)", p.stem)
        if m:
            existentes.append(int(m.group(1)))
    return f"{pre}-{(max(existentes) + 1) if existentes else 1:04d}"


def primer_apellido(autores: str) -> str:
    """Devuelve el apellido del primer autor. Acepta 'Apellido, Nombre; ...' y 'Nombre Apellido'."""
    primero = (autores or "").split(";")[0].strip()
    if not primero:
        return "Anon"
    if "," in primero:
        return primero.split(",")[0].strip()
    return primero.split()[-1]


def destino_pdf(tipo: str, ficha_id: str, autores: str, anio: str, titulo: str) -> Path:
    carpeta = {"paper": PAPERS, "datasheet": DATASHEETS, "norma": NORMAS}.get(tipo, PAPERS)
    carpeta.mkdir(parents=True, exist_ok=True)
    primer = primer_apellido(autores)
    nombre = f"{ficha_id}_{slug(primer, 20)}{anio}_{slug(titulo, 45)}.pdf"
    return carpeta / nombre


def clave_bib(ficha: dict) -> str:
    primer = primer_apellido(ficha.get("autores", ""))
    primer = re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", primer).encode("ascii", "ignore").decode())
    palabras = re.findall(r"[A-Za-z]{4,}", ficha.get("titulo", ""))
    stop = {"para", "with", "from", "photovoltaic", "curve", "tracer", "based", "using", "design", "study"}
    clave = next((w.lower() for w in palabras if w.lower() not in stop), "doc")
    return f"{primer}{ficha.get('anio','')}{clave}"


# ---------------------------------------------------------------- comandos
def cmd_add(args):
    src = Path(args.pdf).expanduser().resolve()
    if not src.exists():
        sys.exit(f"No existe: {src}")
    tipo = args.tipo
    ficha_id = siguiente_id(tipo)
    h = sha256(src)
    for f in recolectar():
        if f.get("sha256") == h:
            print(f"Duplicado exacto de {f['id']}: {f.get('titulo','')}")
            return
    texto = pdf_texto(src)
    doi = args.doi or buscar_doi(texto)
    meta = {}
    if doi:
        try:
            meta = de_crossref(crossref(doi))
        except Exception as e:
            print(f"[aviso] Crossref falló para {doi}: {e}", file=sys.stderr)
    titulo = args.titulo or meta.get("titulo") or (texto.strip().splitlines()[0] if texto.strip() else src.stem)
    autores = args.autores or meta.get("autores", "")
    anio = str(args.anio or meta.get("anio", "") or "")
    venue = args.venue or meta.get("venue", "")
    ficha = {
        "id": ficha_id, "tipo": tipo, "titulo": titulo, "autores": autores, "anio": anio,
        "venue": venue, "volumen": meta.get("volumen", ""), "numero": meta.get("numero", ""),
        "paginas": meta.get("paginas", ""), "doi": doi or "", "url": args.url or meta.get("url", ""),
        "sha256": sha256(src), "paginas_pdf": pdf_paginas(src) or "",
        "estado": "verificado" if doi else "sin-doi",
        "agregado": date.today().isoformat(), "uso": args.uso or "",
    }
    dst = destino_pdf(tipo, ficha_id, autores, anio, titulo)
    if not dst.exists():
        shutil.copy2(src, dst)
    ficha["archivo"] = str(dst.relative_to(BASE))
    ficha["clave"] = clave_bib(ficha)
    escribir_ficha(ficha)
    print(f"{ficha_id} -> {ficha['archivo']}")
    reindexar()


def cmd_add_doi(args):
    msg = crossref(args.doi)
    meta = de_crossref(msg)
    tipo = args.tipo
    ficha_id = siguiente_id(tipo)
    ficha = {
        "id": ficha_id, "tipo": tipo, "titulo": meta["titulo"], "autores": meta["autores"],
        "anio": str(meta["anio"]), "venue": meta["venue"], "volumen": meta.get("volumen", ""),
        "numero": meta.get("numero", ""), "paginas": meta.get("paginas", ""),
        "doi": meta["doi"], "url": meta.get("url", ""), "archivo": "",
        "sha256": "", "estado": "solo-metadatos",
        "agregado": date.today().isoformat(), "uso": args.uso or "",
    }
    ficha["clave"] = clave_bib(ficha)
    escribir_ficha(ficha)
    print(f"{ficha_id} (sin PDF) {ficha['titulo']}")
    reindexar()


def recolectar() -> list[dict]:
    fichas = []
    if FICHAS.exists():
        for p in sorted(FICHAS.glob("*.md")):
            try:
                fichas.append(leer_ficha(p))
            except Exception as e:
                print(f"[aviso] ficha ilegible {p}: {e}", file=sys.stderr)
    return fichas


def reindexar():
    fichas = recolectar()
    campos = ["id", "tipo", "anio", "autores", "titulo", "venue", "doi", "archivo", "estado", "uso"]
    with open(CATALOGO, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        for x in fichas:
            w.writerow({k: x.get(k, "") for k in campos})
    with open(BIB, "w", encoding="utf-8") as f:
        f.write("% Biblioteca Trazador I-V — generado por biblioteca.py\n\n")
        for x in fichas:
            if x.get("titulo"):
                f.write(bibtex_de(x) + "\n")
    lineas = ["# Biblioteca del Trazador I-V", "",
              f"Documentos catalogados: **{len(fichas)}**. Generado el {date.today().isoformat()}.", "",
              "| ID | Año | Tipo | Título | Uso |", "|---|---|---|---|---|"]
    for x in sorted(fichas, key=lambda z: (z.get("tipo", ""), z.get("anio", ""))):
        lineas.append(f"| {x['id']} | {x.get('anio','')} | {x.get('tipo','')} | {x.get('titulo','')} | {x.get('uso','')[:80]} |")
    INDICE.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"Catálogo: {len(fichas)} documentos -> {CATALOGO.name}, {BIB.name}, {INDICE.name}")


def cmd_check(_args):
    fichas = recolectar()
    faltan, malos = [], []
    for x in fichas:
        arch = x.get("archivo")
        if not arch:
            continue
        p = BASE / arch
        if not p.exists():
            faltan.append((x["id"], arch))
        elif x.get("sha256") and sha256(p) != x["sha256"]:
            malos.append((x["id"], arch))
    print(f"Fichas: {len(fichas)} · PDFs ausentes: {len(faltan)} · hash distinto: {len(malos)}")
    for i, a in faltan:
        print(f"  FALTA {i}: {a}")
    for i, a in malos:
        print(f"  HASH  {i}: {a}")
    return 1 if (faltan or malos) else 0


def cmd_list(args):
    for x in recolectar():
        if args.tipo and x.get("tipo") != args.tipo:
            continue
        print(f"{x['id']}  {x.get('anio',''):>4}  {x.get('tipo',''):<9} {x.get('titulo','')[:90]}")


def main():
    ap = argparse.ArgumentParser(description="Biblioteca del Trazador I-V")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--pdf", required=True)
    a.add_argument("--tipo", default="paper", choices=list(PREFIJO))
    for opt in ("titulo", "autores", "venue", "doi", "url", "uso"):
        a.add_argument(f"--{opt}", default="")
    a.add_argument("--anio", default="")
    a.set_defaults(func=cmd_add)
    d = sub.add_parser("add-doi")
    d.add_argument("doi")
    d.add_argument("--tipo", default="paper", choices=list(PREFIJO))
    d.add_argument("--uso", default="")
    d.set_defaults(func=cmd_add_doi)
    r = sub.add_parser("reindex")
    r.set_defaults(func=lambda _a: reindexar())
    c = sub.add_parser("check")
    c.set_defaults(func=cmd_check)
    l = sub.add_parser("list")
    l.add_argument("--tipo", default="")
    l.set_defaults(func=cmd_list)
    args = ap.parse_args()
    sys.exit(args.func(args) or 0)


if __name__ == "__main__":
    main()
