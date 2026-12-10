#!/usr/bin/env python3
"""P1b: edita las hojas copiadas de Mod_MED_V7 para la placa unica.

- 01_Input: se regenera (divisor 55,95:1; entrada/proteccion en 07_Power).
- 02_Sense_I: VIN_FUSED->PANEL+, SHUNT_LO->SHUNT_PWR_N.
- 04_ADC: AIN3 pasa a V2_ATTP/V2_ATTN; J3.2 pasa a GND (referencia de G_G).
- 05_Clock_Power: VIN_FUSED->PANEL+, TP3; elimina PWR_FLAG redundantes.
- 06_MCU: SPARE_GPIO35->PGOOD_3V3, SPARE_GPIO36->PGOOD_12V, GPIO5->DS18B20.
- root: agrega 07/08/09 y renombra el proyecto.
"""
from __future__ import annotations

import json
import re
import sys
import uuid
from pathlib import Path

PU = Path("/home/jc/Projects/Trazador/03_Hardware/V7/placa_unica")
PROJ = "Trazador_V7A_Unica"
SHEETS = ["01_Input", "02_Sense_I", "03_Sense_V", "04_ADC", "05_Clock_Power", "06_MCU"]


def balanced(text: str, start: int) -> tuple[int, str]:
    depth = 0
    j = start
    instr = esc = False
    while j < len(text):
        c = text[j]
        if instr:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                instr = False
        else:
            if c == '"':
                instr = True
            elif c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    return j + 1, text[start:j + 1]
        j += 1
    raise ValueError("bloque sin cerrar")


def lib_symbols(text: str) -> dict[str, dict[str, tuple]]:
    i = text.find("(lib_symbols")
    _end, block = balanced(text, i)
    out = {}
    j = 0
    while True:
        k = block.find('(symbol "', j)
        if k < 0:
            break
        e, b = balanced(block, k)
        name = re.match(r'\(symbol "([^"]+)"', b).group(1)
        pins = {}
        for m in re.finditer(
                r'\(pin\s+(\S+)\s+line\s+\(at\s+([-\d.]+)\s+([-\d.]+)\s+(\d+)\)\s+'
                r'\(length\s+[\d.]+\)(?:\s*\(hide yes\))?\s*'
                r'\(name "([^"]+)".*?\(number "([^"]+)"', b, re.S):
            pins[m.group(6)] = (m.group(1), float(m.group(2)), float(m.group(3)),
                                int(m.group(4)), m.group(5))
        if pins:
            out[name] = pins
        j = e
    return out


def instances(text: str):
    out = []
    i = 0
    pat = re.compile(r'\(symbol\s*\(lib_id "([^"]+)"\)\s*'
                     r'\(at ([-\d.]+) ([-\d.]+) (\d+)\)')
    while True:
        m = pat.search(text, i)
        if not m:
            break
        e, b = balanced(text, m.start())
        ref = re.search(r'\(property "Reference" "([^"]+)"', b)
        mir = re.search(r'\(mirror ([xy])\)', b)
        out.append(dict(start=m.start(), end=e, block=b, lib=m.group(1),
                        x=float(m.group(2)), y=float(m.group(3)), rot=int(m.group(4)),
                        mirror=mir.group(1) if mir else None,
                        ref=ref.group(1) if ref else None))
        i = e
    return out


def xform(px, py, rot, mirror):
    if mirror == "x":
        py = -py
    elif mirror == "y":
        px = -px
    if rot == 0:
        return px, -py
    if rot == 90:
        return -py, -px
    if rot == 180:
        return -px, py
    if rot == 270:
        return py, px
    raise ValueError(rot)


def pin_xy(libs, inst, pin):
    pins = libs.get(inst["lib"], {})
    if pin not in pins:
        raise KeyError(f"{inst['ref']}: pin {pin} no en {inst['lib']}")
    _t, px, py, _a, _n = pins[pin]
    dx, dy = xform(px, py, inst["rot"], inst["mirror"])
    return round(inst["x"] + dx, 3), round(inst["y"] + dy, 3)


def find_pin_by_name(libs, inst, name):
    for num, (_t, _x, _y, _a, nm) in libs.get(inst["lib"], {}).items():
        if nm == name:
            return num
    raise KeyError(f"{inst['ref']}: pin {name} no encontrado")


def wire_blocks(text):
    out = []
    for m in re.finditer(r'\(wire\s*\(pts\s*\(xy ([-\d.]+) ([-\d.]+)\)\s*'
                         r'\(xy ([-\d.]+) ([-\d.]+)\)', text):
        e, b = balanced(text, m.start())
        out.append(dict(start=m.start(), end=e,
                        x1=float(m.group(1)), y1=float(m.group(2)),
                        x2=float(m.group(3)), y2=float(m.group(4))))
    return out


def labels(text):
    out = []
    for m in re.finditer(r'\((global_label|label)\s+"([^"]+)"', text):
        e, b = balanced(text, m.start())
        at = re.search(r'\(at ([-\d.]+) ([-\d.]+)', b)
        out.append(dict(start=m.start(), end=e, kind=m.group(1), name=m.group(2),
                        x=float(at.group(1)), y=float(at.group(2))))
    return out


def label_at(text, x, y, tol=0.06):
    for lb in labels(text):
        if abs(lb["x"] - x) < tol and abs(lb["y"] - y) < tol:
            return lb
    return None


def far_end(wl, x, y, tol=0.06):
    if abs(wl["x1"] - x) < tol and abs(wl["y1"] - y) < tol:
        return wl["x2"], wl["y2"]
    if abs(wl["x2"] - x) < tol and abs(wl["y2"] - y) < tol:
        return wl["x1"], wl["y1"]
    return None


def rename_label_at(text, libs, inst, pin, newname):
    x, y = pin_xy(libs, inst, pin)
    for wl in wire_blocks(text):
        fe = far_end(wl, x, y)
        if fe is None:
            continue
        lb = label_at(text, *fe)
        if lb:
            s, e = lb["start"], lb["end"]
            new_block = re.sub(r'(\((?:global_label|label)\s+")[^"]+(")',
                               lambda m: m.group(1) + newname + m.group(2), text[s:e], count=1)
            return text[:s] + new_block + text[e:], f"{inst['ref']}.{pin}: {lb['name']} -> {newname}"
    raise RuntimeError(f"{inst['ref']}.{pin}: no se hallo etiqueta en el extremo del cable")


def delete_symbol(text, libs, ref):
    """Elimina el simbolo, sus cables de stub y las etiquetas del extremo libre."""
    inst = [i for i in instances(text) if i["ref"] == ref]
    if not inst:
        raise KeyError(ref)
    inst = inst[0]
    spans = [(inst["start"], inst["end"])]
    removed_labels = []
    for pin in libs.get(inst["lib"], {}):
        x, y = pin_xy(libs, inst, pin)
        for wl in wire_blocks(text):
            fe = far_end(wl, x, y)
            if fe is None:
                continue
            spans.append((wl["start"], wl["end"]))
            lb = label_at(text, *fe)
            if lb:
                spans.append((lb["start"], lb["end"]))
                removed_labels.append(lb["name"])
    for s, e in sorted(set(spans), reverse=True):
        text = text[:s] + text[e:]
    return text, removed_labels


def add_stub_label(text, x, y, dx, dy, net):
    tx, ty = x + dx, y + dy
    wire = (f'  (wire\n    (pts\n      (xy {x:.2f} {y:.2f}) (xy {tx:.2f} {ty:.2f})\n    )\n'
            f'    (stroke\n      (width 0.15)\n      (type default)\n    )\n'
            f'    (uuid "{uuid.uuid4()}")\n  )')
    gl = (f'  (global_label "{net}"\n    (shape bidirectional)\n    (at {tx:.2f} {ty:.2f} 0)\n'
          f'    (fields_autoplaced yes)\n    (effects\n      (font\n        (size 1.27 1.27)\n      )\n'
          f'      (justify left bottom)\n    )\n    (uuid "{uuid.uuid4()}")\n'
          f'    (property "Intersheetrefs" "${{INTERSHEET_REFS}}"\n      (at {tx:.2f} {ty:.2f} 0)\n'
          f'      (effects (font (size 1.27 1.27)) hide)\n    )\n  )')
    i = text.find("\t(sheet_instances")
    if i < 0:
        raise RuntimeError("sin sheet_instances")
    return text[:i] + wire + "\n" + gl + "\n" + text[i:]


def connect_pin_to_net(text, libs, inst, pin, net):
    """Agrega cable+etiqueta en un pin que estaba sin conectar."""
    x, y = pin_xy(libs, inst, pin)
    _t, px, py, _a, _n = libs[inst["lib"]][pin]
    if abs(px) >= abs(py):
        dx, dy = (2.54 if px >= 0 else -2.54), 0.0
    else:
        dx, dy = 0.0, (2.54 if py < 0 else -2.54)
    return add_stub_label(text, x, y, dx, dy, net)


def root_sheets(text):
    existing = set(re.findall(r'\(property "Sheetfile" "([^"]+)"', text))
    adds = []
    for fname, name, page, x, y, uid in [
            ("07_Power.kicad_sch", "07 Potencia y conmutacion", "8", 30, 420, "a07c0a07-0000-4000-8000-000000000007"),
            ("08_Supplies.kicad_sch", "08 Alimentacion 12 V y USB", "9", 240, 420, "a08c0a08-0000-4000-8000-000000000008"),
            ("09_TestPoints.kicad_sch", "09 Test points y DS18B20", "10", 450, 420, "a09c0a09-0000-4000-8000-000000000009")]:
        if fname in existing:
            continue
        adds.append(f'''\t(sheet
\t\t(at {x} {y})
\t\t(size 170 120)
\t\t(stroke (width 0) (type solid))
\t\t(fill (color 0 0 0 0.0000))
\t\t(uuid "{uid}")
\t\t(property "Sheetname" "{name}"
\t\t\t(at {x} {y-1.27} 0)
\t\t\t(effects (font (size 1.905 1.905) bold) (justify left bottom))
\t\t)
\t\t(property "Sheetfile" "{fname}"
\t\t\t(at {x+0.5} {y+1.27} 0)
\t\t\t(effects (font (size 1.27 1.27)) (justify left top))
\t\t)
\t\t(instances
\t\t\t(project "{PROJ}"
\t\t\t\t(path "/04eb1d27-83a4-40c1-9f67-ccd4402f2b27"
\t\t\t\t\t(page "{page}")
\t\t\t\t)
\t\t\t)
\t\t)
\t)
''')
    i = text.find("\t(sheet_instances")
    return text[:i] + "".join(adds) + text[i:], len(adds)


def main(apply: bool):
    log = []
    for s in SHEETS:
        p = PU / f"{s}.kicad_sch"
        t = p.read_text()
        t2 = t.replace('(project "Mod_MED_V7"', f'(project "{PROJ}"')
        if t2 != t:
            log.append(f"{s}: proyecto renombrado")
        if apply:
            p.write_text(t2)

    # 02
    p = PU / "02_Sense_I.kicad_sch"
    t = p.read_text()
    n1 = t.count('"VIN_FUSED"')
    t = t.replace('"VIN_FUSED"', '"PANEL+"')
    n2 = t.count('"SHUNT_LO"')
    t = t.replace('"SHUNT_LO"', '"SHUNT_PWR_N"')
    # AMC3301: LDO_OUT (13) -> DCDC_IN (16), como exige el datasheet D-0004
    libs = lib_symbols(t)
    u2 = [i for i in instances(t) if i["ref"] == "U2"][0]
    t, msg = rename_label_at(t, libs, u2, "16", "LDO_OUT")
    t = connect_pin_to_net(t, libs, u2, "13", "LDO_OUT")
    log.append(f"02: {msg}; U2.13 conectado a LDO_OUT")
    log.append(f"02: VIN_FUSED->PANEL+ ({n1}), SHUNT_LO->SHUNT_PWR_N ({n2})")
    if apply:
        p.write_text(t)

    # 03: el rail aislado del canal Vpanel se separa del de Vbanco
    p = PU / "03_Sense_V.kicad_sch"
    t = p.read_text()
    n = t.count('"3V3_ISO"')
    t = t.replace('"3V3_ISO"', '"+3V3_ISO_V"')
    log.append(f"03: 3V3_ISO->+3V3_ISO_V ({n})")
    if apply:
        p.write_text(t)

    # 05
    p = PU / "05_Clock_Power.kicad_sch"
    t = p.read_text()
    n = t.count('"VIN_FUSED"')
    t = t.replace('"VIN_FUSED"', '"PANEL+"')
    log.append(f"05: VIN_FUSED->PANEL+ ({n})")
    libs = lib_symbols(t)
    for ref in ("#FLG01", "#FLG03", "#FLG04", "#FLG08"):
        t, removed = delete_symbol(t, libs, ref)
        log.append(f"05: {ref} eliminado (etiquetas: {removed})")
    if apply:
        p.write_text(t)

    # 06
    p = PU / "06_MCU.kicad_sch"
    t = p.read_text()
    libs = lib_symbols(t)
    u7 = [i for i in instances(t) if i["ref"] == "U7"][0]
    pin5 = find_pin_by_name(libs, u7, "GPIO5")
    # GPIO5 ya estaba ocupado por ADC_DRDY en Mod_MED: se mueve ADC_DRDY a GPIO37
    t, msg = rename_label_at(t, libs, u7, pin5, "DS18B20")
    log.append(f"06: {msg} (D-016; ADC_DRDY se mueve a GPIO37)")
    c = t.count('"SPARE_GPIO37"')
    t = t.replace('"SPARE_GPIO37"', '"ADC_DRDY"')
    log.append(f"06: SPARE_GPIO37->ADC_DRDY ({c})")
    for old, new in [("SPARE_GPIO35", "PGOOD_3V3"), ("SPARE_GPIO36", "PGOOD_12V"),
                     ("SPARE_GPIO38", "CMD_Q1"), ("GPIO46", "CMD_Q2"),
                     ("JTAG_TDI", "REV_FLAG"), ("JTAG_TCK", "RTC_INT"),
                     ("JTAG_TDO", "RTC_SQW"), ("TFT_BL", "+3V3")]:
        c = t.count(f'"{old}"')
        t = t.replace(f'"{old}"', f'"{new}"')
        log.append(f"06: {old}->{new} ({c})")
    if apply:
        p.write_text(t)

    # 04
    p = PU / "04_ADC.kicad_sch"
    t = p.read_text()
    libs = lib_symbols(t)
    inst = {i["ref"]: i for i in instances(t) if i["ref"] in ("R14", "R15", "J3")}
    for ref, pin, new in [("J3", "2", "GND"), ("R14", "1", "V2_ATTP"), ("R15", "1", "V2_ATTN")]:
        t, msg = rename_label_at(t, libs, inst[ref], pin, new)
        log.append("04: " + msg)
    if apply:
        p.write_text(t)

    # root
    p = PU / f"{PROJ}.kicad_sch"
    t = p.read_text()
    t = t.replace('(project "Mod_MED_V7"', f'(project "{PROJ}"')
    t = t.replace("Mod_MED_V7 - PCBA de medicion Trazador I-V V7",
                  f"{PROJ} - placa unica P+S+C+X Trazador I-V V7")
    t = t.replace('(paper "A2")', '(paper "A1")')
    t, n = root_sheets(t)
    log.append(f"root: {n} hoja(s) agregada(s)")
    if apply:
        p.write_text(t)

    # .pro
    p = PU / f"{PROJ}.kicad_pro"
    d = json.loads(p.read_text())
    d.setdefault("meta", {})["filename"] = f"{PROJ}.kicad_pro"
    s = json.dumps(d, indent=2).replace("Mod_MED_V7", PROJ)
    log.append("pro: filename y referencias renombradas")
    if apply:
        p.write_text(s)

    print("\n".join(log))


if __name__ == "__main__":
    main(apply="--apply" in sys.argv)
