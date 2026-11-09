#!/usr/bin/env python3
"""BOM V7 — valorización con precios JLCPCB/LCSC + reporte.
Uso:
  python3 scripts/bom_v7.py --check                 # filas sin precio / sin fuente
  python3 scripts/bom_v7.py --report                # tabla MD por bloques + total
  python3 scripts/bom_v7.py --report -o INFORME.md  # guarda reporte
CSV esperado (11_Disenio_V7/BOM_V7.csv), columnas:
  bloque,designador,descripcion,lcsc_pn,cantidad,precio_usd,fuente,rating,notas
  - precio_usd: unitario USD (qty>=1). Vacío = pendiente.
  - rating: tensión/corriente nominal del parte, p.ej. "1600V" "30A" "5W".
Solo stdlib.
"""
import argparse, csv, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "BOM_V7.csv"

def load():
    return load_from(CSV)

def load_from(path):
    rows = []
    with open(path, newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return rows

def clean(v):
    v = (v or "").strip()
    return "" if v == "$" else v

def price(r):
    try:
        return float(clean(r.get("precio_usd")))
    except ValueError:
        return None

def qty(r):
    try:
        return float((r.get("cantidad") or "1").strip())
    except ValueError:
        return 1.0

def check(rows):
    missing = [r for r in rows if price(r) is None]
    nosrc = [r for r in rows if price(r) is not None and not clean(r.get("fuente"))]
    print(f"Filas: {len(rows)} | sin precio: {len(missing)} | con precio sin fuente: {len(nosrc)}")
    for r in missing:
        print(f"  FALTA $  [{r['bloque']}] {r['designador']} — {r['descripcion']} (LCSC:{r['lcsc_pn'] or '—'})")
    for r in nosrc:
        print(f"  SIN FUENTE [{r['bloque']}] {r['designador']} — {r['descripcion']}")
    return 0 if not missing else 1

def report(rows, out=None):
    by = defaultdict(list)
    for r in rows:
        by[r["bloque"]].append(r)
    L = []
    L.append("# Valorización BOM V7 (JLCPCB/LCSC)\n")
    L.append("| Bloque | Designador | Descripción | LCSC | Cant | P.unit USD | Subtotal | Fuente |")
    L.append("|---|---|---|---|---|---|---|---|")
    total, pending = 0.0, 0
    for b, rs in by.items():
        sub = 0.0
        for r in rs:
            p, q = price(r), qty(r)
            if p is None:
                pending += 1
                L.append(f"| {b} | {r['designador']} | {r['descripcion']} | {r['lcsc_pn']} | {q:g} | **PENDIENTE** | — | — |")
            else:
                s = p * q
                sub += s
                src = clean(r['fuente']) or "—"
                L.append(f"| {b} | {r['designador']} | {r['descripcion']} | {r['lcsc_pn']} | {q:g} | {p:.2f} | {s:.2f} | {src} |")
        total += sub
        L.append(f"|  |  | **Subtotal {b}** |  |  |  | **{sub:.2f}** |  |")
    L.append(f"\n**TOTAL componentes: {total:.2f} USD** (+PCB+ensamble JLCPCB, filas pendientes: {pending})\n")
    L.append(f"Techo REQ-COST-01: 100 USD/placa → margen: {100-total:.2f} USD {'✔' if total <= 100 else '✘ (EXCEDE)'}\n")
    txt = "\n".join(L)
    if out:
        Path(out).write_text(txt, encoding='utf-8')
        print(f"Reporte en {out}")
    else:
        print(txt)
    return 0

def phase_of(r):
    b, d = r["bloque"], r["designador"]
    if b == "CONTROL":
        return "Periféricos" if d in ("DISP1", "J_SD1") else "MCU y control"
    return {"HV-Conmutación": "Conmutación", "LV-Conmutación": "Conmutación",
            "HV-Banco": "Banco de carga", "LV-Banco": "Banco de carga",
            "HV-Descarga": "Descarga", "LV-Descarga": "Descarga", "Protecciones": "Protecciones",
            "Sensado-I": "Sensórica", "Sensado-V": "Sensórica", "Sensado-ADC": "Sensórica",
            "Aislamiento": "Aislamiento", "METROLOGIA": "Metrología", "Mecánico": "Mecánica",
            "MECANICA": "Mecánica", "FABRICACION": "Fabricación"}.get(b, b)

def fases(rows, out=None):
    by = defaultdict(list)
    for r in rows:
        by[phase_of(r)].append(r)
    order = ["Conmutación", "Banco de carga", "Descarga", "Protecciones", "Sensórica",
             "Aislamiento", "MCU y control", "Periféricos", "Metrología", "Mecánica", "Fabricación"]
    order += [f for f in by if f not in order]
    L = ["# Costo por fases — escenario A 1500 V", "",
         "| Fase | Items | Subtotal USD | % del total |", "|---|---|---|---|"]
    grand = sum(price(r) * qty(r) for r in rows if price(r) is not None)
    for f in order:
        rs = by.get(f, [])
        s = sum(price(r) * qty(r) for r in rs if price(r) is not None)
        L.append(f"| {f} | {len(rs)} | {s:.2f} | {100*s/grand:.1f}% |")
        for r in rs:
            p = price(r)
            L.append(f"|  ↳ {r['designador']} {r['descripcion'][:60]} | x{qty(r):g} | {p*qty(r):.2f} |  |")
    L.append(f"\n**TOTAL: {grand:.2f} USD** (techo 100 → {grand-100:+.2f})\n")
    txt = "\n".join(L)
    if out:
        Path(out).write_text(txt, encoding="utf-8")
        print(f"Fases en {out}")
    else:
        print(txt)
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--fases", action="store_true")
    ap.add_argument("--csv", default=None, help="CSV alternativo a BOM_V7.csv")
    ap.add_argument("-o", default=None)
    a = ap.parse_args()
    rows = load() if not a.csv else load_from(a.csv)
    if a.fases:
        sys.exit(fases(rows, a.o))
    if a.check or not a.report:
        sys.exit(check(rows))
    if a.report:
        sys.exit(report(rows, a.o))
