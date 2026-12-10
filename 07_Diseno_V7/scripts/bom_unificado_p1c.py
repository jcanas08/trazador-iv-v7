#!/usr/bin/env python3
"""P1c: unifica BOM potencia (canonico D-029) + BOM Mod_MED en BOM_V7_UNIFICADO.csv.

Fuentes (congeladas, no se modifican):
  A: 07_Diseno_V7/BOM_POTENCIA_V7.csv (49 lineas, D-029)
  B: Mod_MED_V7/Manufacturing/Assembly/BOM_JLCPCB.csv (74 lineas, commit 9f58650)
Reglas: una linea por MPN; sin PN inventados (D-030); designadores con origen
(P:/M:) porque P1b (renombrado) corre en sesion concurrente; CSV con '\\n'.
"""
import csv, sys
from pathlib import Path

ROOT = Path("/home/jc/Projects/Trazador")
P_CSV = ROOT / "07_Diseno_V7/BOM_POTENCIA_V7.csv"
M_CSV = ROOT / "Mod_MED_V7/Manufacturing/Assembly/BOM_JLCPCB.csv"
OUT = ROOT / "07_Diseno_V7/BOM_V7_UNIFICADO.csv"
LOG = ROOT / "07_Diseno_V7/BOM_UNIFICADO_MERGE_LOG.md"

# montaje por defecto segun bloque P (D-038: SMT fino JLCPCB; resto MANUAL)
P_MONTAJE = {
    "F1": "MANUAL", "J_PANEL,J_RD": "MANUAL", "J_PWR": "MANUAL",
    "D1,D2": "SMT", "D_REV": "MANUAL", "U13": "SMT", "R_OPTO": "SMT",
    "D_OPTO": "SMT", "Q1A,Q1B": "MANUAL", "U6A,U6B": "SMT",
    "PS1A,PS1B": "MANUAL", "C1,C2,C3": "MANUAL", "R_BLEED": "SMT",
    "RD": "MANUAL", "Q2": "MANUAL", "R_G_ON": "SMT", "R_G_OFF,R_LED": "SMT",
    "R_GS": "SMT", "D_G": "SMT", "C_DEC": "SMT", "C_BULK": "SMT",
    "C_1U": "SMT", "R_SN": "SMT", "C_SN": "MANUAL", "U3B": "SMT",
    "U16": "MANUAL", "R_DIV3A,R_DIV3B": "SMT", "R_DIV4": "SMT",
    "C_DIV2": "SMT", "R_VI": "SMT", "C_VI": "SMT", "U14,U18": "SMT",
    "U9,U15": "SMT", "U17": "SMT", "U10,U11,U12": "SMT", "Q3,Q4": "SMT",
    "D_LED": "SMT", "R_TH5,R_THOCP": "SMT", "R_THOV": "SMT",
    "R_THB": "SMT", "R_TH1K": "SMT", "R_ATT1,R_ATT2,R_ATT3,R_ATT4": "SMT",
    "R_HYS": "SMT", "R_PD": "SMT", "R_PU": "SMT", "R_B": "SMT",
    "R_LED3": "SMT", "J_S,J_C": "MANUAL", "U_TEMP": "MANUAL",
}
# conectores fuera del techo D-012
P_NO_TECHO = {"J_PANEL,J_RD", "J_PWR", "J_S,J_C"}

def load_p():
    out = []
    with open(P_CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            d = r["designador"]
            out.append({
                "bloque": r["bloque"], "designador": "P:" + d,
                "funcion": r["funcion"], "descripcion": r["descripcion"],
                "mpn": r["mpn"], "lcsc_pn": r["lcsc_pn"],
                "cantidad": int(r["cantidad"]),
                "montaje": P_MONTAJE.get(d, "SMT"), "dnp": "",
                "en_techo": "no" if d in P_NO_TECHO else r["en_techo"],
                "alternativa": r["alternativa"], "nota": r["nota"],
                "fuente": "POTENCIA",
                "precio_q1_usd": r["precio_q1_usd"],
                "precio_q100_usd": r["precio_q100_usd"],
                "stock_lcsc": r["stock_lcsc"],
            })
    return out

def load_m():
    out = []
    with open(M_CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            out.append(r)
    return out

# merges explicitos MPN iguales: (mpn_normalizado, accion)
# accion "merge:P<designadorP>" absorbe en linea P; "drop:<motivo>" elimina con nota
MERGE = {
    "cl10a105kb8nnnc": ("merge_extra", "C15849", "M:C25 1uF sin LCSC -> mismo MPN"),
    "cl05b104kb54pnc": ("merge_extra", "C307331", "M:C10/C12/C14/C17/C19 100nF sin LCSC -> mismo MPN"),
}

def norm(mpn):
    return (mpn or "").strip().lower()

def main():
    p_lines = load_p()
    m_rows = load_m()
    log = ["# Merge log P1c (BOM unificado)", ""]
    by_mpn = {}
    merged_p = []
    seen_p = {}
    for l in p_lines:
        k = (norm(l["mpn"]), l["lcsc_pn"].strip())
        if k in seen_p:
            t = seen_p[k]
            t["cantidad"] += l["cantidad"]
            t["designador"] += "+" + l["designador"]
            t["nota"] = (t["nota"] + " | " if t["nota"] else "") + "linea P duplicada por MPN unificada"
            log.append(f"- P-MERGE {l['designador']} -> {t['designador']}")
        else:
            seen_p[k] = l
            merged_p.append(l)
    p_lines = merged_p
    unified = list(p_lines)
    for l in p_lines:
        by_mpn.setdefault(norm(l["mpn"]), []).append(l)
    absorbed = 0

    # 1. absorciones directas mismo MPN (cantidades se suman a la linea P)
    def absorb(mpn_key, m_qty, m_des, why):
        nonlocal absorbed
        tgt = by_mpn[norm(mpn_key)][0]
        tgt["cantidad"] += m_qty
        tgt["designador"] += "+" + m_des
        tgt["nota"] = (tgt["nota"] + " | " if tgt["nota"] else "") + why
        absorbed += 1
        log.append(f"- ABSORB {m_des} ({mpn_key} x{m_qty}): {why}")

    # mapeo MPN-> (linea P por lcsc) para absorcion
    by_lcsc = {}
    for l in p_lines:
        by_lcsc.setdefault(l["lcsc_pn"].strip(), []).append(l)

    drop = []  # (designador, motivo)
    # D1 MED (DNP, sin LCSC) cubierto por P:D1,D2; F1 MED (DNP) cubierto por P:F1
    drop.append(("M:D1", "DNP en MED; TVS cubierta por P:D1,D2 (C2990111)"))
    drop.append(("M:F1", "DNP en MED; fusible cubierto por P:F1 KLKD030 (C142957)"))

    skip_mpn = {"smcj110a"}  # D1 MED (ya dropeado arriba; red de seguridad)

    # pre-relleno de codigos MED verificados (BOM_VERIFICACION MED + P1c en vivo)
    PREFILL = {  # designador MED -> (mpn, lcsc)
        "C25": ("CL10A105KB8NNNC", "C15849"),
        "C10,C12,C14,C17,C19": ("CL05B104KB54PNC", "C307331"),
        "FB1": ("GZ1608D601TF", "C1002"),
    }
    # acumular MED por MPN final (una linea por MPN)
    from collections import OrderedDict
    med_groups = OrderedDict()  # key -> dict(cantidad, des[], row patron, pref)
    for r in m_rows:
        des = r["Designator"]
        if des in ("D1", "F1"):
            log.append(f"- DROP M:{des} ({r['Comment']}): cubierto por bloque P")
            continue
        mpn, lcsc = r["Manufacturer Part Number"], (r["LCSC Part #"] or "").strip()
        if des in PREFILL:
            mpn, lcsc = PREFILL[des]
            log.append(f"- PREFILL M:{des} -> {mpn} ({lcsc})")
        key = norm(mpn) if norm(mpn) not in ("", "-") else f"__nodes__{des}"
        g = med_groups.setdefault(key, {"cantidad": 0, "des": [], "row": r,
                                        "mpn": mpn, "lcsc": lcsc})
        g["cantidad"] += int(r["Quantity"] or 0)
        g["des"].append(des)
        # conservar LCSC si alguna fila lo trae
        if lcsc and not g["lcsc"]:
            g["lcsc"] = lcsc
            g["mpn"] = mpn or g["mpn"]
    for key, g in med_groups.items():
        if len(g["des"]) > 1:
            log.append(f"- GROUP {'+'.join('M:'+d for d in g['des'])} ({g['mpn']} x{g['cantidad']})")
        r = g["row"]; des = g["des"][0]
        mpn, lcsc, qty = g["mpn"], g["lcsc"], g["cantidad"]
        mdes = "+".join("M:" + d for d in g["des"])
        dnp = (r.get("DNP") or "").strip()
        # mismo MPN que linea P -> absorber (si LCSC coincide o P no tiene)
        if key in by_mpn and key not in skip_mpn:
            pl = by_mpn[key][0]
            if lcsc and lcsc != pl["lcsc_pn"].strip():
                log.append(f"- KEEP-SEPARATE {mdes} ({mpn}): LCSC {lcsc} != P {pl['lcsc_pn']}; optimizacion P2")
            else:
                absorb(mpn, qty, mdes, f"mismo MPN en MED ({r['Comment']})")
                continue
        # J1/J2 MED: funcion cubierta por borneras P (30 A); cantidad 0, trazabilidad
        if des in ("J1", "J2"):
            unified.append({
                "bloque": "X", "designador": "M:" + des,
                "funcion": "Conector (superseded)",
                "descripcion": f"{r['Comment']} {r['Footprint']} (MED; sin LCSC)",
                "mpn": mpn or "-", "lcsc_pn": "", "cantidad": 0,
                "montaje": "MANUAL", "dnp": "superseded",
                "en_techo": "no", "alternativa": "",
                "nota": "Superseded por P:J_PANEL/J_RD (DB910 7.62mm 30A); confirmar en P1b",
                "fuente": "MED",
                "precio_q1_usd": "", "precio_q100_usd": "", "stock_lcsc": "",
            })
            log.append(f"- SUPERSEDED M:{des}: funcion cubierta por borneras P de 30 A")
            continue
        # resto MED: linea propia
        # montaje: SMD->SMT salvo conectores/headers/THT; DNP->igual pero dnp=si
        fp = r["Footprint"] or ""
        is_smd = any(k in fp for k in ("SMD", "SO:", "SOT", "TSSOP", "QFN", "DFN",
                                        "Crystal", "Oscillator", "Inductor_SMD",
                                        "SMA_", "USB_C", "NetTie", "TestPoint",
                                        "Button", "Fuse_Link"))
        is_conn = any(k in fp for k in ("Phoenix", "PinHeader", "SMA_Amphenol",
                                        "USB_C", "Coaxial"))
        mont = "SMT" if (is_smd and not is_conn) else "MANUAL"
        if "USB_C" in fp:
            mont = "SMT"  # JLCPCB coloca USB-C
        if "NetTie" in fp or "TestPoint" in fp:
            mont = "PCB"
        if not lcsc.strip() and mont != "PCB":
            mont = "MANUAL"  # sin PN no hay colocacion JLCPCB (D-030)
        techo = "no" if (is_conn or dnp) else "si"
        if des in ("J4",):
            techo = "no"  # conector USB-C fuera del techo D-012
        unified.append({
            "bloque": {"C": "S", "R": "S", "L": "C", "D": "S", "F": "P", "FB": "S",
                       "J": "X", "NT": "PCB", "N": "PCB", "PS": "C", "P": "C", "F": "P", "FB": "S",
                       "SW": "X", "S": "X", "TP": "PCB", "T": "PCB",
                       "U": "C", "Y": "C"}.get(des[:2] if des[:2] in ("NT", "TP", "SW", "PS", "FB") else des[:1], "?"),
            "designador": mdes,
            "funcion": r["Comment"], "descripcion": fp,
            "mpn": mpn or "-", "lcsc_pn": lcsc.strip(),
            "cantidad": qty, "montaje": mont,
            "dnp": "si" if dnp else "",
            "en_techo": techo, "alternativa": "",
            "nota": ("DNP en MED. " if dnp else "") + ("Excepcion D-030/D-005/D-013: sin LCSC verificado; no inventar PN." if not lcsc.strip() and mont != "PCB" else ""),
            "fuente": "MED",
            "precio_q1_usd": "", "precio_q100_usd": "", "stock_lcsc": "",
        })

    # FB1 -> C1002 verificado en vivo
    for l in unified:
        if l["designador"] == "M:FB1":
            l["lcsc_pn"] = "C1002"
            l["mpn"] = "GZ1608D601TF"
            l["nota"] = "Ferrita 600R 0603 verificada en vivo (stock 1011286); Z/f por confirmar en hoja de datos en P2a."
    # bloque fino + notas de excepcion (por designador contenido, no exacto)
    for l in unified:
        d = l["designador"]
        has = lambda *names: any(n in d for n in names)
        if has("M:U2"):
            l["bloque"] = "S"
        elif has("M:U3") and "M:U30" not in d:
            l["bloque"] = "S"
        elif has("M:U4"):
            l["bloque"] = "C"
        elif has("M:U5"):
            l["bloque"] = "C"
            l["nota"] += " D-013: buck definitivo abierto; sin LCSC (solo variante Q1 C2072225, stock 1)."
        elif has("M:U7"):
            l["bloque"] = "X"
        elif has("M:PS2"):
            l["bloque"] = "C"
        elif has("M:RS1"):
            l["bloque"] = "S"
            l["nota"] += " D-036: shunt unico en PANEL+ (el de retorno de 07_Power se elimina en P1b)."
        if d in ("M:R1", "M:R2"):
            l["bloque"] = "S"
            l["nota"] += " Excepcion C1 (D-005): compra local/Mouser/DigiKey; PN al comprar."
        if d == "M:L1" and l["fuente"] == "MED":
            l["nota"] += " D-013: buck definitivo abierto; inductor 150uH sin LCSC verificado."
        if d in ("M:C31", "M:C32"):
            l["nota"] += " D-013: posible grupo buck; codigo LCSC pendiente."
        if d in ("M:R26", "M:R29", "M:C42", "M:C43"):
            l["nota"] += " Sin LCSC verificable al 2026-12-10; excepcion D-030."

    cols = ["bloque", "designador", "funcion", "descripcion", "mpn", "lcsc_pn",
            "cantidad", "montaje", "dnp", "en_techo", "alternativa", "nota",
            "fuente", "precio_q1_usd", "precio_q100_usd", "stock_lcsc"]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for l in unified:
            w.writerow({k: l.get(k, "") for k in cols})
    with open(LOG, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(log) + "\n")
    n = len(unified)
    sin = sum(1 for l in unified if not l["lcsc_pn"] and l["montaje"] != "PCB" and not l["dnp"] == "superseded")
    print(f"lineas={n} absorbed_extra={absorbed} sin_lcsc_no_pcb={sin}")
    print(f"OK {OUT}")

if __name__ == "__main__":
    sys.exit(main())
