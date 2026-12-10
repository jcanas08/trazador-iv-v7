#!/usr/bin/env python3
"""P2a: crea el PCB de 4 capas, importa el netlist y coloca por bloques.

Empaquetado en rejilla de 0,5 mm: garantiza que los courtyards no se solapen.
No rutea. Genera Trazador_V7A_Unica.kicad_pcb con contorno 150x230 y 4 agujeros M3.
"""
from __future__ import annotations

import re
from pathlib import Path

import pcbnew

ROOT = Path("/home/jc/Projects/Trazador")
PROJ = ROOT / "03_Hardware/V7/placa_unica"
NET = PROJ / "netlist_p1b.net"
OUT = PROJ / "Trazador_V7A_Unica.kicad_pcb"
CUSTOM = PROJ / "lib/Mod_MED_V7.pretty"

MM = pcbnew.FromMM
GAP = 2.0
W, H = 150.0, 230.0
RES = 0.5

REGIONS = {
    "07_Power.kicad_sch": (5, 5, 95, 125),
    "02_Sense_I.kicad_sch": (5, 130, 45, 225),
    "03_Sense_V.kicad_sch": (47, 130, 80, 180),
    "01_Input.kicad_sch": (47, 182, 80, 205),
    "04_ADC.kicad_sch": (47, 207, 80, 225),
    "06_MCU.kicad_sch": (100, 5, 138, 85),
    "05_Clock_Power.kicad_sch": (100, 90, 145, 125),
    "08_Supplies.kicad_sch": (100, 127, 145, 165),
    "09_TestPoints.kicad_sch": (100, 167, 145, 225),
}

# solo conectores de borde; el resto lo empaca la rejilla
MANUAL = {
    "J10": (8, 88, 0), "J11": (8, 100, 0), "F1": (8, 112, 0),
    "J4": (102, 6, 0), "J5": (142, 10, 0),
    "D23": (78, 58, 0), "D24": (78, 68, 0),
    "Q2": (80, 45, 0), "U16": (45, 80, 0),
    "Q5": (25, 12, 0), "PS4": (25, 45, 0),
    "C64": (125, 155, 0), "R51": (30, 105, 0), "C40": (116, 56, 0),
    "R52": (30, 115, 0), "R31": (100, 55, 0), "R86": (45, 120, 0),
    "R87": (45, 125, 0), "C86": (60, 110, 0), "C87": (60, 120, 0),
}


class Grid:
    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0 = x0, y0
        self.nx = int((x1 - x0) / RES) + 1
        self.ny = int((y1 - y0) / RES) + 1
        self.occ = [[False] * self.ny for _ in range(self.nx)]

    def mark(self, box, pad=0.0):
        x0, y0, x1, y1 = box
        ix0 = max(0, int((x0 - pad - self.x0) / RES))
        ix1 = min(self.nx - 1, int((x1 + pad - self.x0) / RES))
        iy0 = max(0, int((y0 - pad - self.y0) / RES))
        iy1 = min(self.ny - 1, int((y1 + pad - self.y0) / RES))
        for i in range(ix0, ix1 + 1):
            row = self.occ[i]
            for j in range(iy0, iy1 + 1):
                row[j] = True

    def free(self, x, y, w, h):
        ix0 = max(0, int((x - self.x0) / RES))
        ix1 = min(self.nx - 1, int((x + w - self.x0) / RES))
        iy0 = max(0, int((y - self.y0) / RES))
        iy1 = min(self.ny - 1, int((y + h - self.y0) / RES))
        for i in range(ix0, ix1 + 1):
            row = self.occ[i]
            for j in range(iy0, iy1 + 1):
                if row[j]:
                    return False
        return True

    def find(self, w, h):
        x = self.x0
        while x + w <= self.x0 + (self.nx - 1) * RES:
            y = self.y0
            while y + h <= self.y0 + (self.ny - 1) * RES:
                if self.free(x, y, w, h):
                    return x, y
                y += RES
            x += RES
        return None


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


def lib_path(lib):
    if lib in ("MED", "ModP_Local"):
        return str(CUSTOM)
    return f"/usr/share/kicad/footprints/{lib}.pretty"


def add_outline(board):
    for x1, y1, x2, y2 in [(0, 0, W, 0), (W, 0, W, H), (W, H, 0, H), (0, H, 0, 0)]:
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pcbnew.VECTOR2I(MM(x1), MM(y1)))
        s.SetEnd(pcbnew.VECTOR2I(MM(x2), MM(y2)))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(MM(0.1))
        board.Add(s)


def add_holes(board):
    for i, (x, y) in enumerate([(5, 5), (145, 5), (5, 225), (145, 225)]):
        f = pcbnew.FootprintLoad("/usr/share/kicad/footprints/MountingHole.pretty",
                                 "MountingHole_3.2mm_M3")
        f.SetReference(f"H{i+1}")
        f.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        board.Add(f)


def abs_box(fp):
    cb = fp.GetCourtyard(pcbnew.F_CrtYd)
    bb = cb.BBox() if cb.OutlineCount() > 0 else fp.GetBoundingBox(False, False)
    return (pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()),
            pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))


def size_of(fp):
    b = abs_box(fp)
    return b[2] - b[0], b[3] - b[1]


def place(fp, x, y, rot=0):
    fp.SetOrientationDegrees(rot)
    b = abs_box(fp)
    cx = (b[0] + b[2]) / 2
    cy = (b[1] + b[3]) / 2
    px = pcbnew.ToMM(fp.GetPosition().x)
    py = pcbnew.ToMM(fp.GetPosition().y)
    fp.Move(pcbnew.VECTOR2I(MM(x + (b[2] - b[0]) / 2 - cx), MM(y + (b[3] - b[1]) / 2 - cy)))
    return b[2] - b[0], b[3] - b[1]


def main():
    root = parse(NET.read_text())
    comps = find(find(root, 'components')[0], 'comp')
    nets = {}
    for net in find(find(root, 'nets')[0], 'net'):
        name = find(net, 'name')[0][1]
        for node in find(net, 'node'):
            nets[(find(node, 'ref')[0][1], find(node, 'pin')[0][1])] = name

    board = pcbnew.BOARD()
    board.SetCopperLayerCount(4)
    board.SetLayerName(pcbnew.In1_Cu, "GND")
    board.SetLayerName(pcbnew.In2_Cu, "PWR")
    add_outline(board)
    add_holes(board)

    netobjs = {}
    by_sheet = {}
    missing = []
    for c in comps:
        ref = find(c, 'ref')[0][1]
        val = find(c, 'value')[0][1] if find(c, 'value') else ''
        fpname = find(c, 'footprint')[0][1]
        sheet = ''
        for p in find(c, 'property'):
            if p[1][1] == 'Sheetfile':
                sheet = p[2][1]
        lib, name = fpname.split(':', 1)
        fp = pcbnew.FootprintLoad(lib_path(lib), name)
        if fp is None:
            missing.append(fpname)
            continue
        fp.SetReference(ref)
        fp.SetValue(val)
        for pad in fp.Pads():
            n = nets.get((ref, pad.GetNumber()))
            if not n:
                continue
            if n not in netobjs:
                net = pcbnew.NETINFO_ITEM(board, n)
                board.Add(net)
                netobjs[n] = net
            pad.SetNet(netobjs[n])
        board.Add(fp)
        by_sheet.setdefault(sheet, []).append((ref, fp))

    bottom_used = []
    for sheet, items in by_sheet.items():
        x0, y0, x1, y1 = REGIONS.get(sheet, (5, 5, 95, 125))
        g = Grid(x0, y0, x1, y1)
        for hx, hy in [(5, 5), (145, 5), (5, 225), (145, 225)]:
            g.mark((hx - 5, hy - 5, hx + 5, hy + 5), pad=1.0)
        rest = []
        for ref, fp in items:
            if ref in MANUAL:
                mx, my, rot = MANUAL[ref]
                place(fp, mx, my, rot)
                g.mark(abs_box(fp), pad=0.5)
            else:
                rest.append((ref, fp))
        rest.sort(key=lambda t: -(size_of(t[1])[0] * size_of(t[1])[1]))
        for ref, fp in rest:
            w, h = size_of(fp)
            w += GAP
            h += GAP
            spot = g.find(w, h)
            if spot is None:
                fp.SetOrientationDegrees(90)
                w, h = size_of(fp)
                w += GAP
                h += GAP
                spot = g.find(w, h)
            if spot is None:
                # a la cara inferior, misma region
                fp.SetOrientationDegrees(0)
                w, h = size_of(fp)
                w += GAP
                h += GAP
                spot = g.find(w, h)
                fp.SetLayer(pcbnew.B_Cu)
                fp.Flip(fp.GetPosition(), False)
                bottom_used.append(ref)
            if spot is None:
                print("SIN HUECO", ref, sheet)
                continue
            place(fp, spot[0], spot[1])
            g.mark(abs_box(fp), pad=0.5)
        print(f"{sheet}: {len(items)} comps, region {x0},{y0}-{x1},{y1}")

    pcbnew.SaveBoard(str(OUT), board)
    print("guardado", OUT, "comps", len(comps), "missing", len(missing),
          "bottom", len(bottom_used))
    if missing:
        print("MISSING", missing)
    if bottom_used:
        print("BOTTOM", bottom_used)


if __name__ == '__main__':
    main()
