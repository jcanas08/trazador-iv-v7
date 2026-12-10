"""Plantilla de layout LTspice sobre rejilla de 16 mil.

Copiar a `tools/layout_<circuito>.py`, cambiar símbolos/valores y ejecutar con
el Python que tenga acceso a `asc_lib.py`:

    python3 tools/layout_<circuito>.py

No es un ejemplo eléctrico complejo: muestra el patrón seguro (pines, cables,
flags horizontales, textos y lint). Para un circuito nuevo, primero guardar su
netlist de referencia y después dibujar.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for candidate in (HERE.parent, HERE.parent / "scripts"):
    if (candidate / "asc_lib.py").exists():
        sys.path.insert(0, str(candidate))
        break
else:
    raise SystemExit("no encuentro asc_lib.py junto a la plantilla ni en scripts/")
from asc_lib import Sch  # noqa: E402

s = Sch(extra_sym_dirs=[HERE])  # añadir aquí la carpeta de .asy propios

# --- componentes ---------------------------------------------------------
# Todas las posiciones deben ser múltiplos de 16. Los textos se colocan con
# coordenadas absolutas deseadas; asc_lib aplica la rotación inversa.
V1 = s.part("voltage", "V1", 240, 320, value="10",
            ref_at=(-40, 40, "Right"), val_at=(-40, 72, "Right"))
R1 = s.part("res", "R1", 400, 208, value="10k",
            ref_at=(-40, 8, "Right"), val_at=(-40, 36, "Right"))
R2 = s.part("res", "R2", 400, 400, value="10k",
            ref_at=(-40, 8, "Right"), val_at=(-40, 36, "Right"))

# --- cableado ------------------------------------------------------------
# Usar part.pin(...) en lugar de suponer coordenadas.
s.wire(V1.pin("+"), (240, 224), R1.pin(0))
s.wire(R1.pin(1), R2.pin(0))
s.wire(R2.pin(1), (416, 528), (240, 528), V1.pin("-"))

# --- etiquetas de red ----------------------------------------------------
# Un stub horizontal corto + flag en el extremo: la etiqueta sale horizontal.
s.wire(R1.pin(0), (416, 192), (448, 192))
s.flag((448, 192), "vmid")
s.flag((416, 528), "0")

# --- textos y directivas -------------------------------------------------
s.text(64, 40, "Plantilla de esquemático LTspice")
s.text(64, 72, "Rejilla de 16 mil; textos fuera de cuerpos y cables")
s.text(64, 104, ".tran 0 5 0", directive=True)

# --- control de calidad --------------------------------------------------
issues = s.lint()
if issues:
    print("LINT:")
    for issue in issues:
        print(" -", issue)
    raise SystemExit(1)

out = Path("/tmp/plantilla_ltspice.asc")
s.emit(out)
print("escrito:", out)
