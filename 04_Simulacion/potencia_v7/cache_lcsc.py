#!/usr/bin/env python3
"""Cache de detalles LCSC para el BOM de potencia."""
import json
import os
import subprocess
import sys

CODES = [
    "C142957", "C315888", "C395876", "C557969", "C395877", "C2990111",
    "C4154636", "C7502759", "C53238111", "C109227", "C109226", "C175352",
    "C81598", "C2128", "C2920", "C7422552", "C55111136", "C474031",
    "C134576", "C17900", "C47278851", "C2580", "C22859", "C25091",
    "C25744", "C124205", "C1525", "C15850", "C3152424", "C506848",
    "C783598", "C7465185", "C53109418", "C861175", "C1523", "C1546",
    "C38199", "C2057349", "C20345924", "C62505", "C52140431", "C150443",
    "C7420354", "C53444", "C2286", "C855341", "C861562", "C95204",
    "C110776", "C122538", "C22356470", "C25803", "C25900", "C11702",
    "C5665", "C492442", "C15849",
]
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "resultados", "lcsc_cache.json")
SCRIPT = os.path.expanduser("~/.hermes/skills/lcsc/scripts/search_lcsc.py")

cache = {}
if os.path.exists(OUT):
    cache = json.load(open(OUT))
for i, code in enumerate(CODES):
    if code in cache:
        continue
    cp = subprocess.run([sys.executable, SCRIPT, code, "--details", "--json"],
                        capture_output=True, text=True, timeout=90)
    if cp.returncode != 0:
        print(code, "FALLO", cp.stderr[-120:])
        continue
    try:
        d = json.loads(cp.stdout)["components"][0]
    except Exception as e:  # noqa: BLE001
        print(code, "PARSE", e)
        continue
    cache[code] = {
        "mpn": d.get("mpn"), "manufacturer": d.get("manufacturer"),
        "package": d.get("package"), "stock": d.get("stock"),
        "price_usd": d.get("price_usd"), "prices": d.get("prices", []),
        "description": d.get("description", ""),
    }
    print(f"{i+1:2d}/{len(CODES)} {code} {cache[code]['mpn']} "
          f"stock={cache[code]['stock']} price={cache[code]['price_usd']}")
    json.dump(cache, open(OUT, "w"), indent=1)
print("Cache:", len(cache), "en", OUT)
