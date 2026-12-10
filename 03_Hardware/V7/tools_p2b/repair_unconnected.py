#!/usr/bin/env python3
"""Cierra huecos de conectividad del ruteo automático con tracks directos.

Lee los pares 'unconnected_items' del DRC JSON y une cada par con un track del
mismo net y ancho de clase. Si los ítems están en capas distintas, pone una via
en cada extremo y un track en F.Cu. Es una reparación geométrica: después hay
que volver a pasar DRC y corregir clearance/shorts.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import pcbnew

if len(sys.argv) != 3:
    raise SystemExit("uso: repair_unconnected.py board.kicad_pcb drc.json")

BOARD = Path(sys.argv[1])
DRC = Path(sys.argv[2])
shutil.copy2(BOARD, BOARD.with_suffix(".kicad_pcb.bak-repair"))

HV = {"PANEL+", "PANEL_IN+", "BANCO+", "SRC_COM", "SHUNT_PWR_N", "SHUNT_HI", "SHUNT_LO_S",
      "SNUB_A", "RD_Q2", "VDIV_MID", "VDIV3_MID", "VDIV_BCO", "U19_VIN", "AMC_VIN",
      "AMC_INP", "AMC_INN", "UVLO_DIV", "RON_NET", "SW_3V3", "BST_3V3", "SW_12V",
      "BST_12V", "EN_3V3", "EN_12V", "RON_12V"}
ISO = {"GND1_HV", "HGND_I", "+3V3_ISO_V", "+3V3_ISO_B", "DCDC_OUT", "LDO_OUT",
       "HLDO_OUT", "V_OUTP", "V_OUTN", "V2_OUTP", "V2_OUTN", "V2_ATTP", "V2_ATTN",
       "I_OUTP", "I_OUTN", "SHTDN_1311"}
PWR = {"GND", "PGND", "+3V3", "+12V_SYS", "+12V_Q1", "+12V_Q2", "+3V3_OR", "VBUS",
       "3V3_VDDA", "PGOOD_3V3", "PGOOD_12V", "EN_Q1", "CMD_Q1", "CMD_Q2", "SAFE5",
       "OV_OK", "OCP_OK", "REF_1242", "VOUT_I", "VOUT_VDIV"}


def width_for(net: str) -> float:
    if net in HV:
        return 3.0
    if net in ISO:
        return 0.4
    if net in PWR:
        return 1.0
    return 0.25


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


def add_track(board, net, layer, p1, p2, width):
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(p1)
    t.SetEnd(p2)
    t.SetWidth(pcbnew.FromMM(width))
    t.SetLayer(layer)
    t.SetNet(net)
    board.Add(t)


def add_via(board, net, pos, width_mm=0.6, drill_mm=0.3):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(pos)
    v.SetWidth(pcbnew.FromMM(width_mm))
    v.SetDrill(pcbnew.FromMM(drill_mm))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetNet(net)
    board.Add(v)


def main() -> int:
    board = pcbnew.LoadBoard(str(BOARD))
    data = json.loads(DRC.read_text())
    added = 0
    skipped = 0
    for item in data.get("unconnected_items", []):
        items = item.get("items") or []
        if len(items) < 2:
            skipped += 1
            continue
        d1, d2 = items[0].get("description", ""), items[1].get("description", "")
        n1, n2 = net_of(d1), net_of(d2)
        if not n1 or n1 != n2:
            skipped += 1
            continue
        net = board.FindNet(n1)
        if net is None:
            skipped += 1
            continue
        p1, p2 = pos_of(items[0]), pos_of(items[1])
        l1, l2 = layer_of(board, d1), layer_of(board, d2)
        width = width_for(n1)
        if l1 == l2:
            add_track(board, net, l1, p1, p2, width)
        else:
            add_via(board, net, p1)
            add_via(board, net, p2)
            add_track(board, net, pcbnew.F_Cu, p1, p2, width)
        added += 1

    pcbnew.SaveBoard(str(BOARD), board)
    print(f"reparaciones: {added}, omitidas: {skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
