#!/usr/bin/env python3
"""Utilidades para generar hojas KiCad 10 del proyecto de placa unica V7-A.

Formato de salida verificado contra los esquematicos de Mod_MED_V7 / Trazador_V7:
simbolos embebidos, una etiqueta global por pin, sin cables largos.
"""
from __future__ import annotations

import re
import uuid
from pathlib import Path

PROJECT = "Trazador_V7A_Unica"
PREFIX = "V7A"
ROOT_UUID = "04eb1d27-83a4-40c1-9f67-ccd4402f2b27"
KICAD_SYM = Path("/home/jc/Projects/Trazador/Mod_MED_V7/lib/Mod_MED_V7.kicad_sym")
SYS_SYM = Path("/usr/share/kicad/symbols")


def U() -> str:
    return str(uuid.uuid4())


# ----------------------------------------------------------------------------
# simbolos
# ----------------------------------------------------------------------------
def _balanced(text: str, start: int) -> str:
    depth = 0
    j = start
    instr = False
    esc = False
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
                    return text[start:j + 1]
        j += 1
    raise ValueError("bloque sin cerrar")


def extract_symbol(path: Path, name: str, new_name: str | None = None,
                   value: str | None = None, footprint: str | None = None,
                   datasheet: str | None = None) -> str:
    """Extrae (symbol "name") de una libreria y lo prepara para embeber."""
    text = path.read_text()
    i = text.find(f'(symbol "{name}"')
    if i < 0:
        raise KeyError(f"{name} no esta en {path}")
    block = _balanced(text, i)
    new_name = new_name or name
    # nombre superior -> "MED:new_name"
    block = block.replace(f'(symbol "{name}"', f'(symbol "{PREFIX}:{new_name}"', 1)
    # subunidades: "<name>_0_1" -> "<new_name>_0_1"
    block = block.replace(f'(symbol "{name}_', f'(symbol "{new_name}_')
    # resolver herencia
    block = re.sub(r'\n\s*\(extends "[^"]+"\)', "", block, count=1)
    block = re.sub(r'\n\s*\(embedded_fonts no\)', "", block)
    # propiedades
    if value is not None:
        block = re.sub(r'(\(property "Value" ")[^"]*(")', lambda m: m.group(1) + value + m.group(2), block, count=1)
    if footprint is not None:
        block = re.sub(r'(\(property "Footprint" ")[^"]*(")', lambda m: m.group(1) + footprint + m.group(2), block, count=1)
    if datasheet is not None:
        block = re.sub(r'(\(property "Datasheet" ")[^"]*(")', lambda m: m.group(1) + datasheet + m.group(2), block, count=1)
    return block.strip()


def sym(name: str, ref: str, pins: list[tuple]) -> str:
    """Simbolo simple: rectangle + pines. pins=(num,name,etype,x,y,angle)."""
    xs = [p[3] for p in pins]
    ys = [p[4] for p in pins]
    x0, x1 = min(xs) - 5.08, max(xs) + 5.08
    y0, y1 = min(ys) - 5.08, max(ys) + 5.08
    L = [f'  (symbol "{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)',
         f'    (property "Reference" "{ref}" (at 0 0 0) (effects (font (size 1.27 1.27))))',
         f'    (property "Value" "{name}" (at 0 0 0) (effects (font (size 1.27 1.27))))',
         f'    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27))))',
         f'    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27))))',
         f'    (symbol "{name}_0_1"',
         f'      (rectangle (start {x0:.2f} {y0:.2f}) (end {x1:.2f} {y1:.2f}) '
         f'(stroke (width 0.254)) (fill (type background)))',
         f'    )',
         f'    (symbol "{name}_1_1"']
    for num, nm, et, x, y, a in pins:
        if a == 0:
            a = 180
        elif a == 180:
            a = 0
        L.append(f'    (pin {et} line (at {x:.2f} {y:.2f} {a}) (length 2.54) '
                 f'(name "{nm}" (effects (font (size 1.27 1.27)))) '
                 f'(number "{num}" (effects (font (size 1.27 1.27)))))')
    L += ['    )', '  )']
    return "\n".join(L)


def pins_of(block: str) -> dict[str, tuple[str, float, float, int]]:
    """num -> (tipo, x, y, angulo) de un bloque (symbol ...)."""
    out = {}
    for m in re.finditer(
            r'\(pin\s+(\S+)\s+line\s+\(at\s+([-\d.]+)\s+([-\d.]+)\s+(\d+)\)\s+'
            r'\(length\s+[\d.]+\)(?:\s*\(hide yes\))?\s*'
            r'\(name "[^"]*".*?\(number "([^"]+)"', block, re.S):
        out[m.group(5)] = (m.group(1), float(m.group(2)), float(m.group(3)), int(m.group(4)))
    return out


# ----------------------------------------------------------------------------
# emision de hoja
# ----------------------------------------------------------------------------
class Sheet:
    def __init__(self, title: str, rev: str = "P1B", paper: str = "A1", notes: list[tuple] | None = None, sheet_uuid: str | None = None):
        self.title = title
        self.rev = rev
        self.sheet_uuid = sheet_uuid or U()
        self.paper = paper
        self.libs: dict[str, str] = {}
        self.comps: list[dict] = []
        self.notes = notes or []

    def add_lib(self, key: str, block: str):
        self.libs[key] = block

    def remap(self, mapping: dict[str, str]):
        for c in self.comps:
            c["ref"] = mapping.get(c["ref"], c["ref"])

    def add(self, ref: str, lib: str, value: str, fp: str, lcsc: str, mpn: str,
            x: float, y: float, pins: dict[str, str], dnp: bool = False,
            datasheet: str = "", desc: str = ""):
        self.comps.append(dict(ref=ref, lib=lib, value=value, fp=fp, lcsc=lcsc, mpn=mpn,
                               x=x, y=y, pins=pins, dnp=dnp, datasheet=datasheet, desc=desc))

    def emit(self, path: Path):
        libtxt = "\n".join(self.libs[k] for k in sorted(self.libs))
        pinmap = {k: pins_of(self.libs[k]) for k in self.libs}
        parts, wires, labels, noconnects = [], [], [], []
        for c in self.comps:
            lname = c["lib"]
            if lname not in self.libs:
                raise KeyError(f"{c['ref']}: lib {lname} no registrada")
            pins = "\n".join([f'      (pin "{n}"\n        (uuid "{U()}")\n      )' for n in c["pins"]])
            props = (
                f'    (property "Reference" "{c["ref"]}"\n      (at {c["x"]} {c["y"]-10} 0)\n'
                f'      (effects (font (size 1.27 1.27)) (justify left))\n    )\n'
                f'    (property "Value" "{c["value"]}"\n      (at {c["x"]} {c["y"]+10} 0)\n'
                f'      (effects (font (size 1.27 1.27)) (justify left))\n    )\n'
                f'    (property "Footprint" "{c["fp"]}"\n      (at {c["x"]} {c["y"]} 0)\n      (hide yes)\n    )\n'
                f'    (property "LCSC" "{c["lcsc"]}"\n      (at {c["x"]} {c["y"]} 0)\n      (hide yes)\n    )\n'
                f'    (property "MPN" "{c["mpn"]}"\n      (at {c["x"]} {c["y"]} 0)\n      (hide yes)\n    )\n'
                f'    (property "Datasheet" "{c["datasheet"]}"\n      (at {c["x"]} {c["y"]} 0)\n      (hide yes)\n    )\n'
                f'    (property "Description" "{c["desc"]}"\n      (at {c["x"]} {c["y"]} 0)\n      (hide yes)\n    )')
            parts.append(
                f'  (symbol (lib_id "{PREFIX}:{c["lib"]}")\n    (at {c["x"]} {c["y"]} 0)\n    (unit 1)\n'
                f'    (exclude_from_sim no)\n    (in_bom yes)\n    (on_board yes)\n'
                f'    (dnp {"yes" if c["dnp"] else "no"})\n    (uuid "{U()}")\n{props}{pins}\n'
                f'    (instances\n      (project "{PROJECT}"\n        (path "/{ROOT_UUID}/{self.sheet_uuid}"\n'
                f'          (reference "{c["ref"]}")\n          (unit 1)\n        )\n      )\n    )\n  )')
            for pn, net in c["pins"].items():
                pm = pinmap[lname].get(pn)
                if pm is None:
                    raise KeyError(f"{c['ref']} pin {pn} no existe en {lname}")
                et, dx, dy, _ang = pm
                if et == "no_connect":
                    continue
                tx, ty = c["x"] + dx, c["y"] - dy
                if net == "NC":
                    noconnects.append(f'  (no_connect\n    (at {tx:.2f} {ty:.2f})\n    (uuid "{U()}")\n  )')
                    continue
                if abs(dx) >= abs(dy):
                    ox, oy = tx + (5.08 if dx > 0 else -5.08), ty
                    ang = 0 if dx > 0 else 180
                    just = "left bottom" if ang == 0 else "right bottom"
                    segs = [(tx, ty, ox, oy)]
                else:
                    ey = ty - 5.08 if dy > 0 else ty + 5.08
                    ox, oy = tx - 7.62, ey
                    ang = 180
                    just = "right bottom"
                    segs = [(tx, ty, tx, ey), (tx, ey, ox, oy)]
                for ax, ay, bx, by in segs:
                    wires.append(f'  (wire\n    (pts\n      (xy {ax:.2f} {ay:.2f}) (xy {bx:.2f} {by:.2f})\n    )\n'
                                 f'    (stroke\n      (width 0.15)\n      (type default)\n    )\n    (uuid "{U()}")\n  )')
                labels.append(
                    f'  (global_label "{net}"\n    (shape bidirectional)\n    (at {ox:.2f} {oy:.2f} {ang})\n'
                    f'    (fields_autoplaced yes)\n    (effects\n      (font\n        (size 1.27 1.27)\n      )\n      (justify {just})\n    )\n'
                    f'    (uuid "{U()}")\n    (property "Intersheetrefs" "${{INTERSHEET_REFS}}"\n'
                    f'      (at {ox:.2f} {oy:.2f} {ang})\n      (effects (font (size 1.27 1.27)) hide)\n    )\n  )')
        texts = []
        for tx, ty, s, size in self.notes:
            texts.append(f'  (text "{s}"\n    (at {tx} {ty} 0)\n'
                         f'    (effects (font (size {size} {size})) (justify left bottom))\n'
                         f'    (uuid "{U()}")\n  )')
        header = (f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "10.0")\n'
                  f'  (uuid "{self.sheet_uuid}") (paper "{self.paper}")\n'
                  f'  (title_block (title "{self.title}") (company "Trazador IV / UAM") '
                  f'(rev "{self.rev}") (date "2026-12-10"))\n'
                  f'  (lib_symbols\n{libtxt}\n  )\n')
        sch = (header + "\n".join(parts) + "\n" + "\n".join(noconnects) + "\n" +
               "\n".join(wires) + "\n" + "\n".join(labels) + "\n" + "\n".join(texts) +
               '\n  (sheet_instances (path "/" (page "1")))\n  (embedded_fonts no)\n)\n')
        path.write_text(sch)
        return len(self.comps), len(labels)
