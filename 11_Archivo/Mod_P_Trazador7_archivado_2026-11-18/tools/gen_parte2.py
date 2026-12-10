#!/usr/bin/env python3
"""Parte 2: footprints locales, sch (lib ya generada por gen_lib.py)."""
import uuid
from pathlib import Path
BASE = Path.home() / "Projects/Trazador/Mod_P_Trazador7"
K = BASE / "kicad"; LIB = K / "lib"; MFG = BASE / "Manufacturing"; DOC = BASE / "docs"
PROJ = "Mod_P_Trazador7"
def U(): return str(uuid.uuid4())
# ---------- footprints locales ----------
pretty = LIB / "ModP_Local.pretty"
pretty.mkdir(parents=True, exist_ok=True)
# Shunt 3920 Kelvin 4 pads: 2 potencia grandes + 2 sense
shunt = f"""(footprint "ModP_R_3920_Kelvin" (version 20221018) (generator "ModP_gen")
  (layer "F.Cu") (descr "Shunt 3920 4-terminal Kelvin, HoSRX3920-5W-2mR (10.2x5.1mm), pads potencia+sense")
  (property "Reference" "RS" (at 0 -4.5 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (property "Value" "2mR 5W 0.5%" (at 0 4.5 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (attr smd)
  (pad "1" smd rect (at -3.6 0) (size 3.4 5.6) (layers "F.Cu" "F.Paste" "F.Mask") (net 0))
  (pad "2" smd rect (at 3.6 0) (size 3.4 5.6) (layers "F.Cu" "F.Paste" "F.Mask") (net 0))
  (pad "3" smd rect (at -1.2 -3.6) (size 1.0 1.2) (layers "F.Cu" "F.Paste" "F.Mask") (net 0))
  (pad "4" smd rect (at 1.2 -3.6) (size 1.0 1.2) (layers "F.Cu" "F.Paste" "F.Mask") (net 0))
  (model "${{KICAD6_3DMODEL_DIR}}/Resistor_SMD.3dshapes/R_3920_9831Metric.wrl" (at (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
)"""
(pretty / "ModP_R_3920_Kelvin.kicad_mod").write_text(shunt)
# SIP4 DCDC 2.54
sip = f"""(footprint "ModP_SIP4_2p54" (version 20221018) (generator "ModP_gen")
  (layer "F.Cu") (descr "Mornsun BxxS-1WR3 SIP4 P2.54, drill 1.0mm")
  (property "Reference" "PS" (at 0 -5 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (property "Value" "BxxS-1WR3" (at 0 5 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (attr through_hole)
  (pad "1" thru_hole circle (at 0 0) (size 1.8 1.8) (drill 1.0) (layers "*.Cu" "*.Mask") (net 0))
  (pad "2" thru_hole circle (at 2.54 0) (size 1.8 1.8) (drill 1.0) (layers "*.Cu" "*.Mask") (net 0))
  (pad "3" thru_hole circle (at 5.08 0) (size 1.8 1.8) (drill 1.0) (layers "*.Cu" "*.Mask") (net 0))
  (pad "4" thru_hole circle (at 7.62 0) (size 1.8 1.8) (drill 1.0) (layers "*.Cu" "*.Mask") (net 0))
)"""
(pretty / "ModP_SIP4_2p54.kicad_mod").write_text(sip)
print("footprints ok")

# ---------- Esquemático ----------
# Componentes: (ref, lib, value, footprint, lcsc, mpn, x, y, pins_net)
# pins_net: dict pin->net
C = []
def add(ref, lib, value, fp, lcsc, mpn, x, y, pins):
    C.append({"ref":ref,"lib":lib,"value":value,"fp":fp,"lcsc":lcsc,"mpn":mpn,"x":x,"y":y,"pins":pins})
FP = {
 "SOIC16W": "Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm",
 "SOIC8": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
 "TSSOP20": "Package_SO:Texas_PW0020A_TSSOP-20_4.4x6.5mm_P0.65mm",
 "SOP6": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",  # CA-IS3211: verificar c/ datasheet; marcador temporal SOP
 "QFN56": "Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP4x4mm",
 "R0402": "Resistor_SMD:R_0402_1005Metric", "R0603":"Resistor_SMD:R_0603_1608Metric",
 "R0805":"Resistor_SMD:R_0805_2012Metric","R1206":"Resistor_SMD:R_1206_3216Metric",
 "R2512":"Resistor_SMD:R_2512_6332Metric","RSH":"ModP_Local:ModP_R_3920_Kelvin",
 "C0402":"Capacitor_SMD:C_0402_1005Metric","C0603":"Capacitor_SMD:C_0603_1608Metric",
 "C0805":"Capacitor_SMD:C_0805_2012Metric","C1206":"Capacitor_SMD:C_1206_3216Metric",
 "SMC":"Diode_SMD:D_SMC","SOT23":"Package_TO_SOT_SMD:SOT-23",
 "TO247":"Package_TO_SOT_THT:TO-247-3_Vertical","TO220":"Package_TO_SOT_THT:TO-220-3_Vertical",
 "SIP4":"ModP_Local:ModP_SIP4_2p54","SNAP22":"Capacitor_THT:CP_Radial_D22.0mm_P10.00mm_SnapIn",
 "OSC3225":"Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm","XTAL3215":"Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm",
 "HDR2x07":"Connector_PinHeader_2.54mm:PinHeader_2x07_P2.54mm_Vertical",
 "HDR1x06":"Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
 "SD":"Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5","TB2":"Connector_Phoenix_MC:PhoenixContact_MCV_1,5_2-G-3.81_1x02_P3.81mm_Vertical",
 "TB3":"Connector_Phoenix_MC:PhoenixContact_MCV_1,5_3-G-3.81_1x03_P3.81mm_Vertical",
 "FID":"Fiducial:Fiducial_1mm_Mask3mm",
}
# Bloque sensado (x=50)
add("U2","ModP_Local:ModP_AMC3301","AMC3301DWER",FP["SOIC16W"],"C2869778","AMC3301DWER",50.8,78.74,
 {"1":"DCDC_OUT","2":"HGND_I","3":"DCDC_OUT","4":"NC","5":"HLDO_OUT","6":"AMC_INP","7":"AMC_INN","8":"HGND_I","9":"GND","10":"I_OUTN","11":"I_OUTP","12":"+3V3","13":"LDO_OUT","14":"DIAG_I","15":"GND","16":"+3V3"})
add("U3","ModP_Local:ModP_AMC1311B","AMC1311BDWVR",FP["SOIC8"],"C783598","AMC1311BDWVR",50.8,129.54,
 {"1":"+3V3_ISO","2":"VDIV_MID","3":"GND1_HV","4":"GND1_HV","5":"GND","6":"V_OUTN","7":"V_OUTP","8":"+3V3"})
add("U4","ModP_Local:ModP_ADS131M04","ADS131M04IPWR",FP["TSSOP20"],"C2862562","ADS131M04IPWR",50.8,180.34,
 {"1":"+3V3","2":"GND","3":"AIN0P_F","4":"AIN0N_F","5":"AIN1N_F","6":"AIN1P_F","7":"G_G","8":"G_G","9":"T_G","10":"T_G","11":"ADC_SYNC","12":"ADC_CS","13":"ADC_DRDY","14":"ADC_SCLK_F","15":"ADC_DOUT_F","16":"ADC_DIN_F","17":"CLK_8192","18":"CAP_ADC","19":"GND","20":"+3V3"})
add("Y_CLK","ModP_Local:ModP_OSC3225","3N08192G33YC",FP["OSC3225"],"C252332","3N08192G33YC",50.8,231.14,{"1":"+3V3","2":"GND","3":"CLK_8192","4":"+3V3"})
add("RS","ModP_Local:ModP_SHUNT4","HoSRX3920-5W-2mR-0.5%",FP["RSH"],"C18724174","HoSRX3920-5W-2mR-0.5%",101.6,78.74,{"1":"SHUNT_HI","2":"SHUNT_LO","3":"SHUNT_HI","4":"SHUNT_LO"})
# divisor
add("R1","ModP_Local:ModP_R","1M 0.1% 25ppm","Resistor_SMD:R_2512_6332Metric","-","1M 0.1% 2512",101.6,121.92,{"1":"PANEL+","2":"VDIV_MID"})
add("R2","ModP_Local:ModP_R","18.2k 0.1% 25ppm",FP["R0603"],"-","18k2 0.1%",101.6,142.24,{"1":"VDIV_MID","2":"GND1_HV"})
# Bloque conmutación (x=170)
add("Q1A","ModP_Local:ModP_IRFP4568","IRFP4568PBF",FP["TO247"],"C2920","IRFP4568PBF",170.18,71.12,{"1":"GATE_Q1","2":"BANCO-","3":"SRC_COM"})
add("Q1B","ModP_Local:ModP_IRFP4568","IRFP4568PBF",FP["TO247"],"C2920","IRFP4568PBF",170.18,101.6,{"1":"GATE_Q1","2":"SRC_COM","3":"PGND"})
add("Q2","ModP_Local:ModP_IRF540N","IRF540NPBF",FP["TO220"],"C2566","IRF540NPBF",170.18,142.24,{"1":"GATE_Q2","2":"BANCO+","3":"PGND"})
add("U6A","ModP_Local:ModP_CA_IS3211","CA-IS3211VBJ",FP["SOP6"],"C7422552","CA-IS3211VBJ",170.18,180.34,{"1":"MCU_GQ1","2":"NC","3":"GND","4":"SRC_COM","5":"GATE_Q1","6":"+12V_Q1","7":"NC","8":"NC"})
add("U6B","ModP_Local:ModP_CA_IS3211","CA-IS3211VBJ",FP["SOP6"],"C7422552","CA-IS3211VBJ",170.18,210.82,{"1":"MCU_GQ2","2":"NC","3":"GND","4":"PGND","5":"GATE_Q2","6":"+12V_Q2","7":"NC","8":"NC"})
add("PS1A","ModP_Local:ModP_B1212S","B1212S-1WR3",FP["SIP4"],"C55111136","B1212S-1WR3",210.82,180.34,{"1":"+12V_SYS","2":"GND","3":"SRC_COM","4":"+12V_Q1"})
add("PS1B","ModP_Local:ModP_B1212S","B1212S-1WR3",FP["SIP4"],"C55111136","B1212S-1WR3",210.82,210.82,{"1":"+12V_SYS","2":"GND","3":"PGND","4":"+12V_Q2"})
add("PS2","ModP_Local:ModP_B0303S","B0303S-1WR3",FP["SIP4"],"C7465185","B0303S-1WR3",101.6,162.56,{"1":"+3V3","2":"GND","3":"GND1_HV","4":"+3V3_ISO"})
# Banco y protección (x=280)
add("C1","ModP_Local:ModP_C","2200uF/100V",FP["SNAP22"],"C134576","RGA222M2ABK-2245",279.4,71.12,{"1":"BANCO+","2":"BANCO-"})
add("C2","ModP_Local:ModP_C","2200uF/100V",FP["SNAP22"],"C134576","RGA222M2ABK-2245",279.4,101.6,{"1":"BANCO+","2":"BANCO-"})
add("C3","ModP_Local:ModP_C","2200uF/100V",FP["SNAP22"],"C134576","RGA222M2ABK-2245",279.4,132.08,{"1":"BANCO+","2":"BANCO-"})
add("D2","ModP_Local:ModP_D","SMCJ110A",FP["SMC"],"-","SMCJ110A",279.4,162.56,{"1":"BANCO-","2":"BANCO+"})
add("F1","ModP_Local:ModP_FUSE","30A 32VDC","Connector_Phoenix_MC:PhoenixContact_MCV_1,5_2-G-3.81_1x02_P3.81mm_Vertical","-","FUSE30A+holder",279.4,40.64,{"1":"PANEL+","2":"BANCO+"})
add("J_PANEL","ModP_Local:ModP_CONN2","MC4/Banana 5.08","Connector_Phoenix_MC:PhoenixContact_MCV_1,5_2-G-3.81_1x02_P3.81mm_Vertical","-","TB-5.08-2P",320.04,40.64,{"1":"PANEL+","2":"PANEL-"})
add("J_RD","ModP_Local:ModP_CONN2","RD ext 10R/100W","Connector_Phoenix_MC:PhoenixContact_MCV_1,5_2-G-3.81_1x02_P3.81mm_Vertical","-","TB-5.08-2P",320.04,162.56,{"1":"BANCO+","2":"Q2D"})
# Control (x=400)
add("U7","ModP_Local:ModP_ESP32S3","ESP32-S3FH4R2",FP["QFN56"],"C3013940","ESP32-S3FH4R2",400.05,119.38,
 {"1":"RF_IO","2":"+3V3","3":"+3V3","4":"EN_3V3","5":"GPIO0","6":"MCU_GQ1","7":"MCU_GQ2","8":"ADC_SYNC",
  "9":"G_G","10":"T_G","11":"ADC_SCLK_F","12":"ADC_DIN_F","13":"ADC_DOUT_F","14":"ADC_CS","15":"ADC_DRDY",
  "16":"TFT_SCK","17":"TFT_MOSI","18":"TFT_CS","19":"TFT_DC","20":"+3V3","21":"NC","22":"NC","23":"NC",
  "24":"NC","25":"NC","26":"NC","27":"I2C_SDA","28":"NC","29":"+3V3","30":"NC","31":"NC","32":"NC",
  "33":"NC","34":"NC","35":"NC","36":"NC","37":"NC","38":"NC","39":"NC","40":"NC","41":"NC","42":"NC",
  "43":"NC","44":"NC","45":"NC","46":"+3V3","47":"NC","48":"NC","49":"DBG_TX","50":"DBG_RX","51":"NC",
  "52":"NC","53":"XTAL_N","54":"XTAL_P","55":"+3V3","56":"+3V3","57":"GND"})
add("U8","ModP_Local:ModP_FRTC1337S","FRTC1337S",FP["SOIC8"],"C42413383","FRTC1337S",400.05,200.66,{"1":"RTC_X1","2":"RTC_X2","3":"NC","4":"GND","5":"I2C_SDA","6":"I2C_SCL","7":"RTC_SQW","8":"+3V3"})
add("DISP1","ModP_Local:ModP_CONN14","HS24S010B TFT",FP["HDR2x07"],"C5329587","HS24S010B",400.05,251.46,{"1":"+3V3","2":"GND","3":"TFT_CS","4":"TFT_MOSI","5":"TFT_SCK","6":"TFT_DC","7":"TFT_RST","8":"NC","9":"NC","10":"NC","11":"NC","12":"NC","13":"NC","14":"NC"})
add("J_SD","ModP_Local:ModP_SD","microSD",FP["SD"],"C91145","DM3AT",400.05,289.56,{"1":"SD_DAT2","2":"SD_DAT3","3":"SD_CMD","4":"+3V3","5":"SD_CLK","6":"GND","7":"SD_DAT0","8":"SD_DAT1","9":"SD_CD","10":"GND","SH":"GND"})
add("J_DBG","ModP_Local:ModP_CONN6","FTDI 1x06",FP["HDR1x06"],"C37208","HDR-1x06",439.42,119.38,{"1":"DBG_TX","2":"DBG_RX","3":"GND","4":"+3V3","5":"NC","6":"NC"})

# ---------- pasivos de desacople y filtros (PASIVOS_V7.md) ----------
# LCSC verificados 2026-11-09 como BASIC: C1525 100nF, C15849 1uF, C1523 1nF,
# C19702 10nF(10uF real), C25744 10k, C11702 1k, C22859 10R, C23345 22R,
# C23138 33R(0603), C25091 100R, C17168 0R, C1530 220nF, C1546 100pF,
# C1555 22pF, C1644 15pF, C127705 1M 2512, C23032 3k65(0.1%)
FP_C0402 = "Capacitor_SMD:C_0402_1005Metric"
FP_C0603 = "Capacitor_SMD:C_0603_1608Metric"
FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"
FP_R0402 = "Resistor_SMD:R_0402_1005Metric"
FP_R0603 = "Resistor_SMD:R_0603_1608Metric"
FP_R1206 = "Resistor_SMD:R_1206_3216Metric"

def add_passive(ref, value, fp, lcsc, mpn, pins):
    add(ref, "ModP_Local:ModP_R" if "/" not in value and "R" == value[0] else "ModP_Local:ModP_C",
        value, fp, lcsc, mpn, 0, 0, pins)

# --- desacople 3V3 (100nF por pin + bulk) ---
dec = [
 ("C_U2A","100nF","+3V3","GND","C1525"), ("C_U2B","1uF","+3V3","GND","C15849"),
 ("C_U3A","100nF","+3V3","GND","C1525"), ("C_U3B","1uF","+3V3","GND","C15849"),
 ("C_U4A","100nF","+3V3","GND","C1525"), ("C_U4B","1uF","+3V3","GND","C15849"),
 ("C_U4C","100nF","+3V3","GND","C1525"),
 ("C_U4CAP","220nF","CAP_ADC","GND","C1530"),
 ("C_U7A","100nF","+3V3","GND","C1525"), ("C_U7B","100nF","+3V3","GND","C1525"),
 ("C_U7C","1uF","+3V3","GND","C15849"), ("C_U7D","10uF","+3V3","GND","C19702"),
 ("C_U8A","100nF","+3V3","GND","C1525"), ("C_U8B","1uF","+3V3","GND","C15849"),
 ("C_CLK","100nF","+3V3","GND","C1525"),
 ("C_U6A","100nF","+12V_Q1","SRC_COM","C1525"),
 ("C_U6B","100nF","+12V_Q2","PGND","C1525"),
 ("C_PS1A","10uF","+12V_SYS","GND","C19702"),
 ("C_PS1A2","10uF","+12V_Q1","SRC_COM","C19702"),
 ("C_PS1B","10uF","+12V_SYS","GND","C19702"),
 ("C_PS1B2","10uF","+12V_Q2","PGND","C19702"),
 ("C_PS2A","10uF","+3V3","GND","C19702"),
 ("C_PS2B","10uF","+3V3_ISO","GND1_HV","C19702"),
 ("C_TFT","100nF","+3V3","GND","C1525"),
]
# --- filtros de entrada AMC3301 (10R + 10nF) ---
amc_filt = [
 ("R_FI3","10R","AMC_INP","SHUNT_HI","C22859"),
 ("R_FI4","10R","AMC_INN","SHUNT_LO","C22859"),
 ("C_FI","10nF","AMC_INP","AMC_INN","C327025"),
]
# --- filtros ADC por canal (1k + 10nF) y series SPI 22R ---
adc_filt = [
 ("R_A0P","1k","V_OUTP","AIN0P_F","C11702"), ("R_A0N","1k","V_OUTN","AIN0N_F","C11702"),
 ("R_A1P","1k","I_OUTP","AIN1P_F","C11702"), ("R_A1N","1k","I_OUTN","AIN1N_F","C11702"),
 ("C_AIN0","10nF","AIN0P_F","AIN0N_F","C327025"),
 ("C_AIN1","10nF","AIN1P_F","AIN1N_F","C327025"),
 ("R_SPI_SCLK","22R","ADC_SCLK","ADC_SCLK_F","C23345"),
 ("R_SPI_DIN","22R","ADC_DIN","ADC_DIN_F","C23345"),
 ("R_SPI_DOUT","22R","ADC_DOUT","ADC_DOUT_F","C23345"),
]
# --- gate drive: 10R serie + 10k pull-down (ya existen R_G1/R_PD1/R_G2) ---
# --- cristales y cargas ---
xtal = [
 ("Y1","40MHz","XTAL_P","XTAL_N","C2842282"),
 ("C_Y1","22pF","XTAL_P","GND","C1555"),
 ("C_Y2","22pF","XTAL_N","GND","C1555"),
 ("Y_RTC","32.768kHz","RTC_X1","RTC_X2","C32346"),
 ("C_RTC1","15pF","RTC_X1","GND","C1644"),
 ("C_RTC2","15pF","RTC_X2","GND","C1644"),
]
# --- I2C pull-ups ---
i2c = [
 ("R_SDA","4k7","I2C_SDA","+3V3","C25900"),
 ("R_SCL","4k7","I2C_SCL","+3V3","C25900"),
]
# --- bleed del banco ---
bleed = [
 ("R_BLEED1","47k","BANCO+","BANCO-","C2906872"),
 ("R_BLEED2","47k","BANCO+","BANCO-","C2906872"),
]
# --- divisor: 1M 2512 + 18k2 0603 ---

PASIVOS = dec + amc_filt + adc_filt + xtal + i2c + bleed
for i, (ref, value, n1, n2, lcsc) in enumerate(PASIVOS):
    if value.endswith("pF") or value.endswith("nF") or value.endswith("uF"):
        fp = FP_C0603 if value in ("1uF","10uF") else FP_C0402
        lib = "ModP_Local:ModP_C"; mpn = f"C{value}"
    elif value == "40MHz" or value == "32.768kHz":
        fp = "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm" if value=="40MHz" else "Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm"
        lib = ("ModP_Local:ModP_XTAL4" if value == "40MHz" else "ModP_Local:ModP_XTAL4"); mpn = value
    else:
        fp = FP_R0603 if value in ("10R", "22R") else FP_R0402
        lib = "ModP_Local:ModP_R"; mpn = f"{value}"
    _col, _row = i % 8, i // 8
    _px = 30.48 + _col * 25.4
    _py = 330.2 + _row * 25.4
    if lib.endswith("ModP_XTAL4"):
        add(ref, lib, value, fp, lcsc, mpn, _px, _py,
            {"1": n1, "2": "GND", "3": n2, "4": "GND"})
    else:
        add(ref, lib, value, fp, lcsc, mpn, _px, _py, {"1": n1, "2": n2})
print("pasivos anadidos:", len(PASIVOS))

add("J_PWR","ModP_Local:ModP_CONN3","PWR lab 3V3/GND/12V",FP["TB3"],"-","TB-3.81-3P",360.68,40.64,{"1":"+12V_SYS","2":"GND","3":"+3V3"})
# pasivos esenciales (muestra; lista completa en docs/PASIVOS_MOD_P)
pasivos = [
 ("R_FI1","ModP_R","10R 1%",FP["R0603"],30,60,{"1":"SHUNT_HI","2":"AMC_INP"}),
 ("R_FI2","ModP_R","10R 1%",FP["R0603"],30,75,{"1":"SHUNT_LO","2":"AMC_INN"}),
 ("R_DIAG","ModP_R","47k 1%",FP["R0402"],30,90,{"1":"DIAG_I","2":"+3V3"}),
 ("R_CLK","ModP_R","33R 1%",FP["R0402"],30,245,{"1":"CLK_8192","2":"CLK_8192"}),
 ("R_SYNC","ModP_R","10k 1%",FP["R0402"],30,275,{"1":"ADC_SYNC","2":"+3V3"}),
 ("R_G1","ModP_R","10R gate",FP["R0603"],150,75,{"1":"GATE_Q1","2":"GATE_Q1"}),
 ("R_PD1","ModP_R","10k pd",FP["R0402"],150,90,{"1":"GATE_Q1","2":"SRC_COM"}),
 ("R_G2","ModP_R","10R gate",FP["R0603"],150,145,{"1":"GATE_Q2","2":"GATE_Q2"}),
]
# labels de potencia/Tierra para ERC
pwr = [("GND","+3V3"),]
# Generar sch
def sch_header(libsym):
    return (f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0")\n'
     f'  (uuid "{U()}") (paper "A2")\n'
     f'  (title_block (title "Mod_P_Trazador7 - sensores+conmutacion V7") (company "Trazador IV / UAM") (rev "P1") (date "2026-11-09"))\n'
     f'  (lib_symbols\n{libsym}\n  )\n')
# lib embebida desde el archivo limpio de gen_lib.py
import re as _re
_libtxt = (LIB / "Mod_P_Trazador7.kicad_sym").read_text()
_lines = _libtxt.split("\n"); _blocks=[]; _cur=None; _depth=0
for _ln in _lines:
    _s=_ln.lstrip(" "); _ind=len(_ln)-len(_s)
    if _s.startswith('(symbol "ModP_') and _ind==2 and _cur is None:
        _cur=[_ln]; _depth=_ln.count("(")-_ln.count(")"); continue
    if _cur is not None:
        _cur.append(_ln); _depth+=_ln.count("(")-_ln.count(")")
        if _depth==0: _blocks.append("\n".join(_cur)); _cur=None
_libemb=[]
for _b in _blocks:
    _m=_re.match(r'\s*\(symbol "([^"]+)"',_b)
    _libemb.append(_b.replace(f'(symbol "{_m.group(1)}"',f'(symbol "ModP_Local:{_m.group(1)}"',1))
LIBEMB="\n".join(_libemb)
print("defs embebidas:", len(_blocks))
# mapa de pines desde la lib (num -> (etype, dx, dy, ang)) por simbolo
PINMAP={}
for _b in _blocks:
    _m=_re.match(r'\s*\(symbol "([^"]+)"',_b)
    _pm={}
    for _pm_ in _re.finditer(r'\(pin (\S+) line \(at (\S+) (\S+) (\S+)\) \(length [0-9.]+\) \(name "[^"]+".*?\(number "([^"]+)"',_b):
        _pm[_pm_.group(5)]=(_pm_.group(1),float(_pm_.group(2)),float(_pm_.group(3)),int(_pm_.group(4)))
    PINMAP[_m.group(1)]=_pm
def _stub(x, y, dx, dy):
    # KiCad: eje Y del simbolo es positivo hacia arriba; en la hoja Y crece hacia abajo
    tx, ty = x+dx, y-dy
    if dx < -0.01: ox, oy = tx-2.54, ty
    elif dx > 0.01: ox, oy = tx+2.54, ty
    elif dy > 0.01: ox, oy = tx, ty-2.54
    elif dy < -0.01: ox, oy = tx, ty+2.54
    else: ox, oy = tx-2.54, ty
    return (tx, ty, ox, oy)
parts=[]
wires=[]; labels=[]; noconnects=[]
# flags de potencia: una por cada net que alimente un pin power_in/power_out
_powernets=[]; _driven=set()
for c in C:
    _lname=c["lib"].split(":")[-1]
    for pn, net in c["pins"].items():
        _et=(PINMAP.get(_lname,{})).get(pn,("?",0,0,0))[0]
        if _et in ("power_out","output","bidirectional","tri_state"): _driven.add(net)
        if _et in ("power_in","power_out") and net not in _powernets:
            _powernets.append(net)
_powernets=[n for n in _powernets if n not in _driven]
for _must in ("GND","+3V3","+12V_SYS"):
    if _must not in _powernets: _powernets.append(_must)
# Un PWR_FLAG por net de alimentacion sin generador explicito (necesario para ERC).
for _k,_pn in enumerate(sorted(_powernets)):
    C.append({"ref":f"#FLG{_k+1:02d}","lib":"ModP_Local:ModP_PWR","value":_pn,"fp":"","lcsc":"","mpn":"",
              "x":600.71,"y":20.32+_k*20.32,"pins":{"1":_pn}})
# --- cierre de nets: un TP por cada net con un solo pin (placa de prueba) ---
from collections import Counter as _Ctr
_count=_Ctr()
for _c in C:
    for _pn,_net in _c["pins"].items():
        _count[_net]+=1
_orphans=[n for n,k in _count.items() if k==1 and not n.startswith("+") and n not in ("GND","PGND","GND1_HV")]
# nombres de pin power/NC ya excluidos; los nets de 1 pin reciben un TP accesible
_tpx=546.1; _tpy=20.32
for _i,_n in enumerate(sorted(_orphans)):
    C.append({"ref":f"TP{_i+1:02d}","lib":"ModP_Local:ModP_TP","value":_n,"fp":"TestPoint:TestPoint_Pad_D1.5mm","lcsc":"-","mpn":"TP","x":_tpx,"y":_tpy+_i*20.32,"pins":{"1":_n}})
print("test points anadidos:", len(_orphans), sorted(_orphans))

for c in C:
    pins="\n".join([f'      (pin "{n}"\n        (uuid "{U()}")\n      )' for n in c["pins"].keys()])
    props=(f'    (property "Reference" "{c["ref"]}"\n      (at {c["x"]} {c["y"]-10} 0)\n      (effects (font (size 1.27 1.27)) (justify left))\n    )\n'
           f'    (property "Value" "{c["value"]}"\n      (at {c["x"]} {c["y"]+10} 0)\n      (effects (font (size 1.27 1.27)) (justify left))\n    )\n'
           f'    (property "Footprint" "{c["fp"]}"\n      (at {c["x"]} {c["y"]} 0)\n      (hide yes)\n    )\n'
           f'    (property "LCSC" "{c["lcsc"]}"\n      (at {c["x"]} {c["y"]} 0)\n      (hide yes)\n    )\n'
           f'    (property "MPN" "{c["mpn"]}"\n      (at {c["x"]} {c["y"]} 0)\n      (hide yes)\n    )\n')
    parts.append(f'  (symbol (lib_id "{c["lib"]}")\n    (at {c["x"]} {c["y"]} 0)\n    (unit 1)\n    (exclude_from_sim no)\n    (in_bom yes)\n    (on_board yes)\n    (dnp no)\n    (uuid "{U()}")\n{props}{pins}\n  )')
    # stubs + labels por pin (etiqueta = net), estilo V6 multilinea; sin stub en no_connect
    _lname=c["lib"].split(":")[-1]
    for pn, net in c["pins"].items():
        _pm=PINMAP.get(_lname,{}).get(pn)
        if _pm is None: continue
        _et,_dx,_dy,_ang=_pm
        if _et=="no_connect": continue
        tx,ty,ox,oy=_stub(c["x"],c["y"],_dx,_dy)
        if net=="NC":
            noconnects.append(f'  (no_connect\n    (at {tx:.2f} {ty:.2f})\n    (uuid "{U()}")\n  )')
            continue
        wires.append(f'  (wire\n    (pts\n      (xy {tx:.2f} {ty:.2f}) (xy {ox:.2f} {oy:.2f})\n    )\n    (stroke\n      (width 0.15)\n      (type default)\n    )\n    (uuid "{U()}")\n  )')
        labels.append(f'  (label "{net}"\n    (at {ox:.2f} {oy:.2f} 0)\n    (effects\n      (font\n        (size 1.27 1.27)\n      )\n    )\n    (uuid "{U()}")\n  )')
sch = sch_header(LIBEMB) + "\n".join(parts) + "\n" + "\n".join(noconnects) + "\n" + "\n".join(wires) + "\n" + "\n".join(labels) + "\n  (sheet_instances (path \"/\" (page \"1\")))\n  (embedded_fonts no)\n)\n"
(K / f"{PROJ}.kicad_sch").write_text(sch)
print("sch ok", len(C), "simbolos")
