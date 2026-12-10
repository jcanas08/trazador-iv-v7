#!/usr/bin/env python3
"""Export an LTspice .asc to a .net and optionally compare it with a reference.

LTspice under Wine needs the Z: drive prefix for absolute paths; the distro
wrapper (`/usr/sbin/ltspice`) detaches through start.exe, so call the exe
directly for batch work.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compare_net import compare

WINEPREFIX = Path.home() / ".local/share/wineprefixes/ltspice"
LTSPICE = Path("/usr/share/ltspice/LTspice.exe")


def export_netlist(asc: Path, timeout: int = 120) -> tuple[Path, Path | None]:
    """Export asc -> net. Returns (net, backup); backup preserves a pre-existing
    .net (often tracked in git) so the caller can restore it."""
    asc = asc.resolve()
    env = dict(os.environ, WINEPREFIX=str(WINEPREFIX), WINEARCH="win64", WINEDEBUG="-all")
    net = asc.with_suffix(".net")
    backup = None
    if net.exists():
        backup = net.with_suffix(".net.preqa")
        shutil.copy2(net, backup)
        net.unlink()
    key = "Z:" + str(asc).replace("\\", "/")
    subprocess.run(["wine", str(LTSPICE), "-netlist", key],
                   env=env, timeout=timeout, check=False,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not net.exists():
        raise SystemExit(f"LTspice did not write {net}")
    return net, backup


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("asc", type=Path)
    ap.add_argument("--reference", type=Path, help="known-good .net for equivalence")
    ap.add_argument("--keep", action="store_true", help="keep the exported .net")
    args = ap.parse_args()

    net, backup = export_netlist(args.asc)
    print(f"netlist: {net}")
    rc = 0
    try:
        if args.reference:
            ok, issues = compare(args.reference, net)
            print("EQUIVALENT" if ok else "DIFFERENCES")
            for issue in issues:
                print(" -", issue)
            rc = 0 if ok else 1
    finally:
        if not args.keep:
            net.unlink(missing_ok=True)
            if backup is not None:
                shutil.move(backup, net)
        elif backup is not None:
            backup.unlink(missing_ok=True)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
