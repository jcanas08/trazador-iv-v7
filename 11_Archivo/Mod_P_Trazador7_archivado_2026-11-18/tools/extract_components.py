"""Extrae el mapa de componentes/nets del generador y lo deja en JSON."""
import json, re, runpy, sys
from pathlib import Path

BASE = Path.home()/"Projects/Trazador/Mod_P_Trazador7"
# ejecuta gen_parte2 en un namespace, capturando C
src = (BASE/"tools"/"gen_parte2.py").read_text()
src = src.replace('(K / f"{PROJ}.kicad_sch").write_text(sch)', 'pass')
ns = {"__name__":"__mp__"}
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src, "gen_parte2.py", "exec"), ns)
C = ns["C"]
out=[]
for c in C:
    if not c["fp"]:  # flags
        continue
    out.append({"ref":c["ref"],"lib":c["lib"],"value":c["value"],"fp":c["fp"],
                "lcsc":c["lcsc"],"mpn":c["mpn"],"x":c["x"],"y":c["y"],
                "pins":c["pins"]})
(BASE/"kicad/components.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print("componentes:", len(out))
nets={}
for c in out:
    for pn,n in c["pins"].items(): nets.setdefault(n,0); nets[n]+=1
print("nets:", len(nets))
print("con lcsc:", sum(1 for c in out if c["lcsc"] not in ("-","")))
