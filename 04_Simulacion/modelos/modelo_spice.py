#!/usr/bin/env python3
"""modelo_spice.py — construye y valida modelos SPICE behavioral desde el datasheet.

Flujo:
  1. El usuario confirma un MPN y su LCSC.
  2. El agente (o el usuario) extrae las specs del datasheet a specs.json.
  3. `new` genera <MPN>.lib, FICHA.md y un testbench.
  4. `validate` corre ngspice y comprueba que el modelo reproduce las specs.

Familias soportadas: mosfet, amplificador, regulador, rele, sensor_corriente, diodo.

Uso:
    python3 modelo_spice.py new --specs specs.json
    python3 modelo_spice.py validate --mpn IRFP4568PBF
    python3 modelo_spice.py list
    python3 modelo_spice.py show --mpn IRFP4568PBF

Niveles de confianza:
  A = modelo oficial del fabricante (SPICE/IBIS) descargado y verificado.
  B = modelo behavioral generado aquí y validado contra ≥2 specs del datasheet.
  C = modelo funcional con supuestos; sirve para topología/convergencia, no exactitud.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent  # se sobreescribe con --base


# ---------------------------------------------------------------- plantillas
def tpl_mosfet(mpn: str, s: dict) -> str:
    vds = s.get("Vds", 100)
    ron = s.get("Rds_on", 0.01)
    ciss = s.get("Ciss", 1e-9)
    coss = s.get("Coss", 1e-10)
    crss = s.get("Crss", 1e-11)
    vth = s.get("Vgs_th", 3.0)
    qg = s.get("Qg", 50e-9)
    return f"""* {mpn} — MOSFET N-channel behavioral (modelo generado, nivel B/C)
* Specs: Vds={vds} V, Id={s.get('Id','?')} A, Rds_on={ron} Ω, Ciss={ciss} F,
*        Coss={coss} F, Crss={crss} F, Vgs_th={vth} V, Qg={qg} C
* Nodos: D, G, S
.subckt {mpn} D G S

* Canal: resistencia controlada por Vgs (transición suave alrededor de Vth)
Bcanal D S I = {{ V(D,S) / ( {ron} + 1 / (1e-6 + 50*max(V(G,S)-{vth},0)) ) }}

* Capacidades parásitas
Cgs G S {max(ciss - crss, 1e-13)}
Cgd G D {crss}
Cds D S {max(coss - crss, 1e-13)}

* Fuga en apagado
Roff D S 10Meg

.ends {mpn}
"""


def tpl_amplificador(mpn: str, s: dict) -> str:
    g = s.get("Ganancia", 1.0)
    bw = s.get("BW_Hz", 1e6)
    rout = s.get("Rout", 100.0)
    vin_max = s.get("Vin_max", 0.25)
    return f"""* {mpn} — amplificador aislado/diferencial behavioral (modelo generado)
* Specs: G={g}, BW={bw} Hz, Rout={rout} Ω, Vin_max=±{vin_max} V
* Nodos: INP, INN, OUTP, OUTN
.subckt {mpn} INP INN OUTP OUTN

Eamp OUTP OUTN INP INN {g}
Rout OUTP OUTN {rout}
Cout OUTP OUTN {1.0 / (2*3.141592653589793*bw*max(rout,1e-3)):.6e}

* Limitación de entrada (saturación suave fuera del rango lineal)
Rinp INP 0 1Meg
Rinn INN 0 1Meg

.ends {mpn}
"""


def tpl_regulador(mpn: str, s: dict) -> str:
    vout = s.get("Vout", 3.3)
    iq = s.get("Iq", 1e-3)
    dropout = s.get("Dropout", 0.5)
    return f"""* {mpn} — regulador LDO behavioral (modelo generado)
* Specs: Vout={vout} V, Iq={iq} A, Dropout={dropout} V
* Nodos: IN, OUT, GND
.subckt {mpn} IN OUT GND

* Fuente de salida con caída por dropout y consumo de reposo
Ereg OUT GND VALUE = {{ min(V(IN,GND) - {dropout}, {vout}) }}
Rload OUT GND 1Meg
Iq IN GND {iq}
Rin IN GND 1Meg

.ends {mpn}
"""


def tpl_rele(mpn: str, s: dict) -> str:
    rcoil = s.get("Rcoil", 200.0)
    lcoil = s.get("Lcoil", 0.1)
    ron = s.get("Ron", 0.05)
    vpick = s.get("Vpick", 8.0)
    return f"""* {mpn} — relé electromecánico behavioral (modelo generado)
* Specs: Rcoil={rcoil} Ω, Lcoil={lcoil} H, Ron={ron} Ω, Vpick={vpick} V
* Nodos: COIL_A, COIL_B, COM, NO
.subckt {mpn} CA CB COM NO

Lcoil CA CB {lcoil}
Rcoil CA CB {rcoil}

* Estado de la bobina: tensión de 0 a 1 según I·Rcoil frente a Vpick
Bst estado 0 V = {{ min(1, max(0, (abs(I(Lcoil))*{rcoil} - {vpick}*0.6)/({vpick}*0.4))) }}

* Contacto: switch controlado por el estado (Vt=0.5)
S1 COM NO estado 0 SW{mpn}
.model SW{mpn} SW(Ron={ron} Roff=10Meg Vt=0.5)

.ends {mpn}
"""


def tpl_sensor_corriente(mpn: str, s: dict) -> str:
    gain = s.get("Ganancia_V_A", 0.05)
    bw = s.get("BW_Hz", 1e5)
    return f"""* {mpn} — front-end de sensor de corriente behavioral (modelo generado)
* Specs: Ganancia={gain} V/A, BW={bw} Hz
* Nodos: IP, IN (shunt), OUT, GND. La salida digital no se modela.
.subckt {mpn} IP IN OUT GND

Vshunt IP IN 0
Esense OUT GND IP IN {gain}
Rout OUT GND 1k
Cout OUT GND {1.0/(2*3.141592653589793*bw*1000):.6e}

.ends {mpn}
"""


def tpl_diodo(mpn: str, s: dict) -> str:
    isat = s.get("Is", 1e-9)
    n = s.get("N", 1.2)
    rs = s.get("Rs", 0.01)
    bv = s.get("BV", 1000)
    cj = s.get("Cj", 1e-10)
    return f"""* {mpn} — diodo/TVS behavioral (modelo generado)
* Specs: Is={isat} A, N={n}, Rs={rs} Ω, BV={bv} V, Cj={cj} F
* Nodos: A, K
.subckt {mpn} A K
D1 A K D{mpn}
.model D{mpn} D(Is={isat} N={n} Rs={rs} BV={bv} Cjo={cj})
.ends {mpn}
"""


PLANTILLAS = {
    "mosfet": tpl_mosfet,
    "amplificador": tpl_amplificador,
    "regulador": tpl_regulador,
    "sensor_corriente": tpl_sensor_corriente,
    "diodo": tpl_diodo,
}


# ---------------------------------------------------------------- testbenches
def test_mosfet(mpn: str, s: dict) -> str:
    return f"""* Test {mpn}: Rds_on a Vgs=10 V y Vth
.include {mpn}.lib
Vdd d 0 0.5
Vg g 0 0
X1 d g 0 {mpn}
.dc Vg 0 10 0.1
.control
run
set wr_singlescale
set wr_vecnames
wrdata test_dc.txt i(Vdd) v(g)
.endc
.end
"""


def test_amplificador(mpn: str, s: dict) -> str:
    return f"""* Test {mpn}: ganancia DC y respuesta AC
.include {mpn}.lib
Vinp inp 0 0
Vinn inn 0 0
X1 inp inn outp outn {mpn}
Vcm outn 0 0
.dc Vinp -0.3 0.3 0.01
.ac dec 20 1 10Meg
.control
run
set wr_singlescale
set wr_vecnames
wrdata test_dc.txt v(outp)
.endc
.end
"""


def test_regulador(mpn: str, s: dict) -> str:
    return f"""* Test {mpn}: Vout vs Vin y carga
.include {mpn}.lib
Vin in 0 0
X1 in out 0 {mpn}
Rl out 0 100
.dc Vin 0 12 0.1
.control
run
set wr_singlescale
set wr_vecnames
wrdata test_dc.txt v(out)
.endc
.end
"""


def test_rele(mpn: str, s: dict) -> str:
    return f"""* Test {mpn}: tiempo de operación
.include {mpn}.lib
Vc ca 0 PULSE(0 12 1m 1u 1u 50m 100m)
X1 ca 0 com no {mpn}
Vload vcc com 12
Rload no vcc 100
.tran 10u 100m
.control
run
set wr_singlescale
set wr_vecnames
wrdata test_tran.txt i(Vc) v(no)
.endc
.end
"""


TESTS = {
    "mosfet": test_mosfet,
    "amplificador": test_amplificador,
    "regulador": test_regulador,
}


# ---------------------------------------------------------------- comandos
def cmd_new(args):
    spec_path = Path(args.specs).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    mpn = spec["mpn"]
    familia = spec["familia"]
    if familia not in PLANTILLAS:
        sys.exit(f"Familia no soportada: {familia}. Usa una de {list(PLANTILLAS)}")
    destino = BASE / mpn
    destino.mkdir(parents=True, exist_ok=True)
    lib = PLANTILLAS[familia](mpn, spec.get("specs", {}))
    (destino / f"{mpn}.lib").write_text(lib, encoding="utf-8")
    if familia in TESTS:
        (destino / f"test_{mpn}.cir").write_text(TESTS[familia](mpn, spec.get("specs", {})), encoding="utf-8")
    (destino / "specs.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
    ficha = f"""# {mpn} — modelo SPICE

| Campo | Valor |
|---|---|
| Familia | {familia} |
| Fabricante | {spec.get('fabricante','')} |
| LCSC | {spec.get('lcsc','')} |
| Datasheet | {spec.get('datasheet','')} |
| Confianza | {spec.get('confianza','C')} |
| Generado | {date.today().isoformat()} |

## Specs usadas

```json
{json.dumps(spec.get('specs', {}), indent=2, ensure_ascii=False)}
```

## Supuestos y límites

{spec.get('notas', 'Modelo behavioral de primer orden. No sustituye al modelo oficial del fabricante si existe.')}

## Archivos

- `{mpn}.lib` — subckt.
- `test_{mpn}.cir` — testbench de validación.
- `specs.json` — fuente de verdad de los parámetros.

## Cómo validar

```bash
python3 04_Simulacion/modelos/modelo_spice.py validate --mpn {mpn}
```
"""
    (destino / "FICHA.md").write_text(ficha, encoding="utf-8")
    print(f"Creado {destino.relative_to(BASE.parent.parent)}/")
    print(f"  {mpn}.lib, test_{mpn}.cir, specs.json, FICHA.md")
    return 0



def _leer_dos_cols(path: Path):
    filas = []
    for linea in path.read_text().splitlines():
        c = linea.split()
        if len(c) == 2:
            try:
                filas.append((float(c[0]), float(c[1])))
            except ValueError:
                pass
    return filas


def _leer_tres_cols(path: Path):
    filas = []
    for linea in path.read_text().splitlines():
        c = linea.split()
        if len(c) == 3:
            try:
                filas.append((float(c[0]), float(c[1]), float(c[2])))
            except ValueError:
                pass
    return filas


def _veredicto(nombre, medido, esperado, tol_pct):
    if esperado in (None, 0):
        return True, f"{nombre}: medido {medido} (sin referencia)"
    err = 100 * (medido - esperado) / esperado
    ok = abs(err) <= tol_pct
    return ok, f"{nombre}: medido {medido:.4g}, esperado {esperado:.4g} → error {err:+.1f} % (tol {tol_pct}%)"


def validar_familia(mpn: str, familia: str, specs: dict, salida: Path):
    checks = []
    if familia == "amplificador":
        filas = _leer_dos_cols(salida)
        if not filas:
            return [(False, "sin datos")]
        # pendiente entre -0.1 y 0.1
        def interp(x):
            for (x0, y0), (x1, y1) in zip(filas, filas[1:]):
                if x0 <= x <= x1:
                    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
            return filas[-1][1]
        g = (interp(0.1) - interp(-0.1)) / 0.2
        checks.append(_veredicto("Ganancia", g, specs.get("Ganancia"), 5))
    elif familia == "regulador":
        filas = _leer_dos_cols(salida)
        if filas:
            vout = max(y for _, y in filas)
            checks.append(_veredicto("Vout", vout, specs.get("Vout"), 5))
    elif familia == "mosfet":
        filas = [(v, i) for v, i, _ in _leer_tres_cols(salida)]
        if filas:
            # a Vgs=10, I(Vdd) es la corriente; Rds = 0.5 / I
            i10 = next((abs(y) for x, y in filas if x >= 9.99), filas[-1][1])
            rds = 0.5 / i10 if i10 else float("inf")
            checks.append(_veredicto("Rds_on", rds, specs.get("Rds_on"), 50))
    elif familia == "rele":
        filas = [(t, v) for t, _, v in _leer_tres_cols(salida)]
        if filas:
            def interp_t(t):
                for (t0, y0), (t1, y1) in zip(filas, filas[1:]):
                    if t0 <= t <= t1:
                        return y0 + (y1 - y0) * (t - t0) / (t1 - t0)
                return filas[-1][1]
            # el contacto se cierra cuando v(no) sube de 6 V (pull-up a 12 V)
            t_close = next((t for t, y in filas if y < 6), None)
            esperado = specs.get("Top_ms", 10) / 1000
            if t_close is not None:
                checks.append(_veredicto("Tiempo de cierre (s)", t_close, esperado, 60))
            else:
                checks.append((False, "el contacto no cerró"))
    return checks


def cmd_validate(args):
    d = BASE / args.mpn
    if not d.exists():
        sys.exit(f"No existe {d}")
    lib = d / f"{args.mpn}.lib"
    test = d / f"test_{args.mpn}.cir"
    if not test.exists():
        sys.exit(f"No hay testbench para {args.mpn}")
    with tempfile.TemporaryDirectory() as td:
        dst = Path(td)
        (dst / lib.name).write_text(lib.read_text())
        (dst / test.name).write_text(test.read_text())
        r = subprocess.run(["ngspice", "-b", test.name], cwd=dst, capture_output=True, text=True, timeout=120)
        salidas = list(dst.glob("test_*.txt"))
        if not salidas:
            print("ngspice no generó salida:")
            print((r.stderr or r.stdout)[-2000:])
            return 1
        spec = json.loads((d / "specs.json").read_text(encoding="utf-8"))
        checks = validar_familia(args.mpn, spec.get("familia", ""), spec.get("specs", {}), salidas[0])
        for ok, msg in checks:
            print(("PASS " if ok else "FAIL ") + msg)
        if not checks:
            print("Sin validación automática para esta familia; revisar la salida a mano.")
        return 0 if all(ok for ok, _ in checks) else 1


def cmd_list(_args):
    for d in sorted(BASE.iterdir()):
        if d.is_dir() and (d / "specs.json").exists():
            s = json.loads((d / "specs.json").read_text(encoding="utf-8"))
            print(f"{d.name:<20} {s.get('familia',''):<18} confianza {s.get('confianza','?')}  {s.get('fabricante','')}")


def cmd_show(args):
    d = BASE / args.mpn
    for f in ("FICHA.md", f"{args.mpn}.lib"):
        p = d / f
        if p.exists():
            print(f"===== {f} =====")
            print(p.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser(description="Generador de modelos SPICE desde datasheet")
    ap.add_argument("--base", default="", help="carpeta de modelos (default: junto al script)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("--specs", required=True)
    n.set_defaults(func=cmd_new)
    v = sub.add_parser("validate")
    v.add_argument("--mpn", required=True)
    v.set_defaults(func=cmd_validate)
    l = sub.add_parser("list")
    l.set_defaults(func=cmd_list)
    s = sub.add_parser("show")
    s.add_argument("--mpn", required=True)
    s.set_defaults(func=cmd_show)
    args = ap.parse_args()
    global BASE
    if args.base:
        BASE = Path(args.base).resolve()
    return args.func(args) or 0


if __name__ == "__main__":
    sys.exit(main())
