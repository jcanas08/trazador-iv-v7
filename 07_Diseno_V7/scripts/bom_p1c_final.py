#!/usr/bin/env python3
"""Construye el BOM unificado P1c desde el netlist final de la placa unica.

- Una linea por (LCSC, MPN) o por (valor, huella) cuando no hay PN (excepcion D-030).
- Montaje SMT / MANUAL / COBRE(TP,NT) / DNP.
- Precios y stock se toman del CSV verificado de P1c y, si falta, se completan con
  verificar_bom_jlc.py en una segunda pasada.
"""
from __future__ import annotations

import csv
import re
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path("/home/jc/Projects/Trazador")
NET = ROOT / "03_Hardware/V7/placa_unica/netlist_p1b.net"
PRICE_DB = ROOT / "07_Diseno_V7/BOM_V7_UNIFICADO_verificado_2026-12-10.csv"
OUT = ROOT / "07_Diseno_V7/BOM_V7_UNIFICADO_final.csv"


def parse(s):
    toks = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', s)
    st = [[]]
    for t in toks:
        if t == '(':
            st.append([])
        elif t == ')':
            x = st.pop()
            st[-1].append(x)
        else:
            if t.startswith('"') and t.endswith('"'):
                t = t[1:-1]
            st[-1].append(t)
    return st[0][0]


def find(n, k):
    return [x for x in n if isinstance(x, list) and x and x[0] == k]


def field(comp, name):
    # netlist: (property (name "LCSC") (value "C..."))
    for p in find(comp, 'property'):
        if len(p) >= 3 and isinstance(p[1], list) and p[1][:1] == ['name'] and p[1][1] == name:
            v = p[2]
            return v[1] if isinstance(v, list) and len(v) > 1 else ''
    # fallback: (fields (field (name "LCSC") "C..."))
    for f in find(comp, 'fields'):
        for x in find(f, 'field'):
            if len(x) >= 3 and isinstance(x[1], list) and x[1][:1] == ['name'] and x[1][1] == name:
                return x[2] if isinstance(x[2], str) else ''
    return ''


SMT_PREFIX = (
    "Resistor_SMD:", "Capacitor_SMD:", "Inductor_SMD:", "Diode_SMD:", "LED_SMD:",
    "Package_SO:", "Package_DFN_QFN:", "Package_TO_SOT_SMD:", "Button_Switch_SMD:",
    "Crystal:", "Oscillator:", "Connector_USB:",
)


def mounting(fp):
    if fp.startswith("TestPoint:"):
        return "COBRE"
    if fp.startswith("NetTie:"):
        return "COBRE"
    if fp.startswith(SMT_PREFIX):
        return "SMT"
    return "MANUAL"


def main():
    import json
    valmap = json.loads((ROOT / "07_Diseno_V7/scripts/lcsc_map_p1c.json").read_text())
    root = parse(NET.read_text())
    comps = find(find(root, 'components')[0], 'comp')
    # precios del CSV verificado previo
    pdb = {}
    if PRICE_DB.exists():
        for r in csv.DictReader(PRICE_DB.open()):
            lc = (r.get('lcsc_pn') or '').strip()
            if lc and lc != '-' and lc not in pdb:
                pdb[lc] = dict(precio=r.get('precio_unit_usd') or r.get('precio_q1_usd') or '',
                               stock=r.get('stock') or r.get('stock_lcsc') or '',
                               tipo=r.get('basic_extended') or '',
                               estado=r.get('estado') or '')
    groups = OrderedDict()
    for c in comps:
        ref = find(c, 'ref')[0][1]
        val = find(c, 'value')[0][1] if find(c, 'value') else ''
        fp = find(c, 'footprint')[0][1] if find(c, 'footprint') else ''
        lcsc = field(c, 'LCSC').strip()
        mpn = field(c, 'MPN').strip()
        desc = field(c, 'Description').strip()
        sheet = field(c, 'Sheetfile').strip()
        key = (lcsc, mpn) if (lcsc or mpn) else (val, fp)
        g = groups.setdefault(key, dict(refs=[], val=val, fp=fp, lcsc=lcsc, mpn=mpn,
                                        desc=desc, sheets=set()))
        g['refs'].append(ref)
        g['sheets'].add(sheet)

    def rkey(r):
        m = re.search(r'\d+', r)
        return (re.sub(r'\d+', '', r), int(m.group()) if m else 0)

    rows = []
    for key, g in groups.items():
        refs = sorted(g['refs'], key=rkey)
        m = mounting(g['fp'])
        nota_map = ''
        if not g['lcsc']:
            size = ''
            for s in ('Shunt_3920_4T_Kelvin', 'SnapIn', 'SOIC-16W', 'SOIC-8', 'TSSOP-20',
                      'QFN-56', 'Crystal_SMD_3225', 'Oscillator', 'USB_C', 'SOT-23-6',
                      'SIP4', 'TerminalBlock', 'SOT-23-5', 'SC-70-6', 'PinHeader_1x03',
                      '2512', '1210', '1206', '0805', '0603', '0402'):
                if s in g['fp']:
                    size = s
                    break
            alias = valmap.get(f"{g['val']}|{size}")
            if alias:
                g['lcsc'], g['mpn'], nota_map = alias
        info = pdb.get(g['lcsc'], {}) if g['lcsc'] else {}
        precio = info.get('precio', '')
        stock = info.get('stock', '')
        estado = 'COBRE' if m == 'COBRE' else ('SIN_PN' if not g['lcsc'] else (info.get('estado') or 'PENDIENTE'))
        rows.append(dict(
            bloque=','.join(sorted(g['sheets'])),
            designador=','.join(refs),
            funcion=g['desc'] or g['val'],
            descripcion=f"{g['val']} | {g['fp']}",
            mpn=g['mpn'], lcsc_pn=g['lcsc'] or '-', cantidad=len(refs), montaje=m,
            dnp='', en_techo='si' if (precio and m in ('SMT', 'MANUAL')) else 'no',
            alternativa='', nota=nota_map, fuente='NETLIST',
            precio_q1_usd=precio, stock_lcsc=stock, estado=estado))
    # orden: por bloque de montaje y designador
    order = {'SMT': 0, 'MANUAL': 1, 'COBRE': 2}
    rows.sort(key=lambda r: (order.get(r['montaje'], 9), r['designador']))
    with OUT.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(f"{OUT}: {len(rows)} lineas")
    from collections import Counter
    print(Counter(r['montaje'] for r in rows))
    print("sin LCSC:", sum(1 for r in rows if r['lcsc_pn'] == '-'))
    print("con precio:", sum(1 for r in rows if r['precio_q1_usd']))


if __name__ == '__main__':
    main()
