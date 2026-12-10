#!/usr/bin/env python3
"""Une los pares unconnected que quedan tras el ruteo incremental."""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import pcbnew

if len(sys.argv) != 3:
    raise SystemExit("uso: repair_final.py board.kicad_pcb drc.json")
BOARD = Path(sys.argv[1])
DRC = Path(sys.argv[2])
shutil.copy2(BOARD, BOARD.with_suffix(".kicad_pcb.bak-final"))


def net_of(desc: str) -> str:
    m = re.search(r"\[([^\]]+)\]", desc)
    return m.group(1) if m else ""


def layer_of(board, desc: str):
    for name in ("F.Cu", "B.Cu", "GND", "PWR"):
        if name in desc:
            return board.GetLayerID(name)
    return pcbnew.F_Cu


def pos(item):
    p = item["pos"]
    return pcbnew.VECTOR2I(pcbnew.FromMM(p["x"]), pcbnew.FromMM(p["y"]))


def width(net: str) -> float:
    if net == "+12V_SYS":
        return 0.5
    if net == "AMC_VIN":
        return 0.5
    return 0.2


def main() -> int:
    board = pcbnew.LoadBoard(str(BOARD))
    data = json.loads(DRC.read_text())
    added = 0
    for item in data.get("unconnected_items", []):
        items = item.get("items") or []
        if len(items) < 2:
            continue
        d1, d2 = items[0]["description"], items[1]["description"]
        n1, n2 = net_of(d1), net_of(d2)
        if not n1 or n1 != n2:
            continue
        net = board.FindNet(n1)
        if net is None:
            continue
        p1, p2 = pos(items[0]), pos(items[1])
        l1, l2 = layer_of(board, d1), layer_of(board, d2)
        if l1 == l2:
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(p1); t.SetEnd(p2); t.SetWidth(pcbnew.FromMM(width(n1)))
            t.SetLayer(l1); t.SetNet(net); board.Add(t)
            added += 1
    pcbnew.SaveBoard(str(BOARD), board)
    print("uniones añadidas:", added)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
