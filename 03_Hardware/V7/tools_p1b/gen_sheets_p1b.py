#!/usr/bin/env python3
"""Genera 07_Power, 08_Supplies y 09_TestPoints de la placa unica V7-A (P1b).

Decisiones aplicadas:
- D-036: shunt 2 mOhm en PANEL+ (hoja 02); Q1A drena SHUNT_PWR_N.
- D-009 errata 3: snubber 10R+10nF en Q1A (SHUNT_PWR_N<->SRC_COM), D22 BAT54WS en
  serie con R_G_ON1, R_G_OFF 110R (2x220R), pull-down 10k, nota Ciss 10,47 nF.
- D-033: GND1_HV es el 0 V aislado de los AMC1311B; U19 pines 3/4 a GND1_HV.
- D-013: F1 KLKD030 30 A/600 VDC externo; D1/D20 SMCJ110A.
- 12 V: LM5164 desde PANEL+ con UVLO ~15 V y PGOOD_12V level-shifted.
"""
from pathlib import Path

from kgen import Sheet, extract_symbol, sym, KICAD_SYM, SYS_SYM

PU = Path("/home/jc/Projects/Trazador/03_Hardware/V7/placa_unica")


def embed_custom(block: str, name: str) -> str:
    return block.replace(f'(symbol "{name}"', f'(symbol "V7A:{name}"', 1)


# ---------------------------------------------------------------------------
# simbolos
# ---------------------------------------------------------------------------
SYMS = {
    "Trazador_AMC1311B": sym("Trazador_AMC1311B", "U", [
        ("1", "VDD1", "power_in", -10.16, 5.08, 0),
        ("2", "VIN", "input", -10.16, 0, 0),
        ("3", "SHTDN", "input", -10.16, -5.08, 0),
        ("4", "GND1", "power_in", -10.16, -7.62, 0),
        ("5", "GND2", "power_in", 10.16, -5.08, 180),
        ("6", "VOUTN", "output", 10.16, 0, 180),
        ("7", "VOUTP", "output", 10.16, 2.54, 180),
        ("8", "VDD2", "power_in", 10.16, 5.08, 180)]),
    "Trazador_CA_IS3211": sym("Trazador_CA_IS3211", "U", [
        ("1", "ANODE", "input", -7.62, 2.54, 0),
        ("2", "NC1", "no_connect", -7.62, 0, 0),
        ("3", "CATHODE", "input", -7.62, -2.54, 0),
        ("4", "VEE", "power_in", 7.62, -2.54, 180),
        ("5", "VOUT", "output", 7.62, 0, 180),
        ("6", "VCC", "power_in", 7.62, 2.54, 180),
        ("7", "NC2", "no_connect", 7.62, 5.08, 180),
        ("8", "NC3", "no_connect", -7.62, 5.08, 0)]),
    "Trazador_B1212S": sym("Trazador_B1212S", "PS", [
        ("1", "VIN", "power_in", -7.62, 2.54, 0),
        ("2", "GND", "power_in", -7.62, -2.54, 0),
        ("3", "0V", "power_out", 7.62, -2.54, 180),
        ("4", "+VO", "power_out", 7.62, 2.54, 180)]),
    "Trazador_B0303S": sym("Trazador_B0303S", "PS", [
        ("1", "VIN", "power_in", -7.62, 2.54, 0),
        ("2", "GND", "power_in", -7.62, -2.54, 0),
        ("3", "0V", "power_out", 7.62, -2.54, 180),
        ("4", "+VO", "power_out", 7.62, 2.54, 180)]),
    "Trazador_IRFP4568": sym("Trazador_IRFP4568", "Q", [
        ("1", "G", "input", -7.62, 0, 0),
        ("2", "D", "passive", 0, 7.62, 270),
        ("3", "S", "passive", 0, -7.62, 90)]),
    "Trazador_IRFP250N": sym("Trazador_IRFP250N", "Q", [
        ("1", "G", "input", -7.62, 0, 0),
        ("2", "D", "passive", 0, 7.62, 270),
        ("3", "S", "passive", 0, -7.62, 90)]),
    "Trazador_TLV3012": sym("Trazador_TLV3012", "U", [
        ("1", "OUT", "output", 10.16, 5.08, 180),
        ("2", "V-", "power_in", 10.16, 0, 180),
        ("3", "IN+", "input", -10.16, -5.08, 0),
        ("4", "IN-", "input", -10.16, 0, 0),
        ("5", "REF", "output", 10.16, -5.08, 180),
        ("6", "V+", "power_in", -10.16, 5.08, 0)]),
    "Trazador_TLV3201": sym("Trazador_TLV3201", "U", [
        ("1", "OUT", "output", 10.16, 2.54, 180),
        ("2", "V-", "power_in", 0, -7.62, 90),
        ("3", "IN+", "input", -10.16, -2.54, 0),
        ("4", "IN-", "input", -10.16, 2.54, 0),
        ("5", "V+", "power_in", 0, 7.62, 270)]),
    "Trazador_INA132": sym("Trazador_INA132", "U", [
        ("1", "REF", "input", -12.7, 7.62, 0),
        ("2", "-IN", "input", -12.7, 2.54, 0),
        ("3", "+IN", "input", -12.7, -2.54, 0),
        ("4", "V-", "power_in", -12.7, -7.62, 0),
        ("5", "SENSE", "input", 12.7, -7.62, 180),
        ("6", "OUT", "output", 12.7, -2.54, 180),
        ("7", "V+", "power_in", 12.7, 2.54, 180),
        ("8", "NC", "no_connect", 12.7, 7.62, 180)]),
    "Trazador_74LVC1G08": sym("Trazador_74LVC1G08", "U", [
        ("1", "A", "input", -7.62, 2.54, 0),
        ("2", "B", "input", -7.62, -2.54, 0),
        ("3", "GND", "power_in", 0, -7.62, 90),
        ("4", "Y", "output", 7.62, 0, 180),
        ("5", "VCC", "power_in", 0, 7.62, 270)]),
    "Trazador_PNP": sym("Trazador_PNP", "Q", [
        ("1", "B", "input", -7.62, 0, 0),
        ("2", "E", "passive", 0, 7.62, 270),
        ("3", "C", "passive", 0, -7.62, 90)]),
    "Trazador_LED": sym("Trazador_LED", "D", [
        ("1", "K", "passive", 5.08, 0, 180),
        ("2", "A", "passive", -5.08, 0, 0)]),
    "Trazador_D": sym("Trazador_D", "D", [
        ("1", "K", "passive", 5.08, 0, 180),
        ("2", "A", "passive", -5.08, 0, 0)]),
    "Trazador_D_DualCC": sym("Trazador_D_DualCC", "D", [
        ("1", "A1", "passive", -7.62, 2.54, 0),
        ("2", "K", "passive", 7.62, 0, 180),
        ("3", "A2", "passive", -7.62, -2.54, 0)]),
    "Trazador_OPTO": sym("Trazador_OPTO", "U", [
        ("1", "A", "input", -7.62, 2.54, 0),
        ("2", "K", "input", -7.62, -2.54, 0),
        ("3", "E", "passive", 7.62, -2.54, 180),
        ("4", "C", "passive", 7.62, 2.54, 180)]),
    "Trazador_R": sym("Trazador_R", "R", [
        ("1", "1", "passive", -5.08, 0, 0), ("2", "2", "passive", 5.08, 0, 180)]),
    "Trazador_C": sym("Trazador_C", "C", [
        ("1", "1", "passive", -5.08, 0, 0), ("2", "2", "passive", 5.08, 0, 180)]),
    "Trazador_L": sym("Trazador_L", "L", [
        ("1", "1", "passive", -5.08, 0, 0), ("2", "2", "passive", 5.08, 0, 180)]),
    "Trazador_FUSE": sym("Trazador_FUSE", "F", [
        ("1", "1", "passive", -5.08, 0, 0), ("2", "2", "passive", 5.08, 0, 180)]),
    "Trazador_CONN2": sym("Trazador_CONN2", "J", [
        ("1", "1", "passive", -5.08, 2.54, 0), ("2", "2", "passive", -5.08, -2.54, 0)]),
    "Trazador_CONN3": sym("Trazador_CONN3", "J", [
        ("1", "1", "passive", -5.08, 5.08, 0), ("2", "2", "passive", -5.08, 0, 0),
        ("3", "3", "passive", -5.08, -5.08, 0)]),
    "Trazador_PWR": sym("Trazador_PWR", "#PWR", [("1", "PWR", "power_out", 0, 0, 270)]),
    "Trazador_TP": sym("Trazador_TP", "TP", [("1", "1", "passive", 0, 0, 270)]),
    "Trazador_NETTIE": sym("Trazador_NETTIE", "NT", [
        ("1", "1", "passive", -2.54, 0, 0), ("2", "2", "passive", 2.54, 0, 180)]),
}


def lib(name: str) -> str:
    return embed_custom(SYMS[name], name)


def extracted(key: str, path: Path, name: str, **kw) -> str:
    return extract_symbol(path, name, **kw)


FPS = {
    "SOIC8": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    "TO247": "Package_TO_SOT_THT:TO-247-3_Vertical",
    "TO220": "Package_TO_SOT_THT:TO-220-3_Vertical",
    "SMC": "Diode_SMD:D_SMC",
    "SOD323": "Diode_SMD:D_SOD-323",
    "SOT23": "Package_TO_SOT_SMD:SOT-23",
    "SOT236": "Package_TO_SOT_SMD:SOT-23-6",
    "SOT353": "Package_TO_SOT_SMD:SOT-23-5",
    "R0402": "Resistor_SMD:R_0402_1005Metric",
    "R0603": "Resistor_SMD:R_0603_1608Metric",
    "R1206": "Resistor_SMD:R_1206_3216Metric",
    "R2512": "Resistor_SMD:R_2512_6332Metric",
    "C0402": "Capacitor_SMD:C_0402_1005Metric",
    "C0603": "Capacitor_SMD:C_0603_1608Metric",
    "C0805": "Capacitor_SMD:C_0805_2012Metric",
    "C1210": "Capacitor_SMD:C_1210_3225Metric",
    "C1206": "Capacitor_SMD:C_1206_3216Metric",
    "SIP4": "ModP_Local:SIP4_2.54mm",
    "SNAP22": "Capacitor_THT:CP_Radial_D22.0mm_P10.00mm_SnapIn",
    "TB762": "TerminalBlock_Wuerth:Wuerth_691311400102_P7.62mm",
    "OFFBOARD2": "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    "LED0603": "LED_SMD:LED_0603_1608Metric",
    "OPTO4": "Package_SO:SOP-4_4.4x2.6mm_P1.27mm",
    "SOT235": "Package_TO_SOT_SMD:SOT-23-5",
    "SC706": "Package_TO_SOT_SMD:SOT-363_SC-70-6",
}


# ---------------------------------------------------------------------------
# 07_Power
# ---------------------------------------------------------------------------
def gen_power():
    sh = Sheet("Trazador V7-A - 07 Potencia, conmutacion y proteccion", rev="P1B", paper="A1", sheet_uuid="a07c0a07-0000-4000-8000-000000000007")
    for n in SYMS:
        sh.add_lib(n, lib(n))
    A = sh.add
    # entrada, proteccion y deteccion de inversa
    A("J_PANEL", "Trazador_CONN2", "PANEL MC4", FPS["TB762"], "", "TB-7.62-2P", 40.64, 25.4,
      {"1": "PANEL_IN+", "2": "PGND"}, desc="Bornera de panel 2P 7,62 mm")
    A("F1", "Trazador_FUSE", "KLKD030 30A/600VDC", FPS["OFFBOARD2"], "C142957", "KLKD030.T", 40.64, 45.72,
      {"1": "PANEL_IN+", "2": "PANEL+"}, desc="Fusible externo 30 A 600 VDC, portafusible fuera de placa")
    A("D1", "Trazador_D", "SMCJ110A", FPS["SMC"], "C2990111", "SMCJ110A", 40.64, 66.04,
      {"1": "PANEL+", "2": "PGND"}, desc="TVS de entrada 110 V")
    A("U13", "Trazador_OPTO", "LTV-817S", FPS["OPTO4"], "C109227", "LTV-817S-TA1-C", 40.64, 91.44,
      {"1": "OPTO_A", "2": "PANEL+", "3": "GND", "4": "REV_FLAG"}, desc="Detector de polaridad inversa")
    A("R_OPTO", "Trazador_R", "22k 2W", FPS["R2512"], "C175352", "CRH2512F22K0E04Z", 40.64, 111.76,
      {"1": "PGND", "2": "OPTO_A"}, desc="Limitador del opto de inversa")
    A("D_OPTO", "Trazador_D", "1N4148W", FPS["SOD323"], "C81598", "1N4148W", 40.64, 127.0,
      {"1": "PANEL+", "2": "OPTO_A"}, desc="Diodo del detector de inversa")
    A("R_REV_PU", "Trazador_R", "10k", FPS["R0402"], "C25744", "0402WGF1002TCE", 40.64, 142.24,
      {"1": "+3V3", "2": "REV_FLAG"}, desc="Pull-up de REV_FLAG")
    # corte bidireccional + driver
    A("Q1A", "Trazador_IRFP4568", "IRFP4568PBF", FPS["TO247"], "C2920", "IRFP4568PBF", 88.9, 25.4,
      {"1": "GATE_Q1", "2": "SHUNT_PWR_N", "3": "SRC_COM"}, desc="MOSFET de corte, lado panel")
    A("Q1B", "Trazador_IRFP4568", "IRFP4568PBF", FPS["TO247"], "C2920", "IRFP4568PBF", 88.9, 55.88,
      {"1": "GATE_Q1", "2": "BANCO+", "3": "SRC_COM"}, desc="MOSFET de corte, lado banco")
    A("R_GS1", "Trazador_R", "10k", FPS["R0402"], "C25744", "0402WGF1002TCE", 88.9, 78.74,
      {"1": "GATE_Q1", "2": "SRC_COM"}, desc="Pull-down de compuerta Q1")
    A("R_G_ON1", "Trazador_R", "10R", FPS["R0603"], "C22859", "0603WAF100JT5E", 88.9, 93.98,
      {"1": "U20_VOUT", "2": "GATE_ON_A"}, desc="Resistencia de encendido Q1")
    A("D22", "Trazador_D", "BAT54WS", FPS["SOD323"], "C124205", "BAT54WS-7-F", 88.9, 109.22,
      {"1": "GATE_Q1", "2": "GATE_ON_A"}, desc="BAT54WS en serie con R_G_ON1 (errata 3)")
    A("R_G_OFF1A", "Trazador_R", "220R", FPS["R0402"], "C25091", "0402WGF2200TCE", 88.9, 124.46,
      {"1": "U20_VOUT", "2": "GATE_Q1"}, desc="Apagado Q1 110R (2x220R)")
    A("R_G_OFF1B", "Trazador_R", "220R", FPS["R0402"], "C25091", "0402WGF2200TCE", 88.9, 139.7,
      {"1": "U20_VOUT", "2": "GATE_Q1"}, desc="Apagado Q1 110R (2x220R)")
    A("R_SN1", "Trazador_R", "10R 2W", FPS["R2512"], "C5123625", "HoCR2512-2W-10R-5%", 88.9, 154.94,
      {"1": "SHUNT_PWR_N", "2": "SNUB_A"}, desc="Snubber Q1A (errata 3)")
    A("C_SN1", "Trazador_C", "10nF 630V", "Capacitor_THT:C_Disc_D7.5mm_W5.0mm_P7.50mm", "C506848", "MPE103J2J07AJ22600", 88.9, 170.18,
      {"1": "SNUB_A", "2": "SRC_COM"}, desc="Snubber Q1A (errata 3)")
    A("U20", "Trazador_CA_IS3211", "CA-IS3211VBJ", FPS["SOIC8"], "C7422552", "CA-IS3211VBJ",
      88.9, 195.58, {"1": "Q1_LED_A", "2": "NC", "3": "GND", "4": "SRC_COM", "5": "U20_VOUT",
                     "6": "+12V_Q1", "7": "NC", "8": "NC"}, desc="Driver aislado de Q1")
    A("R_LED1", "Trazador_R", "220R", FPS["R0402"], "C25091", "0402WGF2200TCE", 88.9, 220.98,
      {"1": "EN_Q1", "2": "Q1_LED_A"}, desc="Limitador del LED del driver Q1")
    A("PS1A", "Trazador_B1212S", "B1212S-1WR3", FPS["SIP4"], "C474031", "B1212S-1WR3",
      88.9, 246.38, {"1": "+12V_SYS", "2": "GND", "3": "SRC_COM", "4": "+12V_Q1"},
      desc="DC-DC aislado 12 V para el driver de Q1")
    for i, (ref, val, y) in enumerate([("C_VCC1A", "100n", 271.78), ("C_VCC1B", "10u", 287.02),
                                      ("C_B12A1", "10u", 302.26), ("C_B12A2", "100n", 317.5),
                                      ("C_B12A3", "10u", 332.74), ("C_B12A4", "100n", 347.98)], 1):
        net1, net2 = ("+12V_Q1", "SRC_COM") if ref.startswith("C_VCC") else ("+12V_SYS", "GND")
        A(ref, "Trazador_C", val, FPS["C0402" if val == "100n" else "C0805"],
          "C1525" if val == "100n" else "C15850", "CL05B104KO5NNNC" if val == "100n" else "CL21A106KAYNNNE",
          y=y, pins={"1": net1, "2": net2}, x=88.9, desc="Desacople de +12V_Q1/+12V_SYS")
    # banco y TVS (C58-C60 libres: C50-C52 ya existen en 06_MCU)
    for i, (ref, y) in enumerate([("C58", 25.4), ("C59", 55.88), ("C60", 86.36)]):
        A(ref, "Trazador_C", "2200uF/100V", FPS["SNAP22"], "C134576", "RGA222M2ABK-2245", 147.32, y,
          {"1": "BANCO+", "2": "PGND"}, desc="Banco capacitivo 2200 uF/100 V")
    A("D20", "Trazador_D", "SMCJ110A", FPS["SMC"], "C2990111", "SMCJ110A", 147.32, 111.76,
      {"1": "BANCO+", "2": "PGND"}, desc="TVS del banco 110 V")
    A("D23", "Trazador_D_DualCC", "MBR30200CT", FPS["TO220"], "C7502759", "MBR30200CT", 147.32, 132.08,
      {"1": "PGND", "2": "BANCO+", "3": "PGND"},
      desc="Diodo de libre circulacion del banco (A1/A2 a PGND, K a BANCO+)")
    A("D24", "Trazador_D_DualCC", "MBR30200CT", FPS["TO220"], "C7502759", "MBR30200CT", 147.32, 147.32,
      {"1": "PGND", "2": "BANCO+", "3": "PGND"},
      desc="Diodo de libre circulacion del banco (A1/A2 a PGND, K a BANCO+)")
    for i, y in enumerate([167.64, 182.88, 198.12, 213.36], 1):
        A(f"R_BLEED{i}", "Trazador_R", "100k", FPS["R1206"], "C17900", "1206W4F1003T5E", 147.32, y,
          {"1": "BANCO+", "2": "PGND"}, desc="Bleed permanente del banco")
    # descarga
    A("J_RD", "Trazador_CONN2", "RD externa", FPS["TB762"], "", "TB-7.62-2P", 147.32, 238.76,
      {"1": "BANCO+", "2": "RD_Q2"}, desc="Bornera de RD externa")
    A("RD", "Trazador_R", "33R 200W", FPS["OFFBOARD2"], "C47278851", "RXLG-200W-33R-J", 147.32, 259.08,
      {"1": "BANCO+", "2": "RD_Q2"}, desc="Resistencia de descarga externa 33R/200W")
    A("Q2", "Trazador_IRFP250N", "IRFP250NPBF", FPS["TO247"], "C2580", "IRFP250NPBF", 147.32, 284.48,
      {"1": "GATE_Q2", "2": "RD_Q2", "3": "PGND"}, desc="MOSFET de descarga")
    A("R_GS2", "Trazador_R", "10k", FPS["R0402"], "C25744", "0402WGF1002TCE", 147.32, 307.34,
      {"1": "GATE_Q2", "2": "PGND"}, desc="Pull-down de compuerta Q2")
    A("R_G2", "Trazador_R", "10R", FPS["R0603"], "C22859", "0603WAF100JT5E", 147.32, 322.58,
      {"1": "U21_VOUT", "2": "GATE_Q2"}, desc="Resistencia de compuerta Q2")
    A("U21", "Trazador_CA_IS3211", "CA-IS3211VBJ", FPS["SOIC8"], "C7422552", "CA-IS3211VBJ",
      147.32, 347.98, {"1": "Q2_LED_A", "2": "NC", "3": "Q2_LED_K", "4": "PGND", "5": "U21_VOUT",
                       "6": "+12V_Q2", "7": "NC", "8": "NC"}, desc="Driver aislado de Q2")
    A("R_LED2", "Trazador_R", "220R", FPS["R0402"], "C25091", "0402WGF2200TCE", 147.32, 373.38,
      {"1": "CMD_Q2", "2": "Q2_LED_A"}, desc="Limitador del LED del driver Q2")
    A("Q3", "Trazador_PNP", "MMBT3906", FPS["SOT23"], "C7420354", "MMBT3906", 147.32, 398.78,
      {"1": "Q3_B", "2": "Q2_LED_K", "3": "GND"}, desc="Interlock de Q2")
    A("R_B3", "Trazador_R", "4k7", FPS["R0402"], "C25900", "0402WGF4701TCE", 147.32, 421.64,
      {"1": "CMD_Q1", "2": "Q3_B"}, desc="Base del interlock Q2")
    A("R_PU3", "Trazador_R", "10k", FPS["R0402"], "C25744", "0402WGF1002TCE", 147.32, 436.88,
      {"1": "+3V3", "2": "Q3_B"}, desc="Pull-up de la base del interlock Q2")
    A("PS1B", "Trazador_B1212S", "B1212S-1WR3", FPS["SIP4"], "C474031", "B1212S-1WR3",
      205.74, 25.4, {"1": "+12V_SYS", "2": "GND", "3": "PGND", "4": "+12V_Q2"},
      desc="DC-DC aislado 12 V para el driver de Q2")
    for ref, val, y in [("C_VCC2A", "100n", 48.26), ("C_VCC2B", "10u", 63.5),
                        ("C_B12B1", "10u", 78.74), ("C_B12B2", "100n", 93.98),
                        ("C_B12B3", "10u", 109.22), ("C_B12B4", "100n", 124.46)]:
        net1, net2 = ("+12V_Q2", "PGND") if ref.startswith("C_VCC") else ("+12V_SYS", "GND")
        A(ref, "Trazador_C", val, FPS["C0402" if val == "100n" else "C0805"],
          "C1525" if val == "100n" else "C15850", "CL05B104KO5NNNC" if val == "100n" else "CL21A106KAYNNNE",
          y=y, pins={"1": net1, "2": net2}, x=205.74, desc="Desacople de +12V_Q2/+12V_SYS")
    # sensado de Vbanco (D-033: lado de entrada a GND1_HV)
    A("U19", "Trazador_AMC1311B", "AMC1311BDWVR", FPS["SOIC8"], "C783598", "AMC1311BDWVR",
      205.74, 154.94, {"1": "+3V3_ISO_B", "2": "U19_VIN", "3": "GND1_HV", "4": "GND1_HV",
                       "5": "GND", "6": "V2_OUTN", "7": "V2_OUTP", "8": "+3V3"},
      desc="AMC1311B del canal Vbanco")
    A("R_DIV3A", "Trazador_R", "499k 0.1%", FPS["R0603"], "C53109418", "TC0325B499KT5F", 205.74, 180.34,
      {"1": "BANCO+", "2": "VDIV3_MID"}, desc="Divisor de Vbanco")
    A("R_DIV3B", "Trazador_R", "499k 0.1%", FPS["R0603"], "C53109418", "TC0325B499KT5F", 205.74, 195.58,
      {"1": "VDIV3_MID", "2": "VDIV_BCO"}, desc="Divisor de Vbanco")
    A("R_DIV4", "Trazador_R", "18k2 0.1%", FPS["R0603"], "C861175", "RT0603BRD0718K2L", 205.74, 210.82,
      {"1": "VDIV_BCO", "2": "GND1_HV"}, desc="Divisor de Vbanco")
    A("C_DIV2", "Trazador_C", "1n", FPS["C0402"], "C1523", "0402B102K500NT", 205.74, 226.06,
      {"1": "VDIV_BCO", "2": "GND1_HV"}, desc="Filtro del divisor de Vbanco")
    A("R_VI", "Trazador_R", "220R", FPS["R0402"], "C25091", "0402WGF2200TCE", 205.74, 241.3,
      {"1": "VDIV_BCO", "2": "U19_VIN"}, desc="Proteccion de entrada del AMC1311B")
    A("C_VI", "Trazador_C", "100p", FPS["C0402"], "C1546", "0402CG101J500NT", 205.74, 256.54,
      {"1": "U19_VIN", "2": "GND1_HV"}, desc="Filtro de entrada del AMC1311B")
    A("U16", "Trazador_B0303S", "B0303S-1WR3", FPS["SIP4"], "C7465185", "B0303S-1WR3",
      205.74, 281.94, {"1": "+3V3", "2": "GND", "3": "GND1_HV", "4": "+3V3_ISO_B"},
      desc="DC-DC aislado 3,3 V para el lado alto")
    for ref, val, y, n1, n2 in [("C_B3A1", "10u", 304.8, "+3V3", "GND"), ("C_B3A2", "100n", 320.04, "+3V3", "GND"),
                                ("C_B3A3", "10u", 335.28, "+3V3_ISO_B", "GND1_HV"),
                                ("C_B3A4", "100n", 350.52, "+3V3_ISO_B", "GND1_HV")]:
        A(ref, "Trazador_C", val, FPS["C0402" if val == "100n" else "C0805"],
          "C1525" if val == "100n" else "C15850", "CL05B104KO5NNNC" if val == "100n" else "CL21A106KAYNNNE",
          205.74, y, {"1": n1, "2": n2}, desc="Desacople del B0303S")
    A("C_U191", "Trazador_C", "1u", FPS["C0603"], "C15849", "CL10A105KB8NNNC", 228.6, 350.52,
      {"1": "+3V3_ISO_B", "2": "GND1_HV"}, desc="Desacople VDD1 del AMC1311B")
    A("C_U192", "Trazador_C", "1u", FPS["C0603"], "C15849", "CL10A105KB8NNNC", 228.6, 365.76,
      {"1": "+3V3", "2": "GND"}, desc="Desacople VDD2 del AMC1311B")
    A("C_U14", "Trazador_C", "1u", FPS["C0603"], "C15849", "CL10A105KB8NNNC", 228.6, 381.0,
      {"1": "+3V3", "2": "GND"}, desc="Desacople de U14")
    A("C_U18", "Trazador_C", "1u", FPS["C0603"], "C15849", "CL10A105KB8NNNC", 228.6, 396.24,
      {"1": "+3V3", "2": "GND"}, desc="Desacople de U18")
    A("R_ATT1", "Trazador_R", "10k 0.1%", FPS["R0603"], "C95204", "RT0603BRD0710KL", 228.6, 411.48,
      {"1": "V2_OUTP", "2": "V2_ATTP"}, desc="Atenuador 0,5 del canal Vbanco")
    A("R_ATT2", "Trazador_R", "10k 0.1%", FPS["R0603"], "C95204", "RT0603BRD0710KL", 228.6, 426.72,
      {"1": "V2_OUTN", "2": "V2_ATTN"}, desc="Atenuador 0,5 del canal Vbanco")
    A("R_ATT3", "Trazador_R", "10k 0.1%", FPS["R0603"], "C95204", "RT0603BRD0710KL", 228.6, 441.96,
      {"1": "V2_ATTP", "2": "GND"}, desc="Atenuador 0,5 del canal Vbanco (referido a GND2)")
    A("R_ATT4", "Trazador_R", "10k 0.1%", FPS["R0603"], "C95204", "RT0603BRD0710KL", 228.6, 457.2,
      {"1": "V2_ATTN", "2": "GND"}, desc="Atenuador 0,5 del canal Vbanco (referido a GND2)")
    # comparadores y umbrales
    A("U14", "Trazador_INA132", "INA132", FPS["SOIC8"], "C38199", "INA132UA/2K5", 264.16, 25.4,
      {"1": "GND", "2": "V2_OUTN", "3": "V2_OUTP", "4": "GND", "5": "VOUT_VDIV", "6": "VOUT_VDIV",
       "7": "+3V3", "8": "NC"}, desc="Acondicionador de Vbanco para SAFE5/OV")
    A("U18", "Trazador_INA132", "INA132", FPS["SOIC8"], "C38199", "INA132UA/2K5", 264.16, 60.96,
      {"1": "GND", "2": "I_OUTN", "3": "I_OUTP", "4": "GND", "5": "VOUT_I", "6": "VOUT_I",
       "7": "+3V3", "8": "NC"}, desc="Acondicionador del canal de corriente para OCP")
    A("U9", "Trazador_TLV3012", "TLV3012B", FPS["SOT236"], "C20345924", "TLV3012BIDBVR", 264.16, 96.52,
      {"1": "SAFE5", "2": "GND", "3": "VOUT_VDIV", "4": "TH5", "5": "REF_1242", "6": "+3V3"},
      desc="Comparador SAFE5 (Vbanco < 5 V)")
    A("U15", "Trazador_TLV3012", "TLV3012B", FPS["SOT236"], "C20345924", "TLV3012BIDBVR", 264.16, 132.08,
      {"1": "OV_OK", "2": "GND", "3": "VOUT_VDIV", "4": "THOV", "5": "NC", "6": "+3V3"},
      desc="Comparador OV (Vbanco < 100 V)")
    A("U17", "Trazador_TLV3201", "TLV3201AIDBVR", FPS["SOT353"], "C105188", "TLV3201AIDBVR", 264.16, 167.64,
      {"1": "OCP_OK", "2": "GND", "3": "VOUT_I", "4": "THOCP", "5": "+3V3"},
      desc="Comparador OCP 33,8 A")
    for ref, val, y, n1, n2 in [("R_TH5", "12k4 0.1%", 193.04, "REF_1242", "TH5"),
                                ("R_TH1K", "1k 0.1%", 208.28, "TH5", "GND"),
                                ("R_THOV", "8k45 0.1%", 223.52, "+3V3", "THOV"),
                                ("R_THB1", "10k 0.1%", 238.76, "THOV", "GND"),
                                ("R_THOCP", "12k4 0.1%", 254.0, "REF_1242", "THOCP"),
                                ("R_THB2", "10k 0.1%", 269.24, "THOCP", "GND")]:
        lcsc = {"R_TH5": "C4264927", "R_THOCP": "C4264927", "R_TH1K": "C110776"}.get(ref, "C95204")
        mpn = {"R_TH5": "TNPW060312K4BEEA", "R_THOCP": "TNPW060312K4BEEA", "R_TH1K": "RT0603BRD071KL"}.get(ref, "RT0603BRD0710KL")
        A(ref, "Trazador_R", val, FPS["R0603"], lcsc, mpn, 264.16, y, {"1": n1, "2": n2}, desc="Umbral de comparador")
    for ref, y, n1, n2 in [("R_HYS9", 284.48, "SAFE5", "VOUT_VDIV"), ("R_HYS15", 299.72, "OV_OK", "VOUT_VDIV"),
                           ("R_HYS17", 314.96, "OCP_OK", "VOUT_I")]:
        A(ref, "Trazador_R", "1M", FPS["R1206"], "C4141712", "CRG1206F1M0", 264.16, y, {"1": n1, "2": n2},
          desc="Histéresis del comparador")
    for ref, y in [("R_PD9", 330.2), ("R_PD15", 345.44), ("R_PD17", 360.68)]:
        A(ref, "Trazador_R", "100k", FPS["R0603"], "C25803", "0603WAF1003T5E", 264.16, y,
          {"1": {"R_PD9": "SAFE5", "R_PD15": "OV_OK", "R_PD17": "OCP_OK"}[ref], "2": "GND"},
          desc="Pull-down de la salida del comparador")
    A("C_DEC9", "Trazador_C", "100n", FPS["C0402"], "C1525", "CL05B104KO5NNNC", 264.16, 375.92,
      {"1": "+3V3", "2": "GND"}, desc="Desacople U9")
    A("C_DEC14", "Trazador_C", "100n", FPS["C0402"], "C1525", "CL05B104KO5NNNC", 264.16, 391.16,
      {"1": "+3V3", "2": "GND"}, desc="Desacople U14")
    # logica de enclavamiento
    A("U10", "Trazador_74LVC1G08", "74LVC1G08", FPS["SOT353"], "C52140431", "74LVC1G08GW", 322.58, 25.4,
      {"1": "CMD_Q1", "2": "SAFE5", "3": "GND", "4": "AND1", "5": "+3V3"}, desc="AND CMD_Q1 & SAFE5")
    A("U11", "Trazador_74LVC1G08", "74LVC1G08", FPS["SOT353"], "C52140431", "74LVC1G08GW", 322.58, 55.88,
      {"1": "OV_OK", "2": "OCP_OK", "3": "GND", "4": "AND2", "5": "+3V3"}, desc="AND OV_OK & OCP_OK")
    A("U12", "Trazador_74LVC1G08", "74LVC1G08", FPS["SOT353"], "C52140431", "74LVC1G08GW", 322.58, 86.36,
      {"1": "AND1", "2": "AND2", "3": "GND", "4": "EN_Q1", "5": "+3V3"}, desc="AND final de habilitacion")
    A("Q4", "Trazador_PNP", "MMBT3906", FPS["SOT23"], "C7420354", "MMBT3906", 322.58, 116.84,
      {"1": "Q4_B", "2": "+3V3", "3": "LED3_A"}, desc="Testigo de banco cargado")
    A("R_B4", "Trazador_R", "4k7", FPS["R0402"], "C25900", "0402WGF4701TCE", 322.58, 139.7,
      {"1": "SAFE5", "2": "Q4_B"}, desc="Base del testigo")
    A("R_PU4", "Trazador_R", "10k", FPS["R0402"], "C25744", "0402WGF1002TCE", 322.58, 154.94,
      {"1": "+3V3", "2": "Q4_B"}, desc="Pull-up de la base del testigo")
    A("R_LED3", "Trazador_R", "1k", FPS["R0402"], "C11702", "0402WGF1001TCE", 322.58, 170.18,
      {"1": "LED3_A", "2": "LED3_K"}, desc="Limitador del LED testigo")
    A("D_LED", "Trazador_LED", "ROJO", FPS["LED0603"], "C2286", "KT-0603R", 322.58, 185.42,
      {"1": "LED3_K", "2": "LED3_A"}, desc="LED testigo de banco cargado")
    A("R_PD_CMD1", "Trazador_R", "10k", FPS["R0402"], "C25744", "0402WGF1002TCE", 322.58, 200.66,
      {"1": "CMD_Q1", "2": "GND"}, desc="Pull-down de CMD_Q1")
    A("R_PD_CMD2", "Trazador_R", "10k", FPS["R0402"], "C25744", "0402WGF1002TCE", 322.58, 215.9,
      {"1": "CMD_Q2", "2": "GND"}, desc="Pull-down de CMD_Q2")
    A("NT_HGND", "Trazador_NETTIE", "HGND_I-SHUNT_PWR_N", "NetTie:NetTie-2_SMD_Pad2.0mm", "", "", 322.58, 238.76,
      {"1": "HGND_I", "2": "SHUNT_PWR_N"}, desc="Union de HGND_I al terminal del shunt del lado Q1A")
    # notas
    notes = [
        (400, 30, "ERRATA 3 (D-009): snubber 10R+10nF en Q1A; D22 BAT54WS en serie con R_G_ON1;", 1.8),
        (400, 36, "R_G_OFF 110R (2x220R); pull-down 10k; Ciss(IRFP4568) = 10,47 nF.", 1.8),
        (400, 46, "D-036: shunt 2 mOhm en PANEL+ (hoja 02); Q1A drena SHUNT_PWR_N;", 1.8),
        (400, 52, "la descarga BANCO+ -> RD -> Q2 -> PGND no pasa por el shunt.", 1.8),
        (400, 62, "D-033: GND1_HV es el 0 V aislado (+3V3_ISO); se une a PGND solo en U16.", 1.8),
        (400, 72, "ENCLAVAMIENTO: Vbanco < 5 V (SAFE5) antes de cerrar Q1; con panel invertido", 1.8),
        (400, 78, "y banco cargado un FET ve 199,4 V (riesgo D-009, ensayo de polaridad inversa).", 1.8),
        (400, 92, "U19: AMC1311B del canal Vbanco (AIN3). Salida referida a GND (GND2).", 1.8),
        (400, 104, "D23/D24 MBR30200CT: pin 1/3 anodos a PGND, pin 2 catodo comun a BANCO+;", 1.8),
        (400, 110, "dos mitades en paralelo por empaque: 15 A por mitad, 30 A por empaque.", 1.8),
    ]
    sh.notes = notes
    return sh


# ---------------------------------------------------------------------------
# 08_Supplies
# ---------------------------------------------------------------------------
def gen_supplies():
    sh = Sheet("Trazador V7-A - 08 Alimentacion 12 V y USB", rev="P1B", paper="A3", sheet_uuid="a08c0a08-0000-4000-8000-000000000008")
    sh.add_lib("Trazador_R", lib("Trazador_R"))
    sh.add_lib("Trazador_C", lib("Trazador_C"))
    sh.add_lib("Trazador_L", lib("Trazador_L"))
    sh.add_lib("Trazador_PWR", lib("Trazador_PWR"))
    sh.add_lib("LM5164", extract_symbol(KICAD_SYM, "LM5164"))
    sh.add_lib("AP2112K-3.3", extract_symbol(
        SYS_SYM / "Regulator_Linear.kicad_sym", "AP2204K-1.5", new_name="AP2112K-3.3",
        value="AP2112K-3.3", footprint=FPS["SOT235"],
        datasheet="https://www.diodes.com/assets/Datasheets/AP2112.pdf"))
    sh.add_lib("LM66100DCK", extract_symbol(
        SYS_SYM / "Power_Management.kicad_sym", "LM66100DCK", value="LM66100DCK",
        footprint=FPS["SC706"], datasheet="https://www.ti.com/lit/ds/symlink/lm66100.pdf"))
    A = sh.add
    # buck 12 V (LM5164)
    A("U22", "LM5164", "LM5169", "Package_SON:WSON-8-1EP_4x4mm_P0.8mm_EP2.6x3mm",
      "C43351170", "LM5169FNGUR", 60.96, 30.48,
      {"1": "PGND", "2": "PANEL+", "3": "EN_12V", "4": "RON_12V", "5": "FB_12V",
       "6": "PGOOD_12V", "7": "BST_12V", "8": "SW_12V", "9": "PGND"}, desc="Buck 120 V/0,65 A (pinout LM5164); 12 V")
    A("R39", "Trazador_R", "100k", FPS["R0402"], "C25744", "0402WGF1002TCE", 30.48, 60.96,
      {"1": "RON_12V", "2": "GND"}, desc="RON del buck de 12 V (~294 kHz)")
    A("R40", "Trazador_R", "100k 1%", FPS["R0402"], "C25744", "0402WGF1002TCE", 30.48, 76.2,
      {"1": "+12V_SYS", "2": "FB_12V"}, desc="Divisor FB 12 V (alto)")
    A("R41", "Trazador_R", "11k 1%", FPS["R0402"], "", "", 30.48, 91.44,
      {"1": "FB_12V", "2": "GND"}, desc="Divisor FB 12 V (bajo)")
    A("R42", "Trazador_R", "100k 1%", FPS["R0402"], "C25744", "0402WGF1002TCE", 30.48, 106.68,
      {"1": "+12V_SYS", "2": "FB_AC12"}, desc="Feedforward del buck de 12 V")
    A("C68", "Trazador_C", "1n", FPS["C0402"], "C1523", "0402B102K500NT", 30.48, 121.92,
      {"1": "FB_AC12", "2": "FB_12V"}, desc="Capacitor de feedforward")
    A("R43", "Trazador_R", "1M 1%", FPS["R1206"], "C4141712", "CRG1206F1M0", 30.48, 137.16,
      {"1": "PANEL+", "2": "EN_12V"}, desc="UVLO del buck de 12 V (alto)")
    A("R44", "Trazador_R", "110k 1%", FPS["R0402"], "", "", 30.48, 152.4,
      {"1": "EN_12V", "2": "PGND"}, desc="UVLO del buck de 12 V (bajo, ~15 V)")
    A("C61", "Trazador_C", "4.7uF 100V", FPS["C1210"], "", "", 60.96, 60.96,
      {"1": "PANEL+", "2": "PGND"}, desc="Capacitor de entrada del buck de 12 V")
    A("C62", "Trazador_C", "4.7uF 100V", FPS["C1210"], "", "", 60.96, 76.2,
      {"1": "PANEL+", "2": "PGND"}, desc="Capacitor de entrada del buck de 12 V")
    A("C63", "Trazador_C", "100nF 100V", FPS["C0805"], "", "", 60.96, 91.44,
      {"1": "PANEL+", "2": "PGND"}, desc="Capacitor de entrada del buck de 12 V")
    A("C64", "Trazador_C", "2.2nF", FPS["C0402"], "", "", 60.96, 106.68,
      {"1": "BST_12V", "2": "SW_12V"}, desc="Capacitor de bootstrap")
    A("L3", "Trazador_L", "100uH 1A", "Inductor_SMD:L_6.3x6.3_H3", "", "", 60.96, 121.92,
      {"1": "SW_12V", "2": "+12V_SYS"}, desc="Inductor del buck de 12 V")
    A("C65", "Trazador_C", "10uF 25V", FPS["C1210"], "", "", 60.96, 144.78,
      {"1": "+12V_SYS", "2": "GND"}, desc="Capacitor de salida del buck de 12 V")
    A("C66", "Trazador_C", "10uF 25V", FPS["C1210"], "", "", 60.96, 160.02,
      {"1": "+12V_SYS", "2": "GND"}, desc="Capacitor de salida del buck de 12 V")
    A("C67", "Trazador_C", "100n", FPS["C0402"], "C1525", "CL05B104KO5NNNC", 60.96, 175.26,
      {"1": "+12V_SYS", "2": "GND"}, desc="Capacitor de salida del buck de 12 V")
    A("R45", "Trazador_R", "100k", FPS["R0402"], "C25744", "0402WGF1002TCE", 60.96, 190.5,
      {"1": "+12V_SYS", "2": "PGOOD_12V"}, desc="Pull-up/divisor de PGOOD_12V")
    A("R46", "Trazador_R", "22k", FPS["R0402"], "", "", 60.96, 205.74,
      {"1": "PGOOD_12V", "2": "GND"}, desc="Divisor de PGOOD_12V (3,3 V seguro)")
    A("C_PG12", "Trazador_C", "100n", FPS["C0402"], "C1525", "CL05B104KO5NNNC", 88.9, 205.74,
      {"1": "PGOOD_12V", "2": "GND"}, desc="Filtro de PGOOD_12V")
    A("#FLG12", "Trazador_PWR", "+12V_SYS", "", "", "", 110.49, 30.48, {"1": "+12V_SYS"},
      desc="PWR_FLAG de +12V_SYS")
    # LDO USB 3,3 V
    A("U23", "AP2112K-3.3", "AP2112K-3.3", FPS["SOT235"], "", "AP2112K-3.3", 130.81, 30.48,
      {"1": "VBUS", "2": "GND", "3": "VBUS", "4": "NC", "5": "+3V3_OR"}, desc="LDO de 3,3 V desde USB")
    A("C69", "Trazador_C", "1u", FPS["C0603"], "C15849", "CL10A105KB8NNNC", 130.81, 53.34,
      {"1": "VBUS", "2": "GND"}, desc="Desacople de entrada del LDO USB")
    A("C70", "Trazador_C", "1u", FPS["C0603"], "C15849", "CL10A105KB8NNNC", 130.81, 68.58,
      {"1": "+3V3_OR", "2": "GND"}, desc="Desacople de salida del LDO USB")
    # OR ideal
    A("U24", "LM66100DCK", "LM66100DCK", FPS["SC706"], "", "LM66100DCK", 160.02, 30.48,
      {"1": "+3V3_OR", "2": "GND", "3": "GND", "5": "NC", "6": "+3V3"}, desc="Diodo ideal USB -> +3V3")
    A("C71", "Trazador_C", "1u", FPS["C0603"], "C15849", "CL10A105KB8NNNC", 160.02, 53.34,
      {"1": "+3V3", "2": "GND"}, desc="Desacople de +3V3 en la salida del OR")
    sh.notes = [
        (30, 240, "BUCK 12 V: LM5164 desde PANEL+ (UVLO ~15 V, RON 100k, L 100 uH,", 1.8),
        (30, 246, "FB 100k/11k = 12,1 V, PGOOD_12V con divisor 100k/22k (3,3 V seguro).", 1.8),
        (30, 256, "USB: VBUS -> LDO AP2112K-3.3 -> +3V3_OR -> LM66100 -> +3V3.", 1.8),
        (30, 262, "El OR ideal no realimenta el buck; el 12 V no se genera con USB.", 1.8),
    ]
    return sh


# ---------------------------------------------------------------------------
# 09_TestPoints
# ---------------------------------------------------------------------------
def gen_tps():
    sh = Sheet("Trazador V7-A - 09 Test points y DS18B20", rev="P1B", paper="A4", sheet_uuid="a09c0a09-0000-4000-8000-000000000009")
    sh.add_lib("Trazador_TP", lib("Trazador_TP"))
    sh.add_lib("Trazador_CONN3", lib("Trazador_CONN3"))
    sh.add_lib("Trazador_R", lib("Trazador_R"))
    sh.add_lib("Trazador_C", lib("Trazador_C"))
    tps = [("TP4", "BANCO+"), ("TP5", "SRC_COM"), ("TP6", "GATE_Q1"), ("TP12", "GATE_Q2"),
           ("TP13", "HGND_I"), ("TP14", "GND1_HV"), ("TP15", "I_OUTN"), ("TP16", "V_OUTN"),
           ("TP17", "V2_OUTP"), ("TP18", "V2_OUTN"), ("TP19", "AIN0P"), ("TP20", "AIN1P"),
           ("TP21", "AIN3P"), ("TP22", "+12V_SYS"), ("TP23", "+3V3_ISO_V"), ("TP24", "DS18B20"), ("TP25", "+3V3_ISO_B")]
    for i, (ref, net) in enumerate(tps):
        x = 25.4 + (i % 4) * 44.45
        y = 25.4 + (i // 4) * 33.02
        sh.add(ref, "Trazador_TP", net, "TestPoint:TestPoint_Pad_D1.5mm", "", "", x, y, {"1": net},
               desc=f"Test point {net}")
    sh.add("J_DS18B20", "Trazador_CONN3", "DS18B20", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
           "", "", 203.2, 30.48, {"1": "+3V3", "2": "DS18B20", "3": "GND"}, desc="Conector DS18B20 (1-Wire)")
    sh.add("R_DS18", "Trazador_R", "4.7k", FPS["R0402"], "C25900", "0402WGF4701TCE", 203.2, 50.8,
           {"1": "+3V3", "2": "DS18B20"}, desc="Pull-up 1-Wire del DS18B20")
    sh.add("C72", "Trazador_C", "100n", FPS["C0402"], "C1525", "CL05B104KO5NNNC", 203.2, 71.12,
           {"1": "LDO_OUT", "2": "GND"}, desc="Desacople DCDC_IN del AMC3301; colocar junto a U2 en P2a")
    sh.notes = [(30, 190, "TP1-TP3 y TP7-TP11 ya existen en 05/06. Esta hoja agrega los 16 restantes y el DS18B20.", 1.6)]
    return sh


def gen_input():
    sh = Sheet("Trazador V7-A - 01 Divisor de tension de panel", rev="P1B", paper="A4", sheet_uuid="c4c689ce-d4a2-49cb-a460-10b3802f82f3")
    sh.add_lib("Trazador_R", lib("Trazador_R"))
    sh.add_lib("Trazador_C", lib("Trazador_C"))
    sh.add("R1", "Trazador_R", "1M 0.1% 25ppm", FPS["R2512"], "", "", 40.64, 40.64,
           {"1": "PANEL+", "2": "VDIV_MID"}, desc="Divisor superior 1 MOhm 2512 0,1% (excepcion D-005 C1)")
    sh.add("R2", "Trazador_R", "18.2k 0.1% 25ppm", FPS["R0603"], "", "", 40.64, 60.96,
           {"1": "VDIV_MID", "2": "GND1_HV"}, desc="Divisor inferior 18,2 kOhm 0603 0,1% (excepcion D-005 C1)")
    sh.add("C1", "Trazador_C", "1nF 200V C0G", FPS["C0603"], "C376765", "TCC0603COG102J500CT", 40.64, 81.28,
           {"1": "VDIV_MID", "2": "GND1_HV"}, desc="Filtro del divisor 1 nF C0G 200 V")
    sh.notes = [(30, 110, "Divisor 55,95:1 desde PANEL+ (protegido en 07_Power) a GND1_HV.", 1.8),
                (30, 116, "El tap VDIV_MID alimenta el AMC1311B de 03_Sense_V.", 1.8)]
    return sh


def main():
    import re
    sheets = [("01_Input.kicad_sch", gen_input()),
              ("07_Power.kicad_sch", gen_power()),
              ("08_Supplies.kicad_sch", gen_supplies()),
              ("09_TestPoints.kicad_sch", gen_tps())]
    # normalizacion de designadores: solo prefijo + numero (KiCad/Waiver)
    std = re.compile(r'^#?[A-Z]+[0-9]+$')
    maxnum = {}
    def _scan(ref):
        m = re.match(r'^#?([A-Z]+)([0-9]+)$', ref)
        if m:
            p, k = m.group(1), int(m.group(2))
            maxnum[p] = max(maxnum.get(p, 0), k)
    for _n, sh in sheets:
        for c in sh.comps:
            _scan(c["ref"])
    # las hojas copiadas 02-06 tambien cuentan para no colisionar
    for _f in ("02_Sense_I", "03_Sense_V", "04_ADC", "05_Clock_Power", "06_MCU"):
        _txt = (PU / f"{_f}.kicad_sch").read_text()
        for _r in re.findall(r'\(property "Reference" "([^"]+)"', _txt):
            _scan(_r)
    mapping = {}
    for _n, sh in sheets:
        for c in sh.comps:
            r = c["ref"]
            if std.match(r):
                continue
            p = re.match(r'^#?([A-Z]+)', r).group(1)
            maxnum[p] = maxnum.get(p, 0) + 1
            mapping[r] = f"{p}{maxnum[p]}"
    all_libs = {}
    for name, sh in sheets:
        sh.remap(mapping)
        n, labels = sh.emit(PU / name)
        for k, v in sh.libs.items():
            all_libs[k] = v
        print(f"{name}: {n} componentes, {labels} etiquetas globales")
    print("designadores normalizados:", {k: v for k, v in sorted(mapping.items())})
    # libreria del proyecto (mismos simbolos embebidos, sin prefijo V7A:)
    blocks = []
    for k in sorted(all_libs):
        b = all_libs[k].replace(f'(symbol "V7A:{k}"', f'(symbol "{k}"', 1)
        blocks.append(b)
    lib = ('(kicad_symbol_lib (version 20231120) (generator "V7A_gen")\n'
           + "\n".join(blocks) + "\n)\n")
    (PU / "lib" / "V7A.kicad_sym").write_text(lib)
    # tablas de librerias
    (PU / "sym-lib-table").write_text(
        '(sym_lib_table\n  (version 7)\n'
        '  (lib (name "MED")(type "KiCad")(uri "${KIPRJMOD}/lib/Mod_MED_V7.kicad_sym")(options "")(descr "Simbolos Mod_MED_V7"))\n'
        '  (lib (name "V7A")(type "KiCad")(uri "${KIPRJMOD}/lib/V7A.kicad_sym")(options "")(descr "Simbolos generados P1b"))\n'
        ')\n')
    (PU / "fp-lib-table").write_text(
        '(fp_lib_table\n  (version 7)\n'
        '  (lib (name "MED")(type "KiCad")(uri "${KIPRJMOD}/lib/Mod_MED_V7.pretty")(options "")(descr "Huellas Mod_MED_V7"))\n'
        '  (lib (name "ModP_Local")(type "KiCad")(uri "${KIPRJMOD}/lib/Mod_MED_V7.pretty")(options "")(descr "Huellas locales"))\n'
        ')\n')
    print(f"lib/V7A.kicad_sym: {len(blocks)} simbolos")


if __name__ == "__main__":
    main()
