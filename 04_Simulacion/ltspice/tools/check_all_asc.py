#!/usr/bin/env python3
"""Regression check for every LTspice .asc tracked in this project.

For each schematic:
  * rejects UTF-8 mojibake in values (the classic `1Âµ` capacitor bug);
  * exports the netlist with LTspice under Wine;
  * compares it with the verified reference in `reference_net/`.

Exit status is non-zero if any schematic fails. Intended to run before a commit
(the optional git hook in `tools/git-hooks/` calls it).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compare_net import compare
from qa_asc import export_netlist

ROOT = Path(__file__).resolve().parents[3]
CASES = [
    ("04_Simulacion/ltspice/V7_conmutacion/V7_conmutacion_B.asc", "V7_conmutacion_B.net"),
    ("04_Simulacion/ltspice/Simulation_Solar_Panels/Solar_Panel_Simulation.asc", "Solar_Panel_Simulation.net"),
    ("04_Simulacion/ltspice/Simulaciones_LTSpice/Simulation_High_side/Simulation1.asc", "Simulation1.net"),
    ("04_Simulacion/ltspice/Simulaciones_LTSpice/Simulation_Power_Circuit_Mosfet_Complete/Simulation_Complet_Avanced.asc", "Simulation_Complet_Avanced.net"),
    ("04_Simulacion/ltspice/Simulation_Power_Circuit_Relay_Complete/Relay_Simulation_Simple_Complete.asc", "Relay_Simulation_Simple_Complete.net"),
    ("04_Simulacion/ltspice/Simulation_Power_Circuit_Relay_Complete/Relay_Simulation_Complete.asc", "Relay_Simulation_Complete_root.net"),
    ("04_Simulacion/ltspice/Simulaciones_LTSpice/Simulation_Power_Circuit_Relay_Complete/Relay_Simulation_Complete.asc", "Relay_Simulation_Complete_simulaciones.net"),
]


def encoding_issue(path: Path) -> str | None:
    data = path.read_bytes()
    if b"\xc2\xb5" in data:
        return "contiene 'µ' codificado en UTF-8 (C2 B5); guardar en cp1252"
    try:
        text = data.decode("cp1252")
    except UnicodeDecodeError as exc:
        return f"no decodifica como cp1252: {exc}"
    if "Â" in text:
        return "contiene 'Â' (mojibake típico de UTF-8 leído como cp1252)"
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    failures = 0
    covered = {(ROOT / rel).resolve() for rel, _ in CASES}
    discovered = {
        p.resolve()
        for p in (ROOT / "04_Simulacion/ltspice").rglob("*.asc")
        if not any(part.startswith("_backup_asc_") for part in p.parts)
    }
    for extra in sorted(discovered - covered):
        print(f"FAIL  {extra.relative_to(ROOT)}: no está en CASES de check_all_asc.py")
        failures += 1
    for rel, refname in CASES:
        asc = ROOT / rel
        ref = ROOT / "04_Simulacion/ltspice/reference_net" / refname
        label = f"{asc.name} ({asc.parent.name})"
        if not asc.exists():
            print(f"FAIL  {label}: no existe")
            failures += 1
            continue
        issue = encoding_issue(asc)
        if issue:
            print(f"FAIL  {label}: {issue}")
            failures += 1
            continue
        if not ref.exists():
            print(f"FAIL  {label}: falta referencia {ref}")
            failures += 1
            continue
        net = None
        backup = None
        try:
            net, backup = export_netlist(asc)
            ok, issues = compare(ref, net)
        except Exception as exc:
            print(f"FAIL  {label}: {exc}")
            failures += 1
            continue
        finally:
            # export_netlist preserves a pre-existing .net in `.net.preqa`
            try:
                if net is not None:
                    net.unlink(missing_ok=True)
                if backup is not None and backup.exists():
                    backup.replace(net)
            except Exception:
                pass
        if ok:
            print(f"PASS  {label}")
        else:
            print(f"FAIL  {label}")
            for item in issues:
                print(f"        - {item}")
            failures += 1
    print(f"\n{len(CASES) - failures}/{len(CASES)} esquemáticos OK")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
