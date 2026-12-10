#!/usr/bin/env python3
"""Repara solo los nets de señal; los de potencia/plano se dejan para zonas."""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import pcbnew

if len(sys.argv) != 3:
    raise SystemExit("uso: repair_signals.py board.kicad_pcb drc.json")

BOARD = Path(sys.argv[1])
DRC = Path(sys.argv[2])
BIG = {
    "GND", "PGND", "+3V3", "GND1_HV", "HGND_I", "PANEL+", "PANEL_IN+", "BANCO+",
    "+12V_SYS", "SRC_COM", "SHUNT_PWR_N", "SHUNT_HI", "SHUNT_LO_S", "SNUB_A", "RD_Q2",
    "+3V3_ISO_V", "+3V3_ISO_B", "DCDC_OUT", "LDO_OUT", "HLDO_OUT", "V_OUTP", "V_OUTN",
    "V2_OUTP", "V2_OUTN", "V2_ATTP", "V2_ATTN", "I_OUTP", "I_OUTN", "SHTDN_1311",
    "VDIV_MID", "VDIV3_MID", "VDIV_BCO", "U19_VIN", "AMC_VIN", "AMC_INP", "AMC_INN",
    "UVLO_DIV", "RON_NET", "SW_3V3", "BST_3V3", "SW_12V", "BST_12V", "EN_3V3",
    "EN_12V", "RON_12V", "VBUS",
}

shutil.copy2(BOARD, BOARD.with_suffix(".kicad_pcb.bak-sigrep"))


def width_for(net: str) -> float:
    return 0.4 if net in {"GND1_HV", "HGND_I", "+3V3_ISO_V", "+3V3_ISO_B"} else 0.25


def layer_of(board, desc: str):
    for name in ("F.Cu", "B.Cu", "GND", "PWR"):
        if name in desc:
            return board.GetLayerID(name)
    return pcbnew.F_Cu


def pos_of(item):
    p = item.get("pos") or {}
    return pcbnew.VECTOR2I(pcbnew.FromMM(p["x"]), pcbnew.FromMM(p["y"]))


def net_of(desc: str) -> str:
    m = re.search(r"\[([^\]]+)\]", desc)
    return m.group(1) if m else ""


def main() -> int:
    board = pcbnew.LoadBoard(str(BOARD))
    data = json.loads(DRC.read_text())
    added = skipped = 0
    for item in data.get("unconnected_items", []):
        items = item.get("items") or []
        if len(items) < 2:
            skipped += 1
            continue
        d1, d2 = items[0].get("description", ""), items[1].get("description", "")
        n1, n2 = net_of(d1), net_of(d2)
        if not n1 or n1 != n2 or n1 in BIG:
            skipped += 1
            continue
        net = board.FindNet(n1)
        if net is None:
            skipped += 1
            continue
        p1, p2 = pos_of(items[0]), pos_of(items[1])
        l1, l2 = layer_of(board, d1), layer_of(board, d2)
        if l1 == l2:
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(p1); t.SetEnd(p2); t.SetWidth(pcbnew.FromMM(width_for(n1)))
            t.SetLayer(l1); t.SetNet(net); board.Add(t)
        added += 1
    pcbnew.SaveBoard(str(BOARD), board)
    print(f"señal reparada: {added}, omitidas: {skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
