#!/usr/bin/env python3
"""Regenera lib limpia + re-embebe en sch."""
from pathlib import Path
import re, sys
BASE = Path.home() / "Projects/Trazador/Mod_P_Trazador7"
K = BASE / "kicad"; LIB = K / "lib"

def pin(num, name, etype, x, y, a, length=2.54):
    return (f'    (pin {etype} line (at {x:.2f} {y:.2f} {a}) (length {length}) '
            f'(name "{name}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))')

def _fixa(pin):
    (num,nm,et,x,y,a)=pin
    if a==0: a=180
    elif a==180: a=0
    return (num,nm,et,x,y,a)
def sym(name, ref, pins, ref_at=(0,0), val_at=(0,0)):
    xs=[p[3] for p in pins]; ys=[p[4] for p in pins]
    x0,x1=min(xs)-5.08,max(xs)+5.08; y0,y1=min(ys)-5.08,max(ys)+5.08
    L=[f'  (symbol "{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)',
       f'    (property "Reference" "{ref}" (at 0 0 0) (effects (font (size 1.27 1.27))))',
       f'    (property "Value" "{name}" (at 0 0 0) (effects (font (size 1.27 1.27))))',
       f'    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27))))',
       f'    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27))))',
       f'    (symbol "{name}_0_0"',
       f'      (rectangle (start {x0:.2f} {y0:.2f}) (end {x1:.2f} {y1:.2f}) (stroke (width 0.254)) (fill (type background)))']
    for (num,nm,et,x,y,a) in [_fixa(p) for p in pins]: L.append(pin(num,nm,et,x,y,a))
    L+=['    )','  )']
    return "\n".join(L)

def gen(name, ref, pinlist):
    L=[f'  (symbol "{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)',
       f'    (property "Reference" "{ref}" (at 0 7.62 0) (effects (font (size 1.27 1.27))))',
       f'    (property "Value" "{name}" (at 0 -7.62 0) (effects (font (size 1.27 1.27))))',
       f'    (property "Footprint" "" (at 0 0 0) (hide yes))',
       f'    (property "Datasheet" "" (at 0 0 0) (hide yes))',
       f'    (symbol "{name}_0_0"']
    xs=[p[3] for p in pinlist]; ys=[p[4] for p in pinlist]
    L.append(f'      (rectangle (start {min(xs)-5.08:.2f} {min(ys)-5.08:.2f}) (end {max(xs)+5.08:.2f} {max(ys)+5.08:.2f}) (stroke (width 0.254)) (fill (type background)))')
    for (num,nm,et,x,y,a) in [_fixa(p) for p in pinlist]: L.append(pin(num,nm,et,x,y,a))
    L+=['    )','  )']
    return "\n".join(L)

P = lambda n,x,y,a,et="passive": (n,n,et,x,y,a)
blocks=[]
blocks.append(sym("ModP_AMC3301","U",[("1","DCDC_OUT","power_out",-12.7,7.62,0),("2","DCDC_HGND","power_in",-12.7,5.08,0),("3","HLDO_IN","power_in",-12.7,2.54,0),("4","NC","no_connect",-12.7,0,0),("5","HLDO_OUT","power_out",-12.7,-2.54,0),("6","INP","input",-12.7,-5.08,0),("7","INN","input",-12.7,-7.62,0),("8","HGND","power_in",12.7,-7.62,180),("9","GND","power_in",12.7,-5.08,180),("10","OUTN","output",12.7,-2.54,180),("11","OUTP","output",12.7,0,180),("12","VDD","power_in",12.7,2.54,180),("13","LDO_OUT","power_out",12.7,5.08,180),("14","DIAG","output",12.7,7.62,180),("15","DCDC_GND","power_in",0,12.7,270),("16","DCDC_IN","input",0,-12.7,90)]))
blocks.append(sym("ModP_AMC1311B","U",[("1","VDD1","power_in",-10.16,5.08,0),("2","VIN","input",-10.16,0,0),("3","SHTDN","input",-10.16,-5.08,0),("4","GND1","power_in",-10.16,-7.62,0),("5","GND2","power_in",10.16,-5.08,180),("6","VOUTN","output",10.16,0,180),("7","VOUTP","output",10.16,2.54,180),("8","VDD2","power_in",10.16,5.08,180)]))
blocks.append(sym("ModP_ADS131M04","U",[("1","AVDD","power_in",-12.7,10.16,0),("2","AGND","power_in",-12.7,7.62,0),("3","AIN0P","passive",-12.7,5.08,0),("4","AIN0N","passive",-12.7,2.54,0),("5","AIN1N","passive",-12.7,0,0),("6","AIN1P","passive",-12.7,-2.54,0),("7","AIN2P","passive",-12.7,-5.08,0),("8","AIN2N","passive",-12.7,-7.62,0),("9","AIN3N","passive",-12.7,-10.16,0),("10","AIN3P","passive",-12.7,-12.7,0),("11","SYNC_RST","input",12.7,-12.7,180),("12","CS","input",12.7,-10.16,180),("13","DRDY","output",12.7,-7.62,180),("14","SCLK","input",12.7,-5.08,180),("15","DOUT","output",12.7,-2.54,180),("16","DIN","input",12.7,0,180),("17","CLKIN","input",12.7,2.54,180),("18","CAP","input",12.7,5.08,180),("19","DGND","power_in",12.7,7.62,180),("20","DVDD","power_in",12.7,10.16,180)]))
blocks.append(sym("ModP_CA_IS3211","U",[("1","ANODE","input",-7.62,2.54,0),("2","NC1","no_connect",-7.62,0,0),("3","CATHODE","input",-7.62,-2.54,0),("4","VEE","power_in",7.62,-2.54,180),("5","VOUT","output",7.62,0,180),("6","VCC","power_in",7.62,2.54,180),("7","NC2","no_connect",7.62,5.08,180),("8","NC3","no_connect",-7.62,5.08,0)]))
blocks.append(sym("ModP_B1212S","PS",[("1","VIN","power_in",-7.62,2.54,0),("2","GND","power_in",-7.62,-2.54,0),("3","0V","power_out",7.62,-2.54,180),("4","+VO","power_out",7.62,2.54,180)]))
blocks.append(sym("ModP_B0303S","PS",[("1","VIN","power_in",-7.62,2.54,0),("2","GND","power_in",-7.62,-2.54,0),("3","0V","power_out",7.62,-2.54,180),("4","+VO","power_out",7.62,2.54,180)]))
blocks.append(sym("ModP_IRFP4568","Q",[("1","G","input",-7.62,0,0),("2","D","passive",0,7.62,270),("3","S","passive",0,-7.62,90)]))
blocks.append(sym("ModP_IRF540N","Q",[("1","G","input",-7.62,0,0),("2","D","passive",0,7.62,270),("3","S","passive",0,-7.62,90)]))
blocks.append(sym("ModP_ESP32S3","U",[
 ("1","LNA_IN","output",-17.78,25.4,0),("2","VDD3P3","power_in",-17.78,22.86,0),
 ("3","VDD3P3","power_in",-17.78,20.32,0),("4","CHIP_PU","input",-17.78,17.78,0),
 ("5","GPIO0","bidirectional",-17.78,15.24,0),("6","GPIO1","bidirectional",-17.78,12.7,0),
 ("7","GPIO2","bidirectional",-17.78,10.16,0),("8","GPIO3","bidirectional",-17.78,7.62,0),
 ("9","GPIO4","bidirectional",-17.78,5.08,0),("10","GPIO5","bidirectional",-17.78,2.54,0),
 ("11","GPIO6","bidirectional",-17.78,0,0),("12","GPIO7","bidirectional",-17.78,-2.54,0),
 ("13","GPIO8","bidirectional",-17.78,-5.08,0),("14","GPIO9","bidirectional",-17.78,-7.62,0),
 ("15","GPIO10","bidirectional",-17.78,-10.16,0),("16","GPIO11","bidirectional",-17.78,-12.7,0),
 ("17","GPIO12","bidirectional",-17.78,-15.24,0),("18","GPIO13","bidirectional",-17.78,-17.78,0),
 ("19","GPIO14","bidirectional",-17.78,-20.32,0),("20","VDD3P3_RTC","power_in",-17.78,-22.86,0),
 ("21","XTAL_32K_P","input",-17.78,-25.4,0),("22","XTAL_32K_N","input",-17.78,-27.94,0),
 ("23","GPIO17","bidirectional",-17.78,-30.48,0),("24","GPIO18","bidirectional",-17.78,-33.02,0),
 ("25","GPIO19","bidirectional",-17.78,-35.56,0),("26","GPIO20","bidirectional",-17.78,-38.1,0),
 ("27","GPIO21","bidirectional",-17.78,-40.64,0),("28","SPICS1","bidirectional",-17.78,-43.18,0),
 ("29","VDD_SPI","power_in",17.78,25.4,180),("30","SPIHD","bidirectional",17.78,22.86,180),
 ("31","SPIWP","bidirectional",17.78,20.32,180),("32","SPICS0","bidirectional",17.78,17.78,180),
 ("33","SPICLK","bidirectional",17.78,15.24,180),("34","SPIQ","bidirectional",17.78,12.7,180),
 ("35","SPID","bidirectional",17.78,10.16,180),("36","SPICLK_N","bidirectional",17.78,7.62,180),
 ("37","SPICLK_P","bidirectional",17.78,5.08,180),("38","GPIO33","bidirectional",17.78,2.54,180),
 ("39","GPIO34","bidirectional",17.78,0,180),("40","GPIO35","bidirectional",17.78,-2.54,180),
 ("41","GPIO36","bidirectional",17.78,-5.08,180),("42","GPIO37","bidirectional",17.78,-7.62,180),
 ("43","GPIO38","bidirectional",17.78,-10.16,180),("44","MTCK","bidirectional",17.78,-12.7,180),
 ("45","MTDO","bidirectional",17.78,-15.24,180),("46","VDD3P3_CPU","power_in",17.78,-17.78,180),
 ("47","MTDI","bidirectional",17.78,-20.32,180),("48","MTMS","bidirectional",17.78,-22.86,180),
 ("49","U0TXD","output",17.78,-25.4,180),("50","U0RXD","input",17.78,-27.94,180),
 ("51","GPIO45","bidirectional",17.78,-30.48,180),("52","GPIO46","bidirectional",17.78,-33.02,180),
 ("53","XTAL_N","input",17.78,-35.56,180),("54","XTAL_P","input",17.78,-38.1,180),
 ("55","VDDA","power_in",17.78,-40.64,180),("56","VDDA","power_in",17.78,-43.18,180),
 ("57","GND_EP","power_in",0,-48.26,90)]))
blocks.append(sym("ModP_FRTC1337S","U",[("1","X1","input",-7.62,2.54,0),("2","X2","input",-7.62,-2.54,0),("3","VBAT","power_in",7.62,-5.08,180),("4","GND","power_in",7.62,-2.54,180),("5","SDA","bidirectional",7.62,0,180),("6","SCL","input",7.62,2.54,180),("7","SQW","output",7.62,5.08,180),("8","VCC","power_in",-7.62,5.08,0)]))
blocks.append(sym("ModP_OSC3225","Y",[("1","OE","input",-7.62,0,0),("2","GND","power_in",-7.62,-5.08,0),("3","OUT","output",7.62,0,180),("4","VDD","power_in",7.62,5.08,180)]))
blocks.append(gen("ModP_R","R",[P("1",-5.08,0,0),P("2",5.08,0,180)]))
blocks.append(gen("ModP_SHUNT4","RS",[("1","P+","passive",-10.16,0,0),("2","P-","passive",10.16,0,180),("3","S+","passive",-5.08,-7.62,90),("4","S-","passive",5.08,-7.62,90)]))
blocks.append(gen("ModP_C","C",[P("1",-5.08,0,0),P("2",5.08,0,180)]))
blocks.append(gen("ModP_D","D",[P("1",-5.08,0,0),P("2",5.08,0,180)]))
blocks.append(gen("ModP_FUSE","F",[P("1",-5.08,0,0),P("2",5.08,0,180)]))
blocks.append(gen("ModP_XTAL4","Y",[("1","XI","passive",-5.08,2.54,0),("2","GND1","passive",-5.08,-2.54,0),("3","XO","passive",5.08,2.54,180),("4","GND2","passive",5.08,-2.54,180)]))
blocks.append(gen("ModP_XTAL","Y",[P("1",-5.08,0,0),P("2",5.08,0,180)]))
blocks.append(gen("ModP_TP","TP",[("1","1","passive",0,0,270)]))
blocks.append(gen("ModP_GND","#PWR",[("1","GND","power_in",0,0,90)]))
blocks.append(gen("ModP_PWR","#PWR",[("1","PWR","power_out",0,0,270)]))
blocks.append(gen("ModP_CONN2","J",[P("1",-5.08,2.54,0),P("2",-5.08,-2.54,0)]))
blocks.append(gen("ModP_CONN6","J",[(str(i+1),str(i+1),"passive",-5.08,6.35-2.54*i,0) for i in range(6)]))
blocks.append(gen("ModP_CONN3","J",[P("1",-5.08,5.08,0),P("2",-5.08,0,0),P("3",-5.08,-5.08,0)]))
blocks.append(gen("ModP_CONN14","J",[(str(i+1),str(i+1),"passive",-5.08,15.24-5.08*i,0) for i in range(14)]))
blocks.append(gen("ModP_SD","J",[(str(k+1),f"P{k+1}","bidirectional",-7.62,10.16-2.54*k,0) for k in range(9)] + [("10","DET","passive",7.62,10.16,180),("SH","SHIELD","passive",7.62,5.08,180)]))
out='(kicad_symbol_lib (version 20231120) (generator "ModP_gen")\n'+"\n".join(blocks)+"\n)\n"
(LIB/"Mod_P_Trazador7.kicad_sym").write_text(out)
print("lib limpia:", len(blocks), "balance:", out.count("(")-out.count(")"))
sys.path.insert(0, str(Path.home()/'.hermes/skills/kicad/scripts'))
from sexp_parser import parse
n=parse(out); syms=[c for c in n if isinstance(c,list) and c and c[0]=='symbol']
print("symbols parseados:", len(syms))
