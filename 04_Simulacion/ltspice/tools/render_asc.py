#!/home/jc/.local/share/uv/tools/ltspice-mcp/bin/python
"""Render an LTspice .asc through the local ltspice-mcp server.

This uses the MCP Python API (same renderer as verify_circuit). It prints the
artifact path and any layout/quality findings. Run it before delivering a
schematic; look at the PNG, do not trust the checks alone (they ignore WINDOW
text placement).
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from ltspice_mcp.api import Api


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("asc", type=Path)
    ap.add_argument("--out", type=Path, help="copy the PNG/SVG here")
    ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--format", choices=["png", "svg"], default="png")
    args = ap.parse_args()

    api = Api(working_dir=str(Path.home()))
    try:
        result = api.verify_circuit(
            path=str(args.asc.resolve()),
            checks=["symbols", "layout", "quality"],
            render={"format": args.format, "delivery": "artifact",
                    "mode": "only", "scale": args.scale},
        )
    finally:
        api.close()

    render = result.get("render") or {}
    src = render.get("path")
    print("render:", src)
    if args.out and src:
        shutil.copy(src, args.out)
        print("copied:", args.out)
    findings = result.get("findings") or []
    print(f"findings: {len(findings)}")
    for item in findings:
        print(f" - {item.get('rule_id')} [{item.get('severity')}] {item.get('subject')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
