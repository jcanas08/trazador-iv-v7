#!/usr/bin/env python3
"""P1c: cierra BOM, CPL y escenarios de costo a partir del BOM verificado."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path("/home/jc/Projects/Trazador")
VER = ROOT / "07_Diseno_V7/BOM_V7_UNIFICADO_verificado_final.csv"
BOM = ROOT / "07_Diseno_V7/BOM_V7_UNIFICADO.csv"
CPL = ROOT / "07_Diseno_V7/CPL_V7_P1C.csv"
COST = ROOT / "07_Diseno_V7/COSTO_P1C_ESCENARIOS.csv"

PCB = 15.78       # estimado 150x230, 4 capas, 2 oz (escala de area del dato 100x150)
STENCIL = 0.31
ASSEMBLY = 26.20  # cota superior Economic, 40 extended sin exencion (cotizacion en P2c)
ALT_LM5017 = 1.7546
LM5169 = 5.0319
NOTAS = {
    'C2': 'EXCEPCION: C0G 0603 sin stock; proponer 10nF 0603 X7R o C277500 0402 (P1d)',
    'C33,C63': 'EXCEPCION: C3151888 sin stock; proponer C597289 100nF 100V 0805 (stock 15)',
    'R29': 'EXCEPCION: C723512 sin stock; proponer 39k 1% C25783 (P1d)',
    'U5': 'LM5169 C43351170 5.0319 USD stock 19; pinout LM5164; conserva PGOOD',
    'U22': 'LM5169 C43351170 5.0319 USD stock 19; pinout LM5164; conserva PGOOD',
    'R1': 'EXCEPCION heredada de Mod_MED (V6 validado); seleccionar en P1d',
    'R26': 'EXCEPCION heredada de Mod_MED (V6 validado); seleccionar en P1d',
    'C42': 'EXCEPCION heredada de Mod_MED (V6 validado); seleccionar en P1d',
    'C43': 'EXCEPCION heredada de Mod_MED (V6 validado); seleccionar en P1d',
    'C31,C32,C61,C62': 'EXCEPCION heredada de Mod_MED (V6 validado); 4.7uF 100V 1210',
    'L1': 'EXCEPCION heredada de Mod_MED; inductor 150uH 6.3x6.3',
    'L3': 'EXCEPCION: inductor 100uH 1A 6.3x6.3; seleccionar en P1d',
    'SW1': 'EXCEPCION: pulsador B3S-1000; PN en P2c',
    'SW2': 'EXCEPCION: pulsador B3S-1000; PN en P2c',
    'J3': 'Conector mecanico; PN en P2c',
    'J5': 'Conector SMA mecanico; PN en P2c',
    'J6': 'Conector mecanico; PN en P2c',
    'J7': 'Conector mecanico; PN en P2c',
    'J8': 'Conector mecanico; PN en P2c',
    'J9': 'Conector mecanico; PN en P2c',
}


def num(v, default=0.0):
    try:
        return float(str(v).replace(',', '.'))
    except Exception:
        return default


def main():
    rows = list(csv.DictReader(VER.open()))
    out = []
    total = 0.0
    total_alt = 0.0
    for r in rows:
        qty = int(num(r.get('cantidad'), 0))
        price = num(r.get('precio_unit_usd'))
        subtotal = price * qty
        total += subtotal
        # escenario LM5017: reemplaza U5 y U22
        if {'U5', 'U22'} & set(r['designador'].split(',')):
            total_alt += ALT_LM5017 * qty
        else:
            total_alt += subtotal
        estado = (r.get('estado') or '').strip().upper()
        if r['montaje'] == 'COBRE':
            estado = 'COBRE'
        elif not r['lcsc_pn'] or r['lcsc_pn'] == '-':
            estado = 'EXCEPCION'
        elif estado in ('', 'NO_ENCONTRADO'):
            estado = 'SIN_VERIFICAR'
        nota = r.get('nota', '')
        extra = NOTAS.get(r['designador'], '')
        if extra:
            nota = (nota + '; ' if nota else '') + extra
        out.append(dict(
            bloque=r['bloque'], designador=r['designador'], funcion=r['funcion'],
            descripcion=r['descripcion'], mpn=r['mpn'], lcsc_pn=r['lcsc_pn'],
            cantidad=qty, montaje=r['montaje'], dnp=r.get('dnp', ''),
            en_techo='si' if (price and r['montaje'] in ('SMT', 'MANUAL')) else 'no',
            alternativa='LM5017 C34355' if r['designador'] in ('U5', 'U22') else '',
            nota=nota, fuente='NETLIST', precio_q1_usd=f'{price:.4f}' if price else '',
            stock_lcsc=r.get('stock') or r.get('stock_lcsc') or '', estado=estado))
    with BOM.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n')
        w.writeheader()
        w.writerows(out)

    # CPL: SMT y MANUAL, sin COBRE
    with CPL.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['Designator', 'MPN', 'LCSC', 'Montaje', 'DNP', 'X', 'Y', 'Rot', 'Layer', 'Nota'])
        for r in out:
            if r['montaje'] == 'COBRE':
                continue
            w.writerow([r['designador'], r['mpn'], r['lcsc_pn'], r['montaje'], r['dnp'],
                        '', '', '', '', r['nota']])

    comp = total
    comp_alt = total_alt
    scen = [
        ('manual_LM5169', comp, PCB, STENCIL, 0.0,
         'Componentes q1 + PCB 150x230 estimado + stencil; LM5169 stock 19, PGOOD conservado'),
        ('pcba_parcial_LM5169', comp, PCB, STENCIL, ASSEMBLY,
         'Economic cota superior; LM5169 stock 19 alcanza para 5 placas'),
        ('manual_LM5017', comp_alt, PCB, STENCIL, 0.0,
         'Alternativa LM5017 (1,7546 USD, stock 11.629); pierde PGOOD y requiere circuito adicional'),
        ('pcba_parcial_LM5017', comp_alt, PCB, STENCIL, ASSEMBLY,
         'Alternativa LM5017 + fee Economic cota superior'),
    ]
    with COST.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['escenario', 'componentes_usd', 'pcb_ref_usd', 'stencil_usd',
                    'assembly_fee_usd', 'total_placa_usd', 'techo_usd', 'cabe', 'notas'])
        for name, c, p, s, a, note in scen:
            t = c + p + s + a
            w.writerow([name, f'{c:.2f}', f'{p:.2f}', f'{s:.2f}', f'{a:.2f}',
                        f'{t:.2f}', '100', 'si' if t <= 100 else 'no', note])
    print(f'componentes LM5169: {comp:.2f} USD/placa')
    print(f'componentes LM5017: {comp_alt:.2f} USD/placa')
    print(f'BOM {BOM.name}: {len(out)} lineas')
    print(f'CPL {CPL.name}: {sum(1 for r in out if r["montaje"] != "COBRE")} lineas')
    print(f'COSTO {COST.name}: 4 escenarios')


if __name__ == '__main__':
    main()
