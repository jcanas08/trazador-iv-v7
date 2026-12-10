#!/usr/bin/python3
"""Genera Mod_P_Trazador7.kicad_pcb con pcbnew:
- 4 capas, stackup JLCPCB 1.6mm
- footprints reales de las librerias KiCad + locales
- nets desde components.json
- outline 100x150, fiduciales, zonas GND
- reglas .kicad_dru JLCPCB
"""
import json, sys, os
from pathlib import Path
import pcbnew

BASE = Path.home()/"Projects/Trazador/Mod_P_Trazador7"
K = BASE/"kicad"
COMPS = json.loads((K/"components.json").read_text())

FPLIBS = {
 "Package_SO": "/usr/share/kicad/footprints/Package_SO.pretty",
 "Package_DFN_QFN": "/usr/share/kicad/footprints/Package_DFN_QFN.pretty",
 "Package_TO_SOT_THT": "/usr/share/kicad/footprints/Package_TO_SOT_THT.pretty",
 "Package_TO_SOT_SMD": "/usr/share/kicad/footprints/Package_TO_SOT_SMD.pretty",
 "Resistor_SMD": "/usr/share/kicad/footprints/Resistor_SMD.pretty",
 "Capacitor_SMD": "/usr/share/kicad/footprints/Capacitor_SMD.pretty",
 "Capacitor_THT": "/usr/share/kicad/footprints/Capacitor_THT.pretty",
 "Diode_SMD": "/usr/share/kicad/footprints/Diode_SMD.pretty",
 "Crystal": "/usr/share/kicad/footprints/Crystal.pretty",
 "Connector_PinHeader_2.54mm": "/usr/share/kicad/footprints/Connector_PinHeader_2.54mm.pretty",
 "Connector_Phoenix_MC": "/usr/share/kicad/footprints/Connector_Phoenix_MC.pretty",
 "Connector_Card": "/usr/share/kicad/footprints/Connector_Card.pretty",
 "TestPoint": "/usr/share/kicad/footprints/TestPoint.pretty",
 "Fiducial": "/usr/share/kicad/footprints/Fiducial.pretty",
 "ModP_Local": str(K/"lib/ModP_Local.pretty"),
}

W_MM, H_MM = 0.0, 0.0   # se calculan tras el auto-placement

board = pcbnew.BOARD()

# ---------- capas / stackup ----------
board.SetCopperLayerCount(4)
fps = {}
missing = []
placed = 0
errors = []
ds = board.GetDesignSettings()
ds.m_MinThroughDrill = pcbnew.FromMM(0.15)
ds.m_TrackMinWidth = pcbnew.FromMM(0.09)
ds.m_ViasMinSize = pcbnew.FromMM(0.25)
ds.m_ViasMinAnnularWidth = pcbnew.FromMM(0.15)
ds.m_MinClearance = pcbnew.FromMM(0.09)
ls = ds.GetStackupDescriptor()
try:
    ls.SetDielectricThickness(1.51)  # 1.6mm total aprox con 4 capas
except Exception:
    pass

# ---------- nets ----------
netinfo = {}
def getnet(name):
    if name not in netinfo:
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        netinfo[name] = ni
    return netinfo[name]

# ---------- carga de footprints ----------
def load_fp(libnick, fpname):
    libdir = FPLIBS.get(libnick)
    if not libdir:
        return None
    path = Path(libdir)/f"{fpname}.kicad_mod"
    if not path.exists():
        # busca por nombre parcial
        cands = list(Path(libdir).glob(f"{fpname}*.kicad_mod"))
        if not cands:
            return None
        path = cands[0]
    io = pcbnew.PCB_IO_KICAD_SEXPR()
    try:
        fp = io.FootprintLoad(str(Path(libdir)), fpname)
    except Exception:
        try:
            fp = pcbnew.FootprintLoad(str(Path(libdir)), fpname)
        except Exception:
            return None
    return fp

errors = []
placed = 0

def make_shunt():
    fp = pcbnew.FOOTPRINT(board)
    fp.SetFPID(pcbnew.LIB_ID("ModP_Local", "ModP_R_3920_Kelvin"))
    fp.SetReference("RS"); fp.SetValue("2mR 5W 0.5%")
    pads = [("-3.6", "0", "3.4", "5.6"), ("3.6", "0", "3.4", "5.6"),
            ("-1.2", "-3.6", "1.0", "1.2"), ("1.2", "-3.6", "1.0", "1.2")]
    for i, (px, py, w, h) in enumerate(pads, start=1):
        p = pcbnew.PAD(fp)
        p.SetNumber(str(i))
        p.SetShape(pcbnew.PAD_SHAPE_RECT)
        p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        p.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(float(w)), pcbnew.FromMM(float(h))))
        p.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(float(px)), pcbnew.FromMM(float(py))))
        ls_ = pcbnew.LSET(); ls_.AddLayer(pcbnew.F_Cu); ls_.AddLayer(pcbnew.F_Mask); ls_.AddLayer(pcbnew.F_Paste); p.SetLayerSet(ls_)
        fp.Add(p)
    return fp

def make_sip4():
    fp = pcbnew.FOOTPRINT(board)
    fp.SetFPID(pcbnew.LIB_ID("ModP_Local", "ModP_SIP4_2p54"))
    fp.SetValue("BxxS-1WR3")
    try:
        m = pcbnew.FP_3DMODEL()
        m.m_Filename = "${KICAD10_3DMODEL_DIR}/Package_DIP.3dshapes/DIP-4_W7.62mm.wrl"
        fp.Add3DModel(m)
    except Exception:
        pass
    for i in range(4):
        p = pcbnew.PAD(fp)
        p.SetNumber(str(i+1))
        p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.8), pcbnew.FromMM(1.8)))
        p.SetDrillSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
        p.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(i*2.54), 0))
        ls_ = pcbnew.LSET.AllCuMask(); ls_.AddLayer(pcbnew.F_Mask); ls_.AddLayer(pcbnew.B_Mask); p.SetLayerSet(ls_)
        fp.Add(p)
    return fp

CUSTOM = {"ModP_Local:ModP_R_3920_Kelvin": make_shunt, "ModP_Local:ModP_SIP4_2p54": make_sip4}

for i, c in enumerate(COMPS):
    ref, fpstr = c["ref"], c["fp"]
    if ":" not in fpstr:
        errors.append((ref, "sin footprint", fpstr)); continue
    libnick, fpname = fpstr.split(":", 1)
    if fpstr in CUSTOM:
        fp = CUSTOM[fpstr]()
    else:
        fp = load_fp(libnick, fpname)
    if fp is None:
        errors.append((ref, "footprint no encontrado", fpstr)); continue
    fp.SetReference(ref)
    fp.SetValue(c["value"])
    try:
        fp.Value().SetVisible(False)
    except Exception:
        pass
    # asigna la net a TODOS los pads con ese numero (los shields van repetidos)
    for pn, net in c["pins"].items():
        for _p in fp.Pads():
            if str(_p.GetNumber()) == str(pn):
                _p.SetNet(getnet(net))
    # las vias termicas del QFN (pads sin numero) van al plano de GND
    for _p in fp.Pads():
        if str(_p.GetNumber()) == "" and _p.GetNetname() == "":
            _p.SetNet(getnet("GND"))
    board.Add(fp)
    placed += 1
    fps[ref] = fp

print("footprints colocados:", placed, "errores:", len(errors))
for e in errors[:12]:
    print("  ", e)

def do_placement():
    global W_MM, H_MM
    # ---------- colocacion por bloques (bandas con bbox real) ----------
    BLOCKS = [
     ("HV",       ["J_PANEL","F1","J_PWR"]),
     ("BANCO",    ["C1","C2","C3","D2","J_RD"]),
     ("CONMUT",   ["Q1A","Q1B","Q2","RS","R_G1","R_PD1","R_G2"]),
     ("DRIVERS",  ["U6A","U6B","PS1A","PS1B"]),
     ("MEDIDA",   ["U2","U3","PS2","R1","R2","R_FI1","R_FI2","R_DIAG"]),
     ("ADC",      ["U4","Y_CLK","R_CLK","R_SYNC"]),
     ("CONTROL",  ["U7","U8","DISP1","J_SD","J_DBG"]),
    ]
    _assigned = set()
    for _,_r in BLOCKS: _assigned |= set(_r)
    _rest = sorted([r for r in fps if r not in _assigned])

    def bbox_mm(fp):
        bb = fp.GetBoundingBox(False, False)
        return (pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight()))

    X0, Y0, GAP, BAND_GAP, MAXW = 8.0, 8.0, 3.5, 5.0, 100.0
    _cx, _cy, _maxx = X0, Y0, 0.0
    def _put(ref, x, y):
        w, h = bbox_mm(fps[ref])
        fps[ref].SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x + w/2), pcbnew.FromMM(y + h/2)))
        return w, h

    # Empaquetado por estanterias con medida REAL tras colocar cada pieza.
    def place_at(ref, x, y):
        """Coloca el footprint con su esquina superior-izquierda en (x,y) y
        devuelve el bbox real ya colocado."""
        fp = fps[ref]
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
        for _ in range(4):
            bb = fp.GetBoundingBox(False, False)
            dx = pcbnew.ToMM(bb.GetLeft()) - x
            dy = pcbnew.ToMM(bb.GetTop()) - y
            if abs(dx) < 0.01 and abs(dy) < 0.01:
                break
            pos = fp.GetPosition()
            fp.SetPosition(pcbnew.VECTOR2I(
                pos.x - pcbnew.FromMM(dx), pos.y - pcbnew.FromMM(dy)))
        bb = fp.GetBoundingBox(False, False)
        return (pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()),
                pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))

    _cx, _cy = X0, Y0
    _row_bottom = _cy
    for _, _refs in BLOCKS:
        for _r in _refs:
            if _r not in fps:
                continue
            l, t, r_, b = place_at(_r, _cx, _cy)
            if r_ > MAXW and _cx > X0:           # no cabe: nueva fila
                _cx = X0
                _cy = _row_bottom + GAP
                l, t, r_, b = place_at(_r, _cx, _cy)
            _maxx = max(_maxx, r_)
            _row_bottom = max(_row_bottom, b)
            _cx = r_ + GAP
        _cx += GAP * 2                            # separacion entre bloques

    # TPs y resto: rejilla debajo de todo lo colocado
    _ymax = 0.0
    for _fp in fps.values():
        _ymax = max(_ymax, pcbnew.ToMM(_fp.GetBoundingBox(False, False).GetBottom()))
    _cols, _step = 11, 9.5
    _tp0 = _ymax + GAP * 2
    for _i, _r in enumerate(_rest):
        _row, _col = divmod(_i, _cols)
        l, t, r_, b = place_at(_r, X0 + _col * _step, _tp0 + _row * _step)
        _maxx = max(_maxx, r_)
        _ymax = max(_ymax, b)
    _cy = _ymax + GAP

    W_MM = round(max(_maxx + X0, 100.0), 1)
    H_MM = round(_cy + Y0, 1)
    print(f"placa {W_MM} x {H_MM} mm")



do_placement()

# ---------- outline ----------
def line(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1), pcbnew.FromMM(y1)))
    s.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2), pcbnew.FromMM(y2)))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(pcbnew.FromMM(0.15))
    board.Add(s)

M = 0.0
line(M, M, W_MM, M); line(W_MM, M, W_MM, H_MM)
line(W_MM, H_MM, M, H_MM); line(M, H_MM, M, M)

# ---------- fiduciales (3) ----------
def make_fid(ref, x, y):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetFPID(pcbnew.LIB_ID("ModP_Local", "ModP_Fiducial_1mm"))
    fp.SetReference(ref)
    try:
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
    except Exception:
        pass
    p = pcbnew.PAD(fp); p.SetNumber("1")
    p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    p.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
    p.SetPosition(pcbnew.VECTOR2I(0, 0))
    ls_ = pcbnew.LSET(); ls_.AddLayer(pcbnew.F_Cu); ls_.AddLayer(pcbnew.F_Mask)
    p.SetLayerSet(ls_)
    fp.Add(p)
    fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
    board.Add(fp)

for i, (fx, fy) in enumerate([(6, 6), (W_MM-6, 6), (6, H_MM-6)], start=1):
    make_fid(f"FID{i}", fx, fy)

# ---------- zonas GND en In1.Cu y B.Cu ----------
def add_zone(layer, netname):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(getnet(netname))
    ol = z.Outline()
    ol.NewOutline()
    for (x, y) in [(0.4,0.4),(W_MM-0.4,0.4),(W_MM-0.4,H_MM-0.4),(0.4,H_MM-0.4)]:
        ol.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
    z.SetLocalClearance(pcbnew.FromMM(0.25))
    z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    board.Add(z)

for lay in (pcbnew.In1_Cu, pcbnew.B_Cu):
    add_zone(lay, "GND")

board.SetFileName(str(K/"Mod_P_Trazador7.kicad_pcb"))
pcbnew.SaveBoard(str(K/"Mod_P_Trazador7.kicad_pcb"), board)
print("PCB guardado")
