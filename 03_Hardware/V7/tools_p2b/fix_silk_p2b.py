#!/usr/bin/env python3
"""Oculta referencias de pasivos en serigrafía para eliminar silk_over_copper.

Los valores se conservan; el dibujo de ensamble sigue en F.Fab. Idempotente.
"""
from __future__ import annotations

import shutil
import sys
from datetime import datetime
from pathlib import Path

import pcbnew

PCB = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    "/home/jc/Projects/Trazador/03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_pcb")
PREFIXES = set("RCLDFNTY")


def main() -> int:
    backup = PCB.with_name(PCB.name + f".bak-silk-{datetime.now():%Y%m%d_%H%M%S}")
    shutil.copy2(PCB, backup)
    board = pcbnew.LoadBoard(str(PCB))
    changed = 0
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if len(ref) >= 2 and ref[0] in PREFIXES and ref[1:].isdigit():
            field = fp.Reference()
            if field.IsVisible():
                field.SetVisible(False)
                changed += 1
    pcbnew.SaveBoard(str(PCB), board)
    print(f"respaldo: {backup}")
    print(f"referencias ocultas: {changed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
