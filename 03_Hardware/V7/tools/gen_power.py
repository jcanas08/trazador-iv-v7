#!/usr/bin/env python3
"""Genera el proyecto KiCad 10 de la hoja de POTENCIA del Trazador V7.

Formato verificado contra Mod_P_Trazador7 (KiCad 10, ERC 0 errores):
simbolos embebidos, una etiqueta de red por pin, sin cables largos.
"""
from pathlib import Path
import json
import re
import shutil
import subprocess
import uuid

BASE = Path.home() / "Projects/Trazador/03_Hardware/V7"
K = BASE / "kicad"
LIB = K / "lib"
PROJ = "Trazador_V7"
K.mkdir(parents=True, exist_ok=True)
LIB.mkdir(parents=True, exist_ok=True)


def U():
    return str(uuid.uuid4())


def pin(num, name, etype, x, y, a, length=2.54):
    return (f'    (pin {etype} line (at {x:.2f} {y:.2f} {a}) (length {length}) '
            f'(name "{name}" (effects (font (size 1.27 1.27)))) '
            f'(number "{num}" (effects (font (size 1.27 1.27)))))')


def _fixa(p):
    num, nm, et, x, y, a = p
    if a == 0:
        a = 180
    elif a == 180:
        a = 0
    return num, nm, et, x, y, a


def sym(name, ref, pins, ref_at=(0, 0), val_at=(0, 0)):
    xs = [p[3] for p in pins]
    ys = [p[4] for p in pins]
    x0, x1 = min(xs) - 5.08, max(xs) + 5.08
    y0, y1 = min(ys) - 5.08, max(ys) + 5.08
    L = [f'  (symbol "{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)',
         f'    (property "Reference" "{ref}" (at 0 0 0) (effects (font (size 1.27 1.27))))',
         f'    (property "Value" "{name}" (at 0 0 0) (effects (font (size 1.27 1.27))))',
         f'    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27))))',
         f'    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27))))',
         f'    (symbol "{name}_0_0"',
         f'      (rectangle (start {x0:.2f} {y0:.2f}) (end {x1:.2f} {y1:.2f}) '
         f'(stroke (width 0.254)) (fill (type background)))']
    for p in [_fixa(q) for q in pins]:
        L.append(pin(*p))
    L += ['    )', '  )']
    return "\n".join(L)


def gen(name, ref, pinlist):
    L = [f'  (symbol "{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)',
         f'    (property "Reference" "{ref}" (at 0 7.62 0) (effects (font (size 1.27 1.27))))',
         f'    (property "Value" "{name}" (at 0 -7.62 0) (effects (font (size 1.27 1.27))))',
         f'    (property "Footprint" "" (at 0 0 0) (hide yes))',
         f'    (property "Datasheet" "" (at 0 0 0) (hide yes))',
         f'    (symbol "{name}_0_0"']
    xs = [p[3] for p in pinlist]
    ys = [p[4] for p in pinlist]
    L.append(f'      (rectangle (start {min(xs)-5.08:.2f} {min(ys)-5.08:.2f}) '
             f'(end {max(xs)+5.08:.2f} {max(ys)+5.08:.2f}) (stroke (width 0.254)) '
             f'(fill (type background)))')
    for p in [_fixa(q) for q in pinlist]:
        L.append(pin(*p))
    L += ['    )', '  )']
    return "\n".join(L)


P = lambda n, x, y, a, et="passive": (n, n, et, x, y, a)

blocks = []
# --- simbolos de la hoja de potencia ---
blocks.append(sym("Trazador_AMC1311B", "U", [
    ("1", "VDD1", "power_in", -10.16, 5.08, 0),
    ("2", "VIN", "input", -10.16, 0, 0),
    ("3", "SHTDN", "input", -10.16, -5.08, 0),
    ("4", "GND1", "power_in", -10.16, -7.62, 0),
    ("5", "GND2", "power_in", 10.16, -5.08, 180),
    ("6", "VOUTN", "output", 10.16, 0, 180),
    ("7", "VOUTP", "output", 10.16, 2.54, 180),
    ("8", "VDD2", "power_in", 10.16, 5.08, 180)]))
blocks.append(sym("Trazador_CA_IS3211", "U", [
    ("1", "ANODE", "input", -7.62, 2.54, 0),
    ("2", "NC1", "no_connect", -7.62, 0, 0),
    ("3", "CATHODE", "input", -7.62, -2.54, 0),
    ("4", "VEE", "power_in", 7.62, -2.54, 180),
    ("5", "VOUT", "output", 7.62, 0, 180),
    ("6", "VCC", "power_in", 7.62, 2.54, 180),
    ("7", "NC2", "no_connect", 7.62, 5.08, 180),
    ("8", "NC3", "no_connect", -7.62, 5.08, 0)]))
blocks.append(sym("Trazador_B1212S", "PS", [
    ("1", "VIN", "power_in", -7.62, 2.54, 0),
    ("2", "GND", "power_in", -7.62, -2.54, 0),
    ("3", "0V", "power_out", 7.62, -2.54, 180),
    ("4", "+VO", "power_out", 7.62, 2.54, 180)]))
blocks.append(sym("Trazador_B0303S", "PS", [
    ("1", "VIN", "power_in", -7.62, 2.54, 0),
    ("2", "GND", "power_in", -7.62, -2.54, 0),
    ("3", "0V", "power_out", 7.62, -2.54, 180),
    ("4", "+VO", "power_out", 7.62, 2.54, 180)]))
blocks.append(sym("Trazador_IRFP4568", "Q", [
    ("1", "G", "input", -7.62, 0, 0),
    ("2", "D", "passive", 0, 7.62, 270),
    ("3", "S", "passive", 0, -7.62, 90)]))
blocks.append(sym("Trazador_IRFP250N", "Q", [
    ("1", "G", "input", -7.62, 0, 0),
    ("2", "D", "passive", 0, 7.62, 270),
    ("3", "S", "passive", 0, -7.62, 90)]))
blocks.append(sym("Trazador_TLV3012", "U", [
    ("1", "OUT", "output", 10.16, 5.08, 180),
    ("2", "V-", "power_in", 10.16, 0, 180),
    ("3", "IN+", "input", -10.16, -5.08, 0),
    ("4", "IN-", "input", -10.16, 0, 0),
    ("5", "REF", "output", 10.16, -5.08, 180),
    ("6", "V+", "power_in", -10.16, 5.08, 0)]))
blocks.append(sym("Trazador_TLV3201", "U", [
    ("1", "OUT", "output", 10.16, 2.54, 180),
    ("2", "V-", "power_in", 0, -7.62, 90),
    ("3", "IN+", "input", -10.16, -2.54, 0),
    ("4", "IN-", "input", -10.16, 2.54, 0),
    ("5", "V+", "power_in", 0, 7.62, 270)]))
blocks.append(sym("Trazador_INA132", "U", [
    ("1", "REF", "input", -12.7, 7.62, 0),
    ("2", "-IN", "input", -12.7, 2.54, 0),
    ("3", "+IN", "input", -12.7, -2.54, 0),
    ("4", "V-", "power_in", -12.7, -7.62, 0),
    ("5", "SENSE", "input", 12.7, -7.62, 180),
    ("6", "OUT", "output", 12.7, -2.54, 180),
    ("7", "V+", "power_in", 12.7, 2.54, 180),
    ("8", "NC", "no_connect", 12.7, 7.62, 180)]))
blocks.append(sym("Trazador_74LVC1G08", "U", [
    ("1", "A", "input", -7.62, 2.54, 0),
    ("2", "B", "input", -7.62, -2.54, 0),
    ("3", "GND", "power_in", 0, -7.62, 90),
    ("4", "Y", "output", 7.62, 0, 180),
    ("5", "VCC", "power_in", 0, 7.62, 270)]))
blocks.append(sym("Trazador_PNP", "Q", [
    ("1", "B", "input", -7.62, 0, 0),
    ("2", "E", "passive", 0, 7.62, 270),
    ("3", "C", "passive", 0, -7.62, 90)]))
blocks.append(sym("Trazador_LED", "D", [
    ("1", "A", "passive", -5.08, 0, 0),
    ("2", "K", "passive", 5.08, 0, 180)]))
blocks.append(sym("Trazador_OPTO", "U", [
    ("1", "A", "input", -7.62, 2.54, 0),
    ("2", "K", "input", -7.62, -2.54, 0),
    ("3", "E", "passive", 7.62, -2.54, 180),
    ("4", "C", "passive", 7.62, 2.54, 180)]))
blocks.append(gen("Trazador_R", "R", [P("1", -5.08, 0, 0), P("2", 5.08, 0, 180)]))
blocks.append(gen("Trazador_C", "C", [P("1", -5.08, 0, 0), P("2", 5.08, 0, 180)]))
blocks.append(gen("Trazador_D", "D", [P("1", -5.08, 0, 0), P("2", 5.08, 0, 180)]))
blocks.append(gen("Trazador_FUSE", "F", [P("1", -5.08, 0, 0), P("2", 5.08, 0, 180)]))
blocks.append(gen("Trazador_SHUNT4", "RS", [
    ("1", "P+", "passive", -10.16, 0, 0),
    ("2", "P-", "passive", 10.16, 0, 180),
    ("3", "S+", "passive", -5.08, -7.62, 90),
    ("4", "S-", "passive", 5.08, -7.62, 90)]))
blocks.append(gen("Trazador_CONN2", "J", [P("1", -5.08, 2.54, 0), P("2", -5.08, -2.54, 0)]))
blocks.append(gen("Trazador_CONN3", "J", [P("1", -5.08, 5.08, 0), P("2", -5.08, 0, 0), P("3", -5.08, -5.08, 0)]))
blocks.append(gen("Trazador_CONN10", "J",
                  [(str(i + 1), str(i + 1), "passive", -7.62, 11.43 - 2.54 * i, 0) for i in range(10)]))
blocks.append(gen("Trazador_PWR", "#PWR", [("1", "PWR", "power_out", 0, 0, 270)]))
blocks.append(gen("Trazador_TP", "TP", [("1", "1", "passive", 0, 0, 270)]))

libtxt = ('(kicad_symbol_lib (version 20231120) (generator "Trazador_gen")\n'
          + "\n".join(blocks) + "\n)\n")
(LIB / f"{PROJ}.kicad_sym").write_text(libtxt)
print("lib:", len(blocks), "simbolos, balance", libtxt.count("(") - libtxt.count(")"))

# --- componentes: (ref, lib, value, footprint, lcsc, mpn, x, y, pins) ---
C = []


def add(ref, lib, value, fp, lcsc, mpn, x, y, pins):
    C.append({"ref": ref, "lib": lib, "value": value, "fp": fp, "lcsc": lcsc,
              "mpn": mpn, "x": x, "y": y, "pins": pins})


FP = {
    "SOIC8": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    "TO247": "Package_TO_SOT_THT:TO-247-3_Vertical",
    "TO220": "Package_TO_SOT_THT:TO-220-3_Vertical",
    "SMC": "Diode_SMD:D_SMC",
    "SOT23": "Package_TO_SOT_SMD:SOT-23",
    "SOT236": "Package_TO_SOT_SMD:SOT-23-6",
    "SOT353": "Package_TO_SOT_SMD:SOT-23-5",
    "SOD323": "Diode_SMD:D_SOD-323",
    "R0402": "Resistor_SMD:R_0402_1005Metric",
    "R0603": "Resistor_SMD:R_0603_1608Metric",
    "R0805": "Resistor_SMD:R_0805_2012Metric",
    "R1206": "Resistor_SMD:R_1206_3216Metric",
    "R2512": "Resistor_SMD:R_2512_6332Metric",
    "C0402": "Capacitor_SMD:C_0402_1005Metric",
    "C0603": "Capacitor_SMD:C_0603_1608Metric",
    "C0805": "Capacitor_SMD:C_0805_2012Metric",
    "SIP4": "ModP_Local:ModP_SIP4_2p54",
    "SNAP22": "Capacitor_THT:CP_Radial_D22.0mm_P10.00mm_SnapIn",
    "TB2": "Connector_Phoenix_MC:PhoenixContact_MCV_1,5_2-G-3.81_1x02_P3.81mm_Vertical",
    "TB3": "Connector_Phoenix_MC:PhoenixContact_MCV_1,5_3-G-3.81_1x03_P3.81mm_Vertical",
    "TB762": "TerminalBlock:TerminalBlock_bornier-2_P7.62mm",
    "TB7623": "TerminalBlock:TerminalBlock_bornier-3_P7.62mm",
    "OFFBOARD2": "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    "HDR10": "Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical",
    "LED0603": "LED_SMD:LED_0603_1608Metric",
    "OPTO4": "Package_SO:SOP-4_4.4x2.6mm_P1.27mm",
    "FILM": "Capacitor_THT:C_Rect_L7.2mm_W4.5mm_P5.00mm",
    "RSH": "ModP_Local:ModP_R_3920_Kelvin",
    "RD": "Connector_Phoenix_MC:PhoenixContact_MCV_1,5_2-G-3.81_1x02_P3.81mm_Vertical",
}

# P1 entrada y proteccion
add("J_PANEL_IN", "Trazador:Trazador_CONN2", "PANEL MC4", FP["TB762"], "-", "TB-5.08-2P", 40.64, 25.4,
    {"1": "PANEL_IN+", "2": "PANEL-"})
add("F1", "Trazador:Trazador_FUSE", "30A 600V", FP["OFFBOARD2"], "C142957", "KLKD030.T", 40.64, 45.72,
    {"1": "PANEL_IN+", "2": "PANEL+"})
add("D1", "Trazador:Trazador_D", "SMCJ110A", FP["SMC"], "C2990111", "SMCJ110A", 40.64, 66.04,
    {"1": "PANEL+", "2": "PANEL-"})
add("U13", "Trazador:Trazador_OPTO", "LTV-817S", FP["OPTO4"], "C109227", "LTV-817S-TA1-C", 40.64, 91.44,
    {"1": "OPTO_A", "2": "PANEL+", "3": "GND", "4": "REV_FLAG"})
add("R_OPTO", "Trazador:Trazador_R", "22k 2W", FP["R2512"], "C175352", "CRH2512F22K0E04Z", 40.64, 111.76,
    {"1": "PANEL-", "2": "OPTO_A"})
add("D_OPTO", "Trazador:Trazador_D", "1N4148W", FP["SOD323"], "C81598", "1N4148W", 40.64, 127.0,
    {"1": "PANEL+", "2": "OPTO_A"})
add("R_REV_PU", "Trazador:Trazador_R", "10k", FP["R0402"], "C25744", "0402WGF1002TCE", 40.64, 142.24,
    {"1": "+3V3", "2": "REV_FLAG"})

# P2 corte bidireccional
add("Q1A", "Trazador:Trazador_IRFP4568", "IRFP4568PBF", FP["TO247"], "C2920", "IRFP4568PBF", 88.9, 25.4,
    {"1": "GATE_Q1", "2": "PANEL+", "3": "SRC_COM"})
add("Q1B", "Trazador:Trazador_IRFP4568", "IRFP4568PBF", FP["TO247"], "C2920", "IRFP4568PBF", 88.9, 55.88,
    {"1": "GATE_Q1", "2": "BANCO+", "3": "SRC_COM"})
add("R_GS1", "Trazador:Trazador_R", "10k", FP["R0402"], "C25744", "0402WGF1002TCE", 88.9, 78.74,
    {"1": "GATE_Q1", "2": "SRC_COM"})
add("R_G_ON1", "Trazador:Trazador_R", "10R", FP["R0603"], "C22859", "0603WAF100JT5E", 88.9, 93.98,
    {"1": "U6A_VOUT", "2": "GATE_Q1"})
add("D_G1", "Trazador:Trazador_D", "BAT54WS", FP["SOD323"], "C124205", "BAT54WS-7-F", 88.9, 109.22,
    {"1": "U6A_VOUT", "2": "GATE_Q1"})
add("R_G_OFF1A", "Trazador:Trazador_R", "220R", FP["R0402"], "C25091", "0402WGF2200TCE", 88.9, 124.46,
    {"1": "U6A_VOUT", "2": "GATE_Q1"})
add("R_G_OFF1B", "Trazador:Trazador_R", "220R", FP["R0402"], "C25091", "0402WGF2200TCE", 88.9, 139.7,
    {"1": "U6A_VOUT", "2": "GATE_Q1"})
add("U6A", "Trazador:Trazador_CA_IS3211", "CA-IS3211VBJ", FP["SOIC8"], "C7422552", "CA-IS3211VBJ",
    88.9, 165.1, {"1": "Q1_LED_A", "2": "NC", "3": "GND", "4": "SRC_COM", "5": "U6A_VOUT",
                  "6": "+12V_Q1", "7": "NC", "8": "NC"})
add("R_LED1", "Trazador:Trazador_R", "220R", FP["R0402"], "C25091", "0402WGF2200TCE", 88.9, 190.5,
    {"1": "EN_Q1", "2": "Q1_LED_A"})
add("PS1A", "Trazador:Trazador_B1212S", "B1212S-1WR3", FP["SIP4"], "C474031", "B1212S-1WR3",
    88.9, 215.9, {"1": "+12V_SYS", "2": "GND", "3": "SRC_COM", "4": "+12V_Q1"})
add("C_VCC1A", "Trazador:Trazador_C", "100n", FP["C0402"], "C1525", "CL05B104KO5NNNC", 88.9, 238.76,
    {"1": "+12V_Q1", "2": "SRC_COM"})
add("C_VCC1B", "Trazador:Trazador_C", "10u", FP["C0805"], "C15850", "CL21A106KAYNNNE", 88.9, 254.0,
    {"1": "+12V_Q1", "2": "SRC_COM"})
add("C_B12A1", "Trazador:Trazador_C", "10u", FP["C0805"], "C15850", "CL21A106KAYNNNE", 88.9, 269.24,
    {"1": "+12V_SYS", "2": "GND"})
add("C_B12A2", "Trazador:Trazador_C", "100n", FP["C0402"], "C1525", "CL05B104KO5NNNC", 88.9, 284.48,
    {"1": "+12V_SYS", "2": "GND"})
add("C_B12A3", "Trazador:Trazador_C", "10u", FP["C0805"], "C15850", "CL21A106KAYNNNE", 88.9, 299.72,
    {"1": "+12V_Q1", "2": "SRC_COM"})
add("C_B12A4", "Trazador:Trazador_C", "100n", FP["C0402"], "C1525", "CL05B104KO5NNNC", 88.9, 314.96,
    {"1": "+12V_Q1", "2": "SRC_COM"})

# P3 banco y TVS
add("C1", "Trazador:Trazador_C", "2200uF/100V", FP["SNAP22"], "C134576", "RGA222M2ABK-2245", 147.32, 25.4,
    {"1": "BANCO+", "2": "PGND"})
add("C2", "Trazador:Trazador_C", "2200uF/100V", FP["SNAP22"], "C134576", "RGA222M2ABK-2245", 147.32, 55.88,
    {"1": "BANCO+", "2": "PGND"})
add("C3", "Trazador:Trazador_C", "2200uF/100V", FP["SNAP22"], "C134576", "RGA222M2ABK-2245", 147.32, 86.36,
    {"1": "BANCO+", "2": "PGND"})
add("D2", "Trazador:Trazador_D", "SMCJ110A", FP["SMC"], "C2990111", "SMCJ110A", 147.32, 111.76,
    {"1": "BANCO+", "2": "PGND"})
add("D_REV1", "Trazador:Trazador_D", "MBR30200CT", FP["TO220"], "C7502759", "MBR30200CT", 147.32, 132.08,
    {"1": "PGND", "2": "BANCO+"})
add("D_REV2", "Trazador:Trazador_D", "MBR30200CT", FP["TO220"], "C7502759", "MBR30200CT", 147.32, 147.32,
    {"1": "PGND", "2": "BANCO+"})
add("R_BLEED1", "Trazador:Trazador_R", "100k", FP["R1206"], "C17900", "1206W4F1003T5E", 147.32, 167.64,
    {"1": "BANCO+", "2": "PGND"})
add("R_BLEED2", "Trazador:Trazador_R", "100k", FP["R1206"], "C17900", "1206W4F1003T5E", 147.32, 182.88,
    {"1": "BANCO+", "2": "PGND"})
add("R_BLEED3", "Trazador:Trazador_R", "100k", FP["R1206"], "C17900", "1206W4F1003T5E", 147.32, 198.12,
    {"1": "BANCO+", "2": "PGND"})
add("R_BLEED4", "Trazador:Trazador_R", "100k", FP["R1206"], "C17900", "1206W4F1003T5E", 147.32, 213.36,
    {"1": "BANCO+", "2": "PGND"})

# P4 descarga
add("J_RD", "Trazador:Trazador_CONN2", "RD externa", FP["TB762"], "-", "TB-5.08-2P", 147.32, 238.76,
    {"1": "BANCO+", "2": "RD_Q2"})
add("RD", "Trazador:Trazador_R", "33R 200W", FP["OFFBOARD2"], "C47278851", "RXLG-200W-33R-J", 147.32, 259.08,
    {"1": "BANCO+", "2": "RD_Q2"})
add("Q2", "Trazador:Trazador_IRFP250N", "IRFP250NPBF", FP["TO247"], "C2580", "IRFP250NPBF", 147.32, 284.48,
    {"1": "GATE_Q2", "2": "RD_Q2", "3": "PGND"})
add("R_GS2", "Trazador:Trazador_R", "10k", FP["R0402"], "C25744", "0402WGF1002TCE", 147.32, 307.34,
    {"1": "GATE_Q2", "2": "PGND"})
add("R_G2", "Trazador:Trazador_R", "10R", FP["R0603"], "C22859", "0603WAF100JT5E", 147.32, 322.58,
    {"1": "U6B_VOUT", "2": "GATE_Q2"})
add("U6B", "Trazador:Trazador_CA_IS3211", "CA-IS3211VBJ", FP["SOIC8"], "C7422552", "CA-IS3211VBJ",
    147.32, 347.98, {"1": "Q2_LED_A", "2": "NC", "3": "Q2_LED_K", "4": "PGND", "5": "U6B_VOUT",
                   "6": "+12V_Q2", "7": "NC", "8": "NC"})
add("R_LED2", "Trazador:Trazador_R", "220R", FP["R0402"], "C25091", "0402WGF2200TCE", 147.32, 373.38,
    {"1": "CMD_Q2", "2": "Q2_LED_A"})
add("Q3", "Trazador:Trazador_PNP", "MMBT3906", FP["SOT23"], "C7420354", "MMBT3906", 147.32, 398.78,
    {"1": "Q3_B", "2": "Q2_LED_K", "3": "GND"})
add("R_B3", "Trazador:Trazador_R", "4k7", FP["R0402"], "C25900", "0402WGF4701TCE", 147.32, 421.64,
    {"1": "CMD_Q1", "2": "Q3_B"})
add("R_PU3", "Trazador:Trazador_R", "10k", FP["R0402"], "C25744", "0402WGF1002TCE", 147.32, 436.88,
    {"1": "+3V3", "2": "Q3_B"})
add("PS1B", "Trazador:Trazador_B1212S", "B1212S-1WR3", FP["SIP4"], "C474031", "B1212S-1WR3",
    205.74, 25.4, {"1": "+12V_SYS", "2": "GND", "3": "PGND", "4": "+12V_Q2"})
add("C_VCC2A", "Trazador:Trazador_C", "100n", FP["C0402"], "C1525", "CL05B104KO5NNNC", 205.74, 48.26,
    {"1": "+12V_Q2", "2": "PGND"})
add("C_VCC2B", "Trazador:Trazador_C", "10u", FP["C0805"], "C15850", "CL21A106KAYNNNE", 205.74, 63.5,
    {"1": "+12V_Q2", "2": "PGND"})
add("C_B12B1", "Trazador:Trazador_C", "10u", FP["C0805"], "C15850", "CL21A106KAYNNNE", 205.74, 78.74,
    {"1": "+12V_SYS", "2": "GND"})
add("C_B12B2", "Trazador:Trazador_C", "100n", FP["C0402"], "C1525", "CL05B104KO5NNNC", 205.74, 93.98,
    {"1": "+12V_SYS", "2": "GND"})
add("C_B12B3", "Trazador:Trazador_C", "10u", FP["C0805"], "C15850", "CL21A106KAYNNNE", 205.74, 109.22,
    {"1": "+12V_Q2", "2": "PGND"})
add("C_B12B4", "Trazador:Trazador_C", "100n", FP["C0402"], "C1525", "CL05B104KO5NNNC", 205.74, 124.46,
    {"1": "+12V_Q2", "2": "PGND"})

# P7 Vbanco
add("U3B", "Trazador:Trazador_AMC1311B", "AMC1311BDWVR", FP["SOIC8"], "C783598", "AMC1311BDWVR",
    205.74, 154.94, {"1": "+3V3_ISO", "2": "U3B_VIN", "3": "PANEL-", "4": "PANEL-", "5": "GND",
                     "6": "V2_OUTN", "7": "V2_OUTP", "8": "+3V3"})
add("R_DIV3A", "Trazador:Trazador_R", "499k 0.1%", FP["R0603"], "C53109418", "TC0325B499KT5F",
    205.74, 180.34, {"1": "BANCO+", "2": "VDIV3_MID"})
add("R_DIV3B", "Trazador:Trazador_R", "499k 0.1%", FP["R0603"], "C53109418", "TC0325B499KT5F",
    205.74, 195.58, {"1": "VDIV3_MID", "2": "VDIV_BCO"})
add("R_DIV4", "Trazador:Trazador_R", "18k2 0.1%", FP["R0603"], "C861175", "RT0603BRD0718K2L",
    205.74, 210.82, {"1": "VDIV_BCO", "2": "PANEL-"})
add("C_DIV2", "Trazador:Trazador_C", "1n", FP["C0402"], "C1523", "0402B102K500NT", 205.74, 226.06,
    {"1": "VDIV_BCO", "2": "PANEL-"})
add("R_VI", "Trazador:Trazador_R", "220R", FP["R0402"], "C25091", "0402WGF2200TCE", 205.74, 241.3,
    {"1": "VDIV_BCO", "2": "U3B_VIN"})
add("C_VI", "Trazador:Trazador_C", "100p", FP["C0402"], "C1546", "0402CG101J500NT", 205.74, 256.54,
    {"1": "U3B_VIN", "2": "PANEL-"})
add("U16", "Trazador:Trazador_B0303S", "B0303S-1WR3", FP["SIP4"], "C7465185", "B0303S-1WR3",
    205.74, 281.94, {"1": "+3V3", "2": "GND", "3": "PANEL-", "4": "+3V3_ISO"})
add("C_B3A1", "Trazador:Trazador_C", "10u", FP["C0805"], "C15850", "CL21A106KAYNNNE", 205.74, 304.8,
    {"1": "+3V3", "2": "GND"})
add("C_B3A2", "Trazador:Trazador_C", "100n", FP["C0402"], "C1525", "CL05B104KO5NNNC", 205.74, 320.04,
    {"1": "+3V3", "2": "GND"})
add("C_B3A3", "Trazador:Trazador_C", "10u", FP["C0805"], "C15850", "CL21A106KAYNNNE", 205.74, 335.28,
    {"1": "+3V3_ISO", "2": "PANEL-"})
add("C_B3A4", "Trazador:Trazador_C", "100n", FP["C0402"], "C1525", "CL05B104KO5NNNC", 205.74, 350.52,
    {"1": "+3V3_ISO", "2": "PANEL-"})
add("C_U3B1", "Trazador:Trazador_C", "1u", FP["C0603"], "C15849", "CL10A105KB8NNNC", 228.6, 350.52,
    {"1": "+3V3_ISO", "2": "PANEL-"})
add("C_U3B2", "Trazador:Trazador_C", "1u", FP["C0603"], "C15849", "CL10A105KB8NNNC", 228.6, 365.76,
    {"1": "+3V3", "2": "GND"})
add("C_U14", "Trazador:Trazador_C", "1u", FP["C0603"], "C15849", "CL10A105KB8NNNC", 228.6, 381.0,
    {"1": "+3V3", "2": "GND"})
add("C_U18", "Trazador:Trazador_C", "1u", FP["C0603"], "C15849", "CL10A105KB8NNNC", 228.6, 396.24,
    {"1": "+3V3", "2": "GND"})
add("R_ATT1", "Trazador:Trazador_R", "10k 0.1%", FP["R0603"], "C95204", "RT0603BRD0710KL",
    228.6, 411.48, {"1": "V2_OUTP", "2": "V2_ATTP"})
add("R_ATT2", "Trazador:Trazador_R", "10k 0.1%", FP["R0603"], "C95204", "RT0603BRD0710KL",
    228.6, 426.72, {"1": "V2_OUTN", "2": "V2_ATTN"})
add("R_ATT3", "Trazador:Trazador_R", "10k 0.1%", FP["R0603"], "C95204", "RT0603BRD0710KL",
    228.6, 441.96, {"1": "V2_ATTP", "2": "PANEL-"})
add("R_ATT4", "Trazador:Trazador_R", "10k 0.1%", FP["R0603"], "C95204", "RT0603BRD0710KL",
    228.6, 457.2, {"1": "V2_ATTN", "2": "PANEL-"})

# P7 comparadores
add("U14", "Trazador:Trazador_INA132", "INA132", FP["SOIC8"], "C38199", "INA132UA/2K5", 264.16, 25.4,
    {"1": "GND", "2": "V2_OUTN", "3": "V2_OUTP", "4": "GND", "5": "VOUT_VDIV", "6": "VOUT_VDIV",
     "7": "+3V3", "8": "NC"})
add("U18", "Trazador:Trazador_INA132", "INA132", FP["SOIC8"], "C38199", "INA132UA/2K5", 264.16, 60.96,
    {"1": "GND", "2": "I_OUTN", "3": "I_OUTP", "4": "GND", "5": "VOUT_I", "6": "VOUT_I",
     "7": "+3V3", "8": "NC"})
add("U9", "Trazador:Trazador_TLV3012", "TLV3012B", FP["SOT236"], "C20345924", "TLV3012BIDBVR",
    264.16, 96.52, {"1": "SAFE5", "2": "GND", "3": "VOUT_VDIV", "4": "TH5", "5": "REF_1242",
                    "6": "+3V3"})
add("U15", "Trazador:Trazador_TLV3012", "TLV3012B", FP["SOT236"], "C20345924", "TLV3012BIDBVR",
    264.16, 132.08, {"1": "OV_OK", "2": "GND", "3": "VOUT_VDIV", "4": "THOV", "5": "NC",
                     "6": "+3V3"})
add("U17", "Trazador:Trazador_TLV3201", "TLV3201AIDBVR", FP["SOT353"], "C105188", "TLV3201AIDBVR",
    264.16, 167.64, {"1": "OCP_OK", "2": "GND", "3": "VOUT_I", "4": "THOCP", "5": "+3V3"})
add("R_TH5", "Trazador:Trazador_R", "12k4 0.1%", FP["R0603"], "C4264927", "TNPW060312K4BEEA",
    264.16, 193.04, {"1": "REF_1242", "2": "TH5"})
add("R_TH1K", "Trazador:Trazador_R", "1k 0.1%", FP["R0603"], "C110776", "RT0603BRD071KL",
    264.16, 208.28, {"1": "TH5", "2": "GND"})
add("R_THOV", "Trazador:Trazador_R", "8k45 0.1%", FP["R0603"], "C861590", "RT0603BRD078K45L",
    264.16, 223.52, {"1": "+3V3", "2": "THOV"})
add("R_THB1", "Trazador:Trazador_R", "10k 0.1%", FP["R0603"], "C95204", "RT0603BRD0710KL",
    264.16, 238.76, {"1": "THOV", "2": "GND"})
add("R_THOCP", "Trazador:Trazador_R", "12k4 0.1%", FP["R0603"], "C4264927", "TNPW060312K4BEEA",
    264.16, 254.0, {"1": "REF_1242", "2": "THOCP"})
add("R_THB2", "Trazador:Trazador_R", "10k 0.1%", FP["R0603"], "C95204", "RT0603BRD0710KL",
    264.16, 269.24, {"1": "THOCP", "2": "GND"})
add("R_HYS9", "Trazador:Trazador_R", "1M", FP["R1206"], "C4141712", "CRG1206F1M0", 264.16, 284.48,
    {"1": "SAFE5", "2": "VOUT_VDIV"})
add("R_HYS15", "Trazador:Trazador_R", "1M", FP["R1206"], "C4141712", "CRG1206F1M0", 264.16, 299.72,
    {"1": "OV_OK", "2": "VOUT_VDIV"})
add("R_HYS17", "Trazador:Trazador_R", "1M", FP["R1206"], "C4141712", "CRG1206F1M0", 264.16, 314.96,
    {"1": "OCP_OK", "2": "VOUT_I"})
add("R_PD9", "Trazador:Trazador_R", "100k", FP["R0603"], "C25803", "0603WAF1003T5E", 264.16, 330.2,
    {"1": "SAFE5", "2": "GND"})
add("R_PD15", "Trazador:Trazador_R", "100k", FP["R0603"], "C25803", "0603WAF1003T5E", 264.16, 345.44,
    {"1": "OV_OK", "2": "GND"})
add("R_PD17", "Trazador:Trazador_R", "100k", FP["R0603"], "C25803", "0603WAF1003T5E", 264.16, 360.68,
    {"1": "OCP_OK", "2": "GND"})
add("C_DEC9", "Trazador:Trazador_C", "100n", FP["C0402"], "C1525", "CL05B104KO5NNNC", 264.16, 375.92,
    {"1": "+3V3", "2": "GND"})
add("C_DEC14", "Trazador:Trazador_C", "100n", FP["C0402"], "C1525", "CL05B104KO5NNNC", 264.16, 391.16,
    {"1": "+3V3", "2": "GND"})

# P7 logica de enclavamiento
add("U10", "Trazador:Trazador_74LVC1G08", "74LVC1G08", FP["SOT353"], "C52140431", "74LVC1G08GW",
    322.58, 25.4, {"1": "CMD_Q1", "2": "SAFE5", "3": "GND", "4": "AND1", "5": "+3V3"})
add("U11", "Trazador:Trazador_74LVC1G08", "74LVC1G08", FP["SOT353"], "C52140431", "74LVC1G08GW",
    322.58, 55.88, {"1": "OV_OK", "2": "OCP_OK", "3": "GND", "4": "AND2", "5": "+3V3"})
add("U12", "Trazador:Trazador_74LVC1G08", "74LVC1G08", FP["SOT353"], "C52140431", "74LVC1G08GW",
    322.58, 86.36, {"1": "AND1", "2": "AND2", "3": "GND", "4": "EN_Q1", "5": "+3V3"})
add("Q4", "Trazador:Trazador_PNP", "MMBT3906", FP["SOT23"], "C7420354", "MMBT3906", 322.58, 116.84,
    {"1": "Q4_B", "2": "+3V3", "3": "LED3_A"})
add("R_B4", "Trazador:Trazador_R", "4k7", FP["R0402"], "C25900", "0402WGF4701TCE", 322.58, 139.7,
    {"1": "SAFE5", "2": "Q4_B"})
add("R_PU4", "Trazador:Trazador_R", "10k", FP["R0402"], "C25744", "0402WGF1002TCE", 322.58, 154.94,
    {"1": "+3V3", "2": "Q4_B"})
add("R_LED3", "Trazador:Trazador_R", "1k", FP["R0402"], "C11702", "0402WGF1001TCE", 322.58, 170.18,
    {"1": "LED3_A", "2": "LED3_K"})
add("D_LED", "Trazador:Trazador_LED", "ROJO", FP["LED0603"], "C2286", "KT-0603R", 322.58, 185.42,
    {"1": "LED3_K", "2": "GND"})
add("R_PD_CMD1", "Trazador:Trazador_R", "10k", FP["R0402"], "C25744", "0402WGF1002TCE", 322.58, 200.66,
    {"1": "CMD_Q1", "2": "GND"})
add("R_PD_CMD2", "Trazador:Trazador_R", "10k", FP["R0402"], "C25744", "0402WGF1002TCE", 322.58, 215.9,
    {"1": "CMD_Q2", "2": "GND"})
add("J_S", "Trazador:Trazador_CONN10", "A S", FP["HDR10"], "C5665", "2.54-2*5P", 322.58, 246.38,
    {"1": "PANEL+", "2": "PANEL-", "3": "SHUNT_HI", "4": "SHUNT_LO", "5": "I_OUTP", "6": "I_OUTN",
     "7": "V2_ATTP", "8": "V2_ATTN", "9": "GND", "10": "GND"})
add("J_C", "Trazador:Trazador_CONN10", "A C", FP["HDR10"], "C5665", "2.54-2*5P", 322.58, 281.94,
    {"1": "CMD_Q1", "2": "CMD_Q2", "3": "SAFE5", "4": "OV_OK", "5": "OCP_OK", "6": "REV_FLAG",
     "7": "+3V3", "8": "+12V_SYS", "9": "GND", "10": "GND"})
add("RS", "Trazador:Trazador_SHUNT4", "2mOhm", FP["RSH"], "C18724174", "HoSRX3920-5W-2mR-0.5%",
    88.9, 347.98, {"1": "PANEL-", "2": "PGND", "3": "SHUNT_HI", "4": "SHUNT_LO"})
add("J_PWR", "Trazador:Trazador_CONN3", "PWR 3V3/GND/12V", FP["TB7623"], "-", "TB-3.81-3P", 381.0, 25.4,
    {"1": "+3V3", "2": "GND", "3": "+12V_SYS"})

# --- escritura del esquematico (misma logica del generador archivado) ---
_libtxt = libtxt
_lines = _libtxt.split("\n")
_blocks = []
_cur = None
_depth = 0
for _ln in _lines:
    _s = _ln.lstrip(" ")
    _ind = len(_ln) - len(_s)
    if _s.startswith('(symbol "Trazador_') and _ind == 2 and _cur is None:
        _cur = [_ln]
        _depth = _ln.count("(") - _ln.count(")")
        continue
    if _cur is not None:
        _cur.append(_ln)
        _depth += _ln.count("(") - _ln.count(")")
        if _depth == 0:
            _blocks.append("\n".join(_cur))
            _cur = None

LIBEMB = []
for _b in _blocks:
    _m = re.match(r'\s*\(symbol "([^"]+)"', _b)
    LIBEMB.append(_b.replace(f'(symbol "{_m.group(1)}"', f'(symbol "Trazador:{_m.group(1)}"', 1))
LIBEMB = "\n".join(LIBEMB)

PINMAP = {}
for _b in _blocks:
    _m = re.match(r'\s*\(symbol "([^"]+)"', _b)
    _pm = {}
    for _pm_ in re.finditer(r'\(pin (\S+) line \(at (\S+) (\S+) (\S+)\) \(length [0-9.]+\) '
                            r'\(name "[^"]+".*?\(number "([^"]+)"', _b):
        _pm[_pm_.group(5)] = (_pm_.group(1), float(_pm_.group(2)),
                              float(_pm_.group(3)), int(_pm_.group(4)))
    PINMAP[_m.group(1)] = _pm


def _stub(x, y, dx, dy):
    tx, ty = x + dx, y - dy
    if dx < -0.01:
        ox, oy = tx - 2.54, ty
    elif dx > 0.01:
        ox, oy = tx + 2.54, ty
    elif dy > 0.01:
        ox, oy = tx, ty - 2.54
    elif dy < -0.01:
        ox, oy = tx, ty + 2.54
    else:
        ox, oy = tx - 2.54, ty
    return tx, ty, ox, oy


# PWR_FLAG por net de alimentacion sin generador
_powernets = []
_driven = set()
for c in C:
    _lname = c["lib"].split(":")[-1]
    for pn, net in c["pins"].items():
        _et = PINMAP.get(_lname, {}).get(pn, ("?", 0, 0, 0))[0]
        if _et in ("power_out", "output", "bidirectional", "tri_state"):
            _driven.add(net)
        if _et in ("power_in", "power_out") and net not in _powernets:
            _powernets.append(net)
_powernets = [n for n in _powernets if n not in _driven]
for _must in ("GND", "PGND", "PANEL-", "SRC_COM", "+3V3", "+3V3_ISO", "+12V_SYS",
              "+12V_Q1", "+12V_Q2", "BANCO+"):
    if _must not in _powernets and _must not in _driven:
        _powernets.append(_must)
for _k, _pn in enumerate(sorted(_powernets)):
    C.append({"ref": f"#FLG{_k+1:02d}", "lib": "Trazador:Trazador_PWR", "value": _pn,
              "fp": "", "lcsc": "", "mpn": "", "x": 393.7, "y": 60.96 + _k * 17.78,
              "pins": {"1": _pn}})

parts = []
wires = []
labels = []
noconnects = []
for c in C:
    pins = "\n".join([f'      (pin "{n}"\n        (uuid "{U()}")\n      )' for n in c["pins"].keys()])
    props = (f'    (property "Reference" "{c["ref"]}"\n      (at {c["x"]} {c["y"]-10} 0)\n'
             f'      (effects (font (size 1.27 1.27)) (justify left))\n    )\n'
             f'    (property "Value" "{c["value"]}"\n      (at {c["x"]} {c["y"]+10} 0)\n'
             f'      (effects (font (size 1.27 1.27)) (justify left))\n    )\n'
             f'    (property "Footprint" "{c["fp"]}"\n      (at {c["x"]} {c["y"]} 0)\n      (hide yes)\n    )\n'
             f'    (property "LCSC" "{c["lcsc"]}"\n      (at {c["x"]} {c["y"]} 0)\n      (hide yes)\n    )\n'
             f'    (property "MPN" "{c["mpn"]}"\n      (at {c["x"]} {c["y"]} 0)\n      (hide yes)\n    )')
    parts.append(f'  (symbol (lib_id "{c["lib"]}")\n    (at {c["x"]} {c["y"]} 0)\n    (unit 1)\n'
                 f'    (exclude_from_sim no)\n    (in_bom yes)\n    (on_board yes)\n    (dnp no)\n'
                 f'    (uuid "{U()}")\n{props}{pins}\n  )')
    _lname = c["lib"].split(":")[-1]
    for pn, net in c["pins"].items():
        _pm = PINMAP.get(_lname, {}).get(pn)
        if _pm is None:
            continue
        _et, _dx, _dy, _ang = _pm
        if _et == "no_connect":
            continue
        tx, ty, ox, oy = _stub(c["x"], c["y"], _dx, _dy)
        if net == "NC":
            noconnects.append(f'  (no_connect\n    (at {tx:.2f} {ty:.2f})\n    (uuid "{U()}")\n  )')
            continue
        wires.append(f'  (wire\n    (pts\n      (xy {tx:.2f} {ty:.2f}) (xy {ox:.2f} {oy:.2f})\n    )\n'
                     f'    (stroke\n      (width 0.15)\n      (type default)\n    )\n    (uuid "{U()}")\n  )')
        labels.append(f'  (label "{net}"\n    (at {ox:.2f} {oy:.2f} 0)\n    (effects\n      (font\n'
                      f'        (size 1.27 1.27)\n      )\n    )\n    (uuid "{U()}")\n  )')

ROOT_UUID = U()
header = (f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "10.0")\n'
          f'  (uuid "{ROOT_UUID}") (paper "A1")\n'
          f'  (title_block (title "Trazador I-V V7 - hoja de POTENCIA") '
          f'(company "Trazador IV / UAM") (rev "P1") (date "2026-12-07"))\n'
          f'  (lib_symbols\n{LIBEMB}\n  )\n')
sch = (header + "\n".join(parts) + "\n" + "\n".join(noconnects) + "\n" + "\n".join(wires)
       + "\n" + "\n".join(labels)
       + '\n  (sheet_instances (path "/" (page "1")))\n  (embedded_fonts no)\n)\n')
(K / f"{PROJ}.kicad_sch").write_text(sch)

# tablas de librerias
(K / "sym-lib-table").write_text(
    '(sym_lib_table (version 7) (lib (name "Trazador")(type "KiCad")'
    f'(uri "${{KIPRJMOD}}/lib/{PROJ}.kicad_sym")(options "")(descr "Simbolos de potencia V7")))')
(K / "fp-lib-table").write_text(
    '(fp_lib_table (version 7) (lib (name "ModP_Local")(type "KiCad")'
    '(uri "${KIPRJMOD}/../ModP_Local.pretty")(options "")(descr "Huellas locales")))')

# .kicad_pro: copia del proyecto archivado, con nombre y hoja raiz nuevas
SRC = Path.home() / "Projects/Trazador/11_Archivo/Mod_P_Trazador7_archivado_2026-11-18/kicad/Mod_P_Trazador7.kicad_pro"
pro = json.load(open(SRC))
pro["meta"]["filename"] = f"{PROJ}.kicad_pro"
pro["sheets"] = [[ROOT_UUID, PROJ]]
pro["schematic"]["top_level_sheets"] = [{"filename": f"{PROJ}.kicad_sch", "name": PROJ, "uuid": ROOT_UUID}]
json.dump(pro, open(K / f"{PROJ}.kicad_pro", "w"), indent=2)
print("sch:", len(C), "simbolos,", len(labels), "etiquetas, root", ROOT_UUID)
