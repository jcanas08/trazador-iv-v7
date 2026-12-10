#!/usr/bin/env python3
"""Genera el paquete de fabricación V7-A (sin ordenar ni pagar).

Salidas en 03_Hardware/V7/placa_unica/Manufacturing/:
  gerbers/  Gerbers + drill + job
  BOM_JLCPCB_V7A.csv
  CPL_JLCPCB_V7A.csv
  Trazador_V7A_Unica.step
  top.png / bottom.png
  GERBERS_V7A.zip
  PEDIDO_LISTO.md
  VERIFICACION_FAB.md

El script se niega a generar un paquete "listo" si el DRC tiene violaciones o
quedan objetos sin conectar, salvo --force. No sube nada a JLCPCB.
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path("/home/jc/Projects/Trazador")
PCB = ROOT / "03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_pcb"
BOM = ROOT / "07_Diseno_V7/BOM_V7_UNIFICADO.csv"
OUT = PCB.parent / "Manufacturing"
GERBERS = OUT / "gerbers"
LAYERS = "F.Cu,GND,PWR,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    print("+", " ".join(cmd))
    return subprocess.run(cmd, check=True, text=True, **kw)


def drc_summary() -> dict:
    report = OUT / "drc.json"
    run(["kicad-cli", "pcb", "drc", str(PCB), "-o", str(report),
         "--format", "json", "--severity-all"])
    data = json.loads(report.read_text())
    return {
        "violations": len(data.get("violations", [])),
        "unconnected": len(data.get("unconnected_items", [])),
        "types": sorted({v.get("type", "?") for v in data.get("violations", [])}),
    }


def read_bom() -> tuple[dict[str, dict], list[dict]]:
    rows = list(csv.DictReader(BOM.open(encoding="utf-8")))
    by_ref = {r["designador"]: r for r in rows if r.get("designador")}
    return by_ref, rows


def export_gerbers() -> None:
    GERBERS.mkdir(parents=True, exist_ok=True)
    run(["kicad-cli", "pcb", "export", "gerbers", "-o", str(GERBERS),
         "--layers", LAYERS, str(PCB)])
    run(["kicad-cli", "pcb", "export", "drill", "-o", str(GERBERS),
         "--format", "excellon", "--excellon-units", "mm",
         "--excellon-separate-th", "--generate-map", str(PCB)])


def export_step() -> None:
    run(["kicad-cli", "pcb", "export", "step", "-o", str(OUT / "Trazador_V7A_Unica.step"),
         "--subst-models", "--force", "--no-dnp", str(PCB)])


def export_render() -> None:
    for side in ("top", "bottom"):
        run(["kicad-cli", "pcb", "render", "-o", str(OUT / f"{side}.png"),
             "--side", side, "--width", "1600", "--height", "2400",
             "--quality", "high", str(PCB)])


def export_cpl(by_ref: dict[str, dict]) -> None:
    tmp = OUT / "pos_kicad.csv"
    run(["kicad-cli", "pcb", "export", "pos", "-o", str(tmp),
         "--format", "csv", "--units", "mm", "--side", "both",
         "--exclude-dnp", str(PCB)])
    rows = list(csv.DictReader(tmp.open(encoding="utf-8")))
    out = OUT / "CPL_JLCPCB_V7A.csv"
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Designator", "Val", "Package", "Mid X", "Mid Y", "Rotation", "Layer"])
        n = 0
        for r in rows:
            ref = r.get("Ref") or r.get("Designator") or ""
            part = by_ref.get(ref)
            if not part or part.get("montaje", "").upper() != "SMT":
                continue
            if part.get("dnp", "").strip().lower() in ("si", "yes", "true", "1"):
                continue
            if not part.get("lcsc_pn"):
                continue
            w.writerow([ref, r.get("Val", ""), r.get("Package", ""),
                        r.get("PosX", ""), r.get("PosY", ""), r.get("Rot", ""),
                        r.get("Side", "")])
            n += 1
    print(f"CPL: {n} líneas")
    tmp.unlink(missing_ok=True)


def export_bom(rows: list[dict]) -> None:
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        if r.get("montaje", "").upper() == "COBRE":
            continue
        if r.get("dnp", "").strip().lower() in ("si", "yes", "true", "1"):
            continue
        if not r.get("lcsc_pn"):
            continue
        groups[(r["lcsc_pn"], r.get("mpn", ""))].append(r)
    out = OUT / "BOM_JLCPCB_V7A.csv"
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Quantity"])
        for (lcsc, mpn), items in sorted(groups.items(), key=lambda kv: kv[0][0]):
            refs = ",".join(sorted(i["designador"] for i in items))
            desc = items[0].get("descripcion", "")
            footprint = desc.split("|")[-1].strip() if "|" in desc else ""
            w.writerow([mpn or desc, refs, footprint, lcsc, len(items)])
    print(f"BOM JLCPCB: {len(groups)} líneas")


def make_zip() -> None:
    zpath = OUT / "GERBERS_V7A.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(GERBERS.iterdir()):
            z.write(p, p.name)
    print(f"zip: {zpath} ({zpath.stat().st_size} bytes)")


def write_pedido(drc: dict) -> None:
    text = f"""# Pedido listo — Trazador V7-A

**Estado:** listo para cotizar y ordenar por el usuario. **NO se ordenó, no se pagó y no se
subió a JLCPCB** (D-039). Este documento es la especificación de compra.

## Placa

- Cantidad: 5 unidades.
- Dimensiones: 150 × 230 mm, contorno cerrado, 4 agujeros M3.
- Capas: 4 (F.Cu / GND / PWR / B.Cu), FR4, 1,6 mm.
- Acabado: ENIG (pads finos y USB-C); máscara verde, serigrafía blanca.
- Cobre: 2 oz exterior para las rutas de 30 A; confirmar con el fabricante.
- Impedancia: USB 90 Ω diferencial y RF 50 Ω; activar control de impedancia.
- Min. track/space: 0,15/0,15 mm; via 0,3/0,6 mm.
- Sin ensamble PCBA: componentes y BOM van aparte para montaje manual.

## Archivos

- `gerbers/` — Gerbers, drill y job; `GERBERS_V7A.zip` es el paquete para subir.
- `BOM_JLCPCB_V7A.csv` — BOM agrupado por LCSC/MPN.
- `CPL_JLCPCB_V7A.csv` — posiciones SMT (referencia para ensamble manual/futuro).
- `Trazador_V7A_Unica.step` — mecánica.
- `top.png`, `bottom.png` — render 3D.

## Verificación

- DRC: {drc['violations']} violaciones, {drc['unconnected']} no conectados.
- Tipos: {', '.join(drc['types']) or 'ninguno'}.
- Estado del paquete: {'LISTO' if drc['violations'] == 0 and drc['unconnected'] == 0 else 'NO LISTO'}.

## Advertencias que el usuario debe aprobar

- 18 excepciones/stock 0 del BOM (C2, C33/C63, R29 y heredadas); alternativas propuestas.
- LM5169FNGUR: stock 19; se necesitan 10 para 5 placas.
- KLKD030: stock 5.
- J5 SMA edge: el cuerpo sobresale del contorno; los pads quedan dentro (x=145,085 mm).
- D23/D24: MBR30200CT con A1/A2 a PGND y K a BANCO+; 60 A con 4 mitades (D-042).

## Lo que NO incluye

- No se ordenó, no se pagó, no se generó orden JLCPCB.
- No incluye ensamble PCBA; el escenario manual es el que cabe en 100 USD/placa.
- No incluye componentes: el BOM es la lista de compra.
"""
    (OUT / "PEDIDO_LISTO.md").write_text(text, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="Genera aunque el DRC no esté limpio.")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for d in (GERBERS,):
        if d.exists():
            shutil.rmtree(d)

    drc = drc_summary()
    print("DRC:", drc)
    if not args.force and (drc["violations"] or drc["unconnected"]):
        print("NO LISTO: DRC con violaciones o no conectados. Usa --force solo para diagnóstico.")
        return 1

    by_ref, rows = read_bom()
    export_gerbers()
    export_step()
    export_render()
    export_cpl(by_ref)
    export_bom(rows)
    make_zip()
    write_pedido(drc)
    (OUT / "VERIFICACION_FAB.md").write_text(
        "# Verificación de fabricación V7-A\n\n"
        f"- DRC: {drc['violations']} violaciones, {drc['unconnected']} no conectados.\n"
        f"- Tipos: {', '.join(drc['types']) or 'ninguno'}.\n"
        "- Archivos: gerbers/, BOM_JLCPCB_V7A.csv, CPL_JLCPCB_V7A.csv, STEP, renders, ZIP.\n"
        "- No se ordenó ni se pagó.\n",
        encoding="utf-8")
    print("paquete:", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
