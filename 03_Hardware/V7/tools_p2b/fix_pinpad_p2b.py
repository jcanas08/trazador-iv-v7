#!/usr/bin/env python3
"""Corrige el pin/pad de la placa V7-A detectado por `kicad-ops pinpad`.

1. J4 (USB-C): las 4 lenguetas `SH` del footprint estandar no tienen pad
   numerado `S1`, que es el pin del simbolo. Se renumeran a `S1` y se atan a
   GND. El footprint fisico no cambia; solo el numero interno del pad.
2. D23/D24 (MBR30200CT, TO-220-3): el datasheet dice pin 1 = A1, pin 2 = K,
   pin 3 = A2. El simbolo anterior tenia 1 = K y 2 = A, dejaba el pad 3
   flotante y invertia el diodo en el cobre. Se atan A1/A2 a PGND y K a BANCO+.

Idempotente: si ya esta corregido, no cambia nada. Respalda el PCB antes de
escribir. Ejecutar con el Python que tiene pcbnew (10.0.8):

    /home/jc/.venvs/kicad/bin/python tools_p2b/fix_pinpad_p2b.py
"""
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

import pcbnew

ROOT = Path("/home/jc/Projects/Trazador")
PCB = ROOT / "03_Hardware/V7/placa_unica/Trazador_V7A_Unica.kicad_pcb"
BACKUP_DIR = ROOT / "00_Gestion" / f"backup_p2b_pinpad_{datetime.now():%Y%m%d_%H%M%S}"


def main() -> int:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    backup = BACKUP_DIR / PCB.name
    shutil.copy2(PCB, backup)
    print(f"respaldo: {backup}")

    board = pcbnew.LoadBoard(str(PCB))
    gnd = board.FindNet("GND")
    pgnd = board.FindNet("PGND")
    banco = board.FindNet("BANCO+")
    if not (gnd and pgnd and banco):
        raise SystemExit("faltan nets GND/PGND/BANCO+ en el PCB")

    changes = []

    j4 = board.FindFootprintByReference("J4")
    if j4 is None:
        raise SystemExit("no existe J4")
    for pad in j4.Pads():
        if (pad.GetNumber() or "").strip() == "SH":
            pad.SetNumber("S1")
            pad.SetNet(gnd)
            changes.append("J4 SH -> S1/GND")

    for ref in ("D23", "D24"):
        fp = board.FindFootprintByReference(ref)
        if fp is None:
            raise SystemExit(f"no existe {ref}")
        for pad in fp.Pads():
            number = (pad.GetNumber() or "").strip()
            if number in ("1", "3"):
                pad.SetNet(pgnd)
                changes.append(f"{ref} pad {number} -> PGND")
            elif number == "2":
                pad.SetNet(banco)
                changes.append(f"{ref} pad {number} -> BANCO+")

    if not changes:
        print("sin cambios: ya estaba corregido")
        return 0

    pcbnew.SaveBoard(str(PCB), board)
    print(f"cambios aplicados: {len(changes)}")
    for change in changes:
        print("  " + change)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
